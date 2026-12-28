from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware, Bot
from aiogram.types import Message, CallbackQuery, TelegramObject

from config import ADMIN_ID
from database import db
from keyboards import get_mandatory_sub_markup
from texts import get_text
from utils import get_unsubscribed_channels


class MandatorySubMiddleware(BaseMiddleware):
    """Enforces mandatory channel subscription across all bot interactions."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        bot: Bot = data.get("bot")
        if not bot:
            return await handler(event, data)

        user_id = None
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
            text = (event.text or "").strip()
            # Let /start, /lang, /language handle language/sub cleanly in start.py
            if text.startswith("/start") or text.startswith("/lang") or text.startswith("/language"):
                return await handler(event, data)
        elif isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id
            cb_data = event.data or ""
            if cb_data.startswith("set_lang_") or cb_data == "check_subscription" or cb_data == "change_lang":
                return await handler(event, data)
        else:
            return await handler(event, data)

        if user_id is None or user_id == ADMIN_ID:
            return await handler(event, data)

        missing = await get_unsubscribed_channels(bot, user_id, "mandatory")
        if missing:
            lang = await db.get_user_lang(user_id)
            sub_text = get_text(lang, "sub_required")
            markup = get_mandatory_sub_markup(missing, lang)
            if isinstance(event, CallbackQuery):
                await event.answer(get_text(lang, "sub_not_yet"), show_alert=True)
                try:
                    await event.message.answer(sub_text, parse_mode="HTML", reply_markup=markup)
                except Exception:
                    pass
            elif isinstance(event, Message):
                await event.answer(sub_text, parse_mode="HTML", reply_markup=markup)
            return None

        return await handler(event, data)
