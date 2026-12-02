# Введение в агенты и Function Calling

Материалы статьи для Хабра: текст, рабочие примеры и заметки для публикации.

Основной сценарий — ассистент магазина DCORP Shop. Рядом — безопасный финансовый ассистент и роутер инструментов. Сначала цикл собирается на чистом Python и Chat Completions API, затем тот же магазин переносится на LangChain `create_agent`.

## Что внутри

| Путь | Зачем |
| --- | --- |
| [article/habr.md](article/habr.md) | Текст статьи в Habr Flavored Markdown |
| [article/publication.md](article/publication.md) | Хабы, теги и подсказки для публикации |
| [examples/](examples/) | Запускаемые примеры по главам |

## Примеры

| Файл | Что показывает |
| --- | --- |
| `01_chat_without_tools.py` | Почему чат без инструментов галлюцинирует статусы |
| `02_function_calling.py` | Один ход Function Calling |
| `03_agent_loop.py` | Полноценный агентный цикл на Python |
| `04_multi_tools.py` | Параллельные инструменты в одном ходе |
| `05_langchain_agent.py` | Тот же магазин через `create_agent` |
| `06_langchain_memory.py` | Память диалога и structured output |
| `07_secure_finance_tools.py` | Финансовые tools без `user_id` в схеме для LLM |
| `08_tool_router.py` | Роутер групп инструментов для экономии контекста |

## Локальное окружение

Проект поднимается целиком в Docker: Python-зависимости и локальная модель через [Ollama](https://ollama.com). Облачный ключ OpenAI не нужен. Модель по умолчанию — `qwen2.5:7b` (умеет tool calling, первый запуск скачивает около 5 ГБ).

```bash
docker compose up -d --build
docker compose exec app python 03_agent_loop.py
```

Или через Makefile:

```bash
make up
make example EXAMPLE=03_agent_loop.py
make shell
make down
```

Каталог `examples/` смонтирован в контейнер, правки скриптов видны без пересборки. Модель лежит в volume `ollama_data` и не скачивается заново.

Другая модель:

```bash
OLLAMA_MODEL=qwen2.5:3b docker compose up -d --build
```

На машине с NVIDIA GPU:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Ollama с хоста доступен на `http://localhost:11434`. Примеры можно гонять и без контейнера `app`, если выставить в `examples/.env`:

```bash
OPENAI_API_KEY=local
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_MODEL=qwen2.5:7b
```

## Как запустить без Docker

Нужен Python 3.11+ и ключ OpenAI.

```bash
cd examples
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

В `examples/.env` укажите ключ:

```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

Дальше по порядку:

```bash
python 01_chat_without_tools.py
python 02_function_calling.py
python 03_agent_loop.py
python 04_multi_tools.py
python 05_langchain_agent.py
python 06_langchain_memory.py
python 07_secure_finance_tools.py
python 08_tool_router.py
```

Модель должна поддерживать tool calling. Если меняете провайдера, поправьте `OPENAI_MODEL` и при необходимости код клиента.

## Публикация на Хабре

1. Откройте [article/habr.md](article/habr.md).
2. В редакторе Хабра включите markdown-режим до начала вставки.
3. Заголовок статьи лучше вставить в поле названия, а не дублировать как `#` в теле.
4. Хабы, теги и лид — в [article/publication.md](article/publication.md).
5. Отметьте материал как обучающий.
6. Перед публикацией прогоните предпросмотр: спойлеры и блоки кода на Хабре чувствительны к пустым строкам.
