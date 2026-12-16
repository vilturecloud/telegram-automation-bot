from app.core.database import database_connection


class TemplateRepository:

    def create(
        self,
        owner_id: int,
        name: str,
        body: str,
    ):

        with database_connection() as connection:

            cursor = connection.execute("""
                INSERT INTO message_templates (
                    owner_id,
                    name,
                    body
                )
                VALUES (?, ?, ?)
            """, (
                owner_id,
                name,
                body,
            ))

            return cursor.lastrowid


    def get_all(
        self,
        owner_id: int,
    ):

        with database_connection() as connection:

            return connection.execute("""
                SELECT *
                FROM message_templates
                WHERE owner_id = ?
                ORDER BY id DESC
            """, (owner_id,)).fetchall()


    def get_by_id(
        self,
        owner_id: int,
        template_id: int,
    ):

        with database_connection() as connection:

            return connection.execute("""
                SELECT *
                FROM message_templates
                WHERE owner_id = ?
                AND id = ?
            """, (
                owner_id,
                template_id,
            )).fetchone()


    def update(
        self,
        owner_id: int,
        template_id: int,
        name: str,
        body: str,
    ):

        with database_connection() as connection:

            cursor = connection.execute("""
                UPDATE message_templates

                SET name = ?,
                    body = ?,
                    updated_at = CURRENT_TIMESTAMP

                WHERE owner_id = ?
                AND id = ?
            """, (
                name,
                body,
                owner_id,
                template_id,
            ))

            return cursor.rowcount > 0


    def delete(
        self,
        owner_id: int,
        template_id: int,
    ):

        with database_connection() as connection:

            cursor = connection.execute("""
                DELETE FROM message_templates
                WHERE owner_id = ?
                AND id = ?
            """, (
                owner_id,
                template_id,
            ))

            return cursor.rowcount > 0