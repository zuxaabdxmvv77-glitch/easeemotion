import random

# Rich bank of 40+ emoji & visual quiz questions with translations in RU, UZ, EN
# Styled exactly like Easy Emotion!

AI_QUESTIONS_BANK = [
    {
        "id": 1,
        "photo": "https://em-content.zobj.net/source/apple/391/waving-hand_1f44b.png",
        "caption": {
            "ru": "🎈 Что значит эмодзи?",
            "uz": "🎈 Bu emodzidning ma'nosi nima?",
            "en": "🎈 What does this emoji mean?"
        },
        "options": {
            "ru": ["👋 Приветствие", "👌 Согласие"],
            "uz": ["👋 Salomlashish", "👌 Rozilik"],
            "en": ["👋 Greeting / Hello", "👌 Agreement"]
        },
        "correct": 0
    },
    {
        "id": 2,
        "photo": "https://em-content.zobj.net/source/apple/391/clown-face_1f921.png",
        "caption": {
            "ru": "🎈 На фото изображен клоун?",
            "uz": "🎈 Suratda kloun tasvirlanganmi?",
            "en": "🎈 Is there a clown on this picture?"
        },
        "options": {
            "ru": ["🤡 Да, клоун", "❌ Нет, это другое"],
            "uz": ["🤡 Ha, kloun", "❌ Yo'q, bu boshqa"],
            "en": ["🤡 Yes, clown", "❌ No, something else"]
        },
        "correct": 0
    },
    {
        "id": 3,
        "photo": "https://em-content.zobj.net/source/apple/391/money-bag_1f4b0.png",
        "caption": {
            "ru": "🎈 Что изображено на фото?",
            "uz": "🎈 Suratda nima tasvirlangan?",
            "en": "🎈 What is shown in the picture?"
        },
        "options": {
            "ru": ["💰 Мешок с деньгами", "👜 Обычная сумка"],
            "uz": ["💰 Pul to'la qop", "👜 Oddiy sumka"],
            "en": ["💰 Bag of money", "👜 Regular bag"]
        },
        "correct": 0
    },
    {
        "id": 4,
        "photo": "https://em-content.zobj.net/source/apple/391/popcorn_1f37f.png",
        "caption": {
            "ru": "🎈 Что чаще всего едят в кинотеатре?",
            "uz": "🎈 Kinoteatrda eng ko'p nima yeyiladi?",
            "en": "🎈 What is most often eaten at the cinema?"
        },
        "options": {
            "ru": ["🍿 Попкорн", "🍟 Картошка фри"],
            "uz": ["🍿 Popkorn", "🍟 Fri kartoshkasi"],
            "en": ["🍿 Popcorn", "🍟 French fries"]
        },
        "correct": 0
    },
    {
        "id": 5,
        "photo": "https://em-content.zobj.net/source/apple/391/rocket_1f680.png",
        "caption": {
            "ru": "🎈 Куда летит этот транспорт?",
            "uz": "🎈 Bu transport qayerga uchadi?",
            "en": "🎈 Where does this vehicle fly?"
        },
        "options": {
            "ru": ["🚀 В космос", "✈️ В другой город"],
            "uz": ["🚀 Koinotga", "✈️ Boshqa shaharga"],
            "en": ["🚀 Into space", "✈️ To another city"]
        },
        "correct": 0
    },
    {
        "id": 6,
        "photo": "https://em-content.zobj.net/source/apple/391/lion_1f981.png",
        "caption": {
            "ru": "🎈 Кого называют царём зверей?",
            "uz": "🎈 Kimni hayvonlar shohi deb atashadi?",
            "en": "🎈 Who is called the king of beasts?"
        },
        "options": {
            "ru": ["🦁 Льва", "🐻 Медведя"],
            "uz": ["🦁 Sherni", "🐻 Ayiqni"],
            "en": ["🦁 Lion", "🐻 Bear"]
        },
        "correct": 0
    },
    {
        "id": 7,
        "photo": "https://em-content.zobj.net/source/apple/391/fire_1f525.png",
        "caption": {
            "ru": "🎈 Что означает этот смайлик в трендах?",
            "uz": "🎈 Trendlarda bu emodzi nimani bildiradi?",
            "en": "🎈 What does this emoji mean in trends?"
        },
        "options": {
            "ru": ["🔥 Огонь / Топ", "❄️ Холод"],
            "uz": ["🔥 Olov / Daho", "❄️ Sovuq"],
            "en": ["🔥 Fire / Lit", "❄️ Cold"]
        },
        "correct": 0
    },
    {
        "id": 8,
        "photo": "https://em-content.zobj.net/source/apple/391/pizza_1f355.png",
        "caption": {
            "ru": "🎈 Родина этого вкусного блюда?",
            "uz": "🎈 Ushbu mazali taomning vatani qayer?",
            "en": "🎈 Where does this delicious dish come from?"
        },
        "options": {
            "ru": ["🍕 Италия", "🍣 Япония"],
            "uz": ["🍕 Italiya", "🍣 Yaponiya"],
            "en": ["🍕 Italy", "🍣 Japan"]
        },
        "correct": 0
    },
    {
        "id": 9,
        "photo": "https://em-content.zobj.net/source/apple/391/glowing-star_1f31f.png",
        "caption": {
            "ru": "🎈 Какая новая валюта появилась в Telegram?",
            "uz": "🎈 Telegramda qanday yangi yulduzcha valyutasi bor?",
            "en": "🎈 What new currency appeared in Telegram?"
        },
        "options": {
            "ru": ["⭐ Telegram Stars", "💎 Notcoin"],
            "uz": ["⭐ Telegram Stars", "💎 Notcoin"],
            "en": ["⭐ Telegram Stars", "💎 Notcoin"]
        },
        "correct": 0
    },
    {
        "id": 10,
        "photo": "https://em-content.zobj.net/source/apple/391/crown_1f451.png",
        "caption": {
            "ru": "🎈 Кто носит этот головной убор?",
            "uz": "🎈 Ushbu bosh kiyimni kim kiyadi?",
            "en": "🎈 Who wears this headpiece?"
        },
        "options": {
            "ru": ["👑 Король / Королева", "🎩 Фокусник"],
            "uz": ["👑 Qirol / Qirolicha", "🎩 Sehrgar"],
            "en": ["👑 King / Queen", "🎩 Magician"]
        },
        "correct": 0
    },
    {
        "id": 11,
        "photo": "https://em-content.zobj.net/source/apple/391/gem-stone_1f48e.png",
        "caption": {
            "ru": "🎈 Какой самый твердый драгоценный камень?",
            "uz": "🎈 Eng qattiq qimmatbaho tosh qaysi?",
            "en": "🎈 What is the hardest gemstone?"
        },
        "options": {
            "ru": ["💎 Алмаз", "🪙 Серебро"],
            "uz": ["💎 Olmos", "🪙 Kumush"],
            "en": ["💎 Diamond", "🪙 Silver"]
        },
        "correct": 0
    },
    {
        "id": 12,
        "photo": "https://em-content.zobj.net/source/apple/391/trophy_1f3c6.png",
        "caption": {
            "ru": "🎈 За что вручают этот кубок?",
            "uz": "🎈 Ushbu kubok nima uchun topshiriladi?",
            "en": "🎈 What is this trophy awarded for?"
        },
        "options": {
            "ru": ["🏆 За победу", "😴 За сон"],
            "uz": ["🏆 G'alaba uchun", "😴 Uxlaganlik uchun"],
            "en": ["🏆 For winning", "😴 For sleeping"]
        },
        "correct": 0
    },
    {
        "id": 13,
        "photo": "https://em-content.zobj.net/source/apple/391/party-popper_1f389.png",
        "caption": {
            "ru": "🎈 Для какого события используют хлопушку?",
            "uz": "🎈 Qarsildoq qaysi voqea uchun ishlatiladi?",
            "en": "🎈 What event is the party popper used for?"
        },
        "options": {
            "ru": ["🎉 Праздник / Вечеринка", "💼 Собеседование"],
            "uz": ["🎉 Bayram / To'y", "💼 Suhbat"],
            "en": ["🎉 Celebration / Party", "💼 Job interview"]
        },
        "correct": 0
    },
    {
        "id": 14,
        "photo": "https://em-content.zobj.net/source/apple/391/video-game_1f3ae.png",
        "caption": {
            "ru": "🎈 Для чего нужен этот джойстик?",
            "uz": "🎈 Bu joystik nima uchun kerak?",
            "en": "🎈 What is this controller used for?"
        },
        "options": {
            "ru": ["🎮 Видеоигры", "🚗 Управление авто"],
            "uz": ["🎮 Video o'yinlar", "🚗 Mashina boshqarish"],
            "en": ["🎮 Video games", "🚗 Car driving"]
        },
        "correct": 0
    },
    {
        "id": 15,
        "photo": "https://em-content.zobj.net/source/apple/391/airplane_2708-fe0f.png",
        "caption": {
            "ru": "🎈 Что изображено на фото?",
            "uz": "🎈 Suratda nima tasvirlangan?",
            "en": "🎈 What is shown in the picture?"
        },
        "options": {
            "ru": ["✈️ Самолёт", "🚁 Вертолёт"],
            "uz": ["✈️ Samolyot", "🚁 Vertolyot"],
            "en": ["✈️ Airplane", "🚁 Helicopter"]
        },
        "correct": 0
    },
    {
        "id": 16,
        "photo": "https://em-content.zobj.net/source/apple/391/soccer-ball_26bd.png",
        "caption": {
            "ru": "🎈 Для какого вида спорта этот мяч?",
            "uz": "🎈 Bu to'p qaysi sport turi uchun?",
            "en": "🎈 Which sport uses this ball?"
        },
        "options": {
            "ru": ["⚽ Футбол", "🏀 Баскетбол"],
            "uz": ["⚽ Futbol", "🏀 Basketbol"],
            "en": ["⚽ Football / Soccer", "🏀 Basketball"]
        },
        "correct": 0
    },
    {
        "id": 17,
        "photo": "https://em-content.zobj.net/source/apple/391/mobile-phone_1f4f1.png",
        "caption": {
            "ru": "🎈 Какое устройство на картинке?",
            "uz": "🎈 Suratdagi qurilma qaysi?",
            "en": "🎈 Which device is in the picture?"
        },
        "options": {
            "ru": ["📱 Смартфон", "📺 Телевизор"],
            "uz": ["📱 Smartfon", "📺 Televizor"],
            "en": ["📱 Smartphone", "📺 TV"]
        },
        "correct": 0
    },
    {
        "id": 18,
        "photo": "https://em-content.zobj.net/source/apple/391/ice-cream_1f368.png",
        "caption": {
            "ru": "🎈 Какой десерт спасает в жаркий день?",
            "uz": "🎈 Issiq kunda qaysi shirinlik asqatadi?",
            "en": "🎈 What dessert cools you on a hot day?"
        },
        "options": {
            "ru": ["🍨 Мороженое", "☕ Горячий чай"],
            "uz": ["🍨 Muzqaymoq", "☕ Issiq choy"],
            "en": ["🍨 Ice cream", "☕ Hot tea"]
        },
        "correct": 0
    },
    {
        "id": 19,
        "photo": "https://em-content.zobj.net/source/apple/391/light-bulb_1f4a1.png",
        "caption": {
            "ru": "🎈 Что символизирует горящая лампочка?",
            "uz": "🎈 Yongan lampochka nimani bildiradi?",
            "en": "🎈 What does a lit bulb symbolize?"
        },
        "options": {
            "ru": ["💡 Отличная идея", "😴 Усталость"],
            "uz": ["💡 Ajoyib g'oya / idea", "😴 Charchoq"],
            "en": ["💡 Great idea", "😴 Tiredness"]
        },
        "correct": 0
    },
    {
        "id": 20,
        "photo": "https://em-content.zobj.net/source/apple/391/musical-notes_1f3b6.png",
        "caption": {
            "ru": "🎈 Что означают эти символы?",
            "uz": "🎈 Bu belgilar nimani bildiradi?",
            "en": "🎈 What do these symbols mean?"
        },
        "options": {
            "ru": ["🎶 Музыка / Ноты", "🔢 Математика"],
            "uz": ["🎶 Musiqa / Notalar", "🔢 Matematika"],
            "en": ["🎶 Music notes", "🔢 Math"]
        },
        "correct": 0
    },
    {
        "id": 21,
        "photo": "https://em-content.zobj.net/source/apple/391/automobile_1f697.png",
        "caption": {
            "ru": "🎈 Сколько колёс обычно у легкового авто?",
            "uz": "🎈 Yengil mashinada odatda nechta g'ildirak bo'ladi?",
            "en": "🎈 How many wheels does a car usually have?"
        },
        "options": {
            "ru": ["🚗 4 колеса", "🚲 2 колеса"],
            "uz": ["🚗 4 ta g'ildirak", "🚲 2 ta g'ildirak"],
            "en": ["🚗 4 wheels", "🚲 2 wheels"]
        },
        "correct": 0
    },
    {
        "id": 22,
        "photo": "https://em-content.zobj.net/source/apple/391/watch_231a.png",
        "caption": {
            "ru": "🎈 Что показывают эти часы?",
            "uz": "🎈 Soat nimani ko'rsatadi?",
            "en": "🎈 What does a watch show?"
        },
        "options": {
            "ru": ["⌚ Время", "⚖️ Вес"],
            "uz": ["⌚ Vaqtni", "⚖️ Og'irlikni"],
            "en": ["⌚ Time", "⚖️ Weight"]
        },
        "correct": 0
    },
    {
        "id": 23,
        "photo": "https://em-content.zobj.net/source/apple/391/camera_1f4f7.png",
        "caption": {
            "ru": "🎈 Для чего нужен фотоаппарат?",
            "uz": "🎈 Fotoapparat nima uchun ishlatiladi?",
            "en": "🎈 What is a camera used for?"
        },
        "options": {
            "ru": ["📸 Делать снимки", "📻 Слушать радио"],
            "uz": ["📸 Rasmga olish", "📻 Radio tinglash"],
            "en": ["📸 Taking photos", "📻 Listening to radio"]
        },
        "correct": 0
    },
    {
        "id": 24,
        "photo": "https://em-content.zobj.net/source/apple/391/birthday-cake_1f382.png",
        "caption": {
            "ru": "🎈 На какой праздник дарят этот десерт со свечами?",
            "uz": "🎈 Shamlar qo'yilgan bu shirinlik qaysi kunda beriladi?",
            "en": "🎈 For what celebration is a cake with candles served?"
        },
        "options": {
            "ru": ["🎂 День рождения", "🎃 Хэллоуин"],
            "uz": ["🎂 Tug'ilgan kun", "🎃 Yangi ish kuni"],
            "en": ["🎂 Birthday", "🎃 Regular workday"]
        },
        "correct": 0
    },
    {
        "id": 25,
        "photo": "https://em-content.zobj.net/source/apple/391/chocolate-bar_1f36b.png",
        "caption": {
            "ru": "🎈 Из чего производят шоколад?",
            "uz": "🎈 Shokolad nimadan tayyorlanadi?",
            "en": "🎈 What is chocolate made from?"
        },
        "options": {
            "ru": ["🍫 Какао-бобы", "🥔 Картофель"],
            "uz": ["🍫 Kakao donalari", "🥔 Kartoshka"],
            "en": ["🍫 Cocoa beans", "🥔 Potatoes"]
        },
        "correct": 0
    },
    {
        "id": 26,
        "photo": "https://em-content.zobj.net/source/apple/391/ring_1f48d.png",
        "caption": {
            "ru": "🎈 Куда обычно надевают кольцо?",
            "uz": "🎈 Uzuk odatda qayerga taqiladi?",
            "en": "🎈 Where is a ring usually worn?"
        },
        "options": {
            "ru": ["💍 На палец", "👂 На ухо"],
            "uz": ["💍 Barmoqqa", "👂 Quloqqa"],
            "en": ["💍 On finger", "👂 On ear"]
        },
        "correct": 0
    },
    {
        "id": 27,
        "photo": "https://em-content.zobj.net/source/apple/391/doughnut_1f369.png",
        "caption": {
            "ru": "🎈 Как называется эта сладость с дыркой посередине?",
            "uz": "🎈 O'rtasi teshik bo'lgan bu pishiriq nima deb ataladi?",
            "en": "🎈 What is this round sweet with a hole in the middle?"
        },
        "options": {
            "ru": ["🍩 Пончик (Донат)", "🥐 Круассан"],
            "uz": ["🍩 Ponchik (Donat)", "🥐 Kruassan"],
            "en": ["🍩 Donut", "🥐 Croissant"]
        },
        "correct": 0
    },
    {
        "id": 28,
        "photo": "https://em-content.zobj.net/source/apple/391/high-voltage_26a1.png",
        "caption": {
            "ru": "🎈 Что означает этот символ?",
            "uz": "🎈 Ushbu belgi nimani bildiradi?",
            "en": "🎈 What does this symbol represent?"
        },
        "options": {
            "ru": ["⚡ Молния / Энергия", "💧 Вода"],
            "uz": ["⚡ Yashin / Energiya", "💧 Suv"],
            "en": ["⚡ Lightning / Energy", "💧 Water"]
        },
        "correct": 0
    },
    {
        "id": 29,
        "photo": "https://em-content.zobj.net/source/apple/391/beach-with-umbrella_1f3d6-fe0f.png",
        "caption": {
            "ru": "🎈 С чем ассоциируется этот пейзаж?",
            "uz": "🎈 Bu manzara nima bilan bog'liq?",
            "en": "🎈 What is this scene associated with?"
        },
        "options": {
            "ru": ["🏖️ Отпуск и море", "❄️ Зимняя метель"],
            "uz": ["🏖️ Ta'til va dengiz", "❄️ Qishki qor"],
            "en": ["🏖️ Vacation and sea", "❄️ Winter snow"]
        },
        "correct": 0
    },
    {
        "id": 30,
        "photo": "https://em-content.zobj.net/source/apple/391/key_1f511.png",
        "caption": {
            "ru": "🎈 Для чего нужен ключ?",
            "uz": "🎈 Kalit nima uchun ishlatiladi?",
            "en": "🎈 What is a key used for?"
        },
        "options": {
            "ru": ["🔑 Открывать замок", "✂️ Резать бумагу"],
            "uz": ["🔑 Qulfni ochish", "✂️ Qog'oz qirqish"],
            "en": ["🔑 Unlocking doors", "✂️ Cutting paper"]
        },
        "correct": 0
    }
]

GIFT_PHOTO_URL = "https://em-content.zobj.net/source/apple/391/wrapped-gift_1f381.png"

# In-memory history to ensure NO repeated questions in a row
_user_history = {}


def get_random_quiz_question(user_id: int, lang: str = "ru"):
    if user_id not in _user_history:
        _user_history[user_id] = []

    seen = _user_history[user_id]
    # Filter available questions not seen recently
    available = [q for q in AI_QUESTIONS_BANK if q["id"] not in seen]

    if not available:
        # Reset history when all questions have been seen
        _user_history[user_id] = []
        available = AI_QUESTIONS_BANK

    q = random.choice(available)
    _user_history[user_id].append(q["id"])
    if len(_user_history[user_id]) > 15:
        _user_history[user_id].pop(0)

    # 50% chance to swap option order
    swap = random.choice([True, False])
    opts = q["options"].get(lang, q["options"]["ru"])
    if swap:
        options = [opts[1], opts[0]]
        correct_index = 1 if q["correct"] == 0 else 0
    else:
        options = [opts[0], opts[1]]
        correct_index = q["correct"]

    caption = q["caption"].get(lang, q["caption"]["ru"])

    return {
        "id": q["id"],
        "photo": q["photo"],
        "caption": caption,
        "options": options,
        "correct_index": correct_index
    }
