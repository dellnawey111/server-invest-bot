import asyncio
import os
import logging
import aiohttp
import random
import string
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, Message
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
WORKER_URL = "https://api.server-invest.ru"

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Хранилища
waiting_for_broadcast = {}
broadcast_keyboards = {}
payment_data = {}
waiting_for_promo = {}

# Эмодзи (ID)
E_SHIELD = "5197288647275071607"
E_EYE = "5341463415137263205"
E_LIKE = "5983399041197675256"
E_PEN = "5985774024968379294"
E_CHECK = "5312326644764018054"
E_USER = "5879770735999717115"
E_KEY = "6005570495603282482"
E_LOCK = "5879895758202735862"
E_GLOBE = "5879585266426973039"
E_REFRESH = "5801028115559882252"
E_BANK = "5363972466857252756"
E_WALLET = "5361914370068613491"
E_CARD = "5312057711091813718"
E_DOLLAR = "5215346626817713558"
E_MONEY = "5811989245761426317"
E_SMILE = "5318817040427949274"

# ═══════════════════════════════════════════════════════════
# СТАРТ (/start) — С CLOUDFLARE API
# ═══════════════════════════════════════════════════════════
@dp.message(CommandStart())
async def start_command(message: types.Message):
    user_id = message.chat.id
    username = message.from_user.username or f"user_{user_id}"
    
    login = f"{username}{random.randint(1000, 9999)}"
    password = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(6))
    
    try:
        async with aiohttp.ClientSession() as session:
            payload = {"chat_id": user_id, "username": username, "login": login, "password": password}
            async with session.post(f"{WORKER_URL}/api/telegram/register", json=payload) as resp:
                data = await resp.json()
                if not data.get("ok"):
                    await message.answer("❌ Ошибка регистрации на сервере.")
                    return
                is_new = data.get("is_new", True)
                real_login = data.get("login", login)
                real_password = data.get("password", password) if is_new else None
    except Exception:
        await message.answer("❌ Ошибка сети при регистрации.")
        return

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

    if is_new:
        auth_text = (
            f'<tg-emoji emoji-id="{E_CHECK}">✅</tg-emoji><b>Ваш аккаунт успешно привязан к Telegram.</b>\n\n'
            f'<tg-emoji emoji-id="{E_USER}">👤</tg-emoji><b>login:</b> <code>{real_login}</code>\n'
            f'<tg-emoji emoji-id="{E_KEY}">🔑</tg-emoji><b>password:</b> <code>{real_password}</code>\n\n'
            f'<tg-emoji emoji-id="{E_LOCK}">🔒</tg-emoji><b>Сохраните эти данные.</b>\n'
            f'<tg-emoji emoji-id="{E_GLOBE}">🌐</tg-emoji><b>Они понадобятся для входа в веб-версию.</b>'
        )
        await message.answer(auth_text)

# ═══════════════════════════════════════════════════════════
# ПРОМО, ПОДДЕРЖКА, ПОПОЛНЕНИЕ (API)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("promo"))
async def promo_cmd(message: Message):
    waiting_for_promo[message.from_user.id] = True
    text = f'<tg-emoji emoji-id="{E_SMILE}">🙂</tg-emoji> <b>Введите свой код активации для получения подарка.</b>'
    await message.answer(text)

@dp.message(Command("support"))
async def support_cmd(message: Message):
    text = f'<tg-emoji emoji-id="{E_REFRESH}">🔄</tg-emoji> <b>Нажми на кнопку чтобы перейти в бот тех поддержки.</b>'
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Перейти", url="https://t.me/serverinvestsupp_bot", style="primary")]]
    )
    await message.answer(text, reply_markup=keyboard)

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
    text = f'<tg-emoji emoji-id="{E_CARD}">💳</tg-emoji> <b>Пополнение картой или через СБП</b>\n\nМинимум: 100 ₽\n\nНапишите сумму пополнения в рублях.'
    await callback.message.answer(text)
    payment_data[callback.from_user.id] = "card"
    await callback.answer()

@dp.callback_query(F.data == "pay_crypto")
async def pay_crypto_choice(callback: types.CallbackQuery):
    text = f'<tg-emoji emoji-id="{E_DOLLAR}">💵</tg-emoji> <b>Пополнение через USDT</b>\n\nКурс: 1 USDT ≈ (актуальный курс)\nМинимум: 100₽\n\nВведите сумму от 100₽'
    await callback.message.answer(text)
    payment_data[callback.from_user.id] = "crypto"
    await callback.answer()

@dp.message(F.text & ~F.text.startswith('/') & (F.from_user.id != ADMIN_ID))
async def handle_text_input(message: Message):
    if waiting_for_promo.get(message.from_user.id):
        promo_code = message.text.strip().upper()
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(f"{WORKER_URL}/api/promo/activate", json={"code": promo_code}) as resp:
                    data = await resp.json()
                    if resp.status == 200 and data.get("ok"):
                        await message.answer(f'✅ <b>Промокод активирован!</b>\nВам начислено: <b>+{data.get("amount", 0)} ₽</b>')
                    else:
                        await message.answer(f"❌ {data.get('error', 'Неверный код.')}")
            except Exception:
                await message.answer("❌ Ошибка сервера.")
        del waiting_for_promo[message.from_user.id]
        return

    method = payment_data.get(message.from_user.id)
    if method:
        try:
            amount = float(message.text)
            if amount < 100:
                await message.answer("❌ Минимальная сумма — 100 ₽.")
                return
            async with aiohttp.ClientSession() as session:
                api_url = f"{WORKER_URL}/api/payments/{'cispay' if method == 'card' else 'crypto'}/create"
                async with session.post(api_url, json={"amount": amount}) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        pay_url = data.get("payment_url") or data.get("payUrl")
                        if not pay_url:
                            await message.answer("❌ Ошибка: API не вернул ссылку.")
                            return
                        text = f'<tg-emoji emoji-id="{E_CARD if method == "card" else E_MONEY}">💳</tg-emoji> <b>Счёт на {amount:.2f} ₽ создан</b>'
                        keyboard = InlineKeyboardMarkup(
                            inline_keyboard=[[InlineKeyboardButton(text=f"Оплатить {amount:.0f}₽", url=pay_url, style="primary")]]
                        )
                        await message.answer(text, reply_markup=keyboard)
                        del payment_data[message.from_user.id]
                    else:
                        await message.answer("❌ Ошибка при создании счёта.")
        except ValueError:
            await message.answer("❌ Введите число.")
        return

# ═══════════════════════════════════════════════════════════
# АДМИН ПАНЕЛЬ И РАССЫЛКА (С КНОПКАМИ)
# ═══════════════════════════════════════════════════════════
@dp.message(Command("admin"))
async def admin_cmd(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📢 Сделать рассылку", callback_data="start_broadcast")]]
    )
    await message.answer("<b>👑 Админ-панель</b>\n\nВыберите действие:", reply_markup=keyboard)

@dp.callback_query(F.data == "start_broadcast", F.from_user.id == ADMIN_ID)
async def prepare_broadcast(callback: types.CallbackQuery):
    waiting_for_broadcast[callback.from_user.id] = True
    await callback.message.answer("Отправьте сообщение для рассылки (текст, фото или видео).\nДля отмены: /cancel")
    await callback.answer()

# Обработка сообщения админа для рассылки
@dp.message(F.from_user.id == ADMIN_ID)
async def handle_admin_message(message: Message):
    if not waiting_for_broadcast.get(message.from_user.id):
        return

    if message.text == "/cancel":
        waiting_for_broadcast.pop(message.from_user.id, None)
        broadcast_keyboards.pop(message.from_user.id, None)
        await message.answer("❌ Отменено.")
        return

    # Сохраняем ID сообщения для рассылки
    waiting_for_broadcast[message.from_user.id] = message.message_id
    
    # Показываем меню управления
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Отправить всем", callback_data="confirm_broadcast")],
            [InlineKeyboardButton(text="➕ Добавить кнопки", callback_data="add_buttons")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_broadcast")]
        ]
    )
    await message.answer("✅ Сообщение сохранено!\nВы можете добавить кнопки или сразу отправить.", reply_markup=kb)

@dp.callback_query(F.data == "add_buttons", F.from_user.id == ADMIN_ID)
async def ask_buttons(callback: types.CallbackQuery):
    await callback.message.answer(
        "Отправьте кнопки в формате (каждая с новой строки):\n"
        "<code>Текст | https://ссылка</code>\n\n"
        "Пример:\n"
        "<code>Купить | https://server-invest.ru\nПоддержка | https://t.me/serverinvestsupp_bot</code>\n\n"
        "Для отмены: /cancel"
    )
    await callback.answer()

# Обработка ввода кнопок
@dp.message(F.text & F.text.contains("|") & (F.from_user.id == ADMIN_ID))
async def process_buttons_input(message: Message):
    # Проверяем, ждет ли бот ввода кнопок (если есть сохраненное сообщение)
    if not waiting_for_broadcast.get(message.from_user.id):
        return
    
    if message.text == "/cancel":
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

        # Сохраняем клавиатуру
        broadcast_keyboards[message.from_user.id] = InlineKeyboardMarkup(inline_keyboard=keyboard)
        
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🚀 Отправить всем", callback_data="confirm_broadcast")],
                [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_broadcast")]
            ]
        )
        await message.answer(f"✅ Добавлено {len(keyboard)} кнопок!\nНажмите 'Отправить всем'.", reply_markup=kb)
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")

@dp.callback_query(F.data == "confirm_broadcast", F.from_user.id == ADMIN_ID)
async def do_broadcast(callback: types.CallbackQuery):
    msg_id = waiting_for_broadcast.get(callback.from_user.id)
    keyboard = broadcast_keyboards.get(callback.from_user.id, None)
    
    if not msg_id or isinstance(msg_id, bool):
        await callback.message.answer("❌ Ошибка: сообщение не найдено.")
        return

    # Получаем юзеров из Cloudflare
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{WORKER_URL}/api/admin/all_users") as resp:
                if resp.status != 200:
                    await callback.message.answer("❌ Ошибка получения базы.")
                    return
                data = await resp.json()
                users = data.get("users", [])
    except Exception:
        await callback.message.answer("❌ Ошибка сети.")
        return

    if not users:
        await callback.message.answer("❌ В базе Cloudflare нет пользователей.")
        return

    await callback.message.answer(f"🚀 Рассылка для {len(users)} пользователей...")
    success, failed = 0, 0
    for chat_id in users:
        try:
            await bot.copy_message(
                chat_id=chat_id, 
                from_chat_id=callback.from_user.id, 
                message_id=msg_id,
                reply_markup=keyboard
            )
            success += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1
            
    await callback.message.answer(f"✅ Рассылка завершена.\nУспешно: {success}\nОшибок: {failed}")
    
    # Очистка
    waiting_for_broadcast.pop(callback.from_user.id, None)
    broadcast_keyboards.pop(callback.from_user.id, None)

@dp.callback_query(F.data == "cancel_broadcast", F.from_user.id == ADMIN_ID)
async def cancel_broadcast(callback: types.CallbackQuery):
    waiting_for_broadcast.pop(callback.from_user.id, None)
    broadcast_keyboards.pop(callback.from_user.id, None)
    await callback.message.answer("❌ Рассылка отменена.")
    await callback.answer()

async def main():
    print("Основной бот запущен (с кнопками рассылки)!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())