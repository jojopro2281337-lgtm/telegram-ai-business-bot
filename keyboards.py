from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


BTN_ASK = "Задать вопрос"
BTN_APPLICATION = "Оставить заявку"
BTN_MY_DATA = "Мои данные"
BTN_CONTACTS = "Контакты"
BTN_MENU = "В меню"


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ASK), KeyboardButton(text=BTN_APPLICATION)],
            [KeyboardButton(text=BTN_MY_DATA), KeyboardButton(text=BTN_CONTACTS)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие",
    )


def cancel_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BTN_MENU)]],
        resize_keyboard=True,
        input_field_placeholder="Напишите сообщение",
    )
