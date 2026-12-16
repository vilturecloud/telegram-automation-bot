from aiogram import F, Router

from aiogram.filters import Command

from aiogram.fsm.context import FSMContext

from aiogram.types import (
    CallbackQuery,
    Message,
)

from app.keyboards.language import (
    language_keyboard,
)

from app.services.language_service import (
    LanguageService,
)


router = Router(name="language")


@router.message(Command("language"))
async def language_handler(
    message: Message,
    i18n: LanguageService,
    state: FSMContext,
):

    # Reset active form state

    await state.clear()

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    await message.answer(
        i18n.translate(
            "language_menu",
            language,
        ),
        reply_markup=language_keyboard(
            language,
            i18n.translate(
                "menu_back",
                language,
            ),
        ),
    )


@router.callback_query(
    F.data.in_([
        "language:id",
        "language:en",
    ])
)
async def change_language_handler(
    callback: CallbackQuery,
    i18n: LanguageService,
    state: FSMContext,
):

    # Reset active form state

    await state.clear()

    if not callback.data:
        await callback.answer()
        return

    language = callback.data.split(":")[1]

    i18n.set_language(
        callback.from_user.id,
        language,
    )

    await callback.answer(
        i18n.translate(
            "language_saved",
            language,
        )
    )

    if isinstance(callback.message, Message):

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

        if (
            callback.message.text != text
            or callback.message.reply_markup != keyboard
        ):

            await callback.message.edit_text(
                text,
                reply_markup=keyboard,
            )