import asyncio
import os
import secrets

from aiogram import Bot
from dotenv import load_dotenv


load_dotenv()


async def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("BOT_TOKEN belum diatur.")

    challenge = secrets.token_hex(8)
    offset = None

    async with Bot(token=token) as bot:
        me = await bot.get_me()

        print(f"Open Telegram: https://t.me/{me.username}")
        print(f"Send this verification code: {challenge}")
        print("Waiting for verification...")

        while True:
            updates = await bot.get_updates(
                offset=offset,
                timeout=20,
                allowed_updates=["message"],
            )

            for update in updates:
                offset = update.update_id + 1
                message = update.message

                if (
                    message
                    and message.from_user
                    and message.chat.type == "private"
                    and message.text == challenge
                ):
                    print("\nVerification successful.")
                    print(f"OWNER_ID={message.from_user.id}")
                    return


if __name__ == "__main__":
    asyncio.run(main())