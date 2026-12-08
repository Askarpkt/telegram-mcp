"""Локальный MCP-сервер Telegram — только чтение и скачивание файлов.
Отправки сообщений здесь нет намеренно."""
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from telethon import TelegramClient
from telethon.utils import get_display_name

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")
DOWNLOADS = Path(os.environ.get("TG_DOWNLOAD_DIR", BASE / "downloads"))
DOWNLOADS.mkdir(parents=True, exist_ok=True)

mcp = FastMCP("telegram")
_client: TelegramClient | None = None


async def client() -> TelegramClient:
    global _client
    if _client is None:
        _client = TelegramClient(
            str(BASE / "telegram"), int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"]
        )
        await _client.connect()
        if not await _client.is_user_authorized():
            raise RuntimeError("Нет входа в Telegram. Запустите в терминале: uv run login.py")
    return _client


async def resolve(chat: str):
    """chat: @username, ссылка t.me, числовой id или часть названия чата."""
    c = await client()
    s = chat.strip()
    if re.fullmatch(r"-?\d+", s):
        return await c.get_entity(int(s))
    if s.startswith("@") or "t.me/" in s:
        return await c.get_entity(s)
    low = s.lower()
    async for d in c.iter_dialogs():
        if low in (d.name or "").lower():
            return d.entity
    raise ValueError(f"Чат не найден: {chat}")


def fmt(m, chat_name: str | None = None) -> str:
    sender = get_display_name(m.sender) if m.sender else "?"
    media = ""
    if m.file:
        media = f" [файл: {m.file.name or m.file.mime_type}, {m.file.size or 0} байт]"
    elif m.media:
        media = f" [{type(m.media).__name__}]"
    where = f"{chat_name} | " if chat_name else ""
    text = (m.message or "").strip()
    return f"#{m.id} {where}{m.date:%Y-%m-%d %H:%M} {sender}:{media} {text}"


@mcp.tool()
async def list_chats(limit: int = 50, unread_only: bool = False) -> str:
    """Список чатов, групп и каналов: id, название, число непрочитанных."""
    c = await client()
    out = []
    async for d in c.iter_dialogs(limit=None if unread_only else limit):
        if unread_only and not d.unread_count:
            continue
        kind = "канал" if d.is_channel and not d.is_group else "группа" if d.is_group else "личный"
        out.append(f"{d.id} | {d.name} | {kind} | непрочитано: {d.unread_count}")
        if len(out) >= limit:
            break
    return "\n".join(out) or "Нет чатов"


@mcp.tool()
async def read_messages(chat: str, limit: int = 50, days: int | None = None, from_user: str | None = None) -> str:
    """Последние сообщения чата (новые сверху). days — только за N дней; from_user — только от этого отправителя."""
    c = await client()
    entity = await resolve(chat)
    sender = await resolve(from_user) if from_user else None
    since = datetime.now(timezone.utc) - timedelta(days=days) if days else None
    out = []
    async for m in c.iter_messages(entity, limit=None if since else limit, from_user=sender):
        if since and m.date < since:
            break
        out.append(fmt(m))
        if len(out) >= limit:
            break
    return "\n".join(out) or "Сообщений нет"


@mcp.tool()
async def search_messages(query: str, chat: str | None = None, limit: int = 30) -> str:
    """Поиск по тексту: в одном чате или (если chat не задан) по всем чатам."""
    c = await client()
    entity = await resolve(chat) if chat else None
    out = []
    async for m in c.iter_messages(entity, search=query, limit=limit):
        name = None if entity else get_display_name(m.chat) if m.chat else str(m.chat_id)
        out.append(fmt(m, name) + (f"  (chat_id={m.chat_id})" if not entity else ""))
    return "\n".join(out) or "Ничего не найдено"


@mcp.tool()
async def get_message(chat: str, message_id: int) -> str:
    """Полный текст одного сообщения."""
    c = await client()
    m = await c.get_messages(await resolve(chat), ids=message_id)
    return fmt(m) if m else "Сообщение не найдено"


@mcp.tool()
async def download_media(chat: str, message_id: int) -> str:
    """Скачать файл/фото/голосовое из сообщения в папку downloads. Возвращает путь к файлу."""
    c = await client()
    entity = await resolve(chat)
    m = await c.get_messages(entity, ids=message_id)
    if not m or not m.media:
        return "В этом сообщении нет файла"
    target = DOWNLOADS / str(m.chat_id)
    target.mkdir(parents=True, exist_ok=True)
    path = await c.download_media(m, file=str(target) + os.sep)
    return f"Сохранено: {path}"


if __name__ == "__main__":
    mcp.run()
