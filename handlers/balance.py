import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters import Command

from database import db
from keyboards import get_balance_markup, get_withdraw_amount_markup
from texts import get_text
from config import (
    MIN_WITHDRAW_STARS, MIN_REFERRALS_FOR_WITHDRAW,
    PAYOUT_CHANNEL_ID, ADMIN_ID
)

router = Router()
logger = logging.getLogger(__name__)


class WithdrawState(StatesGroup):
    waiting_for_amount = State()
    waiting_for_account = State()


def mask_username(account: str) -> str:
    cleaned = account.strip().lstrip("@")
    if len(cleaned) <= 2:
        return f"@{cleaned}***"
    if len(cleaned) <= 4:
        return f"@{cleaned[0]}***{cleaned[-1]}"
    return f"@{cleaned[:2]}**{cleaned[-2:]}"


async def get_payout_channel() -> str:
    return await db.get_setting("payout_channel", PAYOUT_CHANNEL_ID)


@router.message(Command("balance"))
@router.message(F.text.in_(["👤 Баланс", "👤 Balans", "👤 Balance"]))
async def handle_balance_menu(message: Message, bot: Bot):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    if not user:
        return

    lang = user["lang"] or "ru"
    bot_info = await bot.get_me()

    text = get_text(
        lang, "profile",
        user_id=user_id,
        balance=user["balance"],
        referral_count=user["referral_count"],
        questions_left=user["questions_left"],
        bot_username=bot_info.username
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_balance_markup(bot_info.username, user_id, lang))


@router.callback_query(F.data == "open_balance")
async def handle_balance_callback(call: CallbackQuery, bot: Bot):
    await call.answer()
    user_id = call.from_user.id
    user = await db.get_user(user_id)
    if not user:
        return

    lang = user["lang"] or "ru"
    bot_info = await bot.get_me()

    text = get_text(
        lang, "profile",
        user_id=user_id,
        balance=user["balance"],
        referral_count=user["referral_count"],
        questions_left=user["questions_left"],
        bot_username=bot_info.username
    )
    await call.message.answer(text, parse_mode="HTML", reply_markup=get_balance_markup(bot_info.username, user_id, lang))


@router.callback_query(F.data == "withdraw_start")
async def handle_withdraw_start(call: CallbackQuery, bot: Bot, state: FSMContext):
    await call.answer()
    user_id = call.from_user.id

    # Prevent duplicate prompt if already waiting for amount
    current_state = await state.get_state()
    if current_state == WithdrawState.waiting_for_amount.state:
        return

    user = await db.get_user(user_id)
    if not user:
        return

    lang = user["lang"] or "ru"
    bot_info = await bot.get_me()
    ref_count = user["referral_count"]
    balance = user["balance"]

    # Condition 1: Minimum 5 referrals (Bypassed for ADMIN to test)
    if user_id != ADMIN_ID and ref_count < MIN_REFERRALS_FOR_WITHDRAW:
        share_url = f"https://t.me/share/url?url=https://t.me/{bot_info.username}?start=ref_{user_id}&text=🎁+Keling,+savollarga+javob+berib+Stars+ishlang!"
        text = get_text(lang, "withdraw_need_refs", ref_count=ref_count)
        btn_share = get_text(lang, "btn_share")
        markup = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=f"🚀 {btn_share}", url=share_url)]
            ]
        )
        await call.message.answer(text, parse_mode="HTML", reply_markup=markup)
        return

    # Condition 2: Minimum 300 stars (Bypassed for ADMIN to test)
    min_allowed = 1.0 if user_id == ADMIN_ID else MIN_WITHDRAW_STARS
    if balance < min_allowed:
        needed = round(min_allowed - balance, 1)
        text = get_text(lang, "withdraw_min_amount", min_stars=min_allowed, balance=balance, needed=needed)
        await call.message.answer(text, parse_mode="HTML")
        return

    # Ask how much Stars to withdraw
    await state.set_state(WithdrawState.waiting_for_amount)
    await state.update_data(lang=lang, min_allowed=min_allowed)
    text = get_text(lang, "withdraw_enter_amount", balance=balance, min_stars=min_allowed)
    await call.message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_withdraw_amount_markup(balance, lang)
    )


@router.callback_query(F.data == "withdraw_cancel")
async def handle_withdraw_cancel(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.clear()
    try:
        await call.message.delete()
    except Exception:
        pass


@router.callback_query(F.data == "withdraw_all", WithdrawState.waiting_for_amount)
async def handle_withdraw_all(call: CallbackQuery, state: FSMContext):
    await call.answer()
    user_id = call.from_user.id
    user = await db.get_user(user_id)
    if not user:
        await state.clear()
        return

    data = await state.get_data()
    lang = data.get("lang", user["lang"] or "ru")
    min_allowed = data.get("min_allowed", MIN_WITHDRAW_STARS)
    balance = user["balance"]

    if balance < min_allowed:
        await call.message.answer(
            get_text(lang, "withdraw_invalid_amount", min_stars=min_allowed, balance=balance),
            parse_mode="HTML"
        )
        await state.clear()
        return

    await state.update_data(withdraw_amount=balance)
    await state.set_state(WithdrawState.waiting_for_account)
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await call.message.answer(get_text(lang, "withdraw_prompt", amount=balance), parse_mode="HTML")


@router.message(WithdrawState.waiting_for_amount)
async def process_withdraw_amount(message: Message, state: FSMContext):
    raw = (message.text or "").strip().replace(",", ".")
    if raw == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.")
        return

    user_id = message.from_user.id
    user = await db.get_user(user_id)
    if not user:
        await state.clear()
        return

    data = await state.get_data()
    lang = data.get("lang", user["lang"] or "ru")
    min_allowed = data.get("min_allowed", MIN_WITHDRAW_STARS)
    balance = user["balance"]

    try:
        amount = round(float(raw), 1)
    except ValueError:
        await message.answer(
            get_text(lang, "withdraw_invalid_amount", min_stars=min_allowed, balance=balance),
            parse_mode="HTML"
        )
        return

    if amount < min_allowed or amount > balance:
        await message.answer(
            get_text(lang, "withdraw_invalid_amount", min_stars=min_allowed, balance=balance),
            parse_mode="HTML"
        )
        return

    await state.update_data(withdraw_amount=amount)
    await state.set_state(WithdrawState.waiting_for_account)
    await message.answer(get_text(lang, "withdraw_prompt", amount=amount), parse_mode="HTML")


@router.message(WithdrawState.waiting_for_account)
async def process_withdraw_account(message: Message, state: FSMContext, bot: Bot):
    target_account = (message.text or "").strip()
    if target_account == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.")
        return

    if len(target_account) < 2:
        await message.answer("Iltimos, to'g'ri Telegram @username kiriting!")
        return

    if not target_account.startswith("@"):
        target_account = f"@{target_account}"

    data = await state.get_data()
    amount = data.get("withdraw_amount", 0.0)
    lang = data.get("lang", "ru")
    user_id = message.from_user.id

    user = await db.get_user(user_id)
    if not user or user["balance"] < amount or amount <= 0:
        await message.answer("❌ Xatolik: Balans yetarli emas!")
        await state.clear()
        return

    withdrawal_id = await db.create_withdrawal(user_id, amount, target_account)
    await state.clear()

    # 1. Notify user that request is pending admin confirmation
    confirm_text = get_text(
        lang, "withdraw_done",
        id=withdrawal_id,
        amount=amount,
        account=target_account
    )
    await message.answer(confirm_text, parse_mode="HTML")

    # 2. Send withdrawal request directly to ADMIN with Approve / Reject buttons
    user_mention = f"@{message.from_user.username}" if message.from_user.username else "yo'q"
    admin_text = (
        f"💸 <b>Yangi Stars yechib olish arizasi #{withdrawal_id}!</b>\n\n"
        f"👤 Foydalanuvchi: <b>{message.from_user.full_name}</b> ({user_mention})\n"
        f"🆔 User ID: <code>{user_id}</code>\n"
        f"💰 Summa: <b>{amount} ⭐</b>\n"
        f"📲 Qabul qiluvchi: <b>{target_account}</b>\n\n"
        f"<i>Starsni yuborganingizdan so'ng «Tasdiqlash» tugmasini bosing — kanalga avtomatik hisobot chiqadi:</i>"
    )
    admin_markup = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash (Kanalga chiqarish)", callback_data=f"approve_wd_{withdrawal_id}", style="success")],
            [InlineKeyboardButton(text="❌ Rad etish (Balansga qaytarish)", callback_data=f"reject_wd_{withdrawal_id}", style="danger")]
        ]
    )
    try:
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text, parse_mode="HTML", reply_markup=admin_markup)
    except Exception as e:
        logger.error(f"Could not notify admin of withdrawal #{withdrawal_id}: {e}")


@router.callback_query(F.data.startswith("approve_wd_"))
async def handle_approve_withdrawal(call: CallbackQuery, bot: Bot):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Ruxsat yo'q!", show_alert=True)
        return

    wd_id = int(call.data.replace("approve_wd_", ""))
    wd = await db.get_withdrawal(wd_id)
    if not wd:
        await call.answer("Ariza topilmadi!", show_alert=True)
        return

    if wd["status"] != "pending":
        await call.answer(f"Bu ariza allaqachon ko'rib chiqilgan ({wd['status']})!", show_alert=True)
        return

    await db.update_withdrawal_status(wd_id, "completed")
    await call.answer("✅ Ariza tasdiqlandi!", show_alert=True)

    amount = wd["amount"]
    target_account = wd["target_account"]
    target_user_id = wd["user_id"]
    masked = mask_username(target_account)

    # Post formatted proof to payout channel
    proof_text = (
        f"<b>Easy Emotion - Выводы</b>\n"
        f"💎 <b>Заявка #{wd_id}</b>\n\n"
        f"💰 <b>Сумма:</b> {amount} ⭐\n"
        f"📲 <b>Получатель:</b> {masked}\n\n"
        f"✅ <b>Статус: Успешно выведено</b>"
    )

    payout_ch = await get_payout_channel()
    channel_status = ""
    if payout_ch:
        try:
            await bot.send_message(chat_id=payout_ch, text=proof_text, parse_mode="HTML")
            channel_status = f"\n📢 Kanalga ({payout_ch}) yuborildi!"
        except Exception as e:
            logger.warning(f"Could not post to payout channel {payout_ch}: {e}")
            channel_status = f"\n⚠️ Kanalga ({payout_ch}) yuborishda xato: {e}"
    else:
        channel_status = "\n⚠️ Chiqarish kanali ulanmagan (Admin Panel -> Chiqarish kanali)."

    # Notify user
    user_lang = await db.get_user_lang(target_user_id)
    try:
        await bot.send_message(
            chat_id=target_user_id,
            text=get_text(user_lang, "withdraw_approved_user", id=wd_id, amount=amount, account=target_account),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.warning(f"Could not notify user {target_user_id}: {e}")

    # Update admin message
    try:
        await call.message.edit_text(
            f"{call.message.text}\n\n✅ <b>TASDIQLANDI</b>{channel_status}",
            parse_mode="HTML",
            reply_markup=None
        )
    except Exception:
        pass


@router.callback_query(F.data.startswith("reject_wd_"))
async def handle_reject_withdrawal(call: CallbackQuery, bot: Bot):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Ruxsat yo'q!", show_alert=True)
        return

    wd_id = int(call.data.replace("reject_wd_", ""))
    wd = await db.get_withdrawal(wd_id)
    if not wd:
        await call.answer("Ariza topilmadi!", show_alert=True)
        return

    if wd["status"] != "pending":
        await call.answer(f"Bu ariza allaqachon ko'rib chiqilgan ({wd['status']})!", show_alert=True)
        return

    await db.update_withdrawal_status(wd_id, "rejected")
    # Refund Stars back to user
    await db.update_balance(wd["user_id"], wd["amount"])
    await call.answer("❌ Ariza rad etildi va Stars qaytarildi!", show_alert=True)

    # Notify user
    user_lang = await db.get_user_lang(wd["user_id"])
    try:
        await bot.send_message(
            chat_id=wd["user_id"],
            text=get_text(user_lang, "withdraw_rejected_user", id=wd_id, amount=wd["amount"]),
            parse_mode="HTML"
        )
    except Exception:
        pass

    try:
        await call.message.edit_text(
            f"{call.message.text}\n\n❌ <b>RAD ETILDI (Stars balansga qaytarildi)</b>",
            parse_mode="HTML",
            reply_markup=None
        )
    except Exception:
        pass
