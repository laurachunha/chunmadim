# bot/utils/finance_utils.py

from datetime import datetime, date
from typing import List, Dict
from bot.services.gsheet import gsheet_service

def _parse_price(price_str: str) -> int:
    """Безопасно преобразует строку с ценой в число."""
    try:
        cleaned_str = str(price_str).lower().replace("сум", "").replace("so'm", "").replace(" ", "").replace(",", "")
        return int(cleaned_str)
    except (ValueError, TypeError):
        return 0

async def calculate_income_for_period(start_date: date, end_date: date) -> int:
    """Асинхронно рассчитывает доход за указанный период."""
    orders = await gsheet_service.get_all_orders()
    total_income = 0
    
    for order in orders:
        status = str(order.get("Статус оплаты", "")).lower()
        if "одобрено" in status or "готово" in status or "завершил" in status:
            try:
                order_date_str = str(order.get("Дата создания", "")).split(" ")[0]
                order_date = datetime.strptime(order_date_str, "%Y-%m-%d").date()
                if start_date <= order_date <= end_date:
                    total_income += _parse_price(order.get("Сумма"))
            except (ValueError, TypeError):
                continue
    return total_income

async def get_unpaid_orders() -> List[Dict]:
    """Асинхронно возвращает список неоплаченных заказов."""
    orders = await gsheet_service.get_all_orders()
    unpaid = []
    
    for order in orders:
        status = str(order.get("Статус оплаты", "")).lower()
        if "ожидает оплаты" in status:
            unpaid.append(order)
    return unpaid