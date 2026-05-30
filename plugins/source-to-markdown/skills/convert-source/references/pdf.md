# PDF notes

markitdown extracts the **text layer** of a PDF. It does not OCR in this skill's setup.

## Two kinds of PDF

- **Text-based PDF** (exported from Word, LaTeX, "print to PDF"): has a real text layer. markitdown extracts it well, including headings and most tables.
- **Scanned PDF** (photos/scans of pages): has NO text layer — just images. markitdown returns little or nothing.

## How to tell after conversion

If the output is empty or near-empty for a multi-page PDF, it is almost certainly a scan.

- Do NOT report success on empty output.
- Tell the user the PDF is image-only and needs OCR — point them to an OCR tool (e.g. `ocrmypdf` to add a text layer, then re-run convert-source; or a vision-LLM OCR path). OCR itself is out of scope for this skill.

## Tables and layout

Complex multi-column layouts and intricate tables may convert imperfectly. Spot-check tables in the output against the source.

## convert-source vs reading inline

Claude can read a text-based PDF inline without any conversion. Use convert-source when you want a **saved `.md` artifact** — to diff, cite, search, or feed into a pipeline. For a quick one-off look, reading the PDF inline is fine.
