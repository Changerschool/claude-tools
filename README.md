# claude-tools

Marketplace плагинов Claude Code от Changerschool. Содержит два плагина:

- **`source-to-markdown`** — превращение источников (PDF, DOCX, Telegram-каналы, …) в чистый Markdown.
- **`edu-council`** — «педсовет» из 10 мыслителей образования: собрать совет на вопрос или обсудить идею 1-на-1.

## Установка

Добавьте маркетплейс один раз:

```
/plugin marketplace add Changerschool/claude-tools
```

Затем поставьте нужные плагины:

```
/plugin install source-to-markdown@changerschool
/plugin install edu-council@changerschool
```

После установки скилы подхватываются автоматически по запросу.

## source-to-markdown

Скилы: `/source-to-markdown:convert-source`, `/source-to-markdown:fetch-telegram-channel`.

### convert-source
Конвертирует документ (PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML) в чистый Markdown
через [markitdown](https://github.com/microsoft/markitdown). **Только конвертация** —
без пересказа и анализа. Для аудио/видео, YouTube, Telegram, веб-страниц и сканов скил
подсказывает правильный инструмент вместо markitdown.

### fetch-telegram-channel
Выкачивает посты **публичного** Telegram-канала через веб-превью `t.me/s/<канал>` в один
Markdown-файл на пост (текст + метаданные + ссылки на медиа). Инкрементально и с
возобновлением; режим `backfill` идёт вглубь истории. Приватные каналы и скачивание
медиа — вне области.

**Требования:** Python 3 и общий virtualenv `~/.cache/source-to-markdown/venv`
(создаётся один раз и переживает обновления плагина). Подробности — в
[`plugins/source-to-markdown`](plugins/source-to-markdown).

## edu-council

«Педсовет» мыслителей образования для брейншторма о применении находок к собственным
образовательным продуктам. Два режима:

- **Педсовет** — «давай соберём педсовет …» или `edu-council <вопрос>`: 3–4 релевантных
  мыслителя параллельно дают взгляды, на выходе — отчёт, заостряющий твой вопрос (не вердикт).
- **Диалог 1-на-1** — «давай обсудим с мудрецом <имя>» или `edu-talk <имя>`: агент сам
  становится персоной и ведёт живой брейншторм (лучше запускать в новом окне).

Список из 10 персон и как добавлять своих — в [`plugins/edu-council`](plugins/edu-council).

## Разработка

Тесты скрейпера Telegram (нужны `pytest`, `requests`, `beautifulsoup4`, `markdownify`):

```bash
cd plugins/source-to-markdown/skills/fetch-telegram-channel
python3 -m pytest -q
```

## Лицензия

[MIT](LICENSE).
