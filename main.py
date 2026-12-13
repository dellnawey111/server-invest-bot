import asyncio
import os
import httpx
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Токены
BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPPORT_BOT_TOKEN = "9052912684:AAFmhprEWgYJ3M0LlHd4r6lcZHN-g5TGTPE" # <--- ВАЖНО

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

@dp.message(CommandStart())
async def start_command(message: types.Message):
    # 1. Отправляем запрос боту поддержки, чтобы он записал пользователя в базу
    try:
        async with httpx.AsyncClient() as client:
            # Имитируем, что пользователь нажал /start у бота поддержки
            # Это нужно, чтобы база поддержки пополнилась
            url = f"https://api.telegram.org/bot{SUPPORT_BOT_TOKEN}/sendMessage"
            await client.post(url, json={
                "chat_id": message.chat.id,
                "text": "sync"
            })
    except Exception as e:
        print(f"Не удалось синхронизировать с поддержкой: {e}")

    # 2. Отправляем приветствие
    text = (
        '🛡<b>Welcome to Server Invest</b>\n\n'
        '👁‍🗨<b>Платформа аренды вычислительных мощностей с ежедневным доходом.</b>'
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Open the App", 
            web_app=types.WebAppInfo(url="https://server-invest.ru"), 
            icon_custom_emoji_id="5983399041197675256", # 🏪
            style="primary"
        )],
        [InlineKeyboardButton(
            text="Support", 
            url="https://t.me/serverinvestsupp_bot", 
            icon_custom_emoji_id="5985774024968379294", # 🖊
            style="primary"
        )]
    ])
    
    await message.answer(text=text, reply_markup=kb)

async def main():
    print("Основной бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())