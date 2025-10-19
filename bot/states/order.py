from aiogram.fsm.state import StatesGroup, State
from enum import Enum, auto
from typing import Optional

class OrderStep(Enum):
    """Этапы оформления заказа"""
    TYPE = auto()
    SUBJECT = auto()
    TOPIC = auto()
    LANGUAGE = auto()
    VOLUME = auto()
    DEADLINE = auto()
    ANTIPLAGIAT = auto()
    FILE_UPLOAD = auto()
    COMMENT = auto()
    CLIENT_INFO = auto()
    DIFFICULTY = auto()
    PRICE_CONFIRMATION = auto()
    PAYMENT = auto()

class OrderState(StatesGroup):
    """
    Машина состояний для оформления заказа
    с группировкой по логическим этапам
    """
    # Этап 1: Основные параметры заказа
    type = State()          # Тип работы (курсовая, диплом и т.д.)
    subject = State()       # Предмет/дисциплина
    topic = State()         # Тема работы
    lang_exec = State()     # Язык выполнения
    
    # Этап 2: Технические требования
    volume = State()        # Объем работы
    deadline = State()      # Срок выполнения
    antiplag = State()      # Требования к антиплагиату
    difficulty = State()    # Уровень сложности
    
    # Этап 3: Материалы и комментарии
    file = State()          # Загрузка файлов
    comment = State()       # Дополнительные комментарии
    
    # Этап 4: Контактные данные
    name = State()          # Имя клиента
    phone = State()         # Телефон
    username = State()      # Ник в Telegram
    
    # Этап 5: Финансовые вопросы
    price = State()         # Расчет стоимости
    confirm_order = State() # Подтверждение заказа
    
    # Этап 6: Оплата
    payment_proof = State() # Подтверждение оплаты
    confirm_payment = State() # Финал оформления

    # Дополнительные состояния
    edit_request = State()  # Запрос на редактирование
    cancel_confirmation = State() # Подтверждение отмены

class OrderStateUtils:
    """Утилиты для работы с состояниями заказа"""
    
    @staticmethod
    def get_next_state(current_state: str) -> Optional[State]:
        """Возвращает следующее состояние в процессе оформления"""
        state_flow = [
            'type', 'subject', 'topic', 'lang_exec',
            'volume', 'deadline', 'antiplag', 'difficulty',
            'file', 'comment', 'name', 'phone', 'username',
            'price', 'confirm_order', 'payment_proof', 'confirm_payment'
        ]
        try:
            current_index = state_flow.index(current_state)
            return getattr(OrderState, state_flow[current_index + 1])
        except (ValueError, IndexError):
            return None
    
    @staticmethod
    def get_state_group(state_name: str) -> str:
        """Возвращает группу состояния (для логирования)"""
        state_groups = {
            'type': 'Основные параметры',
            'subject': 'Основные параметры',
            'topic': 'Основные параметры',
            'lang_exec': 'Основные параметры',
            'volume': 'Технические требования',
            'deadline': 'Технические требования',
            'antiplag': 'Технические требования',
            'difficulty': 'Технические требования',
            'file': 'Материалы',
            'comment': 'Материалы',
            'name': 'Контактные данные',
            'phone': 'Контактные данные',
            'username': 'Контактные данные',
            'price': 'Финансы',
            'confirm_order': 'Финансы',
            'payment_proof': 'Оплата',
            'confirm_payment': 'Оплата'
        }
        return state_groups.get(state_name, 'Другое')