import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import telegram_channel as tc

FIXTURE = (Path(__file__).parent / "fixtures" / "page.html").read_text(encoding="utf-8")


def test_parse_returns_posts_in_order():
    posts = tc.parse_page(FIXTURE)
    assert [p.message_id for p in posts] == [100, 99]


def test_parse_extracts_datetime_and_views():
    first = tc.parse_page(FIXTURE)[0]
    assert first.datetime == "2026-05-30T17:43:00+00:00"
    assert first.views == "1.66M"


def test_parse_converts_text_to_markdown():
    first = tc.parse_page(FIXTURE)[0]
    assert "Hello **world**" in first.text_md
    assert "[link](https://example.com)" in first.text_md


def test_parse_extracts_media_and_handles_empty_text():
    second = tc.parse_page(FIXTURE)[1]
    assert second.media_urls == ["https://cdn.telegram-cdn.org/file/photo99.jpg"]
    assert second.text_md == ""


def test_parse_empty_page_returns_empty_list():
    assert tc.parse_page("<html><body></body></html>") == []


def test_parse_excludes_inline_emoji_images():
    # Post 100's text contains an inline emoji rendered via background-image;
    # it must NOT be captured as post media, while the real photo on post 99 is.
    posts = tc.parse_page(FIXTURE)
    assert posts[0].media_urls == []
    assert posts[1].media_urls == ["https://cdn.telegram-cdn.org/file/photo99.jpg"]


def test_post_to_markdown_includes_frontmatter_and_body():
    p = tc.Post(425, "2026-05-30T17:43:00+00:00", "1.66M", "Hello **world**", ["https://x/y.jpg"])
    out = tc.post_to_markdown(p, "durov")
    assert out.startswith("---\n")
    assert "channel: durov" in out
    assert "message_id: 425" in out
    assert "url: https://t.me/durov/425" in out
    assert 'views: "1.66M"' in out
    assert "  - https://x/y.jpg" in out
    assert out.rstrip().endswith("Hello **world**")


def test_post_filepath_uses_date_layout(tmp_path):
    p = tc.Post(425, "2026-05-30T17:43:00+00:00", None, "", [])
    path = tc.post_filepath(p, "durov", tmp_path)
    assert path == tmp_path / "durov" / "2026" / "05" / "2026-05-30_1743_425.md"


def test_state_roundtrip(tmp_path):
    channel_dir = tmp_path / "durov"
    assert tc.load_state(channel_dir) == {}
    tc.save_state(channel_dir, {"newest_seen": 100, "oldest_seen": 97})
    loaded = tc.load_state(channel_dir)
    assert loaded["newest_seen"] == 100
    assert loaded["oldest_seen"] == 97


def test_normalize_channel_handles_url_at_and_plain():
    assert tc.normalize_channel("https://t.me/s/durov") == "durov"
    assert tc.normalize_channel("https://t.me/durov/425") == "durov"
    assert tc.normalize_channel("@durov") == "durov"
    assert tc.normalize_channel("durov") == "durov"


def test_fetch_with_backoff_retries_then_succeeds():
    calls = {"n": 0}

    def flaky(channel, before=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("boom")
        return "ok"

    out = tc.fetch_with_backoff(flaky, "durov", None, sleep=lambda s: None)
    assert out == "ok"
    assert calls["n"] == 3


def test_fetch_with_backoff_gives_up_and_raises():
    def always_fails(channel, before=None):
        raise RuntimeError("down")

    try:
        tc.fetch_with_backoff(always_fails, "durov", None, sleep=lambda s: None)
        assert False, "expected RuntimeError"
    except RuntimeError as exc:
        assert "durov" in str(exc)


import json as _json


def _page_html(items):
    blocks = []
    for mid, dt in items:
        blocks.append(
            f'<div class="tgme_widget_message" data-post="durov/{mid}">'
            f'<a class="tgme_widget_message_date"><time datetime="{dt}"></time></a>'
            f'<div class="tgme_widget_message_text">post {mid}</div></div>'
        )
    return "<html><body>" + "".join(blocks) + "</body></html>"


def _fetcher(pages):
    def fetch(channel, before=None):
        return pages.get(before, "")
    return fetch


def test_run_first_pass_writes_all_and_records_cursors(tmp_path):
    pages = {
        None: _page_html([(100, "2026-05-30T17:43:00+00:00"), (99, "2026-05-29T08:00:00+00:00")]),
        99: _page_html([(98, "2026-05-28T08:00:00+00:00"), (97, "2026-05-27T08:00:00+00:00")]),
        97: "",
    }
    result = tc.run("durov", tmp_path, max_requests=10, delay=0, fetcher=_fetcher(pages))
    assert result["saved_this_run"] == 4
    md_files = list((tmp_path / "durov").rglob("*.md"))
    assert len(md_files) == 4
    state = _json.loads((tmp_path / "durov" / "_state.json").read_text())
    assert state["newest_seen"] == 100
    assert state["oldest_seen"] == 97


def test_run_forward_second_pass_writes_no_duplicates(tmp_path):
    page = _page_html([(100, "2026-05-30T17:43:00+00:00"), (99, "2026-05-29T08:00:00+00:00")])
    tc.run("durov", tmp_path, max_requests=10, delay=0, fetcher=_fetcher({None: page, 99: ""}))
    result = tc.run("durov", tmp_path, max_requests=10, delay=0, fetcher=_fetcher({None: page}))
    assert result["saved_this_run"] == 0
    assert len(list((tmp_path / "durov").rglob("*.md"))) == 2


def test_run_respects_max_requests(tmp_path):
    pages = {
        None: _page_html([(100, "2026-05-30T17:43:00+00:00")]),
        100: _page_html([(99, "2026-05-29T08:00:00+00:00")]),
        99: _page_html([(98, "2026-05-28T08:00:00+00:00")]),
    }
    result = tc.run("durov", tmp_path, max_requests=2, delay=0, fetcher=_fetcher(pages))
    assert result["requests_made"] == 2


def test_run_breaks_when_cursor_does_not_advance(tmp_path):
    # Server echoes the same single-post page for every cursor; with no request cap
    # the loop must still terminate instead of spinning forever.
    page = _page_html([(500, "2026-05-30T17:43:00+00:00")])
    result = tc.run("durov", tmp_path, mode="backfill", max_requests=0, delay=0,
                    fetcher=_fetcher({None: page, 500: page}))
    assert result["requests_made"] == 2


def test_run_backfill_skips_when_oldest_reached(tmp_path):
    channel_dir = tmp_path / "durov"
    tc.save_state(channel_dir, {"newest_seen": 100, "oldest_seen": 1,
                                "oldest_reached": True, "total_saved": 5})

    def boom(channel, before=None):
        raise AssertionError("fetcher must not be called when oldest_reached")

    result = tc.run("durov", tmp_path, mode="backfill", max_requests=10, delay=0, fetcher=boom)
    assert result["requests_made"] == 0
    assert result["oldest_reached"] is True
