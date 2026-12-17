from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)


def userbot_keyboard(
    i18n,
    language,
) -> InlineKeyboardMarkup:

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=i18n.translate(
                        "ub_refresh",
                        language,
                    ),
                    callback_data="userbot:refresh",
                )
            ],
            [
                InlineKeyboardButton(
                    text=i18n.translate(
                        "menu_back",
                        language,
                    ),
                    callback_data="menu:settings",
                )
            ],
        ]
    )