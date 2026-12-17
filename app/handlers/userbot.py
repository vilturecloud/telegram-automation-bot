from aiogram import (
    F,
    Router,
)

from aiogram.filters import Command

from aiogram.fsm.context import FSMContext

from aiogram.types import (
    Message,
    CallbackQuery,
)

from app.keyboards.userbot import (
    userbot_keyboard,
)


router = Router(name="userbot")


async def build_userbot_menu(
    owner_id,
    i18n,
    userbot_service,
):

    language = i18n.get_language(
        owner_id
    )

    status = await userbot_service.get_status()

    title = i18n.translate(
        "ub_title",
        language,
    )

    status_text = i18n.translate(
        f"ub_{status}",
        language,
    )

    info = i18n.translate(
        "ub_info",
        language,
    )

    text = (
        f"{title}\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{status_text}\n\n"
        f"{info}"
    )

    keyboard = userbot_keyboard(
        i18n,
        language,
    )

    return text, keyboard


@router.message(Command("userbot"))
async def userbot_handler(
    message: Message,
    state: FSMContext,
    i18n,
    userbot_service,
):

    if not message.from_user:
        return

    await state.clear()

    text, keyboard = await build_userbot_menu(
        owner_id=message.from_user.id,
        i18n=i18n,
        userbot_service=userbot_service,
    )

    await message.answer(
        text,
        reply_markup=keyboard,
    )


@router.callback_query(
    F.data.in_([
        "menu:userbot",
        "userbot:refresh",
    ])
)
async def userbot_callback(
    callback: CallbackQuery,
    state: FSMContext,
    i18n,
    userbot_service,
):

    await state.clear()

    await callback.answer()

    if not isinstance(
        callback.message,
        Message,
    ):
        return

    text, keyboard = await build_userbot_menu(
        owner_id=callback.from_user.id,
        i18n=i18n,
        userbot_service=userbot_service,
    )

    if (
        callback.message.text != text
        or callback.message.reply_markup != keyboard
    ):

        await callback.message.edit_text(
            text,
            reply_markup=keyboard,
        )