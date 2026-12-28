# Multilingual texts dictionary

TEXTS = {
    "ru": {
        "choose_lang": "🌐 <b>Выберите язык интерфейса:</b>",
        "welcome": (
            "🐣 <b>Добро пожаловать, {name}!</b>\n\n"
            "Помогай в развитии ИИ-эмодзи бота и получай награду в виде ⭐\n\n"
            "Приветственный бонус в виде <b>50.0 звезд</b> уже у тебя на балансе! 🐣\n"
            "Тебе доступно <b>15 вопросов</b>.\n\n"
            "Жми кнопку <b>⭐ Получить</b> внизу, чтобы начать!"
        ),
        "welcome_back": (
            "👋 <b>С возвращением, {name}!</b>\n\n"
            "💰 Твой баланс: <b>{balance} ⭐</b>\n"
            "🎯 Осталось вопросов: <b>{questions_left} шт</b>\n\n"
            "Жми <b>⭐ Получить</b> для продолжения!"
        ),
        "menu_get": "⭐ Получить",
        "menu_balance": "👤 Баланс",
        "menu_info": "❔ Подробнее",
        "menu_admin": "⚙️ Admin Panel",
        "info": (
            "⭐️ <b>Easy Emotion — Правила и возможности</b> ⭐️\n\n"
            "💡 <b>Как заработать Stars?</b>\n"
            "1. Нажимай <b>⭐ Получить</b> и отвечай на простые вопросы по эмодзи и картинкам.\n"
            "2. За каждый правильный ответ начисляется <b>8 - 12 ⭐</b>!\n"
            "3. Иногда выпадают секретные подарки <b>+25 ⭐</b>! 🎁\n"
            "4. За каждого приглашенного друга ты получаешь <b>+15.0 ⭐</b> и <b>+20 новых вопросов</b>!\n\n"
            "💳 <b>Условия вывода:</b>\n"
            "• Минимальная сумма вывода: <b>300 ⭐</b>\n"
            "• Пригласить минимум <b>5 друзей</b> в бота."
        ),
        "profile": (
            "👤 <b>Твой профиль:</b>\n\n"
            "🆔 ID: <code>{user_id}</code>\n"
            "💰 Баланс: <b>{balance} ⭐</b>\n"
            "👥 Приглашено друзей: <b>{referral_count} чел</b>\n"
            "🎯 Доступно вопросов: <b>{questions_left} шт</b>\n\n"
            "🔗 <b>Твоя реферальная ссылка:</b>\n"
            "<code>https://t.me/{bot_username}?start=ref_{user_id}</code>\n\n"
            "<i>💡 За каждого друга: +15.0 ⭐ и +20 вопросов!</i>"
        ),
        "btn_withdraw": "💳 Вывод звезд",
        "btn_share": "🚀 Отправить ссылку",
        "btn_check_sub": "✅ Проверить подписку",
        "sub_required": (
            "⚠️ <b>Для использования бота подпишитесь на наши каналы:</b>\n\n"
            "После подписки нажмите кнопку «✅ Проверить подписку» ниже!"
        ),
        "sub_not_yet": "❌ Вы еще не подписались на все каналы!",
        "sub_success": "✅ Отлично! Доступ открыт! Нажмите /start",
        "limit_reached": (
            "⚠️ <b>Вопросы закончились!</b>\n\n"
            "Чтобы получить <b>+20 новых вопросов</b>, подпишитесь на спонсорские каналы или пригласите друзей!\n\n"
            "За каждого друга вы получите <b>+15 ⭐</b> и <b>+20 вопросов</b>! 🔥"
        ),
        "withdraw_need_refs": (
            "⭐️ <b>Твои звездочки готовы к выводу !!</b>\n\n"
            "Пригласи 5-х друзей, чтобы подтвердить (<b>{ref_count}/5</b>)\n\n"
            "❗️ <b>Важно:</b> Твои друзья должны немного попользоваться ботом"
        ),
        "withdraw_min_amount": (
            "⚠️ <b>Минимальная сумма для вывода — {min_stars} ⭐!</b>\n\n"
            "У тебя на балансе: <b>{balance} ⭐</b>\n"
            "Осталось накопить: <b>{needed} ⭐</b>\n\n"
            "Продолжай отвечать на вопросы и зови друзей!"
        ),
        "withdraw_enter_amount": (
            "💰 <b>Сколько звезд вы хотите вывести?</b>\n\n"
            "Ваш баланс: <b>{balance} ⭐</b>\n"
            "Минимум: <b>{min_stars} ⭐</b>\n\n"
            "✍️ Введите сумму (например: <code>300</code>) или нажмите кнопку ниже:"
        ),
        "withdraw_invalid_amount": (
            "❌ <b>Неверная сумма!</b>\n\n"
            "Введите число от <b>{min_stars}</b> до <b>{balance} ⭐</b> (для отмены: /cancel)."
        ),
        "btn_withdraw_all": "💯 Вывести всё ({balance} ⭐)",
        "withdraw_prompt": (
            "✅ Сумма к выводу: <b>{amount} ⭐</b>\n\n"
            "📲 Отправь свой Telegram <b>@username</b> для начисления звезд (Например: @username):"
        ),
        "withdraw_done": (
            "⏳ <b>Заявка на вывод #{id} отправлена на проверку!</b>\n\n"
            "💰 Сумма: <b>{amount} ⭐</b>\n"
            "📲 Получатель: <b>{account}</b>\n\n"
            "Статус: <i>Ожидает подтверждения администратора</i> ⏳"
        ),
        "withdraw_approved_user": (
            "✅ <b>Ваша заявка #{id} одобрена!</b>\n\n"
            "💰 Сумма: <b>{amount} ⭐</b>\n"
            "📲 Получатель: <b>{account}</b>\n\n"
            "🎉 Статус: <b>Успешно выведено!</b>"
        ),
        "withdraw_rejected_user": (
            "❌ <b>Ваша заявка #{id} была отклонена администратором.</b>\n\n"
            "💰 Сумма <b>{amount} ⭐</b> возвращена на ваш баланс!"
        ),
        "sponsor_not_yet": "❌ Подпишитесь (или отправьте заявку) на все спонсорские каналы ниже!",
        "gift_caption": "Тебе подарок 25 ⭐",
        "gift_btn": "Получить 🎁",
        "gift_claimed": "+25.0 ⭐ 🎉 Подарок зачислен!",
        "correct_ans": "+{reward} ⭐  🎉",
        "wrong_ans": "❌ Неправильно! Правильный ответ: {correct}",
        "channel_bonus": "🎉 Вам начислено <b>+20 вопросов</b>!"
    },

    "uz": {
        "choose_lang": "🌐 <b>Interfeys tilini tanlang:</b>",
        "welcome": (
            "🐣 <b>Xush kelibsiz, {name}!</b>\n\n"
            "Sun'iy intellekt emojilari savollariga javob bering va ⭐ ishlang!\n\n"
            "🎁 <b>50.0 Stars</b> kutib olish bonusi balansingizda! 🐣\n"
            "Sizda <b>15 ta savol</b> mavjud.\n\n"
            "Boshlash uchun pastdagi <b>⭐ Olish</b> tugmasini bosing!"
        ),
        "welcome_back": (
            "👋 <b>Qaytganingizdan xursandmiz, {name}!</b>\n\n"
            "💰 Balansingiz: <b>{balance} ⭐</b>\n"
            "🎯 Qolgan savollar: <b>{questions_left} ta</b>\n\n"
            "Davom ettirish uchun <b>⭐ Olish</b> tugmasini bosing!"
        ),
        "menu_get": "⭐ Olish",
        "menu_balance": "👤 Balans",
        "menu_info": "❔ Batafsil",
        "menu_admin": "⚙️ Admin Panel",
        "info": (
            "⭐️ <b>Easy Emotion — Qoidalar va imkoniyatlar</b> ⭐️\n\n"
            "💡 <b>Qanday qilib Stars ishlash mumkin?</b>\n"
            "1. <b>⭐ Olish</b> tugmasini bosing va oson emodzi/suratli savollarga javob bering.\n"
            "2. Har bir to'g'ri javob uchun <b>8 - 12 ⭐</b> beriladi!\n"
            "3. Ba'zan sizga <b>+25 ⭐</b> kutilmagan sovg'a qutisi chiqadi! 🎁\n"
            "4. Har bir taklif qilgan do'stingiz uchun <b>+15.0 ⭐</b> va <b>+20 ta savol</b> olasiz!\n\n"
            "💳 <b>Yechib olish shartlari:</b>\n"
            "• Minimal summa: <b>300 ⭐</b>\n"
            "• Kamida <b>5 ta do'st</b> taklif qilish."
        ),
        "profile": (
            "👤 <b>Sizning profilingiz:</b>\n\n"
            "🆔 ID: <code>{user_id}</code>\n"
            "💰 Balans: <b>{balance} ⭐</b>\n"
            "👥 Taklif qilingan do'stlar: <b>{referral_count} ta</b>\n"
            "🎯 Qolgan savollar: <b>{questions_left} ta</b>\n\n"
            "🔗 <b>Taklif havolangiz:</b>\n"
            "<code>https://t.me/{bot_username}?start=ref_{user_id}</code>\n\n"
            "<i>💡 Har bir do'st uchun: +15.0 ⭐ va +20 ta savol!</i>"
        ),
        "btn_withdraw": "💳 Yechib olish (Вывод)",
        "btn_share": "🚀 Do'stlarga yuborish",
        "btn_check_sub": "✅ Obunani tekshirish",
        "sub_required": (
            "⚠️ <b>Botdan foydalanish uchun kanallarimizga obuna bo'ling:</b>\n\n"
            "Obuna bo'lgach «✅ Obunani tekshirish» tugmasini bosing!"
        ),
        "sub_not_yet": "❌ Hali barcha kanallarga obuna bo'lmadingiz!",
        "sub_success": "✅ Ajoyib! Obuna tasdiqlandi! /start bosing",
        "limit_reached": (
            "⚠️ <b>Savollaringiz limiti tugadi!</b>\n\n"
            "Yana <b>+20 ta yangi savol</b> olish uchun homiy kanallarga obuna bo'ling yoki do'stlaringizni taklif qiling!\n\n"
            "Har bir do'st uchun <b>+15 ⭐</b> va <b>+20 ta savol</b> beriladi! 🔥"
        ),
        "withdraw_need_refs": (
            "⭐️ <b>Yulduzchalaringiz yechib olishga tayyor !!</b>\n\n"
            "Tasdiqlash uchun 5 ta do'stingizni taklif qiling (<b>{ref_count}/5</b>)\n\n"
            "❗️ <b>Muhim:</b> Do'stlaringiz botga kirib biroz foydalanishlari lozim"
        ),
        "withdraw_min_amount": (
            "⚠️ <b>Minimal yechib olish miqdori — {min_stars} ⭐!</b>\n\n"
            "Sizning balansingizda: <b>{balance} ⭐</b>\n"
            "Yana to'plash kerak: <b>{needed} ⭐</b>\n\n"
            "Savollarga javob berishda davom eting!"
        ),
        "withdraw_enter_amount": (
            "💰 <b>Qancha Stars yechib olmoqchisiz?</b>\n\n"
            "Balansingiz: <b>{balance} ⭐</b>\n"
            "Minimal: <b>{min_stars} ⭐</b>\n\n"
            "✍️ Summani kiriting (masalan: <code>300</code>) yoki pastdagi tugmani bosing:"
        ),
        "withdraw_invalid_amount": (
            "❌ <b>Noto'g'ri summa!</b>\n\n"
            "<b>{min_stars}</b> dan <b>{balance} ⭐</b> gacha bo'lgan son kiriting (bekor qilish: /cancel)."
        ),
        "btn_withdraw_all": "💯 Barchasini yechish ({balance} ⭐)",
        "withdraw_prompt": (
            "✅ Yechib olinadigan summa: <b>{amount} ⭐</b>\n\n"
            "📲 Stars tushirilishi kerak bo'lgan Telegram <b>@username</b>ingizni yuboring (Masalan: @username):"
        ),
        "withdraw_done": (
            "⏳ <b>Yechib olish uchun ariza #{id} adminga yuborildi!</b>\n\n"
            "💰 Summa: <b>{amount} ⭐</b>\n"
            "📲 Qabul qiluvchi: <b>{account}</b>\n\n"
            "Status: <i>Admin tasdiqlashi kutilmoqda</i> ⏳"
        ),
        "withdraw_approved_user": (
            "✅ <b>Sizning #{id}-raqamli arizangiz tasdiqlandi!</b>\n\n"
            "💰 Summa: <b>{amount} ⭐</b>\n"
            "📲 Qabul qiluvchi: <b>{account}</b>\n\n"
            "🎉 Status: <b>Muvaffaqiyatli o'tkazildi!</b>"
        ),
        "withdraw_rejected_user": (
            "❌ <b>Sizning #{id}-raqamli arizangiz admin tomonidan rad etildi.</b>\n\n"
            "💰 <b>{amount} ⭐</b> balansingizga qaytarildi!"
        ),
        "sponsor_not_yet": "❌ Barcha homiy kanallarga obuna bo'ling (yoki zayavka tashlang)!",
        "gift_caption": "Sizga 25 ⭐ sovg'a!",
        "gift_btn": "Olish 🎁",
        "gift_claimed": "+25.0 ⭐ 🎉 Sovg'a hisobingizga tushdi!",
        "correct_ans": "+{reward} ⭐  🎉",
        "wrong_ans": "❌ Noto'g'ri! To'g'ri javob: {correct}",
        "channel_bonus": "🎉 Sizga <b>+20 ta yangi savol</b> berildi!"
    },

    "en": {
        "choose_lang": "🌐 <b>Select language:</b>",
        "welcome": (
            "🐣 <b>Welcome, {name}!</b>\n\n"
            "Help develop the AI emoji bot and earn ⭐ rewards!\n\n"
            "🎁 A welcome bonus of <b>50.0 Stars</b> is already credited! 🐣\n"
            "You have <b>15 questions</b> ready.\n\n"
            "Tap <b>⭐ Earn Stars</b> below to start!"
        ),
        "welcome_back": (
            "👋 <b>Welcome back, {name}!</b>\n\n"
            "💰 Your balance: <b>{balance} ⭐</b>\n"
            "🎯 Questions left: <b>{questions_left}</b>\n\n"
            "Tap <b>⭐ Earn Stars</b> to continue!"
        ),
        "menu_get": "⭐ Earn Stars",
        "menu_balance": "👤 Balance",
        "menu_info": "❔ Details",
        "menu_admin": "⚙️ Admin Panel",
        "info": (
            "⭐️ <b>Easy Emotion — Rules & Overview</b> ⭐️\n\n"
            "💡 <b>How to earn Stars?</b>\n"
            "1. Press <b>⭐ Earn Stars</b> and answer fun emoji questions.\n"
            "2. Each correct answer earns you <b>8 - 12 ⭐</b>!\n"
            "3. Surprise gift boxes with <b>+25 ⭐</b> appear randomly! 🎁\n"
            "4. For every invited friend you get <b>+15.0 ⭐</b> and <b>+20 questions</b>!\n\n"
            "💳 <b>Withdrawal terms:</b>\n"
            "• Minimum withdrawal: <b>300 ⭐</b>\n"
            "• Minimum <b>5 invited friends</b>."
        ),
        "profile": (
            "👤 <b>Your profile:</b>\n\n"
            "🆔 ID: <code>{user_id}</code>\n"
            "💰 Balance: <b>{balance} ⭐</b>\n"
            "👥 Invited friends: <b>{referral_count}</b>\n"
            "🎯 Questions left: <b>{questions_left}</b>\n\n"
            "🔗 <b>Your referral link:</b>\n"
            "<code>https://t.me/{bot_username}?start=ref_{user_id}</code>\n\n"
            "<i>💡 Per friend: +15.0 ⭐ and +20 questions!</i>"
        ),
        "btn_withdraw": "💳 Withdraw Stars",
        "btn_share": "🚀 Share link",
        "btn_check_sub": "✅ Verify subscription",
        "sub_required": (
            "⚠️ <b>To use the bot, please subscribe to our channels:</b>\n\n"
            "After subscribing, tap «✅ Verify subscription» below!"
        ),
        "sub_not_yet": "❌ You haven't subscribed to all channels yet!",
        "sub_success": "✅ Great! Access granted! Tap /start",
        "limit_reached": (
            "⚠️ <b>Out of questions!</b>\n\n"
            "To get <b>+20 more questions</b>, subscribe to our sponsor channels or invite friends!\n\n"
            "You get <b>+15 ⭐</b> and <b>+20 questions</b> for every friend! 🔥"
        ),
        "withdraw_need_refs": (
            "⭐️ <b>Your stars are ready for withdrawal !!</b>\n\n"
            "Invite 5 friends to confirm (<b>{ref_count}/5</b>)\n\n"
            "❗️ <b>Important:</b> Your friends must use the bot a bit"
        ),
        "withdraw_min_amount": (
            "⚠️ <b>Minimum withdrawal amount is {min_stars} ⭐!</b>\n\n"
            "Your balance: <b>{balance} ⭐</b>\n"
            "Remaining needed: <b>{needed} ⭐</b>\n\n"
            "Keep answering questions and invite friends!"
        ),
        "withdraw_enter_amount": (
            "💰 <b>How many Stars do you want to withdraw?</b>\n\n"
            "Your balance: <b>{balance} ⭐</b>\n"
            "Minimum: <b>{min_stars} ⭐</b>\n\n"
            "✍️ Enter the amount (e.g. <code>300</code>) or tap the button below:"
        ),
        "withdraw_invalid_amount": (
            "❌ <b>Invalid amount!</b>\n\n"
            "Enter a number between <b>{min_stars}</b> and <b>{balance} ⭐</b> (to cancel: /cancel)."
        ),
        "btn_withdraw_all": "💯 Withdraw all ({balance} ⭐)",
        "withdraw_prompt": (
            "✅ Withdrawal amount: <b>{amount} ⭐</b>\n\n"
            "📲 Send your Telegram <b>@username</b> to receive Stars (e.g. @username):"
        ),
        "withdraw_done": (
            "⏳ <b>Withdrawal request #{id} sent for review!</b>\n\n"
            "💰 Amount: <b>{amount} ⭐</b>\n"
            "📲 Recipient: <b>{account}</b>\n\n"
            "Status: <i>Waiting for admin approval</i> ⏳"
        ),
        "withdraw_approved_user": (
            "✅ <b>Your withdrawal request #{id} has been approved!</b>\n\n"
            "💰 Amount: <b>{amount} ⭐</b>\n"
            "📲 Recipient: <b>{account}</b>\n\n"
            "🎉 Status: <b>Successfully withdrawn!</b>"
        ),
        "withdraw_rejected_user": (
            "❌ <b>Your withdrawal request #{id} was rejected by admin.</b>\n\n"
            "💰 <b>{amount} ⭐</b> has been refunded to your balance!"
        ),
        "sponsor_not_yet": "❌ Please subscribe (or send a join request) to all sponsor channels below!",
        "gift_caption": "You got a 25 ⭐ gift!",
        "gift_btn": "Claim 🎁",
        "gift_claimed": "+25.0 ⭐ 🎉 Gift claimed!",
        "correct_ans": "+{reward} ⭐  🎉",
        "wrong_ans": "❌ Incorrect! Correct answer: {correct}",
        "channel_bonus": "🎉 You received <b>+20 new questions</b>!"
    }
}

def get_text(lang: str, key: str, **kwargs) -> str:
    lang_dict = TEXTS.get(lang, TEXTS["ru"])
    raw = lang_dict.get(key, TEXTS["ru"].get(key, ""))
    if kwargs:
        try:
            return raw.format(**kwargs)
        except Exception:
            return raw
    return raw
