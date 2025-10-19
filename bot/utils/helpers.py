import os
import random
import datetime
import logging
from typing import Dict, List
from dotenv import load_dotenv

# Инициализация логгера
logger = logging.getLogger(__name__)
load_dotenv()

class OrderUtils:
    """
    Класс утилит для работы с заказами, генерации ID и форматирования данных.
    """
    
    @staticmethod
    def generate_order_id(last_number: int = 1) -> str:
        """Генерирует уникальный ID заказа в формате ORD-YYYYMMDD-NNN."""
        today = datetime.datetime.now().strftime("%Y%m%d")
        return f"ORD-{today}-{str(last_number).zfill(3)}"
    
    @staticmethod
    def generate_payment_code(length: int = 6) -> str:
        """Генерирует случайный код для комментария к оплате."""
        chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
        return ''.join(random.choice(chars) for _ in range(length))
    
    @staticmethod
    def format_admin_notification(data: Dict) -> str:
        """Форматирует уведомление о новом заказе для администратора."""
        
        # --- ФИНАЛЬНЫЙ МАЯЧОК ---
        logger.info(f"!!! ВЫЗОВ `format_admin_notification` для заказа #{data.get('order_id')}")
        # --- КОНЕЦ МАЯЧКА ---
        
        return (
            f"📥 <b>Новый платёж на проверку</b>\n"
            f"🧾 Заказ: <b>{data.get('order_id', 'Не указан')}</b>\n"
            f"👤 Клиент: {data.get('name', 'Не указан')}\n"
            f"💰 Сумма: {data.get('price', 'Не указана')} сум\n"
            f"📝 Комментарий к оплате: <b>{data.get('payment_comment', 'Не указан')}</b>\n"
            f"Тип: {data.get('type', 'Не указан')}\n"
            f"Дедлайн: {data.get('deadline', 'Не указан')}\n\n"
            f"🔑 user_id клиента: {data.get('user_id', 'Не указан')}"
        )


class AuthUtils:
    """
    Класс утилит для аутентификации и проверки прав.
    Загружает ID администраторов из файла .env
    """
    _admin_ids: List[int] = []
    
    @classmethod
    def load_admin_ids(cls) -> None:
        """Загружает ID администраторов из переменной окружения ADMIN_IDS."""
        admin_ids_str = os.getenv("ADMIN_IDS", "")
        if admin_ids_str:
            cls._admin_ids = [
                int(admin_id.strip()) 
                for admin_id in admin_ids_str.split(",") 
                if admin_id.strip().isdigit()
            ]
    
    @classmethod
    def is_admin(cls, user_id: int) -> bool:
        """Проверяет, является ли пользователь администратором."""
        if not cls._admin_ids:
            cls.load_admin_ids()
        return user_id in cls._admin_ids

# Инициализация ID администраторов при первом импорте этого файла
AuthUtils.load_admin_ids()