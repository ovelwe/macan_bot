import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import start, horoscope_test, question_test

async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(start.router)
    dp.include_router(horoscope_test.router)
    dp.include_router(question_test.router)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
