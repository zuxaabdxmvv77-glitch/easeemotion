import os, json, hmac, hashlib, urllib.parse, urllib.request, sqlite3, random, time
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
BOT_ROOT = ROOT.parent
# Load bot .env first, then local QUIZ_STARS .env if present
if (BOT_ROOT / ".env").exists():
    load_dotenv(BOT_ROOT / ".env")
if (ROOT / ".env").exists():
    load_dotenv(ROOT / ".env", override=True)

STATIC = Path(__file__).resolve().parent / "static"
_default_db = "/tmp/quiz_stars.sqlite3" if os.getenv("VERCEL") else str(ROOT / "quiz_stars.sqlite3")
DB_PATH = os.getenv("DATABASE_PATH", _default_db)
BOT_DB_PATH = str(BOT_ROOT / "bot.db")
QUESTIONS_FILE = Path(os.getenv("QUESTIONS_FILE", str(ROOT / "app/data/questions.json")))
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID_RAW = os.getenv("ADMIN_ID", os.getenv("ADMIN_IDS", "")).strip().split(",")[0].strip()
ADMIN_ID = int(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else None
ROUND_SIZE = max(1, int(os.getenv("QUESTIONS_PER_ROUND", "20")))
REQUIRE_INITDATA = os.getenv("REQUIRE_TELEGRAM_INITDATA", "true").lower() == "true"
REQUIRED_CHANNELS_ENV = os.getenv("REQUIRED_CHANNELS", "").strip()

app = FastAPI(title="QUIZ STARS API")
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, first_name TEXT, username TEXT, created_at INTEGER);
        CREATE TABLE IF NOT EXISTS seen(user_id INTEGER, question_id INTEGER, seen_at INTEGER, PRIMARY KEY(user_id,question_id));
        CREATE TABLE IF NOT EXISTS rounds(user_id INTEGER PRIMARY KEY, answered INTEGER DEFAULT 0, round_no INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS active(user_id INTEGER PRIMARY KEY, question_id INTEGER, issued_at INTEGER);
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,question_id INTEGER,correct INTEGER,created_at INTEGER);
        CREATE TABLE IF NOT EXISTS gift_claims(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,status TEXT DEFAULT 'pending',created_at INTEGER);
        ''')


init_db()


def questions():
    try:
        data = json.loads(QUESTIONS_FILE.read_text(encoding='utf-8'))
        return [q for q in data if all(k in q for k in ('id', 'question', 'image', 'options', 'correct_index')) and len(q['options']) == 4]
    except Exception:
        return []


def tg_api_call(method: str, payload: dict) -> Optional[dict]:
    if not BOT_TOKEN:
        return None
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def get_bot_channels() -> list:
    """Reads sponsor/mandatory channels from bot.db or REQUIRED_CHANNELS env var."""
    if Path(BOT_DB_PATH).exists():
        try:
            con = sqlite3.connect(BOT_DB_PATH)
            con.row_factory = sqlite3.Row
            rows = con.execute(
                "SELECT channel_id, channel_title, channel_url, COALESCE(channel_type, 'sponsor') AS channel_type "
                "FROM channels ORDER BY id ASC"
            ).fetchall()
            con.close()
            if rows:
                return [dict(r) for r in rows]
        except Exception:
            pass

    if not REQUIRED_CHANNELS_ENV:
        return []

    channels = []
    for item in REQUIRED_CHANNELS_ENV.split(","):
        item = item.strip()
        if not item:
            continue
        if "|" in item:
            parts = [p.strip() for p in item.split("|")]
            title = parts[0]
            ch_id = parts[1]
            url = parts[2] if len(parts) >= 3 else f"https://t.me/{ch_id.lstrip('@')}"
        else:
            ch_id = item if item.startswith("@") or item.lstrip("-").isdigit() else f"@{item}"
            title = ch_id
            url = f"https://t.me/{ch_id.lstrip('@')}"
        channels.append({
            "channel_id": ch_id,
            "channel_title": title,
            "channel_url": url,
            "channel_type": "sponsor",
        })
    return channels


def has_bot_join_request(user_id: int, chat_id: str) -> bool:
    if not Path(BOT_DB_PATH).exists():
        return False
    try:
        con = sqlite3.connect(BOT_DB_PATH)
        row = con.execute(
            "SELECT 1 FROM join_requests WHERE user_id = ? AND chat_id = ?",
            (user_id, str(chat_id)),
        ).fetchone()
        con.close()
        return row is not None
    except Exception:
        return False


def check_channel_membership(user_id: int) -> list:
    """Returns list of channels user has NOT subscribed to yet."""
    channels = get_bot_channels()
    if not channels:
        return []
    missing = []
    for ch in channels:
        ch_id = str(ch["channel_id"]).strip()
        ok = False
        res = tg_api_call("getChatMember", {"chat_id": ch_id, "user_id": user_id})
        if res and res.get("ok"):
            status = res.get("result", {}).get("status", "")
            if status in ("member", "administrator", "creator", "restricted"):
                ok = True
        if not ok and has_bot_join_request(user_id, ch_id):
            ok = True
        if not ok:
            missing.append({
                "title": ch["channel_title"],
                "url": ch["channel_url"],
            })
    return missing


def telegram_user(raw: str):
    if not raw or not BOT_TOKEN:
        raise HTTPException(401, 'Telegram sessiyasi topilmadi.')
    d = dict(urllib.parse.parse_qsl(raw, keep_blank_values=True))
    received = d.pop('hash', None)
    if not received:
        raise HTTPException(401, 'Telegram imzosi topilmadi.')
    check = '\n'.join(f'{k}={v}' for k, v in sorted(d.items()))
    secret = hmac.new(b'WebAppData', BOT_TOKEN.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        raise HTTPException(401, 'Telegram imzosi noto‘g‘ri.')
    if abs(int(time.time()) - int(d.get('auth_date', '0'))) > 86400:
        raise HTTPException(401, 'Sessiya eskirgan. Mini Appni qayta oching.')
    try:
        return json.loads(d['user'])
    except Exception:
        raise HTTPException(401, 'Telegram foydalanuvchisi aniqlanmadi.')


def identify(init_data: Optional[str], demo: Optional[str]):
    if REQUIRE_INITDATA:
        u = telegram_user(init_data or '')
        return int(u['id']), u.get('first_name', 'Player'), u.get('username')
    return int(demo or 10001), 'Demo Player', 'demo_player'


def ensure(uid, name, username):
    with connect() as c:
        c.execute(
            'INSERT INTO users VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET first_name=excluded.first_name,username=excluded.username',
            (uid, name, username, int(time.time())),
        )
        c.execute('INSERT OR IGNORE INTO rounds(user_id) VALUES(?)', (uid,))


def state(uid):
    with connect() as c:
        r = c.execute('SELECT answered,round_no FROM rounds WHERE user_id=?', (uid,)).fetchone()
        seen = c.execute('SELECT COUNT(*) n FROM seen WHERE user_id=?', (uid,)).fetchone()['n']
        correct = c.execute('SELECT COUNT(*) n FROM attempts WHERE user_id=? AND correct=1', (uid,)).fetchone()['n']
        claims = c.execute('SELECT COUNT(*) n FROM gift_claims WHERE user_id=?', (uid,)).fetchone()['n']
    return {
        'answered_in_round': r['answered'],
        'round_number': r['round_no'],
        'seen_total': seen,
        'correct_total': correct,
        'gift_claims': claims,
        'round_size': ROUND_SIZE,
        'locked': r['answered'] >= ROUND_SIZE,
    }


def auth(x_telegram_init_data, x_demo_user):
    uid, name, username = identify(x_telegram_init_data, x_demo_user)
    ensure(uid, name, username)
    return uid


@app.get('/', response_class=HTMLResponse)
def index():
    return (STATIC / 'index.html').read_text(encoding='utf-8')


@app.get('/api/health')
def health():
    return {'ok': True, 'app': 'QUIZ STARS'}


@app.get('/api/me')
def me(x_telegram_init_data: Optional[str] = Header(None), x_demo_user: Optional[str] = Header(None)):
    uid = auth(x_telegram_init_data, x_demo_user)
    with connect() as c:
        u = c.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
    channels = [{"title": c["channel_title"], "url": c["channel_url"]} for c in get_bot_channels()]
    return {
        'user': {'id': uid, 'first_name': u['first_name'], 'username': u['username']},
        'state': state(uid),
        'channels': channels,
    }


@app.get('/api/question/next')
def next_question(x_telegram_init_data: Optional[str] = Header(None), x_demo_user: Optional[str] = Header(None)):
    uid = auth(x_telegram_init_data, x_demo_user)
    s = state(uid)
    if s['locked']:
        return {'locked': True, 'state': s}
    with connect() as c:
        a = c.execute('SELECT question_id FROM active WHERE user_id=?', (uid,)).fetchone()
        seen = {r['question_id'] for r in c.execute('SELECT question_id FROM seen WHERE user_id=?', (uid,)).fetchall()}
    bank = questions()
    if a:
        q = next((x for x in bank if int(x['id']) == a['question_id']), None)
    else:
        q = None
    if q is None:
        choices = [x for x in bank if int(x['id']) not in seen]
        if not choices:
            return {'exhausted': True, 'state': s}
        q = random.choice(choices)
        with connect() as c:
            c.execute('INSERT OR REPLACE INTO active VALUES(?,?,?)', (uid, int(q['id']), int(time.time())))
    return {'question': {k: q[k] for k in ('id', 'category', 'image', 'question', 'options') if k in q}, 'state': s}


class Answer(BaseModel):
    question_id: int
    answer_index: int


@app.post('/api/answer')
def answer(body: Answer, x_telegram_init_data: Optional[str] = Header(None), x_demo_user: Optional[str] = Header(None)):
    uid = auth(x_telegram_init_data, x_demo_user)
    s = state(uid)
    if s['locked']:
        raise HTTPException(403, 'Joriy 20 ta savol tugadi.')
    with connect() as c:
        a = c.execute('SELECT question_id FROM active WHERE user_id=?', (uid,)).fetchone()
    if not a or a['question_id'] != body.question_id:
        raise HTTPException(409, 'Savol eskirgan yoki sizga berilmagan.')
    q = next((x for x in questions() if int(x['id']) == body.question_id), None)
    if not q:
        raise HTTPException(404, 'Savol topilmadi.')
    ok = int(body.answer_index == int(q['correct_index']))
    now = int(time.time())
    with connect() as c:
        c.execute('INSERT OR IGNORE INTO seen VALUES(?,?,?)', (uid, body.question_id, now))
        c.execute('INSERT INTO attempts(user_id,question_id,correct,created_at) VALUES(?,?,?,?)', (uid, body.question_id, ok, now))
        c.execute('DELETE FROM active WHERE user_id=?', (uid,))
        c.execute('UPDATE rounds SET answered=answered+1 WHERE user_id=?', (uid,))
    s = state(uid)
    return {
        'correct': bool(ok),
        'correct_index': int(q['correct_index']),
        'explanation': q.get('explanation', ''),
        'state': s,
        'round_finished': s['locked'],
    }


@app.post('/api/gift/claim')
def gift_claim(x_telegram_init_data: Optional[str] = Header(None), x_demo_user: Optional[str] = Header(None)):
    uid = auth(x_telegram_init_data, x_demo_user)
    s = state(uid)
    if s['correct_total'] < 10:
        raise HTTPException(403, 'Gift so‘rovi uchun kamida 10 ta to‘g‘ri javob kerak.')
    created_new = False
    with connect() as c:
        old = c.execute("SELECT id FROM gift_claims WHERE user_id=? AND status='pending'", (uid,)).fetchone()
        if not old:
            c.execute('INSERT INTO gift_claims(user_id,status,created_at) VALUES(?,?,?)', (uid, 'pending', int(time.time())))
            created_new = True
        u = c.execute('SELECT first_name, username FROM users WHERE id=?', (uid,)).fetchone()

    if created_new and ADMIN_ID:
        uname = f"@{u['username']}" if (u and u['username']) else "yo'q"
        fname = u['first_name'] if u else "Player"
        tg_api_call("sendMessage", {
            "chat_id": ADMIN_ID,
            "text": (
                f"🎁 <b>QUIZ STARS Mini App — Yangi Gift so‘rovi!</b>\n\n"
                f"👤 Foydalanuvchi: <b>{fname}</b> ({uname})\n"
                f"🆔 ID: <code>{uid}</code>\n"
                f"✅ To‘g‘ri javoblar: <b>{s['correct_total']} ta</b>"
            ),
            "parse_mode": "HTML",
        })

    return {'ok': True, 'status': 'pending', 'message': 'Gift so‘rovingiz admin ko‘rib chiqishiga yuborildi.'}


@app.post('/api/round/unlock')
def unlock(x_telegram_init_data: Optional[str] = Header(None), x_demo_user: Optional[str] = Header(None)):
    uid = auth(x_telegram_init_data, x_demo_user)
    s = state(uid)
    if not s['locked']:
        raise HTTPException(403, 'Avval 20 ta savolni yakunlang.')

    missing = check_channel_membership(uid)
    if missing:
        names = ", ".join(m["title"] for m in missing)
        raise HTTPException(403, f"Avval quyidagi kanallarga obuna bo‘ling: {names}")

    with connect() as c:
        c.execute('UPDATE rounds SET answered = 0, round_no = round_no + 1 WHERE user_id = ?', (uid,))

    return {'ok': True, 'unlocked': True, 'message': 'Yangi bosqich ochildi! 🎉', 'state': state(uid)}
