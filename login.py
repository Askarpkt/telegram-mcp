"""Одноразовый вход в Telegram по QR-коду. Запускайте сами:  uv run login.py
Сканируйте QR в телефоне: Настройки -> Устройства -> Подключить устройство.
Если включён облачный пароль (2FA) — скрипт попросит его ввести (символы не видны).
Сохраняется только файл сессии telegram.session в этой папке."""
import asyncio
import getpass
import os
from pathlib import Path

import qrcode
from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import PasswordHashInvalidError, SessionPasswordNeededError

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

api_id = os.environ.get("TG_API_ID")
api_hash = os.environ.get("TG_API_HASH")
if not api_id or not api_hash:
    raise SystemExit("Нет TG_API_ID / TG_API_HASH в файле .env")


def show_qr(url: str) -> None:
    qr = qrcode.QRCode(border=2)
    qr.add_data(url)
    qr.make(fit=True)
    os.system("cls" if os.name == "nt" else "clear")
    print("Отсканируйте телефоном: Telegram -> Настройки -> Устройства -> Подключить устройство\n")
    qr.print_ascii(invert=True)
    print("\nQR обновляется сам каждые ~25 секунд. Ожидание...")


async def main() -> None:
    client = TelegramClient(str(BASE / "telegram"), int(api_id), api_hash)
    await client.connect()
    if not await client.is_user_authorized():
        qr_login = await client.qr_login()
        while True:
            show_qr(qr_login.url)
            try:
                await qr_login.wait(timeout=25)
                break
            except asyncio.TimeoutError:
                await qr_login.recreate()
            except SessionPasswordNeededError:
                while True:
                    try:
                        await client.sign_in(password=getpass.getpass("Облачный пароль (2FA): "))
                        break
                    except PasswordHashInvalidError:
                        print("Неверный пароль. Проверьте раскладку (RU/EN) и Caps Lock, попробуйте снова.")
                break
    me = await client.get_me()
    print(f"\nГотово! Вход выполнен как: {me.first_name} (@{me.username})")
    await client.disconnect()


asyncio.run(main())
