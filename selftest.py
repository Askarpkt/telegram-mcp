"""Проверка: показывает 5 последних чатов. Запуск: uv run selftest.py"""
import asyncio

import server


async def main() -> None:
    print(await server.list_chats(limit=5))
    await (await server.client()).disconnect()


asyncio.run(main())
