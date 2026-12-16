import json

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)


PAGE_SIZE = 6


def button(text, data):

    return InlineKeyboardButton(
        text=text,
        callback_data=data,
    )


def markup(rows):

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def reply_keyboard(
    rules,
    enabled,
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
                t("ar_disable")
                if enabled
                else t("ar_enable"),
                "reply:global",
            )
        ],
        [
            button(
                t("ar_create"),
                "reply:create",
            )
        ]
    ]

    start = page * PAGE_SIZE

    end = start + PAGE_SIZE

    for rule in rules[start:end]:

        keywords = json.loads(
            rule["keywords"]
        )

        status = (
            "🟢"
            if rule["enabled"]
            else "🔴"
        )

        label = (
            f"{status} "
            + " | ".join(keywords)[:45]
        )

        rows.append([
            button(
                label,
                f'reply:view:{rule["id"]}',
            )
        ])

    navigation = []

    if page > 0:
        navigation.append(
            button(
                t("tpl_previous"),
                f"reply:list:{page - 1}",
            )
        )

    if end < len(rules):
        navigation.append(
            button(
                t("tpl_next"),
                f"reply:list:{page + 1}",
            )
        )

    if navigation:
        rows.append(navigation)

    rows.append([
        button(
            t("menu_back"),
            "menu:home",
        )
    ])

    return markup(rows)


def mode_keyboard(i18n, language):

    rows = []

    for mode in (
        "exact",
        "contains",
        "starts",
    ):

        rows.append([
            button(
                i18n.translate(
                    f"ar_{mode}",
                    language,
                ),
                f"reply:mode:{mode}",
            )
        ])

    rows.append([
        button(
            i18n.translate(
                "tpl_cancel",
                language,
            ),
            "reply:cancel",
        )
    ])

    return markup(rows)


def template_selector(
    templates,
    i18n,
    language,
    page=0,
):

    start = page * PAGE_SIZE

    end = start + PAGE_SIZE

    rows = []

    for template in templates[start:end]:

        rows.append([
            button(
                template["name"],
                f'reply:template:{template["id"]}',
            )
        ])

    navigation = []

    if page > 0:

        navigation.append(
            button(
                i18n.translate(
                    "tpl_previous",
                    language,
                ),
                f"reply:templates:{page - 1}",
            )
        )

    if end < len(templates):

        navigation.append(
            button(
                i18n.translate(
                    "tpl_next",
                    language,
                ),
                f"reply:templates:{page + 1}",
            )
        )

    if navigation:
        rows.append(navigation)

    rows.append([
        button(
            i18n.translate(
                "tpl_cancel",
                language,
            ),
            "reply:cancel",
        )
    ])

    return markup(rows)


def rule_detail_keyboard(
    rule_id,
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
                t("ar_edit"),
                f"reply:edit:{rule_id}",
            ),
            button(
                t("ar_delete"),
                f"reply:delete:{rule_id}",
            )
        ],
        [
            button(
                t("ar_toggle"),
                f"reply:toggle:{rule_id}",
            )
        ],
        [
            button(
                t("menu_back"),
                "reply:list",
            )
        ]
    ])


def cancel_reply_keyboard(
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
                "reply:cancel",
            )
        ]
    ])