import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import Database
from handlers.states import AIChat
from keyboards import BTN_ASK, BTN_CONTACTS, BTN_MENU, BTN_MY_DATA, cancel_menu, main_menu
from services.openai_service import OpenAIService


router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text == BTN_ASK)
async def start_ai_chat(message: Message, state: FSMContext, db: Database) -> None:
    db.save_user(message.from_user)
    await state.set_state(AIChat.waiting_question)
    await message.answer(
        "\u041d\u0430\u043f\u0438\u0448\u0438\u0442\u0435 \u0432\u0430\u0448 \u0432\u043e\u043f\u0440\u043e\u0441. "
        "\u042f \u043e\u0442\u0432\u0435\u0447\u0443 \u043a\u0430\u043a AI-\u043a\u043e\u043d\u0441\u0443\u043b\u044c\u0442\u0430\u043d\u0442.",
        reply_markup=cancel_menu(),
    )


@router.message(AIChat.waiting_question, F.text == BTN_MENU)
async def stop_ai_chat(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "\u0412\u0435\u0440\u043d\u0443\u043b\u0438\u0441\u044c \u0432 \u0433\u043b\u0430\u0432\u043d\u043e\u0435 \u043c\u0435\u043d\u044e.",
        reply_markup=main_menu(),
    )


@router.message(AIChat.waiting_question, F.text)
async def process_ai_question(message: Message, db: Database, openai_service: OpenAIService) -> None:
    question = message.text.strip()
    if not question:
        await message.answer("\u041d\u0430\u043f\u0438\u0448\u0438\u0442\u0435 \u0432\u043e\u043f\u0440\u043e\u0441 \u0442\u0435\u043a\u0441\u0442\u043e\u043c.")
        return

    db.add_message(message.from_user.id, "user", question)
    history = db.get_recent_messages(message.from_user.id)

    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        answer = await openai_service.answer(history=history)
    except Exception:
        logger.exception("OpenRouter request failed for user_id=%s", message.from_user.id)
        await message.answer("AI \u0441\u0435\u0439\u0447\u0430\u0441 \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u0435\u043d. \u041f\u043e\u043f\u0440\u043e\u0431\u0443\u0439\u0442\u0435 \u043f\u043e\u0437\u0436\u0435.")
        return

    db.add_message(message.from_user.id, "assistant", answer)
    await message.answer(answer, reply_markup=cancel_menu())


@router.message(F.text == BTN_MY_DATA)
async def show_my_data(message: Message, db: Database) -> None:
    db.save_user(message.from_user)
    summary = db.get_user_summary(message.from_user.id)
    username = f"@{message.from_user.username}" if message.from_user.username else "\u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d"
    await message.answer(
        "\u0412\u0430\u0448\u0438 \u0434\u0430\u043d\u043d\u044b\u0435:\n\n"
        f"Telegram ID: {message.from_user.id}\n"
        f"Username: {username}\n"
        f"\u0421\u043e\u043e\u0431\u0449\u0435\u043d\u0438\u0439 \u0432 AI-\u0447\u0430\u0442\u0435: {summary['messages_count']}\n"
        f"\u0417\u0430\u044f\u0432\u043e\u043a: {summary['applications_count']}",
        reply_markup=main_menu(),
    )


@router.message(F.text == BTN_CONTACTS)
async def show_contacts(message: Message) -> None:
    await message.answer(
        "\u041a\u043e\u043d\u0442\u0430\u043a\u0442\u044b \u043a\u043e\u043c\u043f\u0430\u043d\u0438\u0438:\n\n"
        "\u0422\u0435\u043b\u0435\u0444\u043e\u043d: +7 (000) 000-00-00\n"
        "Email: hello@example.com\n"
        "\u0421\u0430\u0439\u0442: https://example.com",
        reply_markup=main_menu(),
    )


@router.message(F.text == BTN_MENU)
async def show_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("\u0413\u043b\u0430\u0432\u043d\u043e\u0435 \u043c\u0435\u043d\u044e.", reply_markup=main_menu())


@router.message()
async def fallback(message: Message) -> None:
    await message.answer(
        "\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435 \u0432 \u043c\u0435\u043d\u044e \u0438\u043b\u0438 \u043d\u0430\u0436\u043c\u0438\u0442\u0435 /start.",
        reply_markup=main_menu(),
    )
