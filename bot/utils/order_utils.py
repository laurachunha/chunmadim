import re
from typing import Optional
from datetime import datetime

def extract_order_id(text: str, pattern: str = None) -> Optional[str]:
    """
    Извлекает ID заказа из текста по заданному шаблону или стандартному формату.
    
    Args:
        text (str): Текст для поиска ID заказа.
        pattern (str, optional): Кастомный regex-шаблон для поиска. 
                                 По умолчанию r'ORD-\d{8}-\d{3}'.
    
    Returns:
        Optional[str]: Найденный ID заказа или None, если не найден.
        
    Examples:
        >>> extract_order_id("Заказ ORD-20231225-001 готов")
        'ORD-20231225-001'
        
        >>> extract_order_id("Нет ID заказа здесь")
        None
    """
    try:
        if not isinstance(text, str):
            # Лучше просто вернуть None или логировать, чем выбрасывать исключение,
            # если неверный тип данных является ожидаемым поведением.
            return None
            
        # Устанавливаем шаблон по умолчанию, если он не предоставлен
        regex_pattern = pattern or r'ORD-\d{8}-\d{3}'
        compiled_pattern = re.compile(regex_pattern)
        
        # Ищем совпадение в тексте
        match = compiled_pattern.search(text.strip())
        
        if not match:
            return None
            
        order_id = match.group(0)
        
        # Валидация даты в ID заказа (только для стандартного формата)
        if not pattern:
            date_part = order_id[4:12]
            try:
                # Проверяем, является ли часть строки корректной датой
                datetime.strptime(date_part, "%Y%m%d")
            except ValueError:
                # Если дата некорректна, считаем ID невалидным
                return None
                
        return order_id
        
    except Exception:
        # Логирование ошибки можно добавить здесь
        # import logging
        # logging.error(f"Error extracting order ID: {e}")
        return None