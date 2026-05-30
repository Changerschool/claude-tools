"""Scrape a public Telegram channel via the t.me/s web preview into per-post Markdown."""
from __future__ import annotations

import argparse
import json
import random
import re
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as html_to_md

BASE_URL = "https://t.me/s"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.6367.208 Safari/537.36"
)
_BG_URL_RE = re.compile(r"background-image:\s*url\(['\"]?(?P<url>[^'\")]+)['\"]?\)")


@dataclass
class Post:
    message_id: int
    datetime: str
    views: str | None
    text_md: str
    media_urls: list[str]


def parse_page(html: str) -> list[Post]:
    soup = BeautifulSoup(html, "html.parser")
    posts: list[Post] = []
    for node in soup.select("div.tgme_widget_message[data-post]"):
        try:
            message_id = int(node["data-post"].split("/")[-1])
        except (ValueError, KeyError, IndexError):
            continue
        time_el = node.select_one(".tgme_widget_message_date time[datetime]")
        dt = time_el["datetime"] if time_el else ""
        views_el = node.select_one(".tgme_widget_message_views")
        views = views_el.get_text(strip=True) if views_el else None
        text_el = node.select_one(".tgme_widget_message_text")
        text_md = html_to_md(text_el.decode_contents()).strip() if text_el else ""
        media_urls: list[str] = []
        for styled in node.select("[style*='background-image']"):
            match = _BG_URL_RE.search(styled.get("style", ""))
            # Skip inline emoji (rendered as background-image from telegram.org/img/emoji).
            if match and "/img/emoji/" not in match.group("url"):
                media_urls.append(match.group("url"))
        posts.append(Post(message_id, dt, views, text_md, media_urls))
    return posts


def post_to_markdown(post: Post, channel: str) -> str:
    lines = [
        "---",
        f"channel: {channel}",
        f"message_id: {post.message_id}",
        f"date: {post.datetime}",
        f"url: https://t.me/{channel}/{post.message_id}",
    ]
    if post.views:
        lines.append(f'views: "{post.views}"')
    if post.media_urls:
        lines.append("media:")
        lines.extend(f"  - {url}" for url in post.media_urls)
    lines += ["---", "", post.text_md, ""]
    return "\n".join(lines)


def post_filepath(post: Post, channel: str, out_dir: Path) -> Path:
    out_dir = Path(out_dir)
    if post.datetime:
        dt = datetime.fromisoformat(post.datetime)
        folder = out_dir / channel / f"{dt.year:04d}" / f"{dt.month:02d}"
        name = f"{dt.strftime('%Y-%m-%d_%H%M')}_{post.message_id}.md"
    else:
        folder = out_dir / channel / "undated"
        name = f"{post.message_id}.md"
    return folder / name


def load_state(channel_dir: Path) -> dict:
    state_file = Path(channel_dir) / "_state.json"
    if state_file.exists():
        return json.loads(state_file.read_text(encoding="utf-8"))
    return {}


def save_state(channel_dir: Path, state: dict) -> None:
    channel_dir = Path(channel_dir)
    channel_dir.mkdir(parents=True, exist_ok=True)
    (channel_dir / "_state.json").write_text(
        json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _state_dict(newest_seen, oldest_seen, oldest_reached, total_saved) -> dict:
    return {
        "newest_seen": newest_seen,
        "oldest_seen": oldest_seen,
        "oldest_reached": oldest_reached,
        "last_run": datetime.now().isoformat(timespec="seconds"),
        "total_saved": total_saved,
    }


def normalize_channel(value: str) -> str:
    value = value.strip()
    match = re.search(r"t\.me/(?:s/)?(@?[\w\d_]+)", value)
    if match:
        value = match.group(1)
    return value.lstrip("@")


def fetch_page(channel: str, before: int | None = None, timeout: int = 20) -> str:
    params = {"before": before} if before is not None else None
    resp = requests.get(
        f"{BASE_URL}/{channel}",
        params=params,
        headers={"User-Agent": USER_AGENT},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.text


def fetch_with_backoff(fetcher, channel, before, sleep=time.sleep, max_attempts=4):
    wait = 2
    last_exc = None
    for attempt in range(max_attempts):
        try:
            return fetcher(channel, before)
        except Exception as exc:  # network / HTTP 429 / etc.
            last_exc = exc
            if attempt < max_attempts - 1:
                sleep(wait)
                wait *= 2
    raise RuntimeError(f"failed to fetch channel '{channel}' (before={before}): {last_exc}")


def run(channel, out_dir, mode="forward", max_requests=50, delay=2.0,
        fetcher=fetch_page, sleep=time.sleep):
    out_dir = Path(out_dir)
    channel_dir = out_dir / channel
    state = load_state(channel_dir)
    newest_seen = state.get("newest_seen")
    oldest_seen = state.get("oldest_seen")
    oldest_reached = state.get("oldest_reached", False)
    total_saved = state.get("total_saved", 0)
    start_newest = newest_seen

    # Nothing left to backfill if we already walked to the channel's start.
    if mode == "backfill" and oldest_reached:
        return {
            "requests_made": 0,
            "saved_this_run": 0,
            "newest_seen": newest_seen,
            "oldest_seen": oldest_seen,
            "oldest_reached": True,
            "total_saved": total_saved,
        }

    before = oldest_seen if (mode == "backfill" and oldest_seen) else None
    requests_made = 0
    saved_this_run = 0

    while max_requests == 0 or requests_made < max_requests:
        html = fetch_with_backoff(fetcher, channel, before, sleep)
        requests_made += 1
        posts = parse_page(html)

        if not posts:
            if mode == "backfill":
                oldest_reached = True
                save_state(channel_dir, _state_dict(newest_seen, oldest_seen, oldest_reached, total_saved))
            break

        ids = [p.message_id for p in posts]
        page_min, page_max = min(ids), max(ids)

        to_save = posts
        if mode == "forward" and start_newest is not None:
            to_save = [p for p in posts if p.message_id > start_newest]

        for post in to_save:
            path = post_filepath(post, channel, out_dir)
            if path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(post_to_markdown(post, channel), encoding="utf-8")
            saved_this_run += 1
            total_saved += 1

        newest_seen = page_max if newest_seen is None else max(newest_seen, page_max)
        oldest_seen = page_min if oldest_seen is None else min(oldest_seen, page_min)
        save_state(channel_dir, _state_dict(newest_seen, oldest_seen, oldest_reached, total_saved))

        if mode == "forward" and start_newest is not None and page_min <= start_newest:
            break

        # Safety: if the cursor didn't advance (server echoed the boundary post),
        # stop instead of looping forever — matters most when --max-requests is 0.
        if page_min == before:
            break
        before = page_min
        if max_requests == 0 or requests_made < max_requests:
            sleep(delay + random.uniform(0, delay * 0.5))

    return {
        "requests_made": requests_made,
        "saved_this_run": saved_this_run,
        "newest_seen": newest_seen,
        "oldest_seen": oldest_seen,
        "oldest_reached": oldest_reached,
        "total_saved": total_saved,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scrape a public Telegram channel via t.me/s into per-post Markdown."
    )
    parser.add_argument("channel", help="channel username (without @) or a t.me URL")
    parser.add_argument("--mode", choices=["forward", "backfill"], default="forward")
    parser.add_argument("--max-requests", type=int, default=50,
                        help="max pages to fetch this run (0 = no cap)")
    parser.add_argument("--delay", type=float, default=2.0,
                        help="base delay in seconds between page requests")
    parser.add_argument("--out", default=".", help="output directory (default: cwd)")
    args = parser.parse_args(argv)

    channel = normalize_channel(args.channel)
    result = run(channel, args.out, mode=args.mode,
                 max_requests=args.max_requests, delay=args.delay)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
