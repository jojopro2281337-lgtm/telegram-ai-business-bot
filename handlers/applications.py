import logging
import re

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from config import Config
from database import Database
from handlers.states import ApplicationForm
from keyboards import BTN_APPLICATION, BTN_MENU, cancel_menu, main_menu


router = Router()
logger = logging.getLogger(__name__)

PHONE_PATTERN = re.compile(r"^[\d+\s()-]+$")


@router.message(F.text == BTN_APPLICATION)
async def start_application(message: Message, state: FSMContext, db: Database) -> None:
    db.save_user(message.from_user)
    await state.set_state(ApplicationForm.waiting_name)
    await message.answer("Как вас зовут?", reply_markup=cancel_menu())


@router.message(ApplicationForm.waiting_name, F.text == BTN_MENU)
@router.message(ApplicationForm.waiting_phone, F.text == BTN_MENU)
@router.message(ApplicationForm.waiting_description, F.text == BTN_MENU)
async def cancel_application(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Вернулись в главное меню.", reply_markup=main_menu())


@router.message(ApplicationForm.waiting_name, F.text)
async def process_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not 2 <= len(name) <= 50:
        await message.answer("Имя должно быть от 2 до 50 символов. Попробуйте ещё раз.")
        return

    await state.update_data(name=name)
    await state.set_state(ApplicationForm.waiting_phone)
    await message.answer("Укажите телефон для связи.")


@router.message(ApplicationForm.waiting_phone, F.text)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = message.text.strip()
    if len(phone) < 7 or not PHONE_PATTERN.fullmatch(phone):
        await message.answer(
            "Телефон должен быть не короче 7 символов и содержать только цифры, +, пробелы, скобки и дефисы."
        )
        return

    await state.update_data(phone=phone)
    await state.set_state(ApplicationForm.waiting_description)
    await message.answer("Кратко опишите задачу.")


@router.message(ApplicationForm.waiting_description, F.text)
async def process_description(
    message: Message,
    state: FSMContext,
    bot: Bot,
    db: Database,
    config: Config,
) -> None:
    data = await state.get_data()
    name = data["name"]
    phone = data["phone"]
    description = message.text.strip()
    if not 10 <= len(description) <= 1000:
        await message.answer("Описание задачи должно быть от 10 до 1000 символов. Попробуйте ещё раз.")
        return

    application_id = db.add_application(
        user_id=message.from_user.id,
        name=name,
        phone=phone,
        description=description,
    )
    await state.clear()

    username = f"@{message.from_user.username}" if message.from_user.username else "не указан"
    admin_text = (
        f"Новая заявка #{application_id}\n\n"
        f"Имя: {name}\n"
        f"Телефон: {phone}\n"
        f"Описание: {description}\n\n"
        f"Telegram ID: {message.from_user.id}\n"
        f"Username: {username}"
    )
    try:
        await bot.send_message(config.admin_id, admin_text)
    except Exception:
        logger.exception(
            "Failed to send application notification to admin_id=%s application_id=%s",
            config.admin_id,
            application_id,
        )

    await message.answer(
        "Спасибо! Заявка сохранена. Администратор скоро свяжется с вами.",
        reply_markup=main_menu(),
    )
