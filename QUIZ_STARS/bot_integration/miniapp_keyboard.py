import os
from dotenv import load_dotenv
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

load_dotenv()

def mini_app_keyboard() -> InlineKeyboardMarkup:
    url = os.getenv("MINI_APP_URL", "").strip()
    if not url.startswith("https://"):
        raise RuntimeError("MINI_APP_URL must be a public HTTPS URL")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ QUIZ STARS ochish", web_app=WebAppInfo(url=url))]
    ])
