import asyncio
import html
import logging
from datetime import datetime
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from database import db
from keyboards import (
    get_admin_reply_menu, get_admin_back, get_main_menu,
    get_users_pagination_kb
)
from config import ADMIN_ID

router = Router()
logger = logging.getLogger(__name__)


class AdminState(StatesGroup):
    waiting_for_broadcast = State()
    waiting_for_channel = State()
    waiting_for_private_invite = State()
    waiting_for_payout_channel = State()
    waiting_for_admin_reply = State()


class UserSupportState(StatesGroup):
    waiting_for_user_question = State()


MENU_BUTTON_TEXTS = {
    "⭐ Получить", "⭐ Olish", "⭐ Earn Stars",
    "👤 Баланс", "👤 Balans", "👤 Balance",
    "❔ Подробнее", "❔ Batafsil", "❔ Details",
    "💬 Yordam / Adminga savol", "⚙️ Admin Panel",
    "📊 Statistika", "👥 Foydalanuvchilar",
    "🔒 Majburiy kanallar", "📢 Homiy kanallar",
    "💳 Chiqarish kanali", "📋 Arizalar",
    "📢 Xabar tarqatish", "🚪 Chiqish"
}


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


@router.message(Command("admin"))
@router.message(F.text == "⚙️ Admin Panel")
async def show_admin_panel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    text = (
        "👑 <b>Admin boshqaruv paneliga xush kelibsiz!</b>\n\n"
        "Pastdagi tugmalar orqali kerakli bo'limni tanlang:"
    )
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_admin_reply_menu()
    )


@router.message(F.text == "🚪 Chiqish")
async def exit_admin_panel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await message.answer(
        "👤 <b>Asosiy foydalanuvchi menyusiga qaytdingiz.</b>",
        parse_mode="HTML",
        reply_markup=get_main_menu(message.from_user.id, lang)
    )


@router.callback_query(F.data.in_(["admin_back_to_reply", "admin_back_to_menu"]))
async def handle_admin_back(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return
    await state.clear()
    await call.answer()
    try:
        await call.message.delete()
    except Exception:
        pass
    await call.message.answer(
        "👑 <b>Admin panel:</b> Pastdagi tugmalardan foydalaning.",
        parse_mode="HTML",
        reply_markup=get_admin_reply_menu()
    )


@router.callback_query(F.data == "admin_close")
async def handle_admin_close(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.clear()
    try:
        await call.message.delete()
    except Exception:
        pass


@router.callback_query(F.data == "noop")
async def handle_noop(call: CallbackQuery):
    await call.answer()


# ---------------- 📊 STATISTIKA ----------------
async def build_stats_text() -> str:
    stats = await db.get_stats()
    mandatory_chs = await db.get_channels("mandatory")
    sponsor_chs = await db.get_channels("sponsor")

    return (
        "📊 <b>Bot Statistikasi:</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']} ta</b>\n"
        f"🗓 Oylik yangi (30 kun): <b>{stats['monthly_users']} ta</b>\n"
        f"📅 Bugungi yangi: <b>{stats['today_users']} ta</b>\n\n"
        f"⭐️ Balanslardagi jami Stars: <b>{stats['total_stars_in_wallets']} ⭐</b>\n"
        f"💳 Chiqarib olish so'rovlari: <b>{stats['total_withdrawals']} ta</b>\n"
        f"💸 Chiqarilgan jami Stars: <b>{stats['total_withdrawn_stars']} ⭐</b>\n\n"
        f"🔒 Majburiy kanallar: <b>{len(mandatory_chs)} ta</b>\n"
        f"📢 Homiy kanallar: <b>{len(sponsor_chs)} ta</b>"
    )


@router.message(F.text == "📊 Statistika")
async def handle_admin_stats_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer(await build_stats_text(), parse_mode="HTML", reply_markup=get_admin_reply_menu())


@router.callback_query(F.data == "admin_stats")
async def handle_admin_stats_cb(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    await call.message.edit_text(await build_stats_text(), parse_mode="HTML", reply_markup=get_admin_back())


# ---------------- 👥 FOYDALANUVCHILAR (Paginated ALL Users) ----------------
def format_join_date(raw_dt) -> str:
    if not raw_dt:
        return "—"
    if isinstance(raw_dt, datetime):
        return raw_dt.strftime("%d.%m.%Y")
    s = str(raw_dt)
    try:
        dt = datetime.fromisoformat(s.replace("Z", ""))
        return dt.strftime("%d.%m.%Y")
    except Exception:
        return s[:10]


async def send_users_page(target: Message, page: int = 1, is_edit: bool = False):
    per_page = 8
    users, total_users = await db.get_users_page(page=page, per_page=per_page)
    total_pages = max(1, (total_users + per_page - 1) // per_page)
    page = min(max(1, page), total_pages)

    text = f"👥 <b>Foydalanuvchilar</b> | Jami: <b>{total_users}</b> | {page}/{total_pages}\n\n"

    if not users:
        text += "<i>Hozircha foydalanuvchilar yo'q.</i>"
    else:
        for idx, u in enumerate(users, start=(page - 1) * per_page + 1):
            name = html.escape(u["full_name"] or "Foydalanuvchi")
            uname = f"@{html.escape(u['username'])}" if u["username"] else "—"
            date_str = format_join_date(u["joined_at"])

            text += (
                f"<b>{idx}. {name}</b>\n"
                f"ID: <code>{u['user_id']}</code> | {uname}\n"
                f"💰 {u['balance']} ⭐ | 👥 Taklif: {u['referral_count']}\n"
                f"📅 {date_str}\n\n"
            )

    kb = get_users_pagination_kb(page, total_pages)
    if is_edit:
        await target.edit_text(text, parse_mode="HTML", reply_markup=kb)
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=kb)


@router.message(F.text == "👥 Foydalanuvchilar")
async def handle_admin_users_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await send_users_page(message, page=1, is_edit=False)


@router.callback_query(F.data == "admin_users_list")
async def handle_admin_users_cb(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    await send_users_page(call.message, page=1, is_edit=True)


@router.callback_query(F.data.startswith("users_page:"))
async def cb_users_page(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    page = int(call.data.split(":")[1])
    await send_users_page(call.message, page=page, is_edit=True)
    await call.answer()


# ---------------- 🔒 & 📢 KANALLAR BOSHQARUVI ----------------
async def build_channels_panel(channel_type: str):
    channels = await db.get_channels(channel_type)
    if channel_type == "mandatory":
        header = "🔒 <b>Majburiy kanallar (Start va barcha bo'limlarda tekshiriladi):</b>\n\n"
        add_cb = "admin_add_ch_mandatory"
    else:
        header = "📢 <b>Homiy kanallar (20 ta savol tugaganda chiqadi):</b>\n\n"
        add_cb = "admin_add_ch_sponsor"

    text = header
    inline_keyboard = [
        [InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data=add_cb, style="success")]
    ]

    if not channels:
        text += "<i>Hozircha hech qanday kanal ulanmagan.</i>\n"
    else:
        for idx, ch in enumerate(channels, 1):
            text += (
                f"{idx}. <b>{html.escape(ch['channel_title'])}</b>\n"
                f"   🆔 ID/User: <code>{ch['channel_id']}</code>\n"
                f"   🔗 {ch['channel_url']}\n\n"
            )
            inline_keyboard.append([
                InlineKeyboardButton(
                    text=f"🗑 {ch['channel_title']} ni o'chirish",
                    callback_data=f"del_ch_{channel_type}_{ch['id']}",
                    style="danger"
                )
            ])

    inline_keyboard.append([
        InlineKeyboardButton(text="Admin panel", callback_data="admin_back_to_reply", style="primary")
    ])
    return text, InlineKeyboardMarkup(inline_keyboard=inline_keyboard)


@router.message(F.text == "🔒 Majburiy kanallar")
async def handle_mandatory_channels_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    text, markup = await build_channels_panel("mandatory")
    await message.answer(text, parse_mode="HTML", reply_markup=markup)


@router.message(F.text == "📢 Homiy kanallar")
async def handle_sponsor_channels_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    text, markup = await build_channels_panel("sponsor")
    await message.answer(text, parse_mode="HTML", reply_markup=markup)


@router.callback_query(F.data == "admin_mandatory_channels")
async def handle_admin_mandatory_channels(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    text, markup = await build_channels_panel("mandatory")
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=markup)


@router.callback_query(F.data.in_(["admin_sponsor_channels", "admin_channels"]))
async def handle_admin_sponsor_channels(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    text, markup = await build_channels_panel("sponsor")
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=markup)


@router.callback_query(F.data.startswith("del_ch_"))
async def handle_direct_del_channel(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    parts = call.data.split("_")
    if len(parts) >= 4:
        ch_type = parts[2]
        ch_db_id = parts[3]
    else:
        ch_type = "sponsor"
        ch_db_id = parts[-1]

    await db.delete_channel(ch_db_id)
    await call.answer("✅ Kanal o'chirildi!", show_alert=True)
    text, markup = await build_channels_panel(ch_type)
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=markup)


@router.callback_query(F.data.in_(["admin_add_ch_mandatory", "admin_add_ch_sponsor", "admin_add_channel"]))
async def prompt_add_channel(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    ch_type = "mandatory" if call.data == "admin_add_ch_mandatory" else "sponsor"
    type_label = "Majburiy" if ch_type == "mandatory" else "Homiy"

    await state.set_state(AdminState.waiting_for_channel)
    await state.update_data(channel_type=ch_type)
    text = (
        f"➕ <b>Yangi {type_label} kanal qo'shish:</b>\n\n"
        "<b>1-usul (Ochiq kanal):</b>\n"
        "Shunchaki kanal @username yoki havolasini yuboring:\n"
        "<code>@mychannel</code> yoki <code>Mening Kanalim | https://t.me/mychannel</code>\n\n"
        "<b>2-usul (Yopiq / Zayavka kanal):</b>\n"
        "O'sha kanaldan biror xabarni shu yerga <b>Forward (uzatish)</b> qiling!\n"
        "Yoki: <code>-1001234567890 | Kanal nomi | https://t.me/+InviteLink</code>\n\n"
        "<i>⚠️ Eslatma: Obunani tekshirish ishlashi uchun bot o'sha kanalda ADMIN bo'lishi shart!</i>"
    )
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=get_admin_back())


@router.message(AdminState.waiting_for_channel)
async def process_add_channel(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    ch_type = data.get("channel_type", "sponsor")

    if message.forward_from_chat:
        f_chat = message.forward_from_chat
        ch_id = str(f_chat.id)
        title = f_chat.title or "Kanal"
        if f_chat.username:
            url = f"https://t.me/{f_chat.username}"
            await save_and_verify_channel(message, state, bot, ch_id, title, url, ch_type)
        else:
            await state.update_data(pending_ch_id=ch_id, pending_ch_title=title)
            await state.set_state(AdminState.waiting_for_private_invite)
            await message.answer(
                f"📢 Kanal aniqlandi: <b>{title}</b> (<code>{ch_id}</code>)\n\n"
                f"Endi bu yopiq kanalning taklif havolasini (Invite link, masalan: <code>https://t.me/+AbCdEf</code>) yuboring:",
                parse_mode="HTML",
                reply_markup=get_admin_back()
            )
        return

    raw = (message.text or "").strip()
    if raw == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_reply_menu())
        return

    if not raw or raw in MENU_BUTTON_TEXTS:
        await message.answer(
            "⚠️ Siz menyu tugmasini bosdingiz! Bekor qilish uchun /cancel bosing yoki kanal @username / postini yuboring.",
            reply_markup=get_admin_back()
        )
        return

    title = None
    url = ""
    ch_id = ""

    if "|" in raw:
        parts = [p.strip() for p in raw.split("|")]
        if len(parts) >= 3:
            ch_id, title, url = parts[0], parts[1], parts[2]
        else:
            title, url = parts[0], parts[1]
    else:
        url = raw

    if not ch_id and ("t.me/+" in url or "joinchat/" in url):
        await message.answer(
            "❌ <b>Yopiq kanal linki (t.me/+) orqali kanal ID sini aniqlab bo'lmaydi!</b>\n\n"
            "Iltimos, yopiq kanalni qo'shish uchun:\n"
            "1️⃣ O'sha kanaldan bitta postni shu yerga <b>Forward</b> qiling\n"
            "YOKI\n"
            "2️⃣ <code>-1001234567890 | Kanal nomi | https://t.me/+Link</code> formatida yuboring!",
            parse_mode="HTML",
            reply_markup=get_admin_back()
        )
        return

    if not ch_id:
        if "t.me/" in url:
            username_part = url.split("t.me/")[-1].strip().split("/")[0].split("?")[0]
            ch_id = f"@{username_part.lstrip('@')}"
            url = f"https://t.me/{username_part.lstrip('@')}"
        elif url.startswith("@"):
            ch_id = url
            url = f"https://t.me/{url.lstrip('@')}"
        elif url.lstrip("-").isdigit():
            ch_id = url
            url = ""
        else:
            ch_id = f"@{url}"
            url = f"https://t.me/{url}"

    await save_and_verify_channel(message, state, bot, ch_id, title, url, ch_type)


@router.message(AdminState.waiting_for_private_invite)
async def process_private_invite_link(message: Message, state: FSMContext, bot: Bot):
    url = (message.text or "").strip()
    if url == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_reply_menu())
        return

    if not url.startswith("http"):
        await message.answer("Iltimos, to'g'ri havola yuboring (masalan: https://t.me/+AbCdEf):")
        return

    data = await state.get_data()
    ch_id = data.get("pending_ch_id")
    title = data.get("pending_ch_title", "Yopiq Kanal")
    ch_type = data.get("channel_type", "sponsor")

    await save_and_verify_channel(message, state, bot, ch_id, title, url, ch_type)


async def save_and_verify_channel(
    message: Message, state: FSMContext, bot: Bot,
    ch_id: str, title: str, url: str, ch_type: str
):
    bot_is_admin = False
    resolved_title = title
    resolved_url = url

    try:
        chat = await bot.get_chat(ch_id)
        ch_id = str(chat.id)
        if not resolved_title:
            resolved_title = chat.title or (f"@{chat.username}" if chat.username else ch_id)
        if not resolved_url:
            resolved_url = f"https://t.me/{chat.username}" if chat.username else (chat.invite_link or "")
        bot_member = await bot.get_chat_member(chat.id, bot.id)
        if bot_member.status in ("administrator", "creator"):
            bot_is_admin = True
    except Exception as e:
        logger.warning(f"Could not inspect channel {ch_id}: {e}")
        if not resolved_title:
            resolved_title = ch_id

    if not resolved_url:
        await message.answer(
            "❌ Kanal uchun havola (link) topilmadi. Iltimos, havolani ham kiriting!",
            reply_markup=get_admin_back()
        )
        return

    await db.add_channel(ch_id, resolved_title, resolved_url, ch_type)
    await state.clear()

    warn_text = (
        "" if bot_is_admin else
        "\n\n❌ <b>MUHIM OGOHLANTIRISH:</b>\n"
        "Bot (<code>@easeemotion_Bot</code>) hozir bu kanalda <b>ADMIN EMAS</b>!\n"
        "Telegram qoidasiga ko'ra, bot kanalda admin bo'lmasa, kim obuna bo'lganini tekshira olmaydi va barchaga «Obuna bo'lmadingiz» deb chiqaveradi.\n\n"
        "👉 <b>Iltimos, hoziroq botni kanalga Admin qiling!</b>"
    )
    type_name = "Majburiy" if ch_type == "mandatory" else "Homiy"

    text = (
        f"✅ <b>{type_name} kanal muvaffaqiyatli qo'shildi!</b>\n\n"
        f"📢 Nomi: <b>{html.escape(resolved_title)}</b>\n"
        f"🆔 ID/User: <code>{ch_id}</code>\n"
        f"🔗 Havola: {resolved_url}"
        f"{warn_text}"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_admin_reply_menu())


# ---------------- 💳 CHIQARISH KANALI ----------------
async def build_payout_prompt_text() -> str:
    current_ch = await db.get_setting("payout_channel", "Sozlanmagan")
    return (
        "💳 <b>Chiqarish isboti yuboriladigan kanal:</b>\n\n"
        f"📌 Hozirgi kanal: <b>{html.escape(current_ch)}</b>\n\n"
        "O'zgartirish uchun yangi kanal <b>@username</b>, <b>ID</b> (-100...) yoki havolasini yuboring:\n"
        "<i>(Yoki o'sha kanaldan biror postni shu yerga Forward qiling!)</i>\n\n"
        "<i>⚠️ Eslatma: Bot ushbu kanalda ADMIN bo'lishi lozim! (Bekor qilish: /cancel)</i>"
    )


@router.message(F.text == "💳 Chiqarish kanali")
async def prompt_payout_channel_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(AdminState.waiting_for_payout_channel)
    await message.answer(await build_payout_prompt_text(), parse_mode="HTML", reply_markup=get_admin_back())


@router.callback_query(F.data == "admin_payout_ch")
async def prompt_payout_channel_cb(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    await state.set_state(AdminState.waiting_for_payout_channel)
    await call.message.edit_text(await build_payout_prompt_text(), parse_mode="HTML", reply_markup=get_admin_back())


@router.message(AdminState.waiting_for_payout_channel)
async def process_payout_channel(message: Message, state: FSMContext, bot: Bot):
    if message.forward_from_chat:
        ch_id = str(message.forward_from_chat.id)
    else:
        raw = (message.text or "").strip()
        if raw == "/cancel":
            await state.clear()
            await message.answer("Bekor qilindi.", reply_markup=get_admin_reply_menu())
            return

        if not raw or raw in MENU_BUTTON_TEXTS:
            await message.answer(
                "⚠️ Siz menyu tugmasini bosdingiz! Bekor qilish uchun /cancel bosing yoki kanal @username / postini yuboring.",
                reply_markup=get_admin_back()
            )
            return

        ch_id = raw
        if "t.me/" in ch_id:
            if "t.me/+" in ch_id or "joinchat/" in ch_id:
                await message.answer(
                    "❌ Yopiq kanal linki (t.me/+) orqali ID aniqlab bo'lmaydi!\n"
                    "O'sha kanaldan bitta postni shu yerga <b>Forward</b> qiling yoki <code>-100...</code> ID sini yuboring.",
                    parse_mode="HTML",
                    reply_markup=get_admin_back()
                )
                return
            username_part = ch_id.split("t.me/")[-1].strip().split("/")[0].split("?")[0]
            ch_id = f"@{username_part.lstrip('@')}"
        elif not ch_id.startswith("@") and not ch_id.lstrip("-").isdigit():
            ch_id = f"@{ch_id}"

    bot_is_admin = False
    try:
        chat = await bot.get_chat(ch_id)
        if chat.type not in ("channel", "supergroup"):
            await message.answer("❌ Bu kanal yoki guruh emas! Iltimos, kanal yuboring.", reply_markup=get_admin_back())
            return
        ch_id = str(chat.id)
        ch_title = f"{chat.title} ({ch_id})"
        bot_member = await bot.get_chat_member(chat.id, bot.id)
        if bot_member.status in ("administrator", "creator"):
            bot_is_admin = True
    except Exception as e:
        logger.warning(f"Payout channel verify error for {ch_id}: {e}")
        await message.answer(
            f"❌ <b>Kanal topilmadi yoki bot unga kira olmadi!</b> (<code>{ch_id}</code>)\n\n"
            f"Tekshirib ko'ring:\n"
            f"1. Kanal @username yoki <code>-100...</code> ID si to'g'ri ekanini\n"
            f"2. Yoki o'sha kanaldan bitta postni shu yerga <b>Forward</b> qiling\n"
            f"3. Bot (<code>@easeemotion_Bot</code>) kanalda <b>ADMIN</b> bo'lishi shart!",
            parse_mode="HTML",
            reply_markup=get_admin_back()
        )
        return

    await db.set_setting("payout_channel", ch_id)
    await state.clear()
    warn = "" if bot_is_admin else "\n\n⚠️ <b>Diqqat:</b> Bot bu kanalda ADMIN emas! Xabar yubora olishi uchun botni kanalga admin qiling!"
    await message.answer(
        f"✅ Chiqarish kanali <b>{html.escape(ch_title)}</b> ga sozlandi!{warn}",
        parse_mode="HTML",
        reply_markup=get_admin_reply_menu()
    )


# ---------------- 📢 XABAR TARQATISH ----------------
@router.message(F.text == "📢 Xabar tarqatish")
async def handle_broadcast_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(AdminState.waiting_for_broadcast)
    await message.answer(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni (matn, rasm yoki post) yuboring:\n\n"
        "<i>Bekor qilish uchun /cancel deb yozing.</i>",
        parse_mode="HTML",
        reply_markup=get_admin_back()
    )


@router.callback_query(F.data == "admin_broadcast")
async def handle_broadcast_prompt(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    await state.set_state(AdminState.waiting_for_broadcast)
    await call.message.edit_text(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni (matn, rasm yoki post) yuboring:\n\n"
        "<i>Bekor qilish uchun /cancel deb yozing.</i>",
        parse_mode="HTML",
        reply_markup=get_admin_back()
    )


@router.message(AdminState.waiting_for_broadcast)
async def process_broadcast(message: Message, state: FSMContext, bot: Bot):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_reply_menu())
        return

    if message.text in MENU_BUTTON_TEXTS:
        await message.answer("⚠️ Bekor qilish uchun /cancel deb yozing yoki xabarni yuboring.", reply_markup=get_admin_back())
        return

    user_ids = await db.get_all_user_ids()
    await state.clear()
    status_msg = await message.answer(f"⏳ Xabar yuborilmoqda: 0/{len(user_ids)}...")

    sent_count = 0
    blocked_count = 0

    for idx, uid in enumerate(user_ids, 1):
        try:
            await message.copy_to(chat_id=uid)
            sent_count += 1
        except Exception:
            blocked_count += 1

        if idx % 25 == 0 or idx == len(user_ids):
            try:
                await status_msg.edit_text(
                    f"⏳ Yuborilmoqda: {idx}/{len(user_ids)}\n"
                    f"✅ Yetkazildi: {sent_count}\n"
                    f"❌ Xatolik (blok): {blocked_count}"
                )
            except Exception:
                pass
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"✅ <b>Xabar tarqatish yakunlandi!</b>\n\n"
        f"📨 Yetib bordi: <b>{sent_count} ta</b>\n"
        f"🚫 Bloklaganlar: <b>{blocked_count} ta</b>",
        parse_mode="HTML",
        reply_markup=get_admin_back()
    )


# ---------------- 📋 ARIZALAR ----------------
async def build_withdrawals_panel():
    rows = await db.get_recent_withdrawals(10)
    text = "📋 <b>So'nggi 10 ta yechib olish arizalari:</b>\n\n"
    inline_keyboard = []

    if not rows:
        text += "<i>Hozircha arizalar yo'q.</i>"
    else:
        for r in rows:
            st_icon = "⏳ Kutilmoqda" if r["status"] == "pending" else ("✅ Bajarildi" if r["status"] == "completed" else "❌ Rad etildi")
            text += f"💎 #{r['id']} | User ID: <code>{r['user_id']}</code>\n💰 {r['amount']} ⭐ -> <b>{r['target_account']}</b> | {st_icon}\n\n"
            if r["status"] == "pending":
                inline_keyboard.append([
                    InlineKeyboardButton(text=f"✅ #{r['id']} Tasdiqlash", callback_data=f"approve_wd_{r['id']}", style="success"),
                    InlineKeyboardButton(text=f"❌ #{r['id']} Rad etish", callback_data=f"reject_wd_{r['id']}", style="danger")
                ])

    inline_keyboard.append([InlineKeyboardButton(text="Admin panel", callback_data="admin_back_to_reply", style="primary")])
    return text, InlineKeyboardMarkup(inline_keyboard=inline_keyboard)


@router.message(F.text == "📋 Arizalar")
async def handle_admin_withdrawals_msg(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    text, markup = await build_withdrawals_panel()
    await message.answer(text, parse_mode="HTML", reply_markup=markup)


@router.callback_query(F.data == "admin_withdrawals")
async def handle_admin_withdrawals_cb(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    await call.answer()
    text, markup = await build_withdrawals_panel()
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=markup)


# ---------------- 💬 USER SUPPORT ----------------
@router.message(Command("help"))
@router.message(F.text == "💬 Yordam / Adminga savol")
async def handle_user_support_prompt(message: Message, state: FSMContext):
    await state.set_state(UserSupportState.waiting_for_user_question)
    await message.answer(
        "✍️ <b>Adminga savol yoki murojaatingizni yozib yuboring:</b>\n\n"
        "<i>Bekor qilish uchun /cancel deb yozing.</i>",
        parse_mode="HTML"
    )


@router.message(UserSupportState.waiting_for_user_question)
async def process_user_question(message: Message, state: FSMContext, bot: Bot):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    user = message.from_user
    username = f"@{user.username}" if user.username else "mavjud emas"
    admin_notify = (
        f"📩 <b>Foydalanuvchidan yangi savol/murojaat!</b>\n\n"
        f"👤 Ism: <b>{html.escape(user.full_name)}</b> ({username})\n"
        f"🆔 ID: <code>{user.id}</code>\n\n"
        f"💬 <b>Savol matni:</b>\n{html.escape(message.text or '')}"
    )

    markup = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✉️ Javob yozish", callback_data=f"reply_to_{user.id}", style="primary")]
        ]
    )

    try:
        await bot.send_message(chat_id=ADMIN_ID, text=admin_notify, parse_mode="HTML", reply_markup=markup)
        await message.answer("✅ <b>Savolingiz adminga yetkazildi!</b> Tez orada sizga javob yuboriladi.")
    except Exception as e:
        logger.error(f"Failed to forward message to admin: {e}")
        await message.answer("Xatolik yuz berdi, iltimos keyinroq urinib ko'ring.")

    await state.clear()


@router.callback_query(F.data.startswith("reply_to_"))
async def handle_admin_reply_prompt(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return

    target_user_id = int(call.data.replace("reply_to_", ""))
    await state.set_state(AdminState.waiting_for_admin_reply)
    await state.update_data(target_user_id=target_user_id)

    await call.message.answer(
        f"✍️ <code>{target_user_id}</code> foydalanuvchiga yuboriladigan javob xabarini yozing:\n\n"
        f"<i>Bekor qilish uchun /cancel</i>"
    )
    await call.answer()


@router.message(AdminState.waiting_for_admin_reply)
async def process_admin_reply(message: Message, state: FSMContext, bot: Bot):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_reply_menu())
        return

    data = await state.get_data()
    target_user_id = data.get("target_user_id")

    try:
        user_msg = (
            f"📩 <b>Admindan javob:</b>\n\n"
            f"{html.escape(message.text or '')}"
        )
        await bot.send_message(chat_id=target_user_id, text=user_msg, parse_mode="HTML")
        await message.answer(
            f"✅ Javob <code>{target_user_id}</code> ga muvaffaqiyatli yuborildi!",
            reply_markup=get_admin_reply_menu()
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {e}", reply_markup=get_admin_reply_menu())

    await state.clear()
