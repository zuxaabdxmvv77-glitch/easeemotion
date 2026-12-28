import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
QUIZ_STARS_DIR = ROOT_DIR / "QUIZ_STARS"

if str(QUIZ_STARS_DIR) not in sys.path:
    sys.path.insert(0, str(QUIZ_STARS_DIR))

from app.main import app  # noqa: E402, F401
