import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID_RAW = os.getenv("ADMIN_ID", "").strip()
ADMIN_ID = int(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else 8912833113

# Optional: ID or username of channel where withdrawal proofs are posted (e.g. -100... or @channel)
PAYOUT_CHANNEL_ID = os.getenv("PAYOUT_CHANNEL_ID", "").strip()

# Mini App (QUIZ STARS) settings loaded from .env
MINI_APP_URL = os.getenv("MINI_APP_URL", "").strip()
MINI_APP_PORT_RAW = os.getenv("PORT", os.getenv("MINI_APP_PORT", "8000")).strip()
MINI_APP_PORT = int(MINI_APP_PORT_RAW) if MINI_APP_PORT_RAW.isdigit() else 8000

DB_PATH = BASE_DIR / "bot.db"
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Game & Economy constants
WELCOME_BONUS_STARS = 50.0
MIN_WITHDRAW_STARS = 300.0
MIN_REFERRALS_FOR_WITHDRAW = 5
REFERRAL_REWARD_STARS = 15.0

STAR_REWARD_MIN = 8.0
STAR_REWARD_MAX = 12.0

DEFAULT_QUESTION_LIMIT = 20
BONUS_QUESTIONS_PER_SUB = 20
