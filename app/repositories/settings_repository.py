import sqlite3

from contextlib import closing
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "data" / "settings.db"


class SettingsRepository:

    def __init__(self):

        DATABASE_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize()


    def initialize(self):

        with closing(
            sqlite3.connect(DATABASE_PATH)
        ) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS user_settings (
                    user_id INTEGER PRIMARY KEY,
                    language TEXT NOT NULL
                )
            """)

            connection.commit()


    def get_language(self, user_id: int):

        with closing(
            sqlite3.connect(DATABASE_PATH)
        ) as connection:

            result = connection.execute("""
                SELECT language
                FROM user_settings
                WHERE user_id = ?
            """, (user_id,)).fetchone()

        if result:
            return result[0]

        return None


    def set_language(
        self,
        user_id: int,
        language: str,
    ):

        with closing(
            sqlite3.connect(DATABASE_PATH)
        ) as connection:

            connection.execute("""
                INSERT INTO user_settings (
                    user_id,
                    language
                )
                VALUES (?, ?)

                ON CONFLICT(user_id)
                DO UPDATE SET
                    language = excluded.language
            """, (user_id, language))

            connection.commit()