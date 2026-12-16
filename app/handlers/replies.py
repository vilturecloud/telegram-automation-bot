import json

from aiogram import F, Router

from aiogram.filters import (
    Command,
    StateFilter,
)

from aiogram.fsm.context import FSMContext

from aiogram.types import (
    CallbackQuery,
    Message,
)

from app.states.reply_states import ReplyForm

from app.keyboards.replies import (
    PAGE_SIZE,
    button,
    markup,
    reply_keyboard,
    mode_keyboard,
    template_selector,
    rule_detail_keyboard,
    cancel_reply_keyboard,
)


router = Router(name="reply_management")


def build_reply_menu(
    owner_id,
    repository,
    i18n,
    language,
    page=0,
):

    rules = repository.get_all(owner_id)

    enabled = repository.is_enabled(
        owner_id
    )

    max_page = max(
        0,
        (len(rules) - 1) // PAGE_SIZE,
    )

    page = min(
        max(0, page),
        max_page,
    )

    title = i18n.translate(
        "ar_title",
        language,
    )

    status = i18n.translate(
        "ar_on" if enabled else "ar_off",
        language,
    )

    total = i18n.translate(
        "ar_total",
        language,
        total=len(rules),
    )

    text = (
        f"{title}\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{status}\n"
        f"{total}"
    )

    keyboard = reply_keyboard(
        rules,
        enabled,
        i18n,
        language,
        page,
    )

    return text, keyboard


async def update_message(
    message,
    text,
    keyboard,
):

    if (
        message.text != text
        or message.reply_markup != keyboard
    ):

        await message.edit_text(
            text,
            reply_markup=keyboard,
        )


@router.message(Command("autoreply"))
async def reply_command(
    message: Message,
    state: FSMContext,
    i18n,
    reply_repository,
):

    if not message.from_user:
        return

    await state.clear()

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    text, keyboard = build_reply_menu(
        owner_id,
        reply_repository,
        i18n,
        language,
    )

    await message.answer(
        text,
        reply_markup=keyboard,
    )


@router.callback_query(
    F.data.startswith("reply:")
    | (F.data == "menu:reply")
)
async def reply_callback(
    callback: CallbackQuery,
    state: FSMContext,
    i18n,
    reply_repository,
    template_repository,
):

    await callback.answer()

    if not isinstance(
        callback.message,
        Message,
    ):
        return

    owner_id = callback.from_user.id

    language = i18n.get_language(owner_id)

    def t(key):
        return i18n.translate(
            key,
            language,
        )

    data = callback.data or ""

    parts = data.split(":")

    action = parts[1]

    if data == "menu:reply":
        action = "list"

    # Select Matching Mode

    if action == "mode":

        if (
            await state.get_state()
            != ReplyForm.mode.state
        ):
            return

        if len(parts) != 3:
            return

        mode = parts[2]

        if mode not in {
            "exact",
            "contains",
            "starts",
        }:
            return

        await state.update_data(
            match_mode=mode
        )

        await state.set_state(
            ReplyForm.template
        )

        templates = template_repository.get_all(
            owner_id
        )

        await update_message(
            callback.message,
            t("ar_template_prompt"),
            template_selector(
                templates,
                i18n,
                language,
            ),
        )

        return

    # Browse Template Pages

    if action == "templates":

        if (
            await state.get_state()
            != ReplyForm.template.state
        ):
            return

        templates = template_repository.get_all(
            owner_id
        )

        page = 0

        if (
            len(parts) == 3
            and parts[2].isdigit()
        ):
            page = int(parts[2])

        max_page = max(
            0,
            (len(templates) - 1) // PAGE_SIZE,
        )

        page = min(page, max_page)

        await update_message(
            callback.message,
            t("ar_template_prompt"),
            template_selector(
                templates,
                i18n,
                language,
                page,
            ),
        )

        return

    # Select Template

    if action == "template":

        if (
            await state.get_state()
            != ReplyForm.template.state
        ):
            return

        if (
            len(parts) != 3
            or not parts[2].isdigit()
            or len(parts[2]) > 18
        ):
            return

        template_id = int(parts[2])

        template = template_repository.get_by_id(
            owner_id,
            template_id,
        )

        if not template:

            await callback.message.answer(
                t("ar_missing")
            )

            return

        await state.update_data(
            template_id=template_id
        )

        await state.set_state(
            ReplyForm.options
        )

        await update_message(
            callback.message,
            t("ar_options_prompt"),
            cancel_reply_keyboard(
                i18n,
                language,
            ),
        )

        return

    # Clear Previous Form

    await state.clear()

    # Global Toggle

    if action == "global":

        reply_repository.toggle_global(
            owner_id
        )

        action = "list"

    # Reply Menu

    if action in {"list", "cancel"}:

        page = 0

        if (
            len(parts) == 3
            and parts[2].isdigit()
        ):
            page = int(parts[2])

        text, keyboard = build_reply_menu(
            owner_id,
            reply_repository,
            i18n,
            language,
            page,
        )

        await update_message(
            callback.message,
            text,
            keyboard,
        )

        return

    # Create Rule

    if action == "create":

        templates = template_repository.get_all(
            owner_id
        )

        if not templates:

            await update_message(
                callback.message,
                t("ar_no_templates"),
                markup([
                    [
                        button(
                            t("menu_templates"),
                            "menu:templates",
                        )
                    ],
                    [
                        button(
                            t("menu_back"),
                            "reply:list",
                        )
                    ],
                ]),
            )

            return

        await state.set_data({
            "rule_id": None,
        })

        await state.set_state(
            ReplyForm.keywords
        )

        await update_message(
            callback.message,
            t("ar_keywords_prompt"),
            cancel_reply_keyboard(
                i18n,
                language,
            ),
        )

        return

    # Validate Rule

    if action not in {
        "view",
        "edit",
        "toggle",
        "delete",
        "remove",
    }:
        return

    if (
        len(parts) != 3
        or not parts[2].isdigit()
        or len(parts[2]) > 18
    ):
        return

    rule_id = int(parts[2])

    rule = reply_repository.get_by_id(
        owner_id,
        rule_id,
    )

    if not rule:

        text, keyboard = build_reply_menu(
            owner_id,
            reply_repository,
            i18n,
            language,
        )

        await update_message(
            callback.message,
            t("ar_missing") + "\n\n" + text,
            keyboard,
        )

        return

    # Toggle Rule

    if action == "toggle":

        reply_repository.toggle_rule(
            owner_id,
            rule_id,
        )

        rule = reply_repository.get_by_id(
            owner_id,
            rule_id,
        )

        action = "view"

    # View Rule

    if action == "view":

        keywords = " | ".join(
            json.loads(rule["keywords"])
        )

        mode = t(
            f'ar_{rule["match_mode"]}'
        )

        status = t(
            "ar_on"
            if rule["enabled"]
            else "ar_off"
        )

        template = (
            rule["template_name"]
            or t("ar_missing_template")
        )

        text = (
            f'{t("ar_title")}\n'
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f'{status}\n\n'
            f'{t("ar_keywords")}: {keywords}\n'
            f'{t("ar_mode")}: {mode}\n'
            f'{t("ar_template")}: {template}\n'
            f'{t("ar_priority")}: {rule["priority"]}\n'
            f'{t("ar_cooldown")}: {rule["cooldown"]}'
        )

        await update_message(
            callback.message,
            text,
            rule_detail_keyboard(
                rule_id,
                i18n,
                language,
            ),
        )

    # Edit Rule

    elif action == "edit":

        await state.set_data({
            "rule_id": rule_id,
        })

        await state.set_state(
            ReplyForm.keywords
        )

        keywords = " | ".join(
            json.loads(rule["keywords"])
        )

        await update_message(
            callback.message,
            t("ar_keywords_prompt")
            + "\n\n" + keywords,
            cancel_reply_keyboard(
                i18n,
                language,
            ),
        )

    # Delete Confirmation

    elif action == "delete":

        await update_message(
            callback.message,
            t("ar_confirm_delete"),
            markup([
                [
                    button(
                        t("tpl_confirm"),
                        f"reply:remove:{rule_id}",
                    )
                ],
                [
                    button(
                        t("tpl_cancel"),
                        f"reply:view:{rule_id}",
                    )
                ],
            ]),
        )

    # Delete Rule

    elif action == "remove":

        deleted = reply_repository.delete(
            owner_id,
            rule_id,
        )

        text, keyboard = build_reply_menu(
            owner_id,
            reply_repository,
            i18n,
            language,
        )

        await update_message(
            callback.message,
            t(
                "ar_deleted"
                if deleted
                else "ar_missing"
            ) + "\n\n" + text,
            keyboard,
        )


@router.message(
    ReplyForm.keywords,
    F.text,
    ~F.text.startswith("/"),
)
async def keywords_handler(
    message: Message,
    state: FSMContext,
    i18n,
):

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    keywords = [
        keyword.strip()
        for keyword in (
            message.text or ""
        ).split("|")
        if keyword.strip()
    ]

    keywords = list(
        dict.fromkeys(keywords)
    )

    if (
        not keywords
        or len(keywords) > 10
        or any(
            len(keyword) > 50
            for keyword in keywords
        )
    ):

        await message.answer(
            i18n.translate(
                "ar_invalid_keywords",
                language,
            )
        )

        return

    await state.update_data(
        keywords=keywords
    )

    await state.set_state(
        ReplyForm.mode
    )

    await message.answer(
        i18n.translate(
            "ar_mode_prompt",
            language,
        ),
        reply_markup=mode_keyboard(
            i18n,
            language,
        ),
    )


@router.message(
    ReplyForm.options,
    F.text,
    ~F.text.startswith("/"),
)
async def options_handler(
    message: Message,
    state: FSMContext,
    i18n,
    reply_repository,
):

    if not message.from_user:
        return

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    try:

        priority, cooldown = map(
            int,
            (message.text or "").split(),
        )

        if not 1 <= priority <= 100:
            raise ValueError()

        if not 0 <= cooldown <= 3600:
            raise ValueError()

    except ValueError:

        await message.answer(
            i18n.translate(
                "ar_invalid_options",
                language,
            )
        )

        return

    data = await state.get_data()

    saved = reply_repository.save(
        owner_id=owner_id,
        keywords=data["keywords"],
        match_mode=data["match_mode"],
        template_id=data["template_id"],
        priority=priority,
        cooldown=cooldown,
        rule_id=data.get("rule_id"),
    )

    await state.clear()

    text, keyboard = build_reply_menu(
        owner_id,
        reply_repository,
        i18n,
        language,
    )

    result = i18n.translate(
        "ar_saved" if saved else "ar_missing",
        language,
    )

    await message.answer(
        result + "\n\n" + text,
        reply_markup=keyboard,
    )


@router.message(
    Command("cancel"),
    StateFilter(
        ReplyForm.keywords,
        ReplyForm.mode,
        ReplyForm.template,
        ReplyForm.options,
    )
)
async def cancel_reply_handler(
    message: Message,
    state: FSMContext,
    i18n,
    reply_repository,
):

    if not message.from_user:
        return

    await state.clear()

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    text, keyboard = build_reply_menu(
        owner_id,
        reply_repository,
        i18n,
        language,
    )

    await message.answer(
        i18n.translate(
            "ar_cancelled",
            language,
        ) + "\n\n" + text,
        reply_markup=keyboard,
    )