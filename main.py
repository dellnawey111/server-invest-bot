import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

EMOJI_SHIELD = "5197288647275071607"
EMOJI_EYE = "5341463415137263205"
EMOJI_LIKE = "5361643400581907583"
EMOJI_QUESTION = "5312365458383474419"

@dp.message(CommandStart())
async def start_command(message: types.Message):
    text = (
        '<tg-emoji emoji-id="' + EMOJI_SHIELD + '">🛡</tg-emoji> <b>Welcome to Server Invest</b>\n\n'
        '<tg-emoji emoji-id="' + EMOJI_EYE + '">👁‍🗨</tg-emoji> <b>Платформа аренды вычислительных мощностей с ежедневным доходом.</b>'
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Open the App", web_app=types.WebAppInfo(url="https://server-invest.ru"), icon_custom_emoji_id=EMOJI_LIKE)],
        [InlineKeyboardButton(text="Support", url="https://t.me/ServerInvestSupport", icon_custom_emoji_id=EMOJI_QUESTION)]
    ])
    
    await message.answer(text=text, reply_markup=kb)

async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
