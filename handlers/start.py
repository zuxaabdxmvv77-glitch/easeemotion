import html
import logging
from datetime import datetime
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ChatJoinRequest
from aiogram.filters import CommandStart, Command
from database import db
from keyboards import (
    get_language_markup, get_main_menu,
    get_mandatory_sub_markup, get_mini_app_keyboard
)
from texts import get_text
from utils import get_unsubscribed_channels
from config import WELCOME_BONUS_STARS, ADMIN_ID, MINI_APP_URL, MINI_APP_PORT

router = Router()
logger = logging.getLogger(__name__)


async def notify_admin_on_start(
    bot: Bot, user_id: int, full_name: str, username: str,
    is_new: bool, referrer_id: int = None
):
    """Notifies ADMIN_ID whenever someone starts the bot."""
    if user_id == ADMIN_ID:
        return

    safe_name = html.escape(full_name or "Foydalanuvchi")
    user_display = f"@{html.escape(username)}" if username else "— (Username yo'q)"
    now_str = datetime.now().strftime("%d.%m.%Y | %H:%M")

    stats = await db.get_stats()
    total_users = stats.get("total_users", 0)

    header = "🆕 <b>Yangi foydalanuvchi botga kirdi!</b>" if is_new else "🔄 <b>Foydalanuvchi /start bosdi!</b>"
    ref_line = f"\n👥 <b>Taklif qilgan:</b> <code>{referrer_id}</code>" if (is_new and referrer_id) else ""

    text = (
        f"{header}\n\n"
        f"👤 <b>Ism:</b> {safe_name}\n"
        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
        f"🔗 <b>Username:</b> {user_display}"
        f"{ref_line}\n"
        f"📅 <b>Vaqt:</b> {now_str}\n"
        f"📊 <b>Jami foydalanuvchilar:</b> {total_users} ta"
    )
    try:
        await bot.send_message(chat_id=ADMIN_ID, text=text, parse_mode="HTML")
    except Exception as e:
        logger.warning(f"Failed to notify admin on /start: {e}")


@router.chat_join_request()
async def handle_chat_join_request(update: ChatJoinRequest):
    """Automatically records join requests (zayavka) for private channels."""
    user_id = update.from_user.id
    chat_id = str(update.chat.id)
    await db.add_join_request(user_id, chat_id)
    logger.info(f"Recorded join request from user {user_id} for chat {chat_id}")


@router.message(CommandStart())
async def handle_start(message: Message, bot: Bot):
    user_id = message.from_user.id
    username = message.from_user.username or ""
    full_name = message.from_user.full_name or "Foydalanuvchi"

    # Check for referral payload
    referrer_id = None
    args = message.text.split()
    if len(args) > 1 and args[1].startswith("ref_"):
        ref_raw = args[1].replace("ref_", "")
        if ref_raw.isdigit():
            referrer_id = int(ref_raw)

    is_new, user = await db.add_user(user_id, username, full_name, referrer_id)

    # Notify admin that someone pressed /start
    await notify_admin_on_start(bot, user_id, full_name, username, is_new, referrer_id)

    # If user is new or hasn't selected language yet
    if is_new or not user["lang"]:
        text = "🌐 <b>Выберите язык / Tilni tanlang / Choose language:</b>"
        await message.answer(text, parse_mode="HTML", reply_markup=get_language_markup())
        return

    lang = user["lang"] or "ru"

    # Check mandatory channels (strict for non-admin)
    if user_id != ADMIN_ID:
        missing = await get_unsubscribed_channels(bot, user_id, "mandatory")
        if missing:
            sub_text = get_text(lang, "sub_required")
            markup = get_mandatory_sub_markup(missing, lang)
            await message.answer(sub_text, parse_mode="HTML", reply_markup=markup)
            return

    # Show welcome back
    welcome_text = get_text(
        lang, "welcome_back",
        name=full_name,
        balance=user["balance"],
        questions_left=user["questions_left"]
    )
    await message.answer(welcome_text, parse_mode="HTML", reply_markup=get_main_menu(user_id, lang))
    mini_kb = get_mini_app_keyboard()
    if mini_kb:
        await message.answer(
            "🎮 <b>QUIZ STARS Mini Ilovasini ochish uchun bosing:</b>",
            parse_mode="HTML",
            reply_markup=mini_kb
        )


@router.callback_query(F.data.startswith("set_lang_"))
async def handle_set_language(call: CallbackQuery, bot: Bot):
    await call.answer()
    lang = call.data.replace("set_lang_", "")
    user_id = call.from_user.id
    full_name = call.from_user.full_name or "Foydalanuvchi"

    await db.set_user_lang(user_id, lang)
    user = await db.get_user(user_id)

    try:
        await call.message.delete()
    except Exception:
        pass

    # Check mandatory channels
    if user_id != ADMIN_ID:
        missing = await get_unsubscribed_channels(bot, user_id, "mandatory")
        if missing:
            sub_text = get_text(lang, "sub_required")
            markup = get_mandatory_sub_markup(missing, lang)
            await call.message.answer(sub_text, parse_mode="HTML", reply_markup=markup)
            return

    welcome_text = get_text(
        lang, "welcome",
        name=full_name,
        balance=user["balance"] if user else WELCOME_BONUS_STARS
    )
    await call.message.answer(welcome_text, parse_mode="HTML", reply_markup=get_main_menu(user_id, lang))
    mini_kb = get_mini_app_keyboard()
    if mini_kb:
        await call.message.answer(
            "🎮 <b>QUIZ STARS Mini Ilovasini ochish uchun bosing:</b>",
            parse_mode="HTML",
            reply_markup=mini_kb
        )


@router.callback_query(F.data == "check_subscription")
async def handle_check_subscription(call: CallbackQuery, bot: Bot):
    user_id = call.from_user.id
    lang = await db.get_user_lang(user_id)

    missing = await get_unsubscribed_channels(bot, user_id, "mandatory")
    if missing:
        await call.answer(get_text(lang, "sub_not_yet"), show_alert=True)
        return

    await call.answer()
    try:
        await call.message.delete()
    except Exception:
        pass

    user = await db.get_user(user_id)
    full_name = call.from_user.full_name or "Foydalanuvchi"
    welcome_text = get_text(
        lang, "welcome",
        name=full_name,
        balance=user["balance"] if user else WELCOME_BONUS_STARS
    )
    await call.message.answer(welcome_text, parse_mode="HTML", reply_markup=get_main_menu(user_id, lang))
    mini_kb = get_mini_app_keyboard()
    if mini_kb:
        await call.message.answer(
            "🎮 <b>QUIZ STARS Mini Ilovasini ochish uchun bosing:</b>",
            parse_mode="HTML",
            reply_markup=mini_kb
        )


@router.message(Command("miniapp"))
async def handle_miniapp_command(message: Message):
    mini_kb = get_mini_app_keyboard()
    if mini_kb:
        await message.answer(
            "🎮 <b>QUIZ STARS Mini Ilovasi:</b>\n\nO'yinni ochish uchun pastdagi tugmani bosing 👇",
            parse_mode="HTML",
            reply_markup=mini_kb
        )
        return

    if message.from_user.id == ADMIN_ID:
        await message.answer(
            "⚠️ <b>Mini App URL hali `.env` ga kiritilmagan (yoki HTTPS emas)!</b>\n\n"
            f"1. Mini App lokal serverda ishlamoqda: <code>http://127.0.0.1:{MINI_APP_PORT}</code>\n"
            "2. Telegram Mini App ishlashi uchun <b>HTTPS</b> manzil kerak (masalan ngrok, Cloudflare Tunnel yoki Render/Koyeb).\n"
            "3. O'sha HTTPS manzilni <code>new bot/.env</code> faylidagi <code>MINI_APP_URL=https://...</code> qatoriga yozib botni qayta ishga tushiring!",
            parse_mode="HTML"
        )
    else:
        await message.answer("⚠️ Mini App hozircha texnik sozlanmoqda. Tez orada ishga tushadi!")


@router.message(Command("lang"))
@router.message(Command("language"))
@router.callback_query(F.data == "change_lang")
async def handle_change_language_prompt(event, bot: Bot = None):
    text = "🌐 <b>Выберите язык / Tilni tanlang / Choose language:</b>"
    if isinstance(event, CallbackQuery):
        await event.answer()
        await event.message.answer(text, parse_mode="HTML", reply_markup=get_language_markup())
    else:
        await event.answer(text, parse_mode="HTML", reply_markup=get_language_markup())


@router.message(F.text.in_(["❔ Подробнее", "❔ Batafsil", "❔ Details"]))
async def handle_info(message: Message):
    user_id = message.from_user.id
    lang = await db.get_user_lang(user_id)
    info_text = get_text(lang, "info")
    await message.answer(info_text, parse_mode="HTML")
