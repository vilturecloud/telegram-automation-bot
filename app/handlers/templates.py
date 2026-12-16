import sqlite3

from aiogram import F, Router

from aiogram.filters import Command

from aiogram.fsm.context import FSMContext

from aiogram.types import (
    CallbackQuery,
    Message,
)

from app.core.config import Config

from app.states.template_states import TemplateForm

from app.services.language_service import LanguageService

from app.services.template_service import TemplateService

from app.repositories.template_repository import (
    TemplateRepository,
)

from app.keyboards.templates import (
    PAGE_SIZE,
    templates_keyboard,
    template_detail_keyboard,
    cancel_keyboard,
    delete_confirmation_keyboard,
)


router = Router(name="templates")


def build_template_list(
    owner_id,
    repository,
    i18n,
    language,
    page=0,
):

    templates = repository.get_all(owner_id)

    max_page = max(
        0,
        (len(templates) - 1) // PAGE_SIZE,
    )

    page = min(
        max(0, page),
        max_page,
    )

    title = i18n.translate(
        "tpl_title",
        language,
    )

    total = i18n.translate(
        "tpl_total",
        language,
        total=len(templates),
    )

    text = (
        f"{title}\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{total}"
    )

    if not templates:

        text += "\n\n" + i18n.translate(
            "tpl_empty",
            language,
        )

    keyboard = templates_keyboard(
        templates,
        i18n,
        language,
        page,
    )

    return text, keyboard


async def edit_message(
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


@router.message(Command("templates"))
async def templates_command(
    message: Message,
    state: FSMContext,
    i18n: LanguageService,
    template_repository: TemplateRepository,
):

    if not message.from_user:
        return

    await state.clear()

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    text, keyboard = build_template_list(
        owner_id,
        template_repository,
        i18n,
        language,
    )

    await message.answer(
        text,
        reply_markup=keyboard,
    )


@router.callback_query(
    F.data.startswith("template:")
    | (F.data == "menu:templates")
)
async def template_callback(
    callback: CallbackQuery,
    state: FSMContext,
    i18n: LanguageService,
    config: Config,
    template_repository: TemplateRepository,
):

    await callback.answer()

    if not isinstance(
        callback.message,
        Message,
    ):
        return

    owner_id = callback.from_user.id

    language = i18n.get_language(owner_id)

    data = callback.data or ""

    parts = data.split(":")

    action = parts[1]

    if data == "menu:templates":
        action = "list"

    await state.clear()

    # Template List / Cancel

    if action in {"list", "cancel"}:

        page = 0

        if (
            action == "list"
            and len(parts) == 3
            and parts[2].isdigit()
        ):
            page = int(parts[2])

        text, keyboard = build_template_list(
            owner_id,
            template_repository,
            i18n,
            language,
            page,
        )

        await edit_message(
            callback.message,
            text,
            keyboard,
        )

        return

    # Create Template

    if action == "create":

        await state.set_data({
            "template_id": None,
        })

        await state.set_state(
            TemplateForm.name
        )

        await edit_message(
            callback.message,
            i18n.translate(
                "tpl_name_prompt",
                language,
            ),
            cancel_keyboard(
                i18n,
                language,
            ),
        )

        return

    # Validate Template Action

    if action not in {
        "view",
        "preview",
        "edit",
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

    template_id = int(parts[2])

    template = template_repository.get_by_id(
        owner_id,
        template_id,
    )

    if not template:

        text, keyboard = build_template_list(
            owner_id,
            template_repository,
            i18n,
            language,
        )

        await edit_message(
            callback.message,
            i18n.translate(
                "tpl_missing",
                language,
            ) + "\n\n" + text,
            keyboard,
        )

        return

    # View Template

    if action == "view":

        text = (
            f'📝 {template["name"]}\n'
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f'{template["body"]}'
        )

        await edit_message(
            callback.message,
            text,
            template_detail_keyboard(
                template_id,
                i18n,
                language,
            ),
        )

    # Preview Template

    elif action == "preview":

        preview = TemplateService.render(
            template["body"],
            callback.from_user.full_name,
            config.timezone,
        )

        if len(preview) > 3000:
            preview = preview[:3000] + "…"

        title = i18n.translate(
            "tpl_preview",
            language,
        )

        await edit_message(
            callback.message,
            f"{title}\n\n{preview}",
            template_detail_keyboard(
                template_id,
                i18n,
                language,
            ),
        )

    # Edit Template

    elif action == "edit":

        await state.set_data({
            "template_id": template_id,
        })

        await state.set_state(
            TemplateForm.name
        )

        await edit_message(
            callback.message,
            i18n.translate(
                "tpl_name_prompt",
                language,
            ) + f'\n\n{template["name"]}',
            cancel_keyboard(
                i18n,
                language,
            ),
        )

    # Delete Confirmation

    elif action == "delete":

        await edit_message(
            callback.message,
            i18n.translate(
                "tpl_delete_confirm",
                language,
                name=template["name"],
            ),
            delete_confirmation_keyboard(
                template_id,
                i18n,
                language,
            ),
        )

    # Delete Template

    elif action == "remove":

        deleted = template_repository.delete(
            owner_id,
            template_id,
        )

        text, keyboard = build_template_list(
            owner_id,
            template_repository,
            i18n,
            language,
        )

        result = i18n.translate(
            "tpl_deleted" if deleted else "tpl_missing",
            language,
        )

        await edit_message(
            callback.message,
            result + "\n\n" + text,
            keyboard,
        )


@router.message(
    TemplateForm.name,
    F.text,
    ~F.text.startswith("/"),
)
async def template_name_handler(
    message: Message,
    state: FSMContext,
    i18n: LanguageService,
):

    if not message.from_user:
        return

    language = i18n.get_language(
        message.from_user.id
    )

    name = (message.text or "").strip()

    if (
        not name
        or len(name) > 60
        or "\n" in name
    ):

        await message.answer(
            i18n.translate(
                "tpl_invalid_name",
                language,
            )
        )

        return

    await state.update_data(name=name)

    await state.set_state(
        TemplateForm.body
    )

    await message.answer(
        i18n.translate(
            "tpl_body_prompt",
            language,
        ),
        reply_markup=cancel_keyboard(
            i18n,
            language,
        ),
    )


@router.message(
    TemplateForm.body,
    F.text,
    ~F.text.startswith("/"),
)
async def template_body_handler(
    message: Message,
    state: FSMContext,
    i18n: LanguageService,
    template_repository: TemplateRepository,
):

    if not message.from_user:
        return

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    body = (message.text or "").strip()

    if not body or len(body) > 2500:

        await message.answer(
            i18n.translate(
                "tpl_invalid_body",
                language,
            )
        )

        return

    data = await state.get_data()

    name = data["name"]

    template_id = data.get("template_id")

    saved = True

    try:

        if template_id is None:

            template_repository.create(
                owner_id,
                name,
                body,
            )

        else:

            saved = template_repository.update(
                owner_id,
                template_id,
                name,
                body,
            )

    except sqlite3.IntegrityError:

        await state.set_state(
            TemplateForm.name
        )

        await message.answer(
            i18n.translate(
                "tpl_duplicate",
                language,
            ),
            reply_markup=cancel_keyboard(
                i18n,
                language,
            ),
        )

        return

    await state.clear()

    text, keyboard = build_template_list(
        owner_id,
        template_repository,
        i18n,
        language,
    )

    result = i18n.translate(
        "tpl_saved" if saved else "tpl_missing",
        language,
    )

    await message.answer(
        result + "\n\n" + text,
        reply_markup=keyboard,
    )


@router.message(Command("cancel"))
async def cancel_template_command(
    message: Message,
    state: FSMContext,
    i18n: LanguageService,
    template_repository: TemplateRepository,
):

    if not message.from_user:
        return

    await state.clear()

    owner_id = message.from_user.id

    language = i18n.get_language(owner_id)

    text, keyboard = build_template_list(
        owner_id,
        template_repository,
        i18n,
        language,
    )

    await message.answer(
        i18n.translate(
            "tpl_cancelled",
            language,
        ) + "\n\n" + text,
        reply_markup=keyboard,
    )