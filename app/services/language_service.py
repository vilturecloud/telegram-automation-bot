import json

from pathlib import Path

from app.repositories.settings_repository import (
    SettingsRepository,
)


LOCALES_DIR = (
    Path(__file__).resolve().parents[1]
    / "locales"
)


class LanguageService:

    SUPPORTED_LANGUAGES = ("id", "en")


    def __init__(
        self,
        repository: SettingsRepository,
        default_language: str = "id",
    ):

        self.repository = repository

        self.default_language = (
            default_language
            if default_language in self.SUPPORTED_LANGUAGES
            else "id"
        )

        self.translations = {}

        self.load_translations()


    def load_translations(self):

        for language in self.SUPPORTED_LANGUAGES:

            file_path = (
                LOCALES_DIR / f"{language}.json"
            )

            with file_path.open(
                encoding="utf-8"
            ) as file:

                self.translations[language] = (
                    json.load(file)
                )


    def get_language(self, user_id: int) -> str:

        language = self.repository.get_language(
            user_id
        )

        if language not in self.SUPPORTED_LANGUAGES:
            return self.default_language

        return language


    def set_language(
        self,
        user_id: int,
        language: str,
    ):

        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(
                "Unsupported language."
            )

        self.repository.set_language(
            user_id,
            language,
        )


    def translate(
        self,
        key: str,
        language: str,
        **kwargs,
    ) -> str:

        selected = self.translations.get(
            language,
            {},
        )

        fallback = self.translations[
            self.default_language
        ]

        text = selected.get(
            key,
            fallback.get(key, key),
        )

        return text.format(**kwargs)