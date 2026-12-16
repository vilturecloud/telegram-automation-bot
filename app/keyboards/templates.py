from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)


PAGE_SIZE = 6


def button(text, callback_data):

    return InlineKeyboardButton(
        text=text,
        callback_data=callback_data,
    )


def markup(rows):

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def templates_keyboard(
    templates,
    i18n,
    language,
    page=0,
):

    def t(key):
        return i18n.translate(
            key,
            language,
        )

    rows = [
        [
            button(
                t("tpl_create"),
                "template:create",
            )
        ]
    ]

    start = page * PAGE_SIZE
    end = start + PAGE_SIZE

    for template in templates[start:end]:

        rows.append([
            button(
                template["name"],
                f'template:view:{template["id"]}',
            )
        ])

    pagination = []

    if page > 0:

        pagination.append(
            button(
                t("tpl_previous"),
                f"template:list:{page - 1}",
            )
        )

    if end < len(templates):

        pagination.append(
            button(
                t("tpl_next"),
                f"template:list:{page + 1}",
            )
        )

    if pagination:
        rows.append(pagination)

    rows.append([
        button(
            t("menu_back"),
            "menu:home",
        )
    ])

    return markup(rows)


def template_detail_keyboard(
    template_id,
    i18n,
    language,
):

    def t(key):
        return i18n.translate(
            key,
            language,
        )

    return markup([
        [
            button(
                t("tpl_preview"),
                f"template:preview:{template_id}",
            ),
            button(
                t("tpl_edit"),
                f"template:edit:{template_id}",
            ),
        ],
        [
            button(
                t("tpl_delete"),
                f"template:delete:{template_id}",
            )
        ],
        [
            button(
                t("menu_back"),
                "template:list",
            )
        ]
    ])


def cancel_keyboard(
    i18n,
    language,
):

    return markup([
        [
            button(
                i18n.translate(
                    "tpl_cancel",
                    language,
                ),
                "template:cancel",
            )
        ]
    ])


def delete_confirmation_keyboard(
    template_id,
    i18n,
    language,
):

    return markup([
        [
            button(
                i18n.translate(
                    "tpl_confirm",
                    language,
                ),
                f"template:remove:{template_id}",
            )
        ],
        [
            button(
                i18n.translate(
                    "tpl_cancel",
                    language,
                ),
                f"template:view:{template_id}",
            )
        ],
    ])