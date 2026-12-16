import re

from datetime import datetime
from zoneinfo import ZoneInfo


class TemplateService:

    @staticmethod
    def render(
        body: str,
        name: str,
        timezone: str = "Asia/Jakarta",
    ) -> str:

        now = datetime.now(
            ZoneInfo(timezone)
        )

        variables = {
            "name": name,
            "date": now.strftime("%d-%m-%Y"),
            "time": now.strftime("%H:%M"),
            "day": now.strftime("%A"),
            "year": now.strftime("%Y"),
        }

        return re.sub(
            r"\{(name|date|time|day|year)\}",
            lambda match: variables[match.group(1)],
            body,
        )