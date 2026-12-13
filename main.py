import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Берем токен из настроек Railway
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Инициализация бота
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# ═══════════════════════════════════════════════════════════
# ID ПРЕМИУМ-ЭМОДЗИ (обновленные)
# ═══════════════════════════════════════════════════════════
EMOJI_SHIELD = "5197288647275071607"   # 🛡
EMOJI_EYE = "5341463415137263205"      # 👁‍🗨
EMOJI_STORE = "5983399041197675256"    # 🏪 (для Open the App)
EMOJI_PEN = "5985774024968379294"      # 🖊 (для Support)

@dp.message(CommandStart())
async def start_command(message: types.Message):
    # 1. Текст с премиум-эмодзи
    caption_text = (
        f'<tg-emoji emoji-id="{EMOJI_SHIELD}">🛡</tg-emoji> <b>Welcome to Server Invest</b>\n\n'
        f'<tg-emoji emoji-id="{EMOJI_EYE}">👁‍🗨</tg-emoji> <b>Платформа аренды вычислительных мощностей с ежедневным доходом.</b>'
    )

    # 2. Клавиатура с синими кнопками (style="primary") и премиум-эмодзи
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Open the App",
                    web_app=types.WebAppInfo(url="https://server-invest.ru"),
                    icon_custom_emoji_id=EMOJI_STORE,
                    style="primary"  # Делает кнопку синей
                )
            ],
            [
                InlineKeyboardButton(
                    text="Support",
                    url="https://t.me/ServerInvestSupp_bot", # Замените, если ссылка другая
                    icon_custom_emoji_id=EMOJI_PEN,
                    style="primary"  # Делает кнопку синей
                )
            ]
        ]
    )

    # 3. Отправка сообщения с картинкой
    # Убедитесь, что файл logo.jpg загружен в репозиторий рядом с main.py
    try:
        photo = FSInputFile("logo.jpg")
        await message.answer_photo(
            photo=photo,
            caption=caption_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    except Exception as e:
        # Если картинка не найдена, отправим просто текст, чтобы бот не упал
        print(f"Ошибка загрузки картинки: {e}")
        await message.answer(
            text=caption_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )

async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
