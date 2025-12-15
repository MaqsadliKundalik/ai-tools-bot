from aiogram import Router
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from utils.r_client import RClient
from utils.language_chatbots.chat_aies import deepseak_chat
from aiogram.utils.chat_action import ChatActionSender
from asyncio import to_thread

router = Router()

@router.message()
async def f(message: Message, state: FSMContext):
    client = RClient().client
    msg = message.text
    state_data = await state.get_data()

    conversation_history = state_data.get("conversation_history", [])
    
    # Javob va takliflarni olish (async qilib)
    async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action="typing"):
        response, updated_history, suggestions = await to_thread(
            deepseak_chat, client, msg, conversation_history
        )
        
        # State yangilash   
        await state.update_data(conversation_history=updated_history)
        
        # InlineKeyboard yaratish
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"💡 {suggestions[0]}", callback_data=f"suggest:{suggestions[0]}")],
            [InlineKeyboardButton(text=f"💡 {suggestions[1]}", callback_data=f"suggest:{suggestions[1]}")],
            [InlineKeyboardButton(text=f"💡 {suggestions[2]}", callback_data=f"suggest:{suggestions[2]}")]
        ])
        
        await message.answer(response, reply_markup=keyboard)

@router.callback_query(lambda c: c.data.startswith("suggest:"))
async def process_suggestion(callback: CallbackQuery, state: FSMContext):
    # Tugmadagi matnni olish
    suggestion = callback.data.replace("suggest:", "")
    
    # Tugmalarni o'chirish
    await callback.message.edit_reply_markup(reply_markup=None)
    
    # Foydalanuvchi tanlovini ko'rsatish
    await callback.message.answer(f"👤 {suggestion}")
    
    # Yangi savol sifatida qayta ishlash
    client = RClient().client
    state_data = await state.get_data()
    conversation_history = state_data.get("conversation_history", [])
    
    # Async bilan chaqirish
    async with ChatActionSender(bot=callback.message.bot, chat_id=callback.message.chat.id, action="typing"):
        response, updated_history, new_suggestions = await to_thread(
            deepseak_chat, client, suggestion, conversation_history
        )
    
    await state.update_data(conversation_history=updated_history)
    
    # Yangi takliflar bilan keyboard
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💡 {new_suggestions[0]}", callback_data=f"suggest:{new_suggestions[0]}")],
        [InlineKeyboardButton(text=f"💡 {new_suggestions[1]}", callback_data=f"suggest:{new_suggestions[1]}")],
        [InlineKeyboardButton(text=f"💡 {new_suggestions[2]}", callback_data=f"suggest:{new_suggestions[2]}")]
    ])
    
    await callback.message.answer(response, reply_markup=keyboard)
    await callback.answer()   
