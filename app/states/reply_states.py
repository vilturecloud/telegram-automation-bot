from aiogram.fsm.state import (
    State,
    StatesGroup,
)


class ReplyForm(StatesGroup):

    keywords = State()

    mode = State()

    template = State()

    options = State()