from telethon import TelegramClient

from app.core.userbot_config import (
    UserbotConfig,
)


def create_userbot_client(
    config: UserbotConfig,
) -> TelegramClient:

    return TelegramClient(

        session=str(
            config.session_path
        ),

        api_id=config.api_id,

        api_hash=config.api_hash,

        receive_updates=False,

        auto_reconnect=False,

        connection_retries=1,

        request_retries=1,

        timeout=10,

        flood_sleep_threshold=0,
    )