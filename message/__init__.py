from aiogram import Router
from message.deepseek import router as deepseek_router

router = Router()
router.include_router(deepseek_router)