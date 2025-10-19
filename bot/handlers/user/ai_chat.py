# bot/handlers/user/ai_chat.py

from aiogram import F, Router, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from bot.states.ai_chat import AIChatState
from bot.services.gemini_service import gemini_service
from bot.templates.messages import localization, Locale
from bot.keyboards.common import main_menu_keyboard

router = Router()

@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "ask_question_button"),
    localization.get_message(Locale.UZ, "ask_question_button")
])
async def start_ai_chat(message: Message, state: FSMContext):
    """Начинает сессию чата с AI."""
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))

    # Создаем новый объект чата для этого пользователя
    chat_session = await gemini_service.start_chat()
    await state.update_data(chat_session=chat_session)
    await state.set_state(AIChatState.in_conversation)

    stop_chat_keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=localization.get_message(lang_code, "ai_chat_stop_button"))]],
        resize_keyboard=True
    )
    await message.answer(localization.get_message(lang_code, "ai_chat_welcome"), reply_markup=stop_chat_keyboard)

@router.message(AIChatState.in_conversation, F.text)
async def handle_ai_question(message: Message, state: FSMContext):
    """Обрабатывает сообщение пользователя в режиме чата с AI."""
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    chat_session = data.get("chat_session")

    # Проверяем, не нажал ли пользователь кнопку "Завершить чат"
    if message.text == localization.get_message(lang_code, "ai_chat_stop_button"):
        await state.set_state(None)
        await message.answer(localization.get_message(lang_code, "ai_chat_stopped"), reply_markup=main_menu_keyboard(lang_code.value))
        return

    # Показываем сообщение "Думаю..."
    processing_msg = await message.answer(localization.get_message(lang_code, "ai_chat_processing"))

    # Получаем ответ от AI
    response = await gemini_service.generate_response(chat_session, message.text)
    
    # Обновляем сессию в состоянии
    await state.update_data(chat_session=chat_session)

    # Отправляем ответ пользователю
    await processing_msg.delete()
    await message.answer(response)