import asyncio
import logging

from aiogram import (
    Bot,
    Dispatcher,
    F,
)

from aiogram.types import BotCommand

from aiogram.fsm.storage.memory import (
    SimpleEventIsolation,
)

from app.core.config import load_config

from app.core.database import (
    initialize_database,
    initialize_reply_database,
)

from app.handlers.start import (
    router as start_router,
)

from app.handlers.language import (
    router as language_router,
)

from app.handlers.menu import (
    router as menu_router,
)

from app.handlers.templates import (
    router as templates_router,
)

from app.handlers.replies import (
    router as reply_router,
)

from app.handlers.auto_reply import (
    router as auto_reply_router,
)

from app.repositories.settings_repository import (
    SettingsRepository,
)

from app.repositories.template_repository import (
    TemplateRepository,
)

from app.repositories.reply_repository import (
    ReplyRepository,
)

from app.services.language_service import (
    LanguageService,
)

from app.services.reply_engine import (
    ReplyEngine,
)


async def main():

    # Configuration

    config = load_config()

    # Database

    initialize_database()

    initialize_reply_database()

    # Repositories

    settings_repository = SettingsRepository()

    template_repository = TemplateRepository()

    reply_repository = ReplyRepository()

    # Services

    i18n = LanguageService(
        repository=settings_repository,
        default_language=config.default_language,
    )

    reply_engine = ReplyEngine(
        repository=reply_repository,
    )

    # Dispatcher

    dispatcher = Dispatcher(
        events_isolation=SimpleEventIsolation()
    )

    # Dependency Injection

    dispatcher["config"] = config

    dispatcher["i18n"] = i18n

    dispatcher["template_repository"] = (
        template_repository
    )

    dispatcher["reply_repository"] = (
        reply_repository
    )

    dispatcher["reply_engine"] = reply_engine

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

    # Router Registration

    dispatcher.include_router(
        start_router
    )

    dispatcher.include_router(
        language_router
    )

    dispatcher.include_router(
        reply_router
    )

    dispatcher.include_router(
        templates_router
    )

    dispatcher.include_router(
        menu_router
    )

    # Auto Reply must be the last router.

    dispatcher.include_router(
        auto_reply_router
    )

    # Initialize Bot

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
                command="menu",
                description="Open control center",
            ),
            BotCommand(
                command="autoreply",
                description="Manage automatic replies",
            ),
            BotCommand(
                command="templates",
                description="Manage message templates",
            ),
            BotCommand(
                command="language",
                description="Change language",
            ),
            BotCommand(
                command="ping",
                description="Check connection",
            ),
            BotCommand(
                command="cancel",
                description="Cancel current operation",
            ),
        ])

        logging.info(
            "Bot started: @%s",
            bot_info.username,
        )

        logging.info("Access mode: Private")
        logging.info("Language system: ID / EN")
        logging.info("Navigation system: Ready")
        logging.info("Central database: Ready")
        logging.info("Template system: Ready")
        logging.info("Auto reply engine: Ready")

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