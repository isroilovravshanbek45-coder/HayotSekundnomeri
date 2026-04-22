import asyncio
from os import getenv
from dotenv import load_dotenv
from datetime import datetime
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

load_dotenv()

TOKEN =getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()


class UserState(StatesGroup):
    waiting_for_birthdate = State()


# Foydalanuvchi kiritishi mumkin bo'lgan ehtimoliy sana formatlari
SUPPORTED_FORMATS = [
    "%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%m/%d/%Y", "%d-%m-%Y"
]


# Kiritilgan matnni sanaga aylantiruvchi yordamchi funksiya
def parse_date(date_string):
    for fmt in SUPPORTED_FORMATS:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    raise ValueError("Invalid date format")


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await message.answer(
        "Salom! 👋 Qancha vaqt yashaganingizni bilish uchun tug'ilgan sanangizni kiriting.\n\nMisol uchun: 2010-04-08, 08/04/2010 yoki 08.04.2010 🗓")
    await state.set_state(UserState.waiting_for_birthdate)


@dp.message(UserState.waiting_for_birthdate)
async def process_birthdate(message: Message, state: FSMContext):
    try:
        # Sanani tekshirib, to'g'ri formatni ajratib olamiz
        birth_date = parse_date(message.text)

        await state.update_data(birth_date=birth_date.isoformat())

        # Inline tugmalarni 2x2 formatda joylashtiramiz va emojilar qo'shamiz
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="⏱ Sekund", callback_data="calc_seconds"),
                InlineKeyboardButton(text="☀️ Kun", callback_data="calc_days")
            ],
            [
                InlineKeyboardButton(text="📆 Hafta", callback_data="calc_weeks"),
                InlineKeyboardButton(text="🌙 Oy", callback_data="calc_months")
            ]
        ])

        await message.answer(
            "Zo'r! 🎉 Endi qaysi vaqt o'lchovida hisoblashni xohlaysiz? Quyidagilardan birini tanlang 👇",
            reply_markup=keyboard)

    except ValueError:
        await message.answer(
            "Kechirasiz, sanani tushuna olmadim 😔.\nIltimos, quyidagi ko'rinishlardan birida kiriting:\n\n2010-04-08\n08/04/2010\n08.04.2010")


@dp.callback_query(F.data.startswith("calc_"))
async def calculate_life_time(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    birth_date_str = data.get("birth_date")

    if not birth_date_str:
        await callback.answer("Ma'lumot topilmadi 🔄. Iltimos botni /start orqali qayta ishga tushiring.",
                              show_alert=True)
        return

    birth_date = datetime.fromisoformat(birth_date_str)
    now = datetime.now()
    delta = now - birth_date
    calc_type = callback.data.split("_")[1]

    if calc_type == "seconds":
        result = int(delta.total_seconds())
        formatted_result = f"{result:,}".replace(",", " ")
        text = f"⏳ Siz shu kungacha jami <b>{formatted_result}</b> sekund yashagansiz! Ajoyib raqam! 🚀"

    elif calc_type == "days":
        result = delta.days
        formatted_result = f"{result:,}".replace(",", " ")
        text = f"☀️ Siz shu kungacha jami <b>{formatted_result}</b> kun yashagansiz! Har bir kuningiz mazmunli o'tsin! ✨"

    elif calc_type == "weeks":
        result = delta.days // 7
        formatted_result = f"{result:,}".replace(",", " ")
        text = f"📆 Siz shu kungacha jami <b>{formatted_result}</b> hafta yashagansiz! Vaqt tez o'tyapti-a? 😅"

    elif calc_type == "months":
        result = (now.year - birth_date.year) * 12 + now.month - birth_date.month
        formatted_result = f"{result:,}".replace(",", " ")
        text = f"🌙 Siz shu kungacha jami <b>{formatted_result}</b> oy yashagansiz! Umringiz uzoq bo'lsin! 🤲"

    await callback.message.edit_text(text, parse_mode="HTML")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())