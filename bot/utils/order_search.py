# bot/utils/order_search.py

from typing import List, Dict
from bot.services.gsheet import gsheet_service

# <<< ИЗМЕНЕНИЕ: Функция стала асинхронной >>>
async def search_orders(query: str) -> List[Dict]:
    """
    Асинхронно получает все заказы и выполняет поиск по ID, теме, телефону или username.
    """
    # <<< ИЗМЕНЕНИЕ: Добавлен await >>>
    orders = await gsheet_service.get_all_orders()
    query_lower = query.lower().strip()
    results = []

    if not query_lower:
        return results

    for order in orders:
        # Проверяем все возможные поля для поиска
        order_id = str(order.get("ID заказа", "")).lower()
        topic = str(order.get("Тема работы", "")).lower()
        phone = str(order.get("Телефон", "")).lower()
        username = str(order.get("username", "")).lower()
        client_name = str(order.get("Имя клиента", "")).lower()

        if (query_lower in order_id or 
            query_lower in topic or 
            query_lower in phone or 
            query_lower in username or
            query_lower in client_name):
            results.append(order)

    return results