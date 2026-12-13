import asyncio
import os
import sqlite3
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ═══════════════════════════════════════════════════════════
# НАСТРОЙКИ
# ═══════════════════════════════════════════════════════════
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0")) # Твой ID (добавь в Railway переменные!)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Состояния для FSM (рассылка)
class AdminStates(StatesGroup):
    waiting_for_broadcast = State()
    waiting_for_buttons = State()

# Глобальные переменные
broadcast_message_id = None
broadcast_chat_id = None
broadcast_keyboard = None

# ═══════════════════════════════════════════════════════════
# БАЗА ДАННЫХ
# ═══════════════════════════════════════════════════════════
DB_PATH = '/app/main_users.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('CREATE TABLE IF NOT EXISTS users (chat_id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

def add_user(chat_id):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute('INSERT OR IGNORE INTO users (chat_id) VALUES (?)', (chat_id,))
        conn.commit()
    finally:
        conn.close()

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    users = conn.execute('SELECT chat_id FROM users').fetchall()
    conn.close()
    return [u[0] for u in users]

init_db()

# ═══════════════════════════════════════════════════════════
# ПОЛЬЗОВАТЕЛИ (СТАРТ)
# ═══════════════════════════════════════════════════════════
@dp.message(CommandStart())
async def start_command(message: types.Message):
    # Записываем в базу каждого, кто нажал /start
    add_user(message.chat.id)

    caption_text = (
        '<tg-emoji emoji-id="5197288647275071607">🛡</tg-emoji> <b>Welcome to Server Invest</b>\n\n'
        '<tg-emoji emoji-id="5341463415137263205">👁‍🗨</tg-emoji> <b>Платформа аренды вычислительных мощностей с ежедневным доходом.</b>'
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Open the App",
                    web_app=types.WebAppInfo(url="https://server-invest.ru"),
                    icon_custom_emoji_id="5983399041197675256",
                    style="primary"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Support",
                    url="https://t.me/serverinvestsupp_bot",
                    icon_custom_emoji_id="5985774024968379294",
                    style="primary"
                )
            ]
        ]
    )

    try:
        photo = FSInputFile("logo.jpg")
        await message.answer_photo(photo=photo, caption=caption_text, reply_markup=keyboard)
    except Exception as e:
        await message.answer(text=caption_text, reply_markup=keyboard)

# ═══════════════════════════════════════════════════════════
# АДМИН-ПАНЕЛЬ (В ОСНОВНОМ БОТЕ)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("admin"), F.from_user.id == ADMIN_ID)
async def admin_panel(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Сделать рассылку", callback_data="admin_broadcast")],
        ]
    )
    await message.answer("<b>👑 Админ-панель</b>\n\nВыберите действие:", reply_markup=keyboard)

@dp.callback_query(F.data == "admin_broadcast", F.from_user.id == ADMIN_ID)
async def start_broadcast(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Отправьте сообщение для рассылки (текст, фото или видео).\n"
        "Для отмены: /cancel"
    )
    await state.set_state(AdminStates.waiting_for_broadcast)
    await callback.answer()

@dp.message(AdminStates.waiting_for_broadcast, F.from_user.id == ADMIN_ID)
async def process_broadcast_message(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Отменено.")
        return

    global broadcast_message_id, broadcast_chat_id, broadcast_keyboard
    broadcast_message_id = message.message_id
    broadcast_chat_id = message.chat.id
    broadcast_keyboard = None

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Отправить всем", callback_data="confirm_broadcast")],
            [InlineKeyboardButton(text="➕ Добавить кнопки", callback_data="add_buttons")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_broadcast")]
        ]
    )
    
    await message.answer(
        "✅ Сообщение сохранено!\n\nВы можете добавить кнопки или сразу отправить.",
        reply_markup=keyboard
    )

@dp.callback_query(F.data == "add_buttons", F.from_user.id == ADMIN_ID)
async def ask_buttons(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Отправьте кнопки в формате (каждая с новой строки):\n"
        "<code>Текст | https://ссылка</code>\n\nПример:\n<code>Купить | https://server-invest.ru</code>"
    )
    await state.set_state(AdminStates.waiting_for_buttons)
    await callback.answer()

@dp.message(AdminStates.waiting_for_buttons, F.from_user.id == ADMIN_ID)
async def process_buttons(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Отменено.")
        return
    try:
        lines = message.text.split("\n")
        keyboard = []
        for line in lines:
            if "|" in line:
                btn_text, btn_url = line.split("|", 1)
                keyboard.append([InlineKeyboardButton(text=btn_text.strip(), url=btn_url.strip())])
        
        if not keyboard:
            await message.answer("❌ Неверный формат. Используйте: Текст | Ссылка")
            return

        global broadcast_keyboard
        broadcast_keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard)
        
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🚀 Отправить всем", callback_data="confirm_broadcast")],
                [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_broadcast")]
            ]
        )
        await message.answer(f"✅ Добавлено {len(keyboard)} кнопок!\nНажмите 'Отправить всем'.", reply_markup=kb)
        await state.clear()
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")

@dp.callback_query(F.data == "confirm_broadcast", F.from_user.id == ADMIN_ID)
async def execute_broadcast(callback: types.CallbackQuery, state: FSMContext):
    global broadcast_message_id, broadcast_chat_id, broadcast_keyboard
    
    if not broadcast_message_id:
        await callback.message.answer("❌ Сообщение не найдено.")
        await state.clear()
        return

    users = get_all_users()
    
    if not users:
        await callback.message.answer("❌ В базе нет пользователей. Подождите, пока кто-нибудь нажмет /start.")
        await state.clear()
        return

    await callback.message.answer(f"🚀 Рассылка для {len(users)} пользователей...")
    success = 0
    failed = 0

    for chat_id in users:
        try:
            await bot.copy_message(
                chat_id=chat_id,
                from_chat_id=broadcast_chat_id,
                message_id=broadcast_message_id,
                reply_markup=broadcast_keyboard
            )
            success += 1
            await asyncio.sleep(0.05) # Задержка от бана
        except Exception as e:
            failed += 1
            print(f"Ошибка для {chat_id}: {e}")
            
    await callback.message.answer(f"✅ Рассылка завершена.\nУспешно: {success}\nОшибок: {failed}")
    broadcast_message_id = None
    broadcast_chat_id = None
    broadcast_keyboard = None
    await state.clear()
    await callback.answer()

@dp.callback_query(F.data == "cancel_broadcast", F.from_user.id == ADMIN_ID)
async def cancel_broadcast(callback: types.CallbackQuery, state: FSMContext):
    global broadcast_message_id, broadcast_chat_id, broadcast_keyboard
    broadcast_message_id = None
    broadcast_chat_id = None
    broadcast_keyboard = None
    await state.clear()
    await callback.message.answer("❌ Отменено.")
    await callback.answer()

async def main():
    print("Основной бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())