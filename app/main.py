import asyncio
import logging

from aiogram import (
    Bot,
    Dispatcher,
    F,
)

from aiogram.types import BotCommand

from app.core.config import load_config

from app.handlers.start import (
    router as start_router,
)

from app.handlers.language import (
    router as language_router,
)

from app.repositories.settings_repository import (
    SettingsRepository,
)

from app.services.language_service import (
    LanguageService,
)


async def main():

    config = load_config()

    repository = SettingsRepository()

    i18n = LanguageService(
        repository=repository,
        default_language=config.default_language,
    )

    dispatcher = Dispatcher()

    # Dependency Injection

    dispatcher["config"] = config
    dispatcher["i18n"] = i18n

    # Private Message Security

    dispatcher.message.filter(
        F.from_user.id == config.owner_id,
        F.chat.type == "private",
    )

    # Private Callback Security

    dispatcher.callback_query.filter(
        F.from_user.id == config.owner_id,
        F.message.chat.type == "private",
    )

    # Register Routers

    dispatcher.include_router(
        start_router
    )

    dispatcher.include_router(
        language_router
    )

    async with Bot(
        token=config.bot_token
    ) as bot:

        bot_info = await bot.get_me()

        await bot.set_my_commands([
            BotCommand(
                command="start",
                description="Start bot",
            ),

            BotCommand(
                command="ping",
                description="Check connection",
            ),

            BotCommand(
                command="language",
                description="Change language",
            ),
        ])

        logging.info(
            "Bot started: @%s",
            bot_info.username,
        )

        logging.info("Access mode: Private")
        logging.info("Language system: ID / EN")
        logging.info("SQLite database: Ready")

        await dispatcher.start_polling(
            bot,
            allowed_updates=(
                dispatcher.resolve_used_update_types()
            ),
            close_bot_session=False,
        )


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
    )

    asyncio.run(main())