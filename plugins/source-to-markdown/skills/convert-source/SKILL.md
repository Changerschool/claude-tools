---
name: convert-source
description: Use when the user wants to convert a document source file (PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML) into clean Markdown — e.g. "convert this PDF to markdown", "разбери этот источник в markdown", "сделай markdown из этого docx". Conversion only; does not summarize or analyze content.
---

# convert-source

Convert a document file to clean Markdown using [markitdown](https://github.com/microsoft/markitdown). Conversion only — do NOT summarize, analyze, or restructure the content.

## Scope

**In scope:** PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML.

**Out of scope — do NOT convert with markitdown. Redirect to the right tool (exact recipes in `references/other-sources.md`):**
- **Audio / video** → transcribe with Whisper (Groq free tier / OpenAI).
- **YouTube URLs** → fetch the transcript via the youtubetranscribe endpoint.
- **Telegram posts** → fetch as HTML (`?embed=1`), then convert that HTML with this skill.
- **Web page / URL** (not a local file) → use Exa `web_fetch_exa` or the WebFetch tool.
- **Scanned / image-only files** → OCR first (e.g. `ocrmypdf`); see `references/pdf.md`.

markitdown *extracts existing* text and structure from document files. Speech-to-text (audio, YouTube) and live web fetches are different jobs — read `references/other-sources.md` for the exact commands.

## Procedure

1. **Identify the source type** from extension/content. If it is out of scope (audio/video/YouTube/Telegram/URL/scan), do not markitdown-convert it — give the right-tool recipe from `references/other-sources.md`. Stop.

2. **Check markitdown is available** in the shared venv:
   - Run: `~/.cache/source-to-markdown/venv/bin/markitdown --version`
   - If it fails (no venv / not installed), read `references/setup.md` and follow it. Do NOT install silently — show the commands and confirm before changing the environment.

3. **Read format notes if needed:**
   - PDF → read `references/pdf.md` (text layer vs scan).
   - DOCX / PPTX / XLSX → read `references/office.md`.
   - HTML / CSV / JSON / XML → no notes needed; convert directly.

4. **Convert:**
   - Run: `~/.cache/source-to-markdown/venv/bin/markitdown "<path-to-file>"`
   - markitdown prints Markdown to stdout.

5. **Place the result:**
   - Default: write next to the source — `report.pdf` → `report.md` (same folder).
   - If the user named an output folder, write there instead.
   - For a short result, you may also show it directly in chat.
   - Always print the final output path.

## Edge cases

- **markitdown not installed** → follow `references/setup.md`; never auto-install silently.
- **Scanned PDF (little/no text extracted)** → output will be nearly empty. Say so and note OCR is required — do NOT report success on an empty result.
- **Out-of-scope file** → refuse with the right-tool pointer (see Scope).
- **Missing / corrupt file** → report the error plainly; never fabricate output.
- **Target `.md` already exists** → mention it before overwriting.

## Avoid

- Summarizing, analyzing, or reformatting the converted content (conversion only).
- Installing into the system Python — always the shared `~/.cache/source-to-markdown/venv`.
- Silent overwrite of an existing `.md`.
