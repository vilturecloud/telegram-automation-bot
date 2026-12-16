from aiogram import F, Router

from aiogram.filters import StateFilter

from aiogram.types import Message

from app.services.template_service import (
    TemplateService,
)


router = Router(name="auto_reply_engine")


@router.message(
    StateFilter(None),
    F.text,
    ~F.text.startswith("/"),
)
async def automatic_reply_handler(
    message: Message,
    config,
    reply_engine,
):

    if not message.from_user:
        return

    if message.from_user.is_bot:
        return

    rule = reply_engine.get_reply(
        owner_id=config.owner_id,
        chat_id=message.chat.id,
        message=message.text or "",
    )

    if not rule:
        return

    response = TemplateService.render(
        body=rule["body"],
        name=message.from_user.full_name,
        timezone=config.timezone,
    )

    # Limit expanded messages safely.

    encoded = response.encode("utf-16-le")

    if len(encoded) > 8000:

        response = (
            encoded[:7998]
            .decode(
                "utf-16-le",
                errors="ignore",
            )
            + "…"
        )

    if not response.strip():
        return

    await message.answer(response)

    reply_engine.mark_sent(
        message.chat.id,
        rule["id"],
    )