import os
import asyncio
import sqlite3
import random
from aiogram import Bot, Dispatcher, F, types
from aiogram.enums import ParseMode
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton
)
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

class StoryForm(StatesGroup):
    writing = State()

motivations = [
    "🧠 Ты не обязан проигрывать сегодня.",
    "💪 Один день без игры — уже победа.",
    "🛑 Остановиться — это не проигрыш, это выбор.",
    "🔥 Каждый раз, когда ты удержался — ты стал сильнее.",
    "🎯 Сделай паузу. Не сегодня."
]

goals = [
    "🧍 Просто не заходить на сайт сегодня.",
    "🏃 Прогуляться 30 минут вместо автоспина.",
    "📞 Позвонить другу. Вместо того чтобы проиграть — поговори.",
    "📘 Посмотри фильм, который давно откладывал.",
    "💧 Поставь цель прожить день без пополнений. Это реально."
]

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN, session=AiohttpSession(), parse_mode=ParseMode.HTML)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, active INTEGER DEFAULT 1)")
conn.commit()

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🧠 Хочу удержаться")],
        [KeyboardButton(text="✍️ Рассказать, как всё было")],
        [KeyboardButton(text="🎯 Цель на сегодня")],
        [KeyboardButton(text="ℹ️ О боте")]
    ],
    resize_keyboard=True
)

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (message.from_user.id,))
    conn.commit()
    await message.answer(
    "🎰 Привет! Ты не один. Этот бот — для тех, кто устал проигрывать.\n\n"
    "Здесь ты можешь:\n"
    "— Получить поддержку\n"
    "— Рассказать, как всё было\n"
    "— Поставить себе цель на день\n"
    "— Узнать, что делает этот бот",
    reply_markup=main_kb
)


@dp.message(F.text == "🧠 Хочу удержаться")
async def motivation(message: types.Message):
    await message.answer(random.choice(motivations))

@dp.message(F.text == "🎯 Цель на сегодня")
async def goal(message: types.Message):
    await message.answer(f"🎯 Твоя цель на сегодня: {random.choice(goals)}")

@dp.message(F.text == "✍️ Рассказать, как всё было")
async def story_entry(message: types.Message, state: FSMContext):
    await message.answer("✍️ Напиши свою историю. Что ты чувствовал? Как всё началось?")
    await state.set_state(StoryForm.writing)

@dp.message(StoryForm.writing)
async def story_received(message: types.Message, state: FSMContext):
    await message.answer("🙏 Спасибо, что поделился. Это уже шаг. Держись. Ты не один.")
    await state.clear()

@dp.message(F.text == "ℹ️ О боте")
async def about(message: types.Message):
    await message.answer("ℹ️ Этот бот создан, чтобы поддержать тебя, если ты устал от проигрышей в азартных играх. "
                         "Здесь ты можешь получить мотивацию, зафиксировать цель и просто выговориться. "
                         "Ты не один.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
