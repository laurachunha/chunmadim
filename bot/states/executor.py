from aiogram.fsm.state import State, StatesGroup

class ExecutorDeliveryState(StatesGroup):
    awaiting_file = State()
    awaiting_comment = State()
class ExecutorRevisionState(StatesGroup):
    awaiting_revision_file = State()
