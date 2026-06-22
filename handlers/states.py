from aiogram.fsm.state import State, StatesGroup


class AIChat(StatesGroup):
    waiting_question = State()


class ApplicationForm(StatesGroup):
    waiting_name = State()
    waiting_phone = State()
    waiting_description = State()
