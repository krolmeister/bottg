"""
🤖 Telegram-бот на Python с использованием aiogram 3
=====================================================

Базовая версия бота:
- Long Polling (без Webhooks)
- Команда /start с приветствием
- Эхо-повторение любого текста
- Обработка ошибок и логирование
- Асинхронный подход (async/await)

Автор: AI Assistant
"""

import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.enums import ParseMode

# ============================================================
# 📝 КОНФИГУРАЦИЯ
# ============================================================

# Токен бота — получаем у @BotFather в Telegram
# Можно установить через переменную окружения или вписать напрямую
BOT_TOKEN = getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ============================================================
# 📋 ЛОГИРОВАНИЕ
# ============================================================

# Настраиваем логирование для отслеживания работы бота
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    # В продакшене лучше писать в файл:
    # filename="bot.log", filemode="a"
)
logger = logging.getLogger(__name__)


# ============================================================
# 🎯 ОБРАБОТЧИКИ КОМАНД И СООБЩЕНИЙ
# ============================================================

async def cmd_start(message: types.Message) -> None:
    """
    Обработчик команды /start
    Вызывается когда пользователь отправляет боту команду /start
    """
    user = message.from_user
    await message.answer(
        f"👋 Привет, <b>{user.first_name}</b>!\n\n"
        f"Я — эхо-бот. Отправь мне любое сообщение, "
        f"и я повторю его обратно.\n\n"
        f"📋 Доступные команды:\n"
        f"/start — Начать работу\n"
        f"/help — Показать справку\n"
        f"/about — Информация о боте",
        parse_mode=ParseMode.HTML
    )
    logger.info(f"Пользователь {user.id} ({user.username}) запустил бота")


async def cmd_help(message: types.Message) -> None:
    """
    Обработчик команды /help
    Показывает доступные команды и информацию
    """
    await message.answer(
        "📖 <b>Справка по боту</b>\n\n"
        "Этот бот повторяет (эхом) любое текстовое сообщение.\n\n"
        "<b>Команды:</b>\n"
        "/start — Начать работу с ботом\n"
        "/help — Эта справка\n"
        "/about — Информация о боте\n\n"
        "💡 Просто напиши что-нибудь, и я повторю!",
        parse_mode=ParseMode.HTML
    )


async def cmd_about(message: types.Message) -> None:
    """
    Обработчик команды /about
    Показывает информацию о боте
    """
    await message.answer(
        "🤖 <b>Эхо-бот v1.0</b>\n\n"
        "Создан на Python с использованием библиотеки aiogram 3.\n\n"
        "🔧 Технологии:\n"
        "• Python 3.10+\n"
        "• aiogram 3.x\n"
        "• asyncio (асинхронность)\n\n"
        "📡 Режим работы: Long Polling",
        parse_mode=ParseMode.HTML
    )


async def echo_handler(message: types.Message) -> None:
    """
    Обработчик эхо-сообщений
    Повторяет любой текст, отправленный пользователем
    
    Фильтр F.text исключает обработку команд (они уже обработаны выше)
    """
    # Повторяем сообщение пользователя
    await message.answer(
        f"🔁 Ты написал: <i>{message.text}</i>",
        parse_mode=ParseMode.HTML
    )
    logger.info(f"Эхо для пользователя {message.from_user.id}: {message.text}")


# ============================================================
# 🚀 ЗАПУСК БОТА
# ============================================================

async def main() -> None:
    """
    Главная функция — инициализация и запуск бота
    """
    # Проверяем, что токен установлен
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error(
            "❌ BOT_TOKEN не установлен!\n"
            "Установите переменную окружения BOT_TOKEN или впишите токен в код.\n"
            "Получить токен можно у @BotFather в Telegram."
        )
        sys.exit(1)

    # Создаём экземпляр бота
    bot = Bot(token=BOT_TOKEN)

    # Создаём диспетчер — он распределяет обновления по обработчикам
    dp = Dispatcher()

    # ========================================================
    # 📌 РЕГИСТРАЦИЯ ОБРАБОТЧИКОВ
    # ========================================================
    # Порядок важен! Команды регистрируем ПЕРЕД эхо-обработчиком,
    # иначе все сообщения (включая /start) будут перехвачены эхо.

    # Обработчик команды /start
    dp.message.register(cmd_start, Command("start"))

    # Обработчик команды /help
    dp.message.register(cmd_help, Command("help"))

    # Обработчик команды /about
    dp.message.register(cmd_about, Command("about"))

    # Эхо-обработчик — ловит все остальные текстовые сообщения
    # F.text — фильтр, который пропускает только текстовые сообщения
    dp.message.register(echo_handler, F.text)

    # ========================================================
    # 🏁 ЗАПУСК
    # ========================================================
    try:
        logger.info("✅ Бот запущен! Ожидаю сообщения...")
        # Long Polling — бот периодически опрашивает сервер Telegram
        # о новых сообщениях (в отличие от Webhooks)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Произошла ошибка: {e}")
    finally:
        # Закрываем сессию бота при остановке
        await bot.session.close()
        logger.info("🛑 Бот остановлен.")


# Точка входа — запускаем бота
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен пользователем (Ctrl+C)")
