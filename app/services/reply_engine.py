import json
import time


class ReplyEngine:

    def __init__(self, repository):

        self.repository = repository

        self.last_sent = {}


    @staticmethod
    def matches(
        message,
        keyword,
        mode,
    ):

        message = message.strip().casefold()

        keyword = keyword.strip().casefold()

        if not keyword:
            return False

        if mode == "exact":
            return message == keyword

        if mode == "contains":
            return keyword in message

        if mode == "starts":
            return message.startswith(keyword)

        return False


    def get_reply(
        self,
        owner_id,
        chat_id,
        message,
    ):

        if not self.repository.is_enabled(
            owner_id
        ):
            return None

        rules = self.repository.get_active(
            owner_id
        )

        now = time.monotonic()

        for rule in rules:

            keywords = json.loads(
                rule["keywords"]
            )

            matched = any(
                self.matches(
                    message,
                    keyword,
                    rule["match_mode"],
                )
                for keyword in keywords
            )

            if not matched:
                continue

            cooldown_key = (
                chat_id,
                rule["id"],
            )

            last = self.last_sent.get(
                cooldown_key
            )

            if (
                last is not None
                and now - last < rule["cooldown"]
            ):
                return None

            return rule

        return None


    def mark_sent(
        self,
        chat_id,
        rule_id,
    ):

        self.last_sent[
            (chat_id, rule_id)
        ] = time.monotonic()