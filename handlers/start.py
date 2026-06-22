from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from database import Database
from keyboards import main_menu


router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database) -> None:
    db.save_user(message.from_user)
    await message.answer(
        "Здравствуйте! Я AI-бот для бизнеса. Помогу ответить на вопросы и принять заявку.",
        reply_markup=main_menu(),
    )
