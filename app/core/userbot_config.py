import os

from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parents[2]

SESSION_PATH = (
    BASE_DIR
    / "data"
    / "sessions"
    / "owner.session"
)


@dataclass(frozen=True)
class UserbotConfig:

    api_id: int

    api_hash: str

    session_path: Path


def load_userbot_config():

    enabled = os.getenv(
        "USERBOT_ENABLED",
        "false",
    ).strip().lower()

    if enabled != "true":
        return None

    api_id = os.getenv(
        "TELEGRAM_API_ID",
        "",
    ).strip()

    api_hash = os.getenv(
        "TELEGRAM_API_HASH",
        "",
    ).strip()

    if not api_id.isdigit() or int(api_id) <= 0:

        raise RuntimeError(
            "TELEGRAM_API_ID is invalid."
        )

    if not api_hash:

        raise RuntimeError(
            "TELEGRAM_API_HASH is missing."
        )

    return UserbotConfig(
        api_id=int(api_id),
        api_hash=api_hash,
        session_path=SESSION_PATH,
    )