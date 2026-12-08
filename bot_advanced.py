"""
🤖 Telegram-бот на Python с использованием aiogram 3 — ПРОДВИНУТАЯ ВЕРСИЯ
=========================================================================

Расширенная версия бота с:
- Inline-кнопками (inline keyboard)
- FSM (Finite State Machine) — машина состояний для пошаговых диалогов
- SQLite базой данных для хранения данных пользователей
- Обработкой ошибок и логированием

Автор: AI Assistant
"""

import asyncio
import logging
import sqlite3
import sys
from os import getenv
from datetime import datetime

from aiogram import Bot, Dispatcher, types, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.enums import ParseMode

# ============================================================
# 📝 КОНФИГУРАЦИЯ
# ============================================================

BOT_TOKEN = getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ============================================================
# 📋 ЛОГИРОВАНИЕ
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ============================================================
# 💾 БАЗА ДАННЫХ (SQLite)
# ============================================================

class Database:
    """
    Класс для работы с SQLite базой данных.
    Хранит информацию о пользователях и их сообщениях.
    """

    def __init__(self, db_name: str = "bot_database.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        """Создаём таблицы при первом запуске"""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()

            # Таблица пользователей
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    messages_count INTEGER DEFAULT 0,
                    is_active BOOLEAN DEFAULT 1
                )
            """)

            # Таблица сообщений (для статистики)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    text TEXT,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)

            conn.commit()
        logger.info(f"✅ База данных '{self.db_name}' инициализирована")

    def add_or_update_user(self, user_id: int, username: str, first_name: str):
        """Добавляет нового пользователя или обновляет данные существующего"""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (user_id, username, first_name)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    first_name = excluded.first_name
                """,
                (user_id, username, first_name),
            )
            conn.commit()

    def increment_message_count(self, user_id: int):
        """Увеличивает счётчик сообщений пользователя"""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE users SET messages_count = messages_count + 1 WHERE user_id = ?",
                (user_id,),
            )
            conn.commit()

    def save_message(self, user_id: int, text: str):
        """Сохраняет текст сообщения в базу"""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (user_id, text) VALUES (?, ?)",
                (user_id, text),
            )
            conn.commit()

    def get_user_info(self, user_id: int) -> dict | None:
        """Получает информацию о пользователе"""
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def get_total_stats(self) -> dict:
        """Получает общую статистику"""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM messages")
            total_messages = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
            active_users = cursor.fetchone()[0]
            return {
                "total_users": total_users,
                "total_messages": total_messages,
                "active_users": active_users,
            }


# Создаём экземпляр базы данных
db = Database()

# ============================================================
# 🔄 FSM — МАШИНА СОСТОЯНИЙ
# ============================================================

class UserForm(StatesGroup):
    """
    Определяем состояния для пошагового диалога.
    Пользователь будет заполнять анкету шаг за шагом.
    """
    waiting_for_name = State()      # Ожидаем имя
    waiting_for_age = State()       # Ожидаем возраст
    waiting_for_city = State()      # Ожидаем город
    waiting_for_bio = State()       # Ожидаем описание о себе
    confirmation = State()          # Подтверждение данных


# ============================================================
# 🎯 СОЗДАЁМ РОУТЕРЫ (маршрутизатора)
# ============================================================

# Основной роутер для команд
main_router = Router()

# Роутер для FSM (пошагового диалога)
form_router = Router()

# Роутер для inline-кнопок
inline_router = Router()

# ============================================================
# 🎨 INLINE-КНОПКИ — СОЗДАНИЕ КЛАВИАТУР
# ============================================================

def get_main_keyboard() -> InlineKeyboardMarkup:
    """Главная клавиатура с inline-кнопками"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📝 Заполнить анкету", callback_data="form_start"),
                InlineKeyboardButton(text="📊 Моя статистика", callback_data="my_stats"),
            ],
            [
                InlineKeyboardButton(text="ℹ️ О боте", callback_data="about"),
                InlineKeyboardButton(text="📈 Статистика бота", callback_data="bot_stats"),
            ],
            [
                InlineKeyboardButton(
                    text="🌐 Наш сайт",
                    url="https://example.com"  # Кнопка-ссылка
                ),
            ],
        ]
    )
    return keyboard


def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура подтверждения для FSM"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_yes"),
                InlineKeyboardButton(text="❌ Отменить", callback_data="confirm_no"),
            ],
            [
                InlineKeyboardButton(text="🔄 Начать заново", callback_data="form_restart"),
            ],
        ]
    )
    return keyboard


def get_back_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой 'Назад'"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")],
        ]
    )
    return keyboard


# ============================================================
# 📌 ОБРАБОТЧИКИ ОСНОВНЫХ КОМАНД
# ============================================================

@main_router.message(CommandStart())
async def cmd_start(message: types.Message) -> None:
    """Обработчик команды /start"""
    user = message.from_user

    # Сохраняем пользователя в БД
    db.add_or_update_user(
        user_id=user.id,
        username=user.username or "unknown",
        first_name=user.first_name or "Аноним",
    )

    await message.answer(
        f"👋 Привет, <b>{user.first_name}</b>!\n\n"
        f"Я — продвинутый бот с inline-кнопками, FSM и базой данных.\n\n"
        f"Выбери действие:",
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard(),
    )
    logger.info(f"Пользователь {user.id} ({user.username}) запустил бота")


@main_router.message(Command("help"))
async def cmd_help(message: types.Message) -> None:
    """Обработчик команды /help"""
    await message.answer(
        "📖 <b>Справка по боту</b>\n\n"
        "<b>Команды:</b>\n"
        "/start — Главное меню\n"
        "/help — Эта справка\n"
        "/form — Заполнить анкету (FSM)\n"
        "/cancel — Отменить текущее действие\n"
        "/stats — Моя статистика\n"
        "/reset — Сбросить FSM\n\n"
        "<b>Возможности:</b>\n"
        "• Inline-кнопки\n"
        "• Пошаговые диалоги (FSM)\n"
        "• База данных SQLite\n"
        "• Сохранение статистики",
        parse_mode=ParseMode.HTML,
        reply_markup=get_back_keyboard(),
    )


@main_router.message(Command("form"))
async def cmd_form(message: types.Message, state: FSMContext) -> None:
    """Запуск FSM-анкеты через команду"""
    await state.set_state(UserForm.waiting_for_name)
    await message.answer(
        "📝 <b>Заполнение анкеты</b>\n\n"
        "Давайте познакомимся! Как тебя зовут?\n\n"
        "(Напиши своё имя)",
        parse_mode=ParseMode.HTML,
        reply_markup=ReplyKeyboardRemove(),
    )


@main_router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext) -> None:
    """Отмена текущего действия"""
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("🤷 Нет активного действия для отмены.")
        return

    await state.clear()
    await message.answer(
        "❌ Действие отменено.",
        reply_markup=get_main_keyboard(),
    )
    logger.info(f"Пользователь {message.from_user.id} отменил действие")


@main_router.message(Command("stats"))
async def cmd_stats(message: types.Message) -> None:
    """Показать статистику пользователя"""
    user_info = db.get_user_info(message.from_user.id)
    if user_info:
        await message.answer(
            f"📊 <b>Твоя статистика:</b>\n\n"
            f"👤 Имя: {user_info['first_name']}\n"
            f"🆔 ID: {user_info['user_id']}\n"
            f"📅 Регистрация: {user_info['registered_at']}\n"
            f"💬 Сообщений: {user_info['messages_count']}\n"
            f"{'🟢 Активен' if user_info['is_active'] else '🔴 Неактивен'}",
            parse_mode=ParseMode.HTML,
            reply_markup=get_back_keyboard(),
        )
    else:
        await message.answer("🤷 Ты ещё не зарегистрирован в базе.")


# ============================================================
# 🔄 FSM — ПОШАГОВЫЙ ДИАЛОГ (АНКЕТА)
# ============================================================

@form_router.message(StateFilter(UserForm.waiting_for_name))
async def process_name(message: types.Message, state: FSMContext) -> None:
    """Шаг 1: Получаем имя"""
    # Проверяем, что имя не слишком короткое
    if len(message.text.strip()) < 2:
        await message.answer("❌ Имя слишком короткое. Попробуй ещё раз:")
        return

    # Сохраняем данные в FSM-хранилище
    await state.update_data(name=message.text.strip())

    # Переходим к следующему состоянию
    await state.set_state(UserForm.waiting_for_age)
    await message.answer(
        f"✅ Отлично, <b>{message.text.strip()}</b>!\n\n"
        f"Сколько тебе лет? (напиши число)",
        parse_mode=ParseMode.HTML,
    )


@form_router.message(StateFilter(UserForm.waiting_for_age))
async def process_age(message: types.Message, state: FSMContext) -> None:
    """Шаг 2: Получаем возраст"""
    # Проверяем, что возраст — число
    try:
        age = int(message.text.strip())
        if age < 1 or age > 150:
            raise ValueError
    except ValueError:
        await message.answer("❌ Пожалуйста, введи корректный возраст (число от 1 до 150):")
        return

    await state.update_data(age=age)
    await state.set_state(UserForm.waiting_for_city)
    await message.answer("🏙️ Из какого ты города?")


@form_router.message(StateFilter(UserForm.waiting_for_city))
async def process_city(message: types.Message, state: FSMContext) -> None:
    """Шаг 3: Получаем город"""
    if len(message.text.strip()) < 2:
        await message.answer("❌ Название города слишком короткое. Попробуй ещё раз:")
        return

    await state.update_data(city=message.text.strip())
    await state.set_state(UserForm.waiting_for_bio)
    await message.answer(
        "📝 Расскажи немного о себе (пару предложений):\n\n"
        "(Или напиши 'пропустить')"
    )


@form_router.message(StateFilter(UserForm.waiting_for_bio))
async def process_bio(message: types.Message, state: FSMContext) -> None:
    """Шаг 4: Получаем описание"""
    bio = message.text.strip()
    if bio.lower() in ("пропустить", "skip", "-"):
        bio = "Не указано"

    await state.update_data(bio=bio)

    # Переходим к подтверждению
    await state.set_state(UserForm.confirmation)

    # Показываем все введённые данные
    data = await state.get_data()
    await message.answer(
        f"📋 <b>Проверь свои данные:</b>\n\n"
        f"👤 Имя: <b>{data['name']}</b>\n"
        f"🎂 Возраст: <b>{data['age']}</b>\n"
        f"🏙️ Город: <b>{data['city']}</b>\n"
        f"📝 О себе: <i>{data['bio']}</i>\n\n"
        f"Всё верно? Подтверди или начни заново:",
        parse_mode=ParseMode.HTML,
        reply_markup=get_confirmation_keyboard(),
    )


# ============================================================
# 🖱️ ОБРАБОТЧИКИ INLINE-КНОПОК (Callback Queries)
# ============================================================

@inline_router.callback_query(F.data == "form_start")
async def callback_form_start(callback: types.CallbackQuery, state: FSMContext) -> None:
    """Начало заполнения анкеты через inline-кнопку"""
    await state.set_state(UserForm.waiting_for_name)
    await callback.message.edit_text(
        "📝 <b>Заполнение анкеты</b>\n\n"
        "Давайте познакомимся! Как тебя зовут?",
        parse_mode=ParseMode.HTML,
    )
    await callback.answer()  # Убираем "часики" на кнопке


@inline_router.callback_query(F.data == "my_stats")
async def callback_my_stats(callback: types.CallbackQuery) -> None:
    """Показать статистику пользователя"""
    user = callback.from_user
    user_info = db.get_user_info(user.id)

    if user_info:
        text = (
            f"📊 <b>Твоя статистика:</b>\n\n"
            f"👤 Имя: {user_info['first_name']}\n"
            f"🆔 ID: {user_info['user_id']}\n"
            f"💬 Сообщений: {user_info['messages_count']}"
        )
    else:
        text = "🤷 Ты ещё не зарегистрирован в базе."

    await callback.message.edit_text(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=get_back_keyboard(),
    )
    await callback.answer()


@inline_router.callback_query(F.data == "about")
async def callback_about(callback: types.CallbackQuery) -> None:
    """Информация о боте"""
    await callback.message.edit_text(
        "🤖 <b>Продвинутый Эхо-бот v2.0</b>\n\n"
        "🔧 <b>Технологии:</b>\n"
        "• Python 3.10+\n"
        "• aiogram 3.x\n"
        "• asyncio\n"
        "• SQLite\n"
        "• FSM (машина состояний)\n\n"
        "📡 Режим: Long Polling",
        parse_mode=ParseMode.HTML,
        reply_markup=get_back_keyboard(),
    )
    await callback.answer()


@inline_router.callback_query(F.data == "bot_stats")
async def callback_bot_stats(callback: types.CallbackQuery) -> None:
    """Общая статистика бота"""
    stats = db.get_total_stats()
    await callback.message.edit_text(
        f"📈 <b>Статистика бота:</b>\n\n"
        f"👥 Всего пользователей: <b>{stats['total_users']}</b>\n"
        f"🟢 Активных: <b>{stats['active_users']}</b>\n"
        f"💬 Всего сообщений: <b>{stats['total_messages']}</b>",
        parse_mode=ParseMode.HTML,
        reply_markup=get_back_keyboard(),
    )
    await callback.answer()


@inline_router.callback_query(F.data == "back_to_menu")
async def callback_back_to_menu(callback: types.CallbackQuery, state: FSMContext) -> None:
    """Возврат в главное меню"""
    await state.clear()  # Сбрасываем FSM при возврате
    await callback.message.edit_text(
        "🏠 <b>Главное меню</b>\n\nВыбери действие:",
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard(),
    )
    await callback.answer()


@inline_router.callback_query(F.data == "confirm_yes")
async def callback_confirm_yes(callback: types.CallbackQuery, state: FSMContext) -> None:
    """Подтверждение данных анкеты"""
    data = await state.get_data()
    user = callback.from_user

    # Сохраняем в БД
    db.save_message(user.id, f"[Анкета] Имя: {data['name']}, Возраст: {data['age']}, Город: {data['city']}")

    await state.clear()
    await callback.message.edit_text(
        f"✅ <b>Анкета сохранена!</b>\n\n"
        f"Спасибо, <b>{data['name']}</b>! Твои данные успешно записаны в базу данных.\n\n"
        f"🏠 Возвращаю в главное меню...",
        parse_mode=ParseMode.HTML,
    )
    await callback.answer("✅ Данные сохранены!")
    logger.info(f"Пользователь {user.id} заполнил анкету: {data}")


@inline_router.callback_query(F.data == "confirm_no")
async def callback_confirm_no(callback: types.CallbackQuery, state: FSMContext) -> None:
    """Отмена анкеты"""
    await state.clear()
    await callback.message.edit_text(
        "❌ Анкета отменена.\n\n🏠 Возвращаю в главное меню...",
        reply_markup=get_main_keyboard(),
    )
    await callback.answer()


@inline_router.callback_query(F.data == "form_restart")
async def callback_form_restart(callback: types.CallbackQuery, state: FSMContext) -> None:
    """Перезапуск анкеты"""
    await state.clear()
    await state.set_state(UserForm.waiting_for_name)
    await callback.message.edit_text(
        "🔄 <b>Начинаем заново!</b>\n\n"
        "Как тебя зовут?",
        parse_mode=ParseMode.HTML,
    )
    await callback.answer()


# ============================================================
# 🔁 ЭХО-ОБРАБОТЧИК (для текстов вне FSM)
# ============================================================

@main_router.message(F.text)
async def echo_handler(message: types.Message) -> None:
    """Эхо-обработчик — повторяет текст и сохраняет в БД"""
    user = message.from_user

    # Обновляем счётчик сообщений
    db.increment_message_count(user.id)
    db.save_message(user.id, message.text)

    await message.answer(
        f"🔁 Ты написал: <i>{message.text}</i>\n\n"
        f"💾 Сообщение сохранено в базу данных.",
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard(),
    )
    logger.info(f"Эхо для {user.id}: {message.text}")


# ============================================================
# 🚀 ЗАПУСК БОТА
# ============================================================

async def main() -> None:
    """Главная функция запуска"""
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ BOT_TOKEN не установлен!")
        sys.exit(1)

    # Создаём бота
    bot = Bot(token=BOT_TOKEN)

    # Создаём хранилище для FSM (в памяти — для продакшена используйте Redis)
    storage = MemoryStorage()

    # Создаём диспетчер с хранилищем
    dp = Dispatcher(storage=storage)

    # Подключаем роутеры (порядок важен!)
    # FSM-роутер должен быть ПЕРЕД основным, чтобы перехватывать
    # сообщения в определённых состояниях
    dp.include_router(form_router)
    dp.include_router(inline_router)
    dp.include_router(main_router)

    try:
        logger.info("✅ Продвинутый бот запущен!")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
    finally:
        await bot.session.close()
        logger.info("🛑 Бот остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен пользователем (Ctrl+C)")
