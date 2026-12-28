import random
import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from database import db
from keyboards import (
    get_quiz_options_markup, get_gift_markup,
    get_sponsor_channels_markup
)
from texts import get_text
from utils import get_unsubscribed_channels
from questions_ai import get_random_quiz_question, GIFT_PHOTO_URL
from config import (
    STAR_REWARD_MIN, STAR_REWARD_MAX,
    BONUS_QUESTIONS_PER_SUB
)

router = Router()
logger = logging.getLogger(__name__)


async def send_quiz_question(user_id: int, bot: Bot, reply_to_msg: Message = None):
    user = await db.get_user(user_id)
    if not user:
        return

    lang = user["lang"] or "ru"
    questions_left = user["questions_left"]

    # Limit reached (after 20 questions)
    if questions_left <= 0:
        channels = await db.get_channels("sponsor")
        bot_info = await bot.get_me()

        # Check official/payout channel link if any
        official_link = None
        payout_val = await db.get_setting("payout_channel")
        if payout_val:
            val = payout_val.strip()
            if val.startswith("http"):
                official_link = val
            elif val.startswith("@"):
                official_link = f"https://t.me/{val.lstrip('@')}"

        if channels:
            msg_text = get_text(lang, "limit_reached")
        else:
            if lang == "uz":
                msg_text = (
                    "⚠️ <b>Savollaringiz limiti tugadi!</b>\n\n"
                    "Yana <b>+20 ta yangi savol</b> olish uchun do'stlaringizni taklif qiling!\n\n"
                    "Har bir do'st uchun <b>+15 ⭐</b> va <b>+20 ta savol</b> beriladi! 🔥"
                )
            elif lang == "en":
                msg_text = (
                    "⚠️ <b>Out of questions!</b>\n\n"
                    "Invite friends to get <b>+20 questions</b>!\n\n"
                    "You get <b>+15 ⭐</b> and <b>+20 questions</b> per friend! 🔥"
                )
            else:
                msg_text = (
                    "⚠️ <b>Вопросы закончились!</b>\n\n"
                    "Пригласите друзей, чтобы получить <b>+20 новых вопросов</b>!\n\n"
                    "За каждого друга вы получите <b>+15 ⭐</b> и <b>+20 вопросов</b>! 🔥"
                )

        markup = get_sponsor_channels_markup(channels, bot_info.username, user_id, lang, official_link)
        if reply_to_msg:
            await reply_to_msg.answer(msg_text, parse_mode="HTML", reply_markup=markup)
        else:
            await bot.send_message(user_id, msg_text, parse_mode="HTML", reply_markup=markup)
        return

    # 15% chance to show Surprise Gift Box (like Easy Emotion!)
    if random.random() < 0.15:
        gift_amount = 25.0
        caption = get_text(lang, "gift_caption")
        markup = get_gift_markup(lang, gift_amount)
        try:
            await bot.send_photo(
                chat_id=user_id,
                photo=GIFT_PHOTO_URL,
                caption=caption,
                reply_markup=markup
            )
            return
        except Exception as e:
            logger.warning(f"Error sending gift photo: {e}")

    # Generate non-repeating AI quiz question
    q_data = get_random_quiz_question(user_id, lang)

    # Deduct 1 question
    await db.deduct_question(user_id)

    caption = q_data["caption"]
    markup = get_quiz_options_markup(q_data["options"], q_data["correct_index"])

    try:
        await bot.send_photo(
            chat_id=user_id,
            photo=q_data["photo"],
            caption=caption,
            reply_markup=markup
        )
    except Exception as e:
        logger.warning(f"Error sending quiz photo {q_data['photo']}: {e}")
        await bot.send_message(
            chat_id=user_id,
            text=caption,
            reply_markup=markup
        )


@router.message(F.text.in_(["⭐ Получить", "⭐ Olish", "⭐ Earn Stars"]))
async def handle_get_stars(message: Message, bot: Bot):
    await send_quiz_question(message.from_user.id, bot, message)


@router.callback_query(F.data.startswith("ans_"))
async def handle_quiz_answer(call: CallbackQuery, bot: Bot):
    # Answer callback immediately to eliminate loading spinner
    await call.answer()

    user_id = call.from_user.id
    lang = await db.get_user_lang(user_id)
    is_correct = call.data.replace("ans_", "") == "1"

    # Remove buttons from the answered message
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    if is_correct:
        reward = round(random.uniform(STAR_REWARD_MIN, STAR_REWARD_MAX), 1)
        await db.update_balance(user_id, reward)
        result_text = get_text(lang, "correct_ans", reward=reward)
        await call.message.answer(result_text, parse_mode="HTML")
    else:
        result_text = get_text(lang, "wrong_ans", correct="")
        await call.message.answer(result_text, parse_mode="HTML")

    # Seamlessly serve the next non-repeating question immediately!
    await send_quiz_question(user_id, bot)


@router.callback_query(F.data.startswith("claim_gift_"))
async def handle_claim_gift(call: CallbackQuery, bot: Bot):
    await call.answer()
    user_id = call.from_user.id
    lang = await db.get_user_lang(user_id)

    raw_amount = call.data.replace("claim_gift_", "")
    amount = float(raw_amount) if raw_amount.replace(".", "", 1).isdigit() else 25.0

    await db.update_balance(user_id, amount)

    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    claimed_text = get_text(lang, "gift_claimed")
    await call.message.answer(claimed_text, parse_mode="HTML")

    # Continue quiz
    await send_quiz_question(user_id, bot)


@router.callback_query(F.data == "check_channels")
async def handle_check_channels(call: CallbackQuery, bot: Bot):
    user_id = call.from_user.id
    lang = await db.get_user_lang(user_id)

    missing = await get_unsubscribed_channels(bot, user_id, "sponsor")
    if missing:
        await call.answer(get_text(lang, "sponsor_not_yet"), show_alert=True)
        return

    try:
        await call.message.delete()
    except Exception:
        pass

    # Award bonus questions only when subscribed
    await db.add_questions(user_id, BONUS_QUESTIONS_PER_SUB)
    await call.answer(get_text(lang, "channel_bonus").replace("<b>", "").replace("</b>", ""), show_alert=True)
    await call.message.answer(get_text(lang, "channel_bonus"), parse_mode="HTML")

    # Resume quiz
    await send_quiz_question(user_id, bot)
