from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from utils.r_client import RClient
from utils.language_chatbots.chat_aies import deepseak_chat
router = Router()

@router.message()
async def f(message: Message, state: FSMContext):
    client = RClient().client
    msg = message.text
    state_data = await state.get_data()
    conversation_history = state_data.get("conversation_history", [])

    resp = deepseak_chat(client, msg, conversation_history)
    await message.answer(resp[0])   
