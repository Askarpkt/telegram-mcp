# telegram-mcp: MCP-сервер Telegram только для чтения

> Local read-only Telegram MCP server (FastMCP + Telethon) that lets an AI assistant (Claude Code, Claude Desktop) list chats, read and search messages and download files. Sending is intentionally not implemented.

Свой [MCP](https://modelcontextprotocol.io)-сервер, через который ИИ-ассистент получает доступ к вашему Telegram. Доступ **только на чтение**: функции отправки сообщений нет намеренно, поэтому ассистент не может ничего написать от вашего имени.

## Инструменты

| Инструмент | Что делает |
| --- | --- |
| `list_chats(limit, unread_only)` | Список чатов, можно только с непрочитанными |
| `read_messages(chat, limit, days, from_user)` | Сообщения чата с фильтром по дням и автору |
| `search_messages(query, chat, limit)` | Поиск по всем чатам или по одному |
| `get_message(chat, message_id)` | Одно сообщение целиком |
| `download_media(chat, message_id)` | Скачивание файла из сообщения в папку `downloads/` |

## Стек
Python 3.11+ · [FastMCP](https://github.com/modelcontextprotocol/python-sdk) · Telethon · python-dotenv · uv

## Запуск
1. Получите `api_id` и `api_hash` на https://my.telegram.org. Скопируйте `.env.example` в `.env` и заполните.
2. Войдите один раз по QR-коду: `uv run login.py` (Telegram → Настройки → Устройства → Подключить устройство). Если включён облачный пароль, скрипт его запросит.
3. Проверка: `uv run selftest.py` покажет 5 последних чатов.
4. Подключите сервер к Claude Code:
   ```bash
   claude mcp add telegram -- uv --directory /путь/к/telegram-mcp run server.py
   ```

## Безопасность
- Файлы `.env` и `telegram.session` (по сути ключ от вашего аккаунта) в `.gitignore`. Никому их не передавайте.
- Отправки, удаления и изменения сообщений в коде нет.

## Автор
Аскар Туганбай · [github.com/Askarpkt](https://github.com/Askarpkt)
