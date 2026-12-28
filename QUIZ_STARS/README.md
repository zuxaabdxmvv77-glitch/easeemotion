# QUIZ STARS — Python Telegram Mini App

Standalone FastAPI + SQLite starter with a responsive Telegram-style Mini App frontend. It is an add-on and does not replace your existing bot.

## Install (Windows)
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Edit `.env`: set `BOT_TOKEN`, public `MINI_APP_URL`, database path and settings.

## Run web app
```powershell
py -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Open `http://127.0.0.1:8000` for preview. Telegram Mini Apps require a public HTTPS URL. Deploy this app to HTTPS hosting and set that URL in `.env` and BotFather.

## Connect to existing aiogram 3 bot
Import `mini_app_keyboard` from `bot_integration/miniapp_keyboard.py` (copy the file into your current bot project if needed), then add the keyboard to your EXISTING `/start` response:
```python
from bot_integration.miniapp_keyboard import mini_app_keyboard

await message.answer(
    "QUIZ STARS mini ilovasini ochish uchun tugmani bosing:",
    reply_markup=mini_app_keyboard(),
)
```
If your bot already has a `/start` handler, do not register a duplicate handler; add `reply_markup=mini_app_keyboard()` to the existing response. Load the same `.env` in your bot process.

## Questions
Edit `app/data/questions.json`. The package contains 6 demo questions, not the promised final 400+. Add your 400+ original questions and licensed images. Each object needs `id`, `category`, `image`, `question`, four `options`, and `correct_index` (0-3). Previously seen questions are not repeated per user.

## Important implementation notes
- `REQUIRE_TELEGRAM_INITDATA=true` validates Telegram Mini App `initData` on the server. Keep this true in production.
- `REQUIRE_TELEGRAM_INITDATA=false` is only for local preview; never deploy demo identity mode.
- Each user has a 20-question round. Once complete, `/api/round/unlock` deliberately returns 501 until you implement channel membership verification using the bot's `getChatMember` method. The bot must be an administrator in required channels.
- Gift claims are stored as `pending` for admin review. This starter does not claim a Gift was sent. Add an admin approval flow and funded Telegram `sendGift` implementation before sending actual Gifts.
- No deposits, paid entry, or betting are implemented. Never trust score, answer, user ID, or reward values from the browser; keep validation server-side.
- SQLite is used for easy setup. For production with many users, migrate to PostgreSQL and configure backups.
