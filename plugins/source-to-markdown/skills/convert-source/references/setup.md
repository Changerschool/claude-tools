# Setup: markitdown in a shared venv

markitdown is a Python tool. Install it into a **stable virtualenv in your home
directory** so it survives plugin updates and is shared across all projects —
never the system Python, and never a per-project `.venv` (this skill ships as a
plugin and has no project root of its own).

Canonical location: `~/.cache/source-to-markdown/venv`

## 1. Create the venv and install (document extras only)

```bash
python3 -m venv ~/.cache/source-to-markdown/venv
~/.cache/source-to-markdown/venv/bin/pip install 'markitdown[pdf,docx,pptx,xlsx]'
```

Only document extras are installed — no audio/OCR dependencies (out of scope for
this skill). HTML, CSV, JSON, and XML are handled by markitdown's core and need
no extra.

## 2. Verify

```bash
~/.cache/source-to-markdown/venv/bin/markitdown --version
```

If this prints a version, conversion is ready.

## Notes

- Show these commands to the user and confirm before running them — do not change
  the environment silently.
- If `python3` is missing, ask the user to install Python 3 first.
- The `fetch-telegram-channel` skill reuses this same venv (plus `requests`).
