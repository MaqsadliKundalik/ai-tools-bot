from aiogram import Bot, Dispatcher
from config import BOT_TOKEN    
from asyncio import run
import message
import logging

dp = Dispatcher()
dp.include_router(message.router)

async def main():
    bot = Bot(token=BOT_TOKEN)  


    await dp.start_polling(bot) 

logging.basicConfig(level=logging.INFO)
run(main())