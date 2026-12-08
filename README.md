# 🤖 Telegram-бот на Python + aiogram 3

Полноценный Telegram-бот с двумя версиями: базовой и продвинутой.

## 📋 Содержание

- [Требования](#требования)
- [Получение токена бота](#получение-токена-бота)
- [Установка](#установка)
- [Запуск базового бота](#запуск-базового-бота)
- [Запуск продвинутого бота](#запуск-продвинутого-бота)
- [Структура проекта](#структура-проекта)
- [Описание возможностей](#описание-возможностей)
- [Деплой (развёртывание)](#деплой-развёртывание)
- [Полезные ссылки](#полезные-ссылки)

---

## 📝 Требования

- **Python 3.10+** (рекомендуется 3.11 или 3.12)
- **pip** (менеджер пакетов Python)
- **Telegram-аккаунт** для создания бота

---

## 🔑 Получение токена бота

### Пошаговая инструкция:

1. **Открой Telegram** и найди бота **[@BotFather](https://t.me/BotFather)**

2. **Напиши команду** `/newbot`

3. **BotFather спросит имя бота** — это отображаемое имя (например: `Мой Эхо Бот`)

4. **BotFather спросит username** — это уникальный идентификатор, должен:
   - Заканчиваться на `bot` (например: `my_echo_cool_bot`)
   - Быть уникальным (если занят — попробуй другой)

5. **BotFather выдаст токен** — выглядит примерно так:
   ```
   7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT
   ```

6. **Скопируй токен** — он понадобится для запуска бота

### ⚠️ Важно!
- **Никогда не публикуй токен** в открытом доступе (GitHub, форумы и т.д.)
- Используй **переменные окружения** для хранения токена
- Если токен скомпрометирован — используй `/revoke` у @BotFather для генерации нового

---

## 📦 Установка

### 1. Клонируй или скачай проект

```bash
# Если проект на GitHub:
git clone <url-репозитория>
cd telegram-bot

# Или просто создай папку и скопируй файлы
```

### 2. Создай виртуальное окружение (рекомендуется)

```bash
# Linux / macOS:
python3 -m venv venv
source venv/bin/activate

# Windows:
python -m venv venv
venv\Scripts\activate
```

### 3. Установи зависимости

```bash
pip install -r requirements.txt
```

Или вручную:

```bash
pip install aiogram>=3.4.0
```

### 4. Установи токен бота

**Вариант A — через переменную окружения (рекомендуется):**

```bash
# Linux / macOS:
export BOT_TOKEN="7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT"

# Windows (CMD):
set BOT_TOKEN=7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT

# Windows (PowerShell):
$env:BOT_TOKEN="7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT"
```

**Вариант B — создать файл `.env`:**

```bash
# Создай файл .env в корне проекта
echo 'BOT_TOKEN=7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT' > .env
```

> ⚠️ Добавь `.env` в `.gitignore`, чтобы не закоммитить токен!

**Вариант C — вписать напрямую в код** (только для тестирования!):

Откройте `bot.py` или `bot_advanced.py` и замените:
```python
BOT_TOKEN = getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
```
на:
```python
BOT_TOKEN = getenv("BOT_TOKEN", "7123456789:AAH1bK2cD3eF4gH5iJ6kL7mN8oP9qR0sT")
```

---

## 🚀 Запуск базового бота

```bash
python bot.py
```

Вы увидите:
```
2024-01-15 12:00:00 - __main__ - INFO - ✅ Бот запущен! Ожидаю сообщения...
```

Теперь откройте Telegram, найдите своего бота по username и нажмите **Start** (или `/start`).

### Что умеет базовый бот:
| Команда | Действие |
|---------|----------|
| `/start` | Приветствие |
| `/help` | Справка |
| `/about` | Информация о боте |
| Любой текст | Эхо-повторение |

---

## 🚀 Запуск продвинутого бота

```bash
python bot_advanced.py
```

### Что умеет продвинутый бот:

| Команда / Действие | Описание |
|---------------------|----------|
| `/start` | Главное меню с inline-кнопками |
| `/help` | Справка |
| `/form` | Заполнение анкеты (FSM) |
| `/cancel` | Отмена текущего действия |
| `/stats` | Личная статистика |
| Inline-кнопки | Навигация по меню |
| FSM-анкета | Пошаговый диалог (имя → возраст → город → био) |
| SQLite | Сохранение данных в базу |

---

## 📁 Структура проекта

```
telegram-bot/
├── bot.py              # Базовая версия бота
├── bot_advanced.py     # Продвинутая версия (FSM + SQLite + inline)
├── requirements.txt    # Зависимости Python
├── README.md           # Эта документация
├── .env                # Переменные окружения (создать вручную!)
└── bot_database.db     # SQLite база (создаётся автоматически)
```

---

## 📖 Описание возможностей

### 🏗️ Базовая версия (`bot.py`)

Минимальный рабочий бот, демонстрирующий:
- Создание бота и диспетчера
- Обработку команд через `Command` фильтр
- Эхо-обработчик через `F.text` фильтр
- Логирование
- Обработку ошибок

### 🏗️ Продвинутая версия (`bot_advanced.py`)

Полноценный бот с:

**1. Inline-кнопки:**
```python
InlineKeyboardButton(text="📝 Заполнить анкету", callback_data="form_start")
```

**2. FSM (машина состояний):**
```python
class UserForm(StatesGroup):
    waiting_for_name = State()
    waiting_for_age = State()
    waiting_for_city = State()
```

**3. SQLite база данных:**
- Таблица `users` — данные пользователей
- Таблица `messages` — история сообщений
- Статистика использования

**4. Роутеры (Router):**
- Разделение логики на модули
- `main_router` — команды и эхо
- `form_router` — FSM-диалоги
- `inline_router` — callback-кнопки

---

## 🌐 Деплой (развёртывание)

### Вариант 1: VPS (Virtual Private Server)

```bash
# Подключись к серверу
ssh user@your-server-ip

# Установи Python
sudo apt update && sudo apt install python3 python3-pip python3-venv

# Загрузи проект
scp -r ./telegram-bot user@your-server-ip:/home/user/

# Запусти в фоне (через screen или tmux)
screen -S bot
python bot_advanced.py
# Ctrl+A, D — отсоединить screen
```

### Вариант 2: systemd (автозапуск)

Создай файл `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram Bot
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/home/your-user/telegram-bot
Environment="BOT_TOKEN=your-token-here"
ExecStart=/home/your-user/telegram-bot/venv/bin/python bot_advanced.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot  # Проверить статус
```

### Вариант 3: Docker

Создай `Dockerfile`:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "bot_advanced.py"]
```

```bash
docker build -t telegram-bot .
docker run -d --name bot -e BOT_TOKEN=your-token telegram-bot
```

---

## 🔗 Полезные ссылки

- [Документация aiogram 3](https://docs.aiogram.dev/en/latest/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [BotFather](https://t.me/BotFather) — создание и управление ботами
- [Python asyncio](https://docs.python.org/3/library/asyncio.html)
- [SQLite в Python](https://docs.python.org/3/library/sqlite3.html)

---

## ❓ Частые вопросы

**Q: Бот не отвечает. Что делать?**
- Проверь, что токен правильный
- Убедись, что бот запущен (нет ошибок в консоли)
- Проверь интернет-соединение

**Q: Можно ли использовать Webhook вместо Long Polling?**
- Да! В aiogram 3 это делается через `dp.start_polling()` → webhook setup.
- Webhook быстрее, но требует HTTPS-сервер.

**Q: Как подключить Redis для FSM?**
```python
from aiogram.fsm.storage.redis import RedisStorage
storage = RedisStorage(redis=Redis(host="localhost", port=6379))
```

**Q: Как добавить обработку фото/документов?**
```python
@dp.message(F.photo)
async def handle_photo(message: types.Message):
    await message.answer("Получил фото!")
```

---

## 📄 Лицензия

MIT — используйте свободно!
