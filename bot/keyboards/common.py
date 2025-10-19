# bot/keyboards/common.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Импортируем наш централизованный объект с текстами
from bot.templates.messages import localization, Locale

def language_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для выбора языка."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇺🇿 O‘zbek"), KeyboardButton(text="🇷🇺 Русский")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def main_menu_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Создает главное меню, получая текст кнопок из локализации."""
    lang_code = Locale(lang)
    
    # Получаем тексты для всех кнопок из messages.py
    order_btn = KeyboardButton(text=localization.get_message(lang_code, "order_button"))
    my_orders_btn = KeyboardButton(text=localization.get_message(lang_code, "my_orders_button"))
    ask_question_btn = KeyboardButton(text=localization.get_message(lang_code, "ask_question_button"))
    faq_btn = KeyboardButton(text=localization.get_message(lang_code, "faq_button"))
    about_us_btn = KeyboardButton(text=localization.get_message(lang_code, "about_us_button"))
    
    return ReplyKeyboardMarkup(
        keyboard=[
            [order_btn, my_orders_btn],
            [ask_question_btn],
            [faq_btn, about_us_btn],
        ],
        resize_keyboard=True
    )

def about_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Создает меню для раздела "О нас" с кнопкой техподдержки."""
    lang_code = Locale(lang)
    
    support_btn = KeyboardButton(text=localization.get_message(lang_code, "support_button"))
    price_btn = KeyboardButton(text=localization.get_message(lang_code, "price_button"))
    back_btn = KeyboardButton(text=localization.get_message(lang_code, "back_button"))
    
    return ReplyKeyboardMarkup(
        keyboard=[
            [support_btn],
            [price_btn],
            [back_btn]
        ],
        resize_keyboard=True
    )

def back_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Создает клавиатуру с единственной кнопкой "Назад"."""
    lang_code = Locale(lang)
    back_btn = KeyboardButton(text=localization.get_message(lang_code, "back_button"))
    
    return ReplyKeyboardMarkup(
        keyboard=[[back_btn]],
        resize_keyboard=True
    )
