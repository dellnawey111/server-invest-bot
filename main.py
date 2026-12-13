import asyncio
import os
import sqlite3
import logging
import aiohttp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, Message
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Настройка логов
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Хранилища состояний (в памяти)
waiting_for_broadcast = {}
broadcast_keyboards = {}
payment_data = {}
waiting_for_promo = {}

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
# ЭМОДЗИ (ID)
# ═══════════════════════════════════════════════════════════
E_SHIELD = "5197288647275071607"
E_EYE = "5341463415137263205"
E_LIKE = "5983399041197675256"
E_PEN = "5985774024968379294"
E_REFRESH = "5801028115559882252"
E_BANK = "5363972466857252756"
E_WALLET = "5361914370068613491"
E_CARD = "5312057711091813718"
E_DOLLAR = "5215346626817713558"
E_MONEY = "5811989245761426317"
E_SMILE = "5318817040427949274"

# ═══════════════════════════════════════════════════════════
# СТАРТ (/start)
# ═══════════════════════════════════════════════════════════
@dp.message(CommandStart())
async def start_command(message: types.Message):
    add_user(message.chat.id)

    caption_text = (
        f'<tg-emoji emoji-id="{E_SHIELD}">🛡</tg-emoji> <b>Welcome to Server Invest</b>\n\n'
        f'<tg-emoji emoji-id="{E_EYE}">👁‍🗨</tg-emoji> <b>Платформа аренды вычислительных мощностей с ежедневным доходом.</b>'
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Open the App", web_app=types.WebAppInfo(url="https://server-invest.ru"), icon_custom_emoji_id=E_LIKE, style="primary")],
            [InlineKeyboardButton(text="Support", url="https://t.me/serverinvestsupp_bot", icon_custom_emoji_id=E_PEN, style="primary")]
        ]
    )

    try:
        photo = FSInputFile("logo.jpg")
        await message.answer_photo(photo=photo, caption=caption_text, reply_markup=keyboard)
    except:
        await message.answer(text=caption_text, reply_markup=keyboard)

# ═══════════════════════════════════════════════════════════
# ПРОМОКОД (/promo)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("promo"))
async def promo_cmd(message: Message):
    waiting_for_promo[message.from_user.id] = True
    text = f'<tg-emoji emoji-id="{E_SMILE}">🙂</tg-emoji> <b>Введите свой код активации для получения подарка.</b>'
    await message.answer(text)

# ═══════════════════════════════════════════════════════════
# ПОДДЕРЖКА (/support)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("support"))
async def support_cmd(message: Message):
    text = f'<tg-emoji emoji-id="{E_REFRESH}">🔄</tg-emoji> <b>Нажми на кнопку чтобы перейти в бот тех поддержки.</b>'
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Перейти", url="https://t.me/serverinvestsupp_bot", style="primary")]]
    )
    await message.answer(text, reply_markup=keyboard)

# ═══════════════════════════════════════════════════════════
# ПОПОЛНЕНИЕ (/pay)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("pay"))
async def pay_cmd(message: Message):
    text = f'<tg-emoji emoji-id="{E_REFRESH}">🔄</tg-emoji> <b>Выберите способ пополнения</b>'
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="СПБ/Карта", callback_data="pay_card", icon_custom_emoji_id=E_BANK, style="primary")],
            [InlineKeyboardButton(text="Crypto Bot", callback_data="pay_crypto", icon_custom_emoji_id=E_WALLET, style="primary")]
        ]
    )
    await message.answer(text, reply_markup=keyboard)

@dp.callback_query(F.data == "pay_card")
async def pay_card_choice(callback: types.CallbackQuery):
    text = (
        f'<tg-emoji emoji-id="{E_CARD}">💳</tg-emoji> <b>Пополнение картой или через СБП</b>\n\n'
        f'Минимум: 100 ₽\n\n'
        f'Напишите сумму пополнения в рублях (одним сообщением).\n\n'
        f'Например: 100'
    )
    await callback.message.answer(text)
    payment_data[callback.from_user.id] = "card"
    await callback.answer()

@dp.callback_query(F.data == "pay_crypto")
async def pay_crypto_choice(callback: types.CallbackQuery):
    text = (
        f'<tg-emoji emoji-id="{E_DOLLAR}">💵</tg-emoji> <b>Пополнение через USDT</b>\n\n'
        f'Курс: 1 USDT ≈ (актуальный курс)\n'
        f'Минимум: 100₽\n\n'
        f'Введите сумму от 100₽'
    )
    await callback.message.answer(text)
    payment_data[callback.from_user.id] = "crypto"
    await callback.answer()

# ═══════════════════════════════════════════════════════════
# ОБРАБОТКА ВВОДА (Промокод или Сумма)
# ═══════════════════════════════════════════════════════════
@dp.message(F.text & ~F.text.startswith('/') & (F.from_user.id != ADMIN_ID))
async def handle_text_input(message: Message):
    # 1. Проверяем, ждет ли пользователь ввода промокода
    if waiting_for_promo.get(message.from_user.id):
        promo_code = message.text.strip().upper()
        
        async with aiohttp.ClientSession() as session:
            api_url = "https://api.server-invest.ru/api/promo/activate"
            payload = {"code": promo_code, "user_id": message.from_user.id, "username": message.from_user.username}
            
            try:
                async with session.post(api_url, json=payload) as resp:
                    data = await resp.json()
                    if resp.status == 200 and data.get("ok"):
                        bonus = data.get("amount", 0)
                        await message.answer(f'✅ <b>Промокод активирован!</b>\nВам начислено: <b>+{bonus} ₽</b>')
                    else:
                        await message.answer(f"❌ {data.get('error', 'Неверный или использованный код.')}")
            except Exception as e:
                await message.answer("❌ Ошибка сервера. Попробуйте позже.")
        del waiting_for_promo[message.from_user.id]
        return

    # 2. Проверяем, ждет ли пользователь ввода суммы для оплаты
    method = payment_data.get(message.from_user.id)
    if method:
        try:
            amount = float(message.text)
            if amount < 100:
                await message.answer("❌ Минимальная сумма — 100 ₽.")
                return
            
            async with aiohttp.ClientSession() as session:
                if method == "card":
                    api_url = "https://api.server-invest.ru/api/payments/cispay/create"
                else:
                    api_url = "https://api.server-invest.ru/api/payments/crypto/create"

                payload = {"amount": amount, "user_id": message.from_user.id}
                
                async with session.post(api_url, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        # Ищем ссылку на оплату (API может возвращать payment_url или payUrl)
                        pay_url = data.get("payment_url") or data.get("payUrl") or data.get("url")
                        
                        if not pay_url:
                            await message.answer("❌ Ошибка: API не вернул ссылку на оплату.")
                            return

                        if method == "card":
                            text = f'<tg-emoji emoji-id="{E_CARD}">💳</tg-emoji> <b>Счёт на {amount:.2f} ₽ создан</b>\n\nНажмите кнопку ниже:'
                        else:
                            text = f'<tg-emoji emoji-id="{E_MONEY}">💰</tg-emoji> <b>Счёт создан</b>\n\nСумма: {amount:.2f}₽\nК оплате: по курсу'
                        
                        keyboard = InlineKeyboardMarkup(
                            inline_keyboard=[[InlineKeyboardButton(text=f"Оплатить {amount:.0f}₽", url=pay_url, style="primary")]]
                        )
                        await message.answer(text, reply_markup=keyboard)
                        del payment_data[message.from_user.id]
                    else:
                        await message.answer("❌ Ошибка при создании счёта. Попробуйте позже.")
        except ValueError:
            await message.answer("❌ Пожалуйста, введите число (например, 100).")
        except Exception as e:
            await message.answer(f"❌ Ошибка: {e}")
        return

# ═══════════════════════════════════════════════════════════
# АДМИН ПАНЕЛЬ (/admin)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("admin"))
async def admin_cmd(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer(f"⛔ Вы не админ.\nВаш ID: <code>{message.from_user.id}</code>")
        return
        
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📢 Сделать рассылку", callback_data="start_broadcast")]]
    )
    await message.answer("<b>👑 Админ-панель</b>\n\nВыберите действие:", reply_markup=keyboard)

@dp.callback_query(F.data == "start_broadcast", F.from_user.id == ADMIN_ID)
async def prepare_broadcast(callback: types.CallbackQuery):
    waiting_for_broadcast[callback.from_user.id] = True
    await callback.message.answer("Отправьте сообщение для рассылки (текст, фото или видео).\nДля отмены напишите /cancel")
    await callback.answer()

@dp.message(F.from_user.id == ADMIN_ID)
async def handle_admin_message(message: Message):
    if waiting_for_broadcast.get(message.from_user.id):
        if message.text == "/cancel":
            waiting_for_broadcast.pop(message.from_user.id, None)
            await message.answer("❌ Отменено.")
            return

        broadcast_keyboards[message.from_user.id] = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🚀 Отправить всем", callback_data="confirm_broadcast")],
                [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_broadcast")]
            ]
        )
        waiting_for_broadcast[message.from_user.id] = message.message_id
        await message.answer("✅ Сообщение готово!\nНажмите кнопку ниже.", reply_markup=broadcast_keyboards[message.from_user.id])

@dp.callback_query(F.data == "confirm_broadcast", F.from_user.id == ADMIN_ID)
async def do_broadcast(callback: types.CallbackQuery):
    msg_id = waiting_for_broadcast.get(callback.from_user.id)
    if not msg_id or isinstance(msg_id, bool):
        await callback.message.answer("❌ Ошибка: сообщение не найдено.")
        return

    users = get_all_users()
    if not users:
        await callback.message.answer("❌ В базе нет пользователей.")
        return

    await callback.message.answer(f"🚀 Рассылка для {len(users)} пользователей...")
    success, failed = 0, 0

    for chat_id in users:
        try:
            await bot.copy_message(chat_id=chat_id, from_chat_id=callback.from_user.id, message_id=msg_id)
            success += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1
            
    await callback.message.answer(f"✅ Рассылка завершена.\nУспешно: {success}\nОшибок: {failed}")
    waiting_for_broadcast.pop(callback.from_user.id, None)
    broadcast_keyboards.pop(callback.from_user.id, None)

@dp.callback_query(F.data == "cancel_broadcast", F.from_user.id == ADMIN_ID)
async def cancel_broadcast(callback: types.CallbackQuery):
    waiting_for_broadcast.pop(callback.from_user.id, None)
    broadcast_keyboards.pop(callback.from_user.id, None)
    await callback.message.answer("❌ Рассылка отменена.")
    await callback.answer()

async def main():
    print("Основной бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())