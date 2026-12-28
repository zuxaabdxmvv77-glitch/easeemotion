import asyncio
import logging
import socket
import sys
from pathlib import Path
import aiohttp

# UTF-8 encoding support for Windows Console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, MenuButtonWebApp, MenuButtonCommands, WebAppInfo
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, MINI_APP_URL, MINI_APP_PORT, BASE_DIR
from database import db
from middlewares import MandatorySubMiddleware
from handlers import start, quiz, balance, admin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("StarsBot")


class WindowsOptimizedSession(AiohttpSession):
    """Guarantees reliable IPv4 networking on Windows."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._connector_custom = None

    async def create_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            if self._connector_custom is None or self._connector_custom.closed:
                self._connector_custom = aiohttp.TCPConnector(family=socket.AF_INET)
            self._session = aiohttp.ClientSession(connector=self._connector_custom)
        return self._session


async def start_mini_app_server():
    """Runs the QUIZ_STARS FastAPI Mini App server alongside the bot."""
    quiz_stars_dir = BASE_DIR / "QUIZ_STARS"
    if not (quiz_stars_dir / "app" / "main.py").exists():
        logger.warning("QUIZ_STARS papkasi topilmadi, faqat bot ishga tushiriladi.")
        return

    try:
        import uvicorn
        if str(quiz_stars_dir) not in sys.path:
            sys.path.insert(0, str(quiz_stars_dir))
        from app.main import app as mini_app_fastapi

        config = uvicorn.Config(
            mini_app_fastapi,
            host="0.0.0.0",
            port=MINI_APP_PORT,
            log_level="info",
        )
        server = uvicorn.Server(config)
        # Prevent uvicorn from overriding asyncio signal handlers
        server.install_signal_handlers = lambda: None
        logger.info(f"QUIZ STARS Mini App server ishga tushmoqda: http://0.0.0.0:{MINI_APP_PORT}")
        await server.serve()
    except ImportError:
        logger.warning("uvicorn/fastapi o'rnatilmagan. Mini App server ishga tushirilmadi.")
    except Exception as e:
        logger.error(f"Mini App server xatosi: {e}")


async def main():
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN aniqlanmadi! .env faylini tekshiring.")
        return

    logger.info("Bot ma'lumotlar bazasi ishga tushirilmoqda...")
    await db.init()

    session = WindowsOptimizedSession() if sys.platform == "win32" else AiohttpSession()
    bot = Bot(
        token=BOT_TOKEN,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=MemoryStorage())

    # Register strict mandatory subscription middleware
    sub_middleware = MandatorySubMiddleware()
    dp.message.middleware(sub_middleware)
    dp.callback_query.middleware(sub_middleware)

    # Register routers in priority order
    dp.include_router(admin.router)
    dp.include_router(start.router)
    dp.include_router(quiz.router)
    dp.include_router(balance.router)

    try:
        bot_info = await bot.get_me()
        logger.info(f"Bot muvaffaqiyatli ishga tushdi: @{bot_info.username} ({bot_info.first_name})")

        # Set Telegram bot slash commands menu
        await bot.set_my_commands([
            BotCommand(command="start", description="🚀 Botni ishga tushirish / Перезапустить"),
            BotCommand(command="miniapp", description="🎮 QUIZ STARS Mini App"),
            BotCommand(command="lang", description="🌐 Tilni tanlash / Сменить язык"),
            BotCommand(command="balance", description="💰 Balans / Мой баланс"),
            BotCommand(command="help", description="💬 Yordam / Adminga murojaat"),
            BotCommand(command="admin", description="⚙️ Admin panel (boshqaruv)")
        ])

        # Configure Telegram Chat Menu Button for Mini App if HTTPS MINI_APP_URL is provided
        if MINI_APP_URL.startswith("https://"):
            await bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(
                    text="🎮 QUIZ STARS",
                    web_app=WebAppInfo(url=MINI_APP_URL)
                )
            )
            logger.info(f"Mini App ulanishi faol: {MINI_APP_URL}")
        else:
            await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
            logger.warning(
                "MINI_APP_URL .env da hali HTTPS qilib ko'rsatilmagan! "
                "Lokal Mini App: http://127.0.0.1:%s (Telegram uchun HTTPS link kerak)",
                MINI_APP_PORT
            )

        await bot.delete_webhook(drop_pending_updates=True)

        # Run Bot polling and Mini App FastAPI server concurrently
        await asyncio.gather(
            dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types()),
            start_mini_app_server()
        )
    finally:
        await bot.session.close()
        await db.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot to'xtatildi.")
