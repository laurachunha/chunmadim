# bot/keyboards/admin.py

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from bot.templates.messages import localization, Locale

def get_admin_panel_keyboard() -> ReplyKeyboardMarkup:
    """
    Создает главную клавиатуру администратора.
    Тексты кнопок берутся из файла локализации.
    """
    builder = ReplyKeyboardBuilder()
    
    # Используем localization.get_message для получения текста кнопок
    builder.row(
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_stats_button")),
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_search_order_button")),
        width=2
    )
    builder.row(
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_today_orders_button")),
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_date_orders_button")),
        width=2
    )
    builder.row(
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_broadcast_button")),
        KeyboardButton(text=localization.get_message(Locale.RU, "admin_settings_button")),
        width=2
    )
    builder.row(KeyboardButton(text=localization.get_message(Locale.RU, "admin_finances_button")))
    
    return builder.as_markup(resize_keyboard=True)


def get_file_approval_keyboard(order_id: str) -> InlineKeyboardMarkup:
    """
    Создает инлайн-клавиатуру для админа 'Принять/Отклонить' файл от исполнителя.
    """
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=localization.get_message(Locale.RU, "admin_send_to_client_button"),
                callback_data=f"send_to_client:{order_id}"
            ),
            InlineKeyboardButton(
                text=localization.get_message(Locale.RU, "admin_reject_file_button"),
                callback_data=f"reject_file:{order_id}"
            )
        ]
    ])

# Экземпляр клавиатуры для импорта в другие модули
admin_panel_keyboard = get_admin_panel_keyboard()