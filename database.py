import aiosqlite
from config import (
    DB_PATH, DATABASE_URL, WELCOME_BONUS_STARS,
    DEFAULT_QUESTION_LIMIT, REFERRAL_REWARD_STARS
)

INITIAL_QUESTIONS = [
    {
        "text": "🤡 Savol: Suratda kloun (masxaraboz) emojisi tasvirlanganmi?",
        "photo_url": "https://em-content.zobj.net/source/apple/391/clown-face_1f921.png",
        "option_a": "Ha, Kloun",
        "option_b": "Yo'q, bu boshqa",
        "correct_option": "A"
    },
    {
        "text": "💰 Savol: Ushbu qopda qaysi valyuta belgisi bor?",
        "photo_url": "https://em-content.zobj.net/source/apple/391/money-bag_1f4b0.png",
        "option_a": "Yevro (€)",
        "option_b": "Dollar ($)",
        "correct_option": "B"
    },
    {
        "text": "🍿 Savol: Ushbu yegulik nima deb ataladi?",
        "photo_url": "https://em-content.zobj.net/source/apple/391/popcorn_1f37f.png",
        "option_a": "Popkorn",
        "option_b": "Makkajo'xori donasi",
        "correct_option": "A"
    }
]


class Database:
    def __init__(self, db_path=DB_PATH, database_url=DATABASE_URL):
        self.db_path = db_path
        self.database_url = database_url
        self.use_pg = bool(database_url)
        self._pg_pool = None

    async def _get_pg_pool(self):
        if self._pg_pool is None:
            import asyncpg
            self._pg_pool = await asyncpg.create_pool(self.database_url, min_size=1, max_size=5)
        return self._pg_pool

    async def close(self):
        if self._pg_pool is not None:
            await self._pg_pool.close()
            self._pg_pool = None

    async def init(self):
        if self.use_pg:
            await self._init_pg()
        else:
            await self._init_sqlite()

    async def _init_pg(self):
        pool = await self._get_pg_pool()
        async with pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT DEFAULT 'ru',
                    balance DOUBLE PRECISION DEFAULT 0.0,
                    referrer_id BIGINT,
                    referral_count INTEGER DEFAULT 0,
                    questions_left INTEGER DEFAULT 20,
                    is_banned INTEGER DEFAULT 0,
                    completed_channels TEXT DEFAULT '',
                    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    id SERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    photo_url TEXT,
                    option_a TEXT NOT NULL,
                    option_b TEXT NOT NULL,
                    correct_option TEXT NOT NULL
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS channels (
                    id SERIAL PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    channel_title TEXT NOT NULL,
                    channel_url TEXT NOT NULL,
                    channel_type TEXT DEFAULT 'sponsor',
                    UNIQUE(channel_id, channel_type)
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS join_requests (
                    user_id BIGINT NOT NULL,
                    chat_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, chat_id)
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS withdrawals (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL,
                    amount DOUBLE PRECISION NOT NULL,
                    target_account TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)

            count = await conn.fetchval("SELECT COUNT(*) FROM questions")
            if count == 0:
                for q in INITIAL_QUESTIONS:
                    await conn.execute(
                        "INSERT INTO questions (text, photo_url, option_a, option_b, correct_option) VALUES ($1, $2, $3, $4, $5)",
                        q["text"], q["photo_url"], q["option_a"], q["option_b"], q["correct_option"]
                    )

    async def _init_sqlite(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT DEFAULT 'ru',
                    balance REAL DEFAULT 0.0,
                    referrer_id INTEGER,
                    referral_count INTEGER DEFAULT 0,
                    questions_left INTEGER DEFAULT 20,
                    is_banned INTEGER DEFAULT 0,
                    completed_channels TEXT DEFAULT '',
                    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    photo_url TEXT,
                    option_a TEXT NOT NULL,
                    option_b TEXT NOT NULL,
                    correct_option TEXT NOT NULL
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS channels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    channel_id TEXT NOT NULL,
                    channel_title TEXT NOT NULL,
                    channel_url TEXT NOT NULL,
                    channel_type TEXT DEFAULT 'sponsor',
                    UNIQUE(channel_id, channel_type)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS join_requests (
                    user_id INTEGER NOT NULL,
                    chat_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, chat_id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS withdrawals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    target_account TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            await db.commit()

            for alter_sql in [
                "ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'ru'",
                "ALTER TABLE channels ADD COLUMN channel_type TEXT DEFAULT 'sponsor'",
            ]:
                try:
                    await db.execute(alter_sql)
                    await db.commit()
                except Exception:
                    pass

            async with db.execute("SELECT COUNT(*) FROM questions") as cursor:
                count = (await cursor.fetchone())[0]
                if count == 0:
                    for q in INITIAL_QUESTIONS:
                        await db.execute(
                            "INSERT INTO questions (text, photo_url, option_a, option_b, correct_option) VALUES (?, ?, ?, ?, ?)",
                            (q["text"], q["photo_url"], q["option_a"], q["option_b"], q["correct_option"])
                        )
                    await db.commit()

    # User operations
    async def get_user(self, user_id: int):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                return await conn.fetchrow("SELECT * FROM users WHERE user_id = $1", user_id)
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchone()

    async def get_user_lang(self, user_id: int) -> str:
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                val = await conn.fetchval("SELECT lang FROM users WHERE user_id = $1", user_id)
                return val or "ru"
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT lang FROM users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                return row[0] if (row and row[0]) else "ru"

    async def set_user_lang(self, user_id: int, lang: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute("UPDATE users SET lang = $1 WHERE user_id = $2", lang, user_id)
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id))
            await db.commit()

    async def add_user(self, user_id: int, username: str, full_name: str, referrer_id: int = None):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                existing = await conn.fetchrow("SELECT * FROM users WHERE user_id = $1", user_id)
                if existing:
                    await conn.execute(
                        "UPDATE users SET username = $1, full_name = $2 WHERE user_id = $3",
                        username, full_name, user_id
                    )
                    return False, existing

                valid_referrer = None
                if referrer_id and referrer_id != user_id:
                    ref_id_row = await conn.fetchval("SELECT user_id FROM users WHERE user_id = $1", referrer_id)
                    if ref_id_row:
                        valid_referrer = referrer_id

                await conn.execute(
                    """
                    INSERT INTO users (user_id, username, full_name, lang, balance, referrer_id, referral_count, questions_left)
                    VALUES ($1, $2, $3, NULL, $4, $5, 0, $6)
                    """,
                    user_id, username, full_name, WELCOME_BONUS_STARS, valid_referrer, DEFAULT_QUESTION_LIMIT
                )

                if valid_referrer:
                    await conn.execute(
                        """
                        UPDATE users
                        SET referral_count = referral_count + 1,
                            balance = ROUND(CAST(balance + $1 AS NUMERIC), 1)
                        WHERE user_id = $2
                        """,
                        REFERRAL_REWARD_STARS, valid_referrer
                    )

                user = await conn.fetchrow("SELECT * FROM users WHERE user_id = $1", user_id)
                return True, user

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                existing = await cursor.fetchone()
                if existing:
                    await db.execute(
                        "UPDATE users SET username = ?, full_name = ? WHERE user_id = ?",
                        (username, full_name, user_id)
                    )
                    await db.commit()
                    return False, existing

            valid_referrer = None
            if referrer_id and referrer_id != user_id:
                async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (referrer_id,)) as cur:
                    if await cur.fetchone():
                        valid_referrer = referrer_id

            await db.execute(
                """
                INSERT INTO users (user_id, username, full_name, lang, balance, referrer_id, referral_count, questions_left)
                VALUES (?, ?, ?, NULL, ?, ?, 0, ?)
                """,
                (user_id, username, full_name, WELCOME_BONUS_STARS, valid_referrer, DEFAULT_QUESTION_LIMIT)
            )

            if valid_referrer:
                await db.execute(
                    """
                    UPDATE users
                    SET referral_count = referral_count + 1,
                        balance = ROUND(balance + ?, 1)
                    WHERE user_id = ?
                    """,
                    (REFERRAL_REWARD_STARS, valid_referrer)
                )

            await db.commit()
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return True, await cursor.fetchone()

    async def update_balance(self, user_id: int, amount: float):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET balance = ROUND(CAST(balance + $1 AS NUMERIC), 1) WHERE user_id = $2",
                    float(amount), user_id
                )
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET balance = ROUND(balance + ?, 1) WHERE user_id = ?",
                (amount, user_id)
            )
            await db.commit()

    async def deduct_question(self, user_id: int):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET questions_left = GREATEST(0, questions_left - 1) WHERE user_id = $1",
                    user_id
                )
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET questions_left = MAX(0, questions_left - 1) WHERE user_id = ?",
                (user_id,)
            )
            await db.commit()

    async def add_questions(self, user_id: int, count: int):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET questions_left = questions_left + $1 WHERE user_id = $2",
                    count, user_id
                )
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET questions_left = questions_left + ? WHERE user_id = ?",
                (count, user_id)
            )
            await db.commit()

    # Channel operations (Mandatory / Sponsor)
    async def get_channels(self, channel_type: str = None):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                if channel_type:
                    return await conn.fetch(
                        "SELECT * FROM channels WHERE COALESCE(channel_type, 'sponsor') = $1 ORDER BY id ASC",
                        channel_type
                    )
                return await conn.fetch("SELECT * FROM channels ORDER BY id ASC")

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if channel_type:
                async with db.execute(
                    "SELECT * FROM channels WHERE COALESCE(channel_type, 'sponsor') = ? ORDER BY id ASC",
                    (channel_type,)
                ) as cursor:
                    return await cursor.fetchall()
            async with db.execute("SELECT * FROM channels ORDER BY id ASC") as cursor:
                return await cursor.fetchall()

    async def add_channel(self, channel_id: str, channel_title: str, channel_url: str, channel_type: str = "sponsor"):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM channels WHERE channel_id = $1 AND COALESCE(channel_type, 'sponsor') = $2",
                    str(channel_id), channel_type
                )
                await conn.execute(
                    "INSERT INTO channels (channel_id, channel_title, channel_url, channel_type) VALUES ($1, $2, $3, $4)",
                    str(channel_id), channel_title, channel_url, channel_type
                )
            return

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM channels WHERE channel_id = ? AND COALESCE(channel_type, 'sponsor') = ?",
                (str(channel_id), channel_type)
            )
            await db.execute(
                "INSERT OR REPLACE INTO channels (channel_id, channel_title, channel_url, channel_type) VALUES (?, ?, ?, ?)",
                (str(channel_id), channel_title, channel_url, channel_type)
            )
            await db.commit()

    async def delete_channel(self, channel_id: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                if str(channel_id).isdigit():
                    await conn.execute(
                        "DELETE FROM channels WHERE channel_id = $1 OR id = $2",
                        str(channel_id), int(channel_id)
                    )
                else:
                    await conn.execute("DELETE FROM channels WHERE channel_id = $1", str(channel_id))
            return

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM channels WHERE channel_id = ? OR CAST(id AS TEXT) = ?",
                (str(channel_id), str(channel_id))
            )
            await db.commit()

    # Join requests tracking
    async def add_join_request(self, user_id: int, chat_id: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO join_requests (user_id, chat_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
                    user_id, str(chat_id)
                )
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO join_requests (user_id, chat_id) VALUES (?, ?)",
                (user_id, str(chat_id))
            )
            await db.commit()

    async def has_join_request(self, user_id: int, chat_id: str) -> bool:
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                val = await conn.fetchval(
                    "SELECT 1 FROM join_requests WHERE user_id = $1 AND chat_id = $2",
                    user_id, str(chat_id)
                )
                return val is not None
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT 1 FROM join_requests WHERE user_id = ? AND chat_id = ?",
                (user_id, str(chat_id))
            ) as cursor:
                return (await cursor.fetchone()) is not None

    # Withdrawal operations
    async def create_withdrawal(self, user_id: int, amount: float, target_account: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "UPDATE users SET balance = ROUND(CAST(balance - $1 AS NUMERIC), 1) WHERE user_id = $2",
                    float(amount), user_id
                )
                return await conn.fetchval(
                    "INSERT INTO withdrawals (user_id, amount, target_account, status) VALUES ($1, $2, $3, 'pending') RETURNING id",
                    user_id, float(amount), target_account
                )

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET balance = ROUND(balance - ?, 1) WHERE user_id = ?",
                (amount, user_id)
            )
            cursor = await db.execute(
                "INSERT INTO withdrawals (user_id, amount, target_account, status) VALUES (?, ?, ?, 'pending')",
                (user_id, amount, target_account)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_withdrawal(self, withdrawal_id: int):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                return await conn.fetchrow("SELECT * FROM withdrawals WHERE id = $1", withdrawal_id)
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM withdrawals WHERE id = ?", (withdrawal_id,)) as cursor:
                return await cursor.fetchone()

    async def get_recent_withdrawals(self, limit: int = 10):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                return await conn.fetch("SELECT * FROM withdrawals ORDER BY id DESC LIMIT $1", limit)
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM withdrawals ORDER BY id DESC LIMIT ?", (limit,)) as cursor:
                return await cursor.fetchall()

    async def update_withdrawal_status(self, withdrawal_id: int, status: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute("UPDATE withdrawals SET status = $1 WHERE id = $2", status, withdrawal_id)
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE withdrawals SET status = ? WHERE id = ?", (status, withdrawal_id))
            await db.commit()

    # Settings
    async def get_setting(self, key: str, default: str = "") -> str:
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                val = await conn.fetchval("SELECT value FROM settings WHERE key = $1", key)
                return val if val else default
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT value FROM settings WHERE key = ?", (key,)) as cursor:
                row = await cursor.fetchone()
                return row[0] if (row and row[0]) else default

    async def set_setting(self, key: str, value: str):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO settings (key, value) VALUES ($1, $2) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
                    key, value
                )
            return
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
            await db.commit()

    # Users & Stats
    async def get_users_page(self, page: int = 1, per_page: int = 8):
        offset = max(0, (page - 1) * per_page)
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                total = await conn.fetchval("SELECT COUNT(*) FROM users")
                rows = await conn.fetch(
                    "SELECT user_id, username, full_name, lang, balance, referral_count, questions_left, joined_at "
                    "FROM users ORDER BY joined_at DESC LIMIT $1 OFFSET $2",
                    per_page, offset
                )
                return rows, total

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT COUNT(*) FROM users") as cur:
                total = (await cur.fetchone())[0]
            async with db.execute(
                "SELECT user_id, username, full_name, lang, balance, referral_count, questions_left, joined_at "
                "FROM users ORDER BY joined_at DESC LIMIT ? OFFSET ?",
                (per_page, offset)
            ) as cursor:
                rows = await cursor.fetchall()
            return rows, total

    async def get_all_users_detailed(self, limit: int = 50):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                return await conn.fetch(
                    "SELECT user_id, username, full_name, lang, balance, referral_count, questions_left, joined_at FROM users ORDER BY joined_at DESC LIMIT $1",
                    limit
                )
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT user_id, username, full_name, lang, balance, referral_count, questions_left, joined_at FROM users ORDER BY joined_at DESC LIMIT ?",
                (limit,)
            ) as cursor:
                return await cursor.fetchall()

    async def get_all_user_ids(self):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch("SELECT user_id FROM users WHERE is_banned = 0")
                return [r["user_id"] for r in rows]
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT user_id FROM users WHERE is_banned = 0") as cursor:
                return [r[0] for r in await cursor.fetchall()]

    async def get_stats(self):
        if self.use_pg:
            pool = await self._get_pg_pool()
            async with pool.acquire() as conn:
                total_users = await conn.fetchval("SELECT COUNT(*) FROM users")
                monthly_users = await conn.fetchval(
                    "SELECT COUNT(*) FROM users WHERE joined_at >= NOW() - INTERVAL '30 days'"
                )
                today_users = await conn.fetchval(
                    "SELECT COUNT(*) FROM users WHERE joined_at >= CURRENT_DATE"
                )
                total_stars = await conn.fetchval("SELECT COALESCE(SUM(balance), 0) FROM users")
                wd_row = await conn.fetchrow("SELECT COUNT(*) AS cnt, COALESCE(SUM(amount), 0) AS amt FROM withdrawals")
                total_questions = await conn.fetchval("SELECT COUNT(*) FROM questions")
                total_channels = await conn.fetchval("SELECT COUNT(*) FROM channels")
                return {
                    "total_users": total_users,
                    "monthly_users": monthly_users,
                    "today_users": today_users,
                    "total_stars_in_wallets": round(float(total_stars), 1),
                    "total_withdrawals": wd_row["cnt"],
                    "total_withdrawn_stars": round(float(wd_row["amt"]), 1),
                    "total_questions": total_questions,
                    "total_channels": total_channels
                }

        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cur:
                total_users = (await cur.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM users WHERE joined_at >= datetime('now', '-30 days')") as cur:
                monthly_users = (await cur.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM users WHERE date(joined_at) = date('now')") as cur:
                today_users = (await cur.fetchone())[0]
            async with db.execute("SELECT COALESCE(SUM(balance), 0) FROM users") as cur:
                total_stars = (await cur.fetchone())[0]
            async with db.execute("SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM withdrawals") as cur:
                row = await cur.fetchone()
                total_withdrawals, total_withdrawn_stars = row[0], row[1]
            async with db.execute("SELECT COUNT(*) FROM questions") as cur:
                total_questions = (await cur.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM channels") as cur:
                total_channels = (await cur.fetchone())[0]
            return {
                "total_users": total_users,
                "monthly_users": monthly_users,
                "today_users": today_users,
                "total_stars_in_wallets": round(total_stars, 1),
                "total_withdrawals": total_withdrawals,
                "total_withdrawn_stars": round(total_withdrawn_stars, 1),
                "total_questions": total_questions,
                "total_channels": total_channels
            }


db = Database()
