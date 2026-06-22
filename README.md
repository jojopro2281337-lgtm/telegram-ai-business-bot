# Telegram AI Business Bot

Python 3.11+ Telegram bot built with aiogram 3, SQLite, python-dotenv, and the OpenAI Python SDK configured for OpenRouter.

## Features

- `/start` greeting and main menu.
- Menu buttons: ask a question, create a lead request, view user data, contacts.
- AI consultant responses through OpenRouter API.
- Dialog history stored in SQLite.
- Lead form with name, phone, and task description.
- Lead notifications sent to the Telegram admin.
- Safe fallback: if AI is unavailable, the bot replies with a normal message and does not crash.

## Project Structure

```text
.
|-- main.py
|-- config.py
|-- database.py
|-- keyboards.py
|-- handlers/
|   |-- __init__.py
|   |-- applications.py
|   |-- common.py
|   |-- start.py
|   `-- states.py
|-- services/
|   |-- __init__.py
|   `-- openai_service.py
|-- requirements.txt
|-- .env.example
`-- .gitignore
```

## Environment

Create `.env` from `.env.example`:

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_ID=123456789
OPENROUTER_API_KEY=your_openrouter_api_key
OPENAI_MODEL=openrouter/free
DATABASE_PATH=bot.db
```

`OPENROUTER_API_KEY` is used as the API key for OpenRouter.
`OPENAI_MODEL` keeps its old variable name for compatibility, but the default model is `openrouter/free`.

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Open the bot in Telegram and send `/start`.
