---
name: fetch-telegram-channel
description: Use when the user wants to scrape/download a public Telegram channel's posts into Markdown files — e.g. "выкачай телеграм-канал @name", "scrape this t.me channel", "собери посты канала в md". Public channels only, incremental and resumable.
---

# fetch-telegram-channel

Scrape a **public** Telegram channel via the `t.me/s/<channel>` web preview into one Markdown file per post. Runs the bundled Python script — do NOT re-implement scraping by hand.

## Scope

- **In scope:** public channels, post text + metadata (id, date, views) + media URLs (links, not downloaded).
- **Out of scope:** private channels and MTProto/Telethon (need auth); downloading media; non-Telegram sources.

## Prerequisites

The script needs `requests` in the project venv (`beautifulsoup4`/`markdownify` come with markitdown):

```bash
~/.cache/source-to-markdown/venv/bin/pip install requests
```

If that venv does not exist yet, set it up first (see the convert-source skill's `references/setup.md`).

## Procedure

1. **Normalize the channel** — accept `@name`, `name`, or a `t.me/...` URL; the script handles all three.
2. **Pick the mode:**
   - First time on a channel, or "get everything": run default (`forward`) — on a fresh channel it pulls history down to `--max-requests` pages.
   - Already scraped and want only new posts: `--mode forward` again (stops at the newest already-saved post).
   - Want to keep going further back: `--mode backfill` (continues from the oldest saved post toward the channel start).
3. **Run it.** `telegram_channel.py` sits in **this skill's own folder** — use its
   absolute path (the directory this SKILL.md was loaded from); do NOT hardcode a
   guessed project-relative path:
   ```bash
   ~/.cache/source-to-markdown/venv/bin/python "<this-skill-dir>/telegram_channel.py" <channel> --out <dir>
   ```
   Useful flags: `--max-requests N` (page cap per run, default 50; `0` = no cap), `--delay S` (seconds between pages, default 2.0), `--mode backfill`.
4. **Report the JSON result** the script prints (`saved_this_run`, `requests_made`, cursors) and where files landed: `<dir>/<channel>/YYYY/MM/*.md` plus `_state.json`.

## Edge cases

- **Not a public channel / not found** → the page has no posts; the script saves nothing. Tell the user the channel isn't publicly previewable (private channels need MTProto, which is out of scope).
- **Rate-limited / network errors** → the script backs off and, if it still fails, stops with the cursor saved. Just re-run later to resume — no duplicates.
- **Big channel** → expect several `--mode backfill` runs; each is bounded by `--max-requests`. Raise it cautiously to avoid IP blocks.

## Avoid

- Do not lower `--delay` aggressively or remove the cap on large channels — that invites rate-limiting.
- Do not attempt private channels or media downloads with this tool.
