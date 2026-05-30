# Setup: markitdown in a local .venv

markitdown is a Python tool. Install it into a **local `.venv`** in the project root — never the system Python.

## 1. Keep .venv out of git

Before creating the venv, make sure `.venv/` is ignored:

```bash
grep -qxF '.venv/' .gitignore 2>/dev/null || echo '.venv/' >> .gitignore
```

## 2. Create the venv and install (document extras only)

```bash
python3 -m venv .venv
./.venv/bin/pip install 'markitdown[pdf,docx,pptx,xlsx]'
```

Only document extras are installed — no audio/OCR dependencies (out of scope for this skill). HTML, CSV, JSON, and XML are handled by markitdown's core and need no extra.

## 3. Verify

```bash
./.venv/bin/markitdown --version
```

If this prints a version, conversion is ready.

## Notes

- Show these commands to the user and confirm before running them — do not change the environment silently.
- If `python3` is missing, ask the user to install Python 3 first.
