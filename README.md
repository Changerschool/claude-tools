# claude-tools

Marketplace плагинов Claude Code от Changerschool. Сейчас содержит один плагин —
**`source-to-markdown`** — с двумя скилами для превращения источников в Markdown.

## Установка

В Claude Code выполните:

```
/plugin marketplace add Changerschool/claude-tools
/plugin install source-to-markdown@changerschool
```

После установки скилы доступны и подхватываются автоматически по запросу:

- `/source-to-markdown:convert-source`
- `/source-to-markdown:fetch-telegram-channel`

## Что внутри

### convert-source
Конвертирует документ (PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML) в чистый
Markdown через [markitdown](https://github.com/microsoft/markitdown). **Только
конвертация** — без пересказа и анализа. Для аудио/видео, YouTube, Telegram, веб-
страниц и сканов скил подсказывает правильный инструмент вместо markitdown.

### fetch-telegram-channel
Выкачивает посты **публичного** Telegram-канала через веб-превью `t.me/s/<канал>`
в один Markdown-файл на пост (текст + метаданные + ссылки на медиа). Инкрементально
и с возобновлением: повторный запуск добирает только новое, режим `backfill` идёт
вглубь истории. Приватные каналы и скачивание медиа — вне области.

## Требования

- **Python 3.**
- Общий virtualenv `~/.cache/source-to-markdown/venv` — создаётся один раз и
  переживает обновления плагина. Скил `convert-source` показывает команды установки
  (`references/setup.md`) и просит подтверждение перед изменением окружения.
  `fetch-telegram-channel` доустанавливает в тот же venv пакет `requests`.

## Разработка

Тесты скрейпера Telegram (нужны `pytest`, `requests`, `beautifulsoup4`, `markdownify`):

```bash
cd plugins/source-to-markdown/skills/fetch-telegram-channel
python3 -m pytest -q
```

## Лицензия

[MIT](LICENSE).
