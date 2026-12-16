from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from app.services.language_service import (
    LanguageService,
)


def main_menu_keyboard(
    i18n: LanguageService,
    language: str,
) -> InlineKeyboardMarkup:

    def button(key: str):

        return InlineKeyboardButton(
            text=i18n.translate(
                f"menu_{key}",
                language,
            ),
            callback_data=f"menu:{key}",
        )

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                button("reply"),
                button("send"),
            ],
            [
                button("scheduler"),
                button("notification"),
            ],
            [
                button("templates"),
                button("broadcast"),
            ],
            [
                button("destinations"),
                button("logs"),
            ],
            [
                button("settings"),
            ],
        ]
    )


def back_keyboard(
    i18n: LanguageService,
    language: str,
    destination: str = "home",
) -> InlineKeyboardMarkup:

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=i18n.translate(
                        "menu_back",
                        language,
                    ),
                    callback_data=f"menu:{destination}",
                )
            ]
        ]
    )


def settings_keyboard(
    i18n: LanguageService,
    language: str,
) -> InlineKeyboardMarkup:

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=i18n.translate(
                        "menu_language",
                        language,
                    ),
                    callback_data="menu:language",
                )
            ],
            [
                InlineKeyboardButton(
                    text=i18n.translate(
                        "menu_back",
                        language,
                    ),
                    callback_data="menu:home",
                )
            ],
        ]
    )