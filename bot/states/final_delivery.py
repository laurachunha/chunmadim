from aiogram.fsm.state import StatesGroup, State

class FinalDelivery(StatesGroup):
    waiting_for_file = State()
    waiting_for_comment = State()
