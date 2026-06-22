import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage

from config import load_config
from database import Database
from handlers import routers
from services.openai_service import OpenAIService


logger = logging.getLogger(__name__)
TELEGRAM_API_TIMEOUT = 90


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    config = load_config()
    logger.info(
        "Loaded config: admin_id=%s, openai_model=%s, database_path=%s, bot_token_set=%s, openrouter_key_set=%s",
        config.admin_id,
        config.openai_model,
        config.database_path,
        bool(config.bot_token),
        bool(config.openrouter_api_key),
    )

    db = Database(config.database_path)
    db.init()
    logger.info("Database initialized: %s", config.database_path)

    session = AiohttpSession(timeout=TELEGRAM_API_TIMEOUT)
    bot = Bot(token=config.bot_token, session=session)
    dp = Dispatcher(storage=MemoryStorage())

    dp["config"] = config
    dp["db"] = db
    dp["openai_service"] = OpenAIService(
        api_key=config.openrouter_api_key,
        model=config.openai_model,
    )

    for router in routers:
        dp.include_router(router)

    try:
        me = await bot.get_me()
    except Exception as exc:
        logger.exception(
            "Failed to connect to Telegram API via get_me. "
            "Check network, firewall, DNS, proxy, and access to api.telegram.org:443."
        )
        await bot.session.close()
        raise RuntimeError("Telegram API is unavailable for aiogram/aiohttp; polling was not started") from exc

    logger.info("Telegram bot connected: id=%s, username=@%s", me.id, me.username)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
    except Exception:
        logger.exception("Failed to delete webhook before polling startup; continuing with polling")

    logger.info("Start polling")
    await dp.start_polling(bot)


if __name__ == "__main__":
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(main())
