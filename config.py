from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_id: int
    openrouter_api_key: str
    openai_model: str
    database_path: str


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    admin_id = os.getenv("ADMIN_ID", "").strip()
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()

    missing = []
    if not bot_token:
        missing.append("BOT_TOKEN")
    if not admin_id:
        missing.append("ADMIN_ID")
    if not openrouter_api_key:
        missing.append("OPENROUTER_API_KEY")

    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    try:
        admin_id_int = int(admin_id)
    except ValueError as exc:
        raise RuntimeError("ADMIN_ID must be an integer") from exc

    return Config(
        bot_token=bot_token,
        admin_id=admin_id_int,
        openrouter_api_key=openrouter_api_key,
        openai_model=os.getenv("OPENAI_MODEL", "openrouter/free").strip(),
        database_path=os.getenv("DATABASE_PATH", "bot.db").strip(),
    )
