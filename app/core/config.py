import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    owner_id: int
    bot_name: str
    timezone: str
    default_language: str


def load_config() -> Config:

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    owner_id = os.getenv("OWNER_ID", "").strip()

    if not bot_token:
        raise RuntimeError(
            "BOT_TOKEN is missing."
        )

    if not owner_id.isdigit() or int(owner_id) <= 0:
        raise RuntimeError(
            "OWNER_ID is missing or invalid."
        )

    return Config(
        bot_token=bot_token,
        owner_id=int(owner_id),
        bot_name=os.getenv(
            "BOT_NAME", "Automation Bot"
        ),
        timezone=os.getenv(
            "TIMEZONE", "Asia/Jakarta"
        ),
        default_language=os.getenv(
            "DEFAULT_LANGUAGE", "id"
        ),
    )