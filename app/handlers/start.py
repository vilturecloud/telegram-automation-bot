from aiogram import Router

from aiogram.filters import (
    Command,
    CommandStart,
)

from aiogram.types import Message

from app.core.config import Config

from app.services.language_service import (
    LanguageService,
)


router = Router(name="start")


@router.message(CommandStart())
async def start_handler(
    message: Message,
    i18n: LanguageService,
    config: Config,
):

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    await message.answer(
        i18n.translate(
            "welcome",
            language,
            bot_name=config.bot_name,
        )
    )


@router.message(Command("ping"))
async def ping_handler(
    message: Message,
    i18n: LanguageService,
):

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    await message.answer(
        i18n.translate(
            "ping",
            language,
        )
    )