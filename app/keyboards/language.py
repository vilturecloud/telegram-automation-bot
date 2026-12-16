from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)


def language_keyboard(
    current_language: str,
) -> InlineKeyboardMarkup:

    indonesia = "🇮🇩 Indonesia"
    english = "🇬🇧 English"

    if current_language == "id":
        indonesia += " ✓"

    if current_language == "en":
        english += " ✓"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=indonesia,
                    callback_data="language:id",
                ),

                InlineKeyboardButton(
                    text=english,
                    callback_data="language:en",
                ),
            ]
        ]
    )