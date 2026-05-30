# Office notes (DOCX / PPTX / XLSX)

## XLSX (Excel)

- Each **sheet** becomes a section; tabular data becomes a Markdown table.
- A workbook with many sheets produces a long file — that's expected.
- Formulas are converted to their **computed values**, not the formula text.
- Charts and embedded images are not represented as data.

## PPTX (PowerPoint)

- Each **slide** becomes a section, in slide order.
- Slide text, titles, and tables are extracted; speaker notes and embedded media generally are not.

## DOCX (Word)

- Headings, lists, and tables map to their Markdown equivalents.
- Tracked changes, comments, and embedded objects are not reliably represented — spot-check if the source uses them heavily.
