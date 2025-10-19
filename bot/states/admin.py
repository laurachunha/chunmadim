from aiogram.fsm.state import StatesGroup, State
from enum import Enum

class OrderSearchType(Enum):
    """Типы поиска заказов"""
    BY_ID = "по ID заказа"
    BY_DATE = "по дате"
    BY_STATUS = "по статусу"
    BY_EXECUTOR = "по исполнителю"
    BY_CLIENT = "по клиенту"

class OrderSearchState(StatesGroup):
    """Состояния FSM для поиска заказов"""
    waiting_search_type = State()  # Ожидание выбора типа поиска
    waiting_query = State()       # Ожидание ввода поискового запроса
    waiting_date_range = State()  # Ожидание ввода диапазона дат
    waiting_status = State()      # Ожидание выбора статуса
    waiting_confirmation = State()  # Ожидание подтверждения
    
    # Дополнительные состояния для уточнения параметров
    waiting_additional_filter = State()  # Для сложных фильтров
    waiting_sort_method = State()       # Для выбора сортировки
from aiogram.fsm.state import StatesGroup, State

class OrderSearchState(StatesGroup):
    waiting_query = State()

class DateRangeState(StatesGroup):
    start_date = State()
    end_date = State()
class OrderSearchState(StatesGroup):
    """Состояния для поиска заказа по тексту."""
    waiting_query = State()

class DateRangeState(StatesGroup):
    """Состояния для выбора диапазона дат."""
    start_date = State()
    end_date = State()

class RejectFileState(StatesGroup):
    """Состояния для процесса отклонения файла исполнителю."""
    waiting_for_reason = State()
class BroadcastState(StatesGroup):
    waiting_for_message = State()
    waiting_for_confirmation = State()
class SettingsState(StatesGroup):
    waiting_for_payment_details = State()
class AddExecutorState(StatesGroup):
    waiting_for_name = State()
    waiting_for_id = State()
class FinanceDateRangeState(StatesGroup):
    start_date = State()
    end_date = State()