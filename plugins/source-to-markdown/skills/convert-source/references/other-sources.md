# Non-document sources — use these tools instead

This skill converts *document files*. The sources below are NOT document conversion — use the right tool, then (where noted) feed the result back into convert-source. Save results next to the project's other sources, e.g. `<slug>.transcript.md` / `<slug>.html`.

## Audio / video → transcribe with Whisper

markitdown's built-in audio path uses weak defaults (English-first, online). Use a real Whisper instead.

**Groq (free tier, fast)** — needs `GROQ_API_KEY` in the environment (e.g. `source .env`):

```bash
curl -s https://api.groq.com/openai/v1/audio/transcriptions \
  -H "Authorization: Bearer $GROQ_API_KEY" \
  -F "file=@<path-to-audio>" \
  -F "model=whisper-large-v3" \
  -F "response_format=text" > "<slug>.transcript.md"
```

**OpenAI (~$0.006/min)** — needs `OPENAI_API_KEY`:

```bash
curl -s https://api.openai.com/v1/audio/transcriptions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -F "file=@<path-to-audio>" \
  -F "model=whisper-1" \
  -F "response_format=text" > "<slug>.transcript.md"
```

For Russian audio, whisper-large auto-detects the language and handles it well.

## YouTube → fetch the existing transcript

No download needed, no API key. Take the **11-character video ID** from the URL (works for any shape: `watch?v=`, `youtu.be/`, `/shorts/`, `/live/`), then:

```bash
curl -s "https://youtubetranscribe.khabaroff.studio/transcript/<VIDEO_ID>" > "<slug>.transcript.json"
```

Returns JSON with timestamps (TXT/VTT also available from the same service).

## Telegram → fetch as HTML, then convert with this skill

```bash
curl -sL "<t.me-url>?embed=1" -A "Mozilla/5.0" > "<slug>.html"
```

Then run convert-source on `<slug>.html` — HTML is in scope. Use `https://t.me/s/<channel>` for a public feed preview.

## A web page / URL (not a local file)

convert-source is for *local files*. To turn a URL into Markdown, use Exa MCP (`web_fetch_exa`) or the WebFetch tool instead.

## Scanned / image-only PDF or images → OCR first

These have no text layer. Add one with `ocrmypdf` (then run convert-source), or use a vision-LLM OCR path. See `pdf.md`.
