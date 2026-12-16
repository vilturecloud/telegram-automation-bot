import json

from app.core.database import (
    database_connection,
)


class ReplyRepository:

    def is_enabled(self, owner_id):

        with database_connection() as connection:

            row = connection.execute("""
                SELECT enabled
                FROM auto_reply_settings
                WHERE owner_id = ?
            """, (owner_id,)).fetchone()

        return bool(row and row["enabled"])


    def toggle_global(self, owner_id):

        with database_connection() as connection:

            connection.execute("""
                INSERT INTO auto_reply_settings (
                    owner_id,
                    enabled
                )
                VALUES (?, 1)

                ON CONFLICT(owner_id)
                DO UPDATE SET enabled = 1 - enabled
            """, (owner_id,))


    def get_all(self, owner_id):

        with database_connection() as connection:

            return connection.execute("""
                SELECT r.*, t.name AS template_name

                FROM auto_reply_rules r

                LEFT JOIN message_templates t
                ON t.id = r.template_id
                AND t.owner_id = r.owner_id

                WHERE r.owner_id = ?

                ORDER BY r.priority DESC, r.id ASC
            """, (owner_id,)).fetchall()


    def get_by_id(self, owner_id, rule_id):

        with database_connection() as connection:

            return connection.execute("""
                SELECT r.*, t.name AS template_name

                FROM auto_reply_rules r

                LEFT JOIN message_templates t
                ON t.id = r.template_id
                AND t.owner_id = r.owner_id

                WHERE r.owner_id = ?
                AND r.id = ?
            """, (
                owner_id,
                rule_id,
            )).fetchone()


    def get_active(self, owner_id):

        with database_connection() as connection:

            return connection.execute("""
                SELECT r.*, t.body

                FROM auto_reply_rules r

                INNER JOIN message_templates t
                ON t.id = r.template_id
                AND t.owner_id = r.owner_id

                WHERE r.owner_id = ?
                AND r.enabled = 1

                ORDER BY r.priority DESC, r.id ASC
            """, (owner_id,)).fetchall()


    def save(
        self,
        owner_id,
        keywords,
        match_mode,
        template_id,
        priority,
        cooldown,
        rule_id=None,
    ):

        with database_connection() as connection:

            template = connection.execute("""
                SELECT id
                FROM message_templates
                WHERE owner_id = ?
                AND id = ?
            """, (
                owner_id,
                template_id,
            )).fetchone()

            if not template:
                return False

            payload = (
                json.dumps(
                    keywords,
                    ensure_ascii=False,
                ),
                match_mode,
                template_id,
                priority,
                cooldown,
            )

            if rule_id is None:

                connection.execute("""
                    INSERT INTO auto_reply_rules (
                        owner_id,
                        keywords,
                        match_mode,
                        template_id,
                        priority,
                        cooldown
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    owner_id,
                    *payload,
                ))

                return True

            cursor = connection.execute("""
                UPDATE auto_reply_rules

                SET keywords = ?,
                    match_mode = ?,
                    template_id = ?,
                    priority = ?,
                    cooldown = ?,
                    updated_at = CURRENT_TIMESTAMP

                WHERE owner_id = ?
                AND id = ?
            """, (
                *payload,
                owner_id,
                rule_id,
            ))

            return cursor.rowcount > 0


    def toggle_rule(self, owner_id, rule_id):

        with database_connection() as connection:

            connection.execute("""
                UPDATE auto_reply_rules
                SET enabled = 1 - enabled
                WHERE owner_id = ?
                AND id = ?
            """, (owner_id, rule_id))


    def delete(self, owner_id, rule_id):

        with database_connection() as connection:

            cursor = connection.execute("""
                DELETE FROM auto_reply_rules
                WHERE owner_id = ?
                AND id = ?
            """, (owner_id, rule_id))

            return cursor.rowcount > 0