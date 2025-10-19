from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_menu = ReplyKeyboardMarkup(
    resize_keyboard=True,
    keyboard=[
        [KeyboardButton(text="📋 Мои заказы")],
        [KeyboardButton(text="📋 Оформить заказ")],
        [KeyboardButton(text="ℹ️ О нас"), KeyboardButton(text="❓ Частые вопросы")]
    ]
)
