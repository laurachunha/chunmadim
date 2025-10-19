from aiogram.fsm.state import State, StatesGroup

class RevisionState(StatesGroup):
    waiting_for_comment = State()