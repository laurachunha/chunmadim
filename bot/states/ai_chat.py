# bot/states/ai_chat.py

from aiogram.fsm.state import StatesGroup, State

class AIChatState(StatesGroup):
    in_conversation = State()