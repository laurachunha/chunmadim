from aiogram.fsm.state import State, StatesGroup

class LanguageState(StatesGroup):
    choosing_language = State()
    waiting_for_subscription_check = State()

