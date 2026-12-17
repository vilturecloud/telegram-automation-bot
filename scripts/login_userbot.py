import asyncio
import os
import sys

from getpass import getpass

from app.core.config import load_config

from app.core.userbot_config import (
    load_userbot_config,
)

from app.userbot.client import (
    create_userbot_client,
)


async def main():

    if not sys.stdin.isatty():

        raise RuntimeError(
            "Run this script in an interactive terminal."
        )

    os.umask(0o077)

    config = load_config()

    userbot_config = load_userbot_config()

    if userbot_config is None:

        raise RuntimeError(
            "USERBOT_ENABLED is disabled."
        )

    session_path = userbot_config.session_path

    session_path.parent.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700,
    )

    session_path.parent.chmod(0o700)

    if session_path.exists():

        session_path.chmod(0o600)

    client = create_userbot_client(
        userbot_config
    )

    try:

        print("==============================")
        print("USERBOT AUTHENTICATION")
        print("==============================")

        await client.start(

            phone=lambda: input(
                "Telegram phone number: "
            ).strip(),

            code_callback=lambda: getpass(
                "Telegram login code: "
            ),

            password=lambda: getpass(
                "Telegram 2FA password: "
            ),
        )

        account = await client.get_me()

        if (
            account is None
            or account.bot
            or account.id != config.owner_id
        ):

            raise RuntimeError(
                "Telegram account does not match OWNER_ID. "
                "Revoke the incorrect session via Telegram Settings > Devices."
            )

        print()
        print("==============================")
        print("USERBOT LOGIN SUCCESSFUL")
        print("==============================")
        print("Owner verification : VERIFIED")
        print("Session status      : AUTHORIZED")
        print("Protocol            : MTProto")
        print("Automation          : DISABLED")
        print("==============================")

    finally:

        await client.disconnect()

        if session_path.exists():

            session_path.chmod(0o600)


if __name__ == "__main__":

    asyncio.run(main())