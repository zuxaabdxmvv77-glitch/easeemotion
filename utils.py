import logging
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from database import db

logger = logging.getLogger(__name__)


async def get_unsubscribed_channels(bot: Bot, user_id: int, channel_type: str = "mandatory") -> list:
    """
    Strictly checks whether user_id is subscribed (or sent a join request) to all channels of channel_type.
    Returns a list of channels the user has NOT subscribed to yet.
    """
    channels = await db.get_channels(channel_type)
    if not channels:
        return []

    unsubscribed = []
    for ch in channels:
        ch_id = str(ch["channel_id"]).strip()
        is_ok = False

        # 1. Check live membership via Telegram Bot API
        try:
            member = await bot.get_chat_member(chat_id=ch_id, user_id=user_id)
            if member.status in ("member", "administrator", "creator", "restricted"):
                is_ok = True
        except TelegramBadRequest as e:
            err_msg = str(e).lower()
            if "member list is inaccessible" in err_msg:
                logger.error(
                    f"❌ XATOLIK: Bot '{ch_id}' ({ch['channel_title']}) kanalida ADMIN EMAS! "
                    f"Obunani tekshirish uchun botni kanalga Admin qiling!"
                )
            else:
                logger.warning(f"get_chat_member TelegramBadRequest for user {user_id} in {ch_id}: {e}")
        except Exception as e:
            logger.warning(f"get_chat_member check error for user {user_id} in {ch_id}: {e}")

        # 2. If not directly a member, check if user sent a join request (zayafka)
        if not is_ok:
            if await db.has_join_request(user_id, ch_id):
                is_ok = True

        if not is_ok:
            unsubscribed.append(ch)

    return unsubscribed


async def is_user_subscribed(bot: Bot, user_id: int, channel_type: str = "mandatory") -> bool:
    missing = await get_unsubscribed_channels(bot, user_id, channel_type)
    return len(missing) == 0
