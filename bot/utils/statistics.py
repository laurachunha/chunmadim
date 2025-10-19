# bot/utils/statistics.py

from datetime import datetime, timedelta
from bot.services.gsheet import gsheet_service

async def calculate_statistics():
    """
    Асинхронно получает все заказы и рассчитывает по ним статистику.
    """
    orders = await gsheet_service.get_all_orders()
    
    now = datetime.now()
    today = now.date()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    stats = {
        "total_orders": 0, "total_sum": 0, "in_progress": 0,
        "completed": 0, "canceled": 0, "today_count": 0,
        "today_sum": 0, "week_count": 0, "week_sum": 0,
        "month_count": 0, "month_sum": 0,
    }

    if not orders:
        return stats

    for order in orders:
        stats["total_orders"] += 1

        # Обработка суммы
        raw_price = str(order.get("Сумма", "0")).lower().replace("сум", "").replace("so'm", "").replace(" ", "").replace(",", "")
        try:
            price = int(raw_price)
        except (ValueError, TypeError):
            price = 0
        stats["total_sum"] += price

        # Обработка статуса
        status = str(order.get("Статус оплаты", "")).lower()
        if "ожидает" in status or "процессе" in status or "подтверждено" in status:
            stats["in_progress"] += 1
        elif "готово" in status or "завершен" in status:
            stats["completed"] += 1
        elif "отменен" in status or "отклонен" in status:
            stats["canceled"] += 1

        # Обработка даты
        date_str = str(order.get("Дата создания", "")).strip()
        try:
            created_at = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            continue

        if created_at.date() == today:
            stats["today_count"] += 1
            stats["today_sum"] += price
        if created_at >= week_ago:
            stats["week_count"] += 1
            stats["week_sum"] += price
        if created_at >= month_ago:
            stats["month_count"] += 1
            stats["month_sum"] += price

    return stats