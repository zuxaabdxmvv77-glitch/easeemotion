from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
    WebAppInfo
)
from config import ADMIN_ID, MINI_APP_URL
from texts import get_text


def has_valid_mini_app() -> bool:
    return MINI_APP_URL.startswith("https://")


def get_mini_app_keyboard():
    if not has_valid_mini_app():
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎮 QUIZ STARS ochish", web_app=WebAppInfo(url=MINI_APP_URL), style="primary")]
        ]
    )


def get_language_markup():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang_ru", style="primary")],
            [InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="set_lang_uz", style="success")],
            [InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang_en", style="primary")]
        ]
    )


def get_main_menu(user_id: int, lang: str = "ru"):
    btn_get = get_text(lang, "menu_get")
    btn_balance = get_text(lang, "menu_balance")
    btn_info = get_text(lang, "menu_info")
    btn_admin = get_text(lang, "menu_admin")

    keyboard = [
        [KeyboardButton(text=btn_get, style="success")],
        [KeyboardButton(text=btn_balance, style="primary"), KeyboardButton(text=btn_info)],
        [KeyboardButton(text="💬 Yordam / Adminga savol")]
    ]
    if has_valid_mini_app():
        keyboard.insert(1, [KeyboardButton(text="🎮 QUIZ STARS (Mini App)", web_app=WebAppInfo(url=MINI_APP_URL), style="primary")])
    if user_id == ADMIN_ID:
        keyboard.append([KeyboardButton(text=btn_admin, style="primary")])

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        is_persistent=True
    )


def get_admin_reply_menu() -> ReplyKeyboardMarkup:
    """Bottom ReplyKeyboard Admin Panel with colored buttons."""
    keyboard = [
        [
            KeyboardButton(text="📊 Statistika", style="primary"),
            KeyboardButton(text="👥 Foydalanuvchilar", style="primary")
        ],
        [
            KeyboardButton(text="🔒 Majburiy kanallar"),
            KeyboardButton(text="📢 Homiy kanallar")
        ],
        [
            KeyboardButton(text="💳 Chiqarish kanali"),
            KeyboardButton(text="📋 Arizalar")
        ],
        [
            KeyboardButton(text="📢 Xabar tarqatish", style="success"),
            KeyboardButton(text="🚪 Chiqish", style="danger")
        ]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        is_persistent=True
    )


def get_users_pagination_kb(page: int, total_pages: int) -> InlineKeyboardMarkup:
    """Pagination for users list matching screenshot: [<-] [1/N] [->] and blue [Admin panel] below."""
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"users_page:{page - 1}"))

    nav_buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="noop"))

    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"users_page:{page + 1}"))

    return InlineKeyboardMarkup(
        inline_keyboard=[
            nav_buttons,
            [InlineKeyboardButton(text="Admin panel", callback_data="admin_back_to_reply", style="primary")]
        ]
    )


def get_quiz_options_markup(options: list, correct_index: int):
    buttons = []
    for idx, opt_text in enumerate(options):
        is_correct = 1 if idx == correct_index else 0
        buttons.append([InlineKeyboardButton(text=opt_text, callback_data=f"ans_{is_correct}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_gift_markup(lang: str = "ru", amount: float = 25.0):
    btn_text = get_text(lang, "gift_btn")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=btn_text, callback_data=f"claim_gift_{amount}", style="success")]
        ]
    )


def get_balance_markup(bot_username: str, user_id: int, lang: str = "ru"):
    share_text = "🎁 Keling, savollarga javob berib Telegram Stars ishlang!"
    share_url = f"https://t.me/share/url?url=https://t.me/{bot_username}?start=ref_{user_id}&text={share_text}"

    btn_withdraw = get_text(lang, "btn_withdraw")
    btn_share = get_text(lang, "btn_share")

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=btn_withdraw, callback_data="withdraw_start", style="success")],
            [InlineKeyboardButton(text=btn_share, url=share_url, style="primary")],
            [InlineKeyboardButton(text="🌐 Tilni o'zgartirish / Язык", callback_data="change_lang")]
        ]
    )


def get_withdraw_amount_markup(balance: float, lang: str = "ru"):
    btn_all = get_text(lang, "btn_withdraw_all", balance=balance)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=btn_all, callback_data="withdraw_all", style="success")],
            [InlineKeyboardButton(text="❌ Otmena / Bekor qilish", callback_data="withdraw_cancel", style="danger")]
        ]
    )


def get_mandatory_sub_markup(channels: list, lang: str = "ru"):
    buttons = []
    for ch in channels:
        title = ch["channel_title"] if ch["channel_title"] else "Kanal"
        url = ch["channel_url"]
        buttons.append([InlineKeyboardButton(text=f"📢 {title}", url=url, style="primary")])

    btn_check = get_text(lang, "btn_check_sub")
    buttons.append([InlineKeyboardButton(text=btn_check, callback_data="check_subscription", style="success")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_sponsor_channels_markup(channels: list, bot_username: str, user_id: int, lang: str = "ru", official_ch_link: str = None):
    buttons = []
    share_url = f"https://t.me/share/url?url=https://t.me/{bot_username}?start=ref_{user_id}&text=🎁+Keling,+savollarga+javob+berib+Stars+ishlang!"

    if channels:
        for ch in channels:
            title = ch["channel_title"] or "Kanal"
            buttons.append([InlineKeyboardButton(text=f"📢 {title}", url=ch["channel_url"], style="primary")])
        btn_check = get_text(lang, "btn_check_sub")
        buttons.append([InlineKeyboardButton(text=btn_check, callback_data="check_channels", style="success")])
    elif official_ch_link:
        buttons.append([InlineKeyboardButton(text="📢 Rasmiy kanalimiz", url=official_ch_link, style="primary")])

    buttons.append([InlineKeyboardButton(text=f"👥 {get_text(lang, 'btn_share')} (+20 ⭐)", url=share_url, style="primary")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_admin_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats", style="primary"),
                InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users_list", style="primary")
            ],
            [
                InlineKeyboardButton(text="🔒 Majburiy kanallar", callback_data="admin_mandatory_channels"),
                InlineKeyboardButton(text="📢 Homiy kanallar", callback_data="admin_sponsor_channels")
            ],
            [
                InlineKeyboardButton(text="💳 Chiqarish kanali", callback_data="admin_payout_ch"),
                InlineKeyboardButton(text="📋 Arizalar", callback_data="admin_withdrawals")
            ],
            [
                InlineKeyboardButton(text="📢 Xabar tarqatish", callback_data="admin_broadcast", style="success"),
                InlineKeyboardButton(text="❌ Yopish", callback_data="admin_close", style="danger")
            ]
        ]
    )


def get_admin_back():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Admin panel", callback_data="admin_back_to_reply", style="primary")]
        ]
    )
