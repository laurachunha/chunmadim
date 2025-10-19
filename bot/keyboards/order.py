# bot/keyboards/order.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
# Импортируем наш централизованный объект с текстами
from bot.templates.messages import localization, Locale

def type_of_work_keyboard(lang: str):
    """Клавиатура для выбора типа работы."""
    lang_code = Locale(lang)
    if lang == "uz":
        buttons = [
            KeyboardButton(text="📄 Referat"),
            KeyboardButton(text="📚 Kurs ishi"),
            KeyboardButton(text="🎓 Diplom ishi"),
            KeyboardButton(text="📰 Maqola"),
            KeyboardButton(text="🧾 Boshqa"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    else:
        buttons = [
            KeyboardButton(text="📄 Реферат"),
            KeyboardButton(text="📚 Курсовая"),
            KeyboardButton(text="🎓 Диплом"),
            KeyboardButton(text="📰 Статья"),
            KeyboardButton(text="🧾 Другое"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def language_exec_keyboard(lang: str):
    """Клавиатура для выбора языка выполнения работы."""
    lang_code = Locale(lang)
    if lang == "uz":
        buttons = [
            KeyboardButton(text="🇺🇿 O‘zbekcha"),
            KeyboardButton(text="🇷🇺 Ruscha"),
            KeyboardButton(text="🇬🇧 Inglizcha"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    else:
        buttons = [
            KeyboardButton(text="🇷🇺 Русский"),
            KeyboardButton(text="🇺🇿 Узбекский"),
            KeyboardButton(text="🇬🇧 Английский"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def antiplag_keyboard(lang: str):
    """Клавиатура для выбора необходимости антиплагиата."""
    lang_code = Locale(lang)
    if lang == "uz":
        buttons = [
            KeyboardButton(text="✅ Ha"),
            KeyboardButton(text="❌ Yo'q"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    else:
        buttons = [
            KeyboardButton(text="✅ Да"),
            KeyboardButton(text="❌ Нет"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def difficulty_keyboard(lang: str):
    """Клавиатура для выбора сложности работы."""
    lang_code = Locale(lang)
    if lang == "uz":
        buttons = [
            KeyboardButton(text="🟢 Oson"),
            KeyboardButton(text="🟡 O‘rtacha"),
            KeyboardButton(text="🟠 Qiyin"),
            KeyboardButton(text="🔴 Juda qiyin"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    else:
        buttons = [
            KeyboardButton(text="🟢 Лёгкое"),
            KeyboardButton(text="🟡 Среднее"),
            KeyboardButton(text="🟠 Сложное"),
            KeyboardButton(text="🔴 Очень сложное"),
            KeyboardButton(text=localization.get_message(lang_code, "back_button"))
        ]
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def confirm_order_keyboard(lang: str):
    """Клавиатура для подтверждения или отмены заказа."""
    lang_code = Locale(lang)
    buttons = [
        KeyboardButton(text=localization.get_message(lang_code, "confirm_button")),
        KeyboardButton(text=localization.get_message(lang_code, "cancel_button"))
    ]
    return ReplyKeyboardMarkup(keyboard=[buttons], resize_keyboard=True)


def skip_file_keyboard(lang: str):
    """Клавиатура для пропуска шага загрузки файла."""
    lang_code = Locale(lang)
    buttons = [
        KeyboardButton(text=localization.get_message(lang_code, "skip_button")),
        KeyboardButton(text=localization.get_message(lang_code, "back_button"))
    ]
    return ReplyKeyboardMarkup(keyboard=[buttons], resize_keyboard=True)