from aiogram.fsm.state import (
    State,
    StatesGroup,
)


class TemplateForm(StatesGroup):

    name = State()

    body = State()