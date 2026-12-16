from aiogram import F, Router

from aiogram.filters import Command

from aiogram.types import (
    CallbackQuery,
    Message,
)

from aiogram.fsm.context import FSMContext

from app.core.config import Config

from app.services.language_service import (
    LanguageService,
)

from app.keyboards.menu import (
    main_menu_keyboard,
    back_keyboard,
    settings_keyboard,
)

from app.keyboards.language import (
    language_keyboard,
)


router = Router(name="menu")


MODULES = {
    "reply",
    "send",
    "scheduler",
    "notification",
    "templates",
    "broadcast",
    "destinations",
    "logs",
}


@router.message(Command("menu"))
async def menu_handler(
    message: Message,
    i18n: LanguageService,
    config: Config,
    state: FSMContext,
):

    await state.clear()

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    await message.answer(
        i18n.translate(
            "menu_home",
            language,
            bot_name=config.bot_name,
        ),
        reply_markup=main_menu_keyboard(
            i18n,
            language,
        ),
    )


@router.callback_query(
    F.data.startswith("menu:")
)
async def menu_callback_handler(
    callback: CallbackQuery,
    i18n: LanguageService,
    config: Config,
    state: FSMContext,
):

    await state.clear()

    if not callback.data:
        await callback.answer()
        return

    language = i18n.get_language(
        callback.from_user.id
    )

    page = callback.data.split(":", 1)[1]

    # Home

    if page == "home":

        text = i18n.translate(
            "menu_home",
            language,
            bot_name=config.bot_name,
        )

        keyboard = main_menu_keyboard(
            i18n,
            language,
        )

    # Settings

    elif page == "settings":

        title = i18n.translate(
            "menu_settings",
            language,
        )

        description = i18n.translate(
            "page_settings",
            language,
        )

        text = (
            f"{title}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{description}"
        )

        keyboard = settings_keyboard(
            i18n,
            language,
        )

    # Language

    elif page == "language":

        text = i18n.translate(
            "language_menu",
            language,
        )

        keyboard = language_keyboard(
            language,
            i18n.translate(
                "menu_back",
                language,
            ),
        )

    # Module Pages

    elif page in MODULES:

        title = i18n.translate(
            f"menu_{page}",
            language,
        )

        description = i18n.translate(
            f"page_{page}",
            language,
        )

        status = i18n.translate(
            "module_pending",
            language,
        )

        text = (
            f"{title}\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{description}\n\n"
            f"{status}"
        )

        keyboard = back_keyboard(
            i18n,
            language,
        )

    # Invalid Menu

    else:

        await callback.answer(
            i18n.translate(
                "invalid_menu",
                language,
            ),
            show_alert=True,
        )

        return

    await callback.answer()

    if isinstance(
        callback.message,
        Message,
    ):

        if (
            callback.message.text != text
            or callback.message.reply_markup != keyboard
        ):

            await callback.message.edit_text(
                text,
                reply_markup=keyboard,
            )