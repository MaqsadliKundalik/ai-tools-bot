from aiogram import Router
from message.deepseek.chat_with_ai import router as deepseek_router

router = Router()
router.include_router(deepseek_router)