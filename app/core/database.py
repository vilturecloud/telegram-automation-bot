import sqlite3

from pathlib import Path
from contextlib import contextmanager, closing


BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "data" / "settings.db"


@contextmanager
def database_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with closing(
        sqlite3.connect(DATABASE_PATH)
    ) as connection:

        connection.row_factory = sqlite3.Row

        with connection:
            yield connection


# =====================================
# DATABASE MIGRATION VERSION 1
# =====================================

def initialize_database():

    with database_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                applied_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                language TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS message_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                owner_id INTEGER NOT NULL,

                name TEXT NOT NULL COLLATE NOCASE,

                body TEXT NOT NULL,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(owner_id, name)
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO schema_migrations (
                version
            )
            VALUES (1)
        """)


# =====================================
# DATABASE MIGRATION VERSION 2
# =====================================

def initialize_reply_database():

    with database_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS auto_reply_settings (
                owner_id INTEGER PRIMARY KEY,

                enabled INTEGER NOT NULL DEFAULT 0
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS auto_reply_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                owner_id INTEGER NOT NULL,

                keywords TEXT NOT NULL,

                match_mode TEXT NOT NULL DEFAULT 'contains',

                template_id INTEGER NOT NULL,

                priority INTEGER NOT NULL DEFAULT 50,

                cooldown INTEGER NOT NULL DEFAULT 5,

                enabled INTEGER NOT NULL DEFAULT 1,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO schema_migrations (
                version
            )
            VALUES (2)
        """)