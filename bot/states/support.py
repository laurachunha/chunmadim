# bot/states/support.py

from aiogram.fsm.state import StatesGroup, State

class SupportState(StatesGroup):
    """Состояния для диалога с техподдержкой."""
    waiting_for_question = State()