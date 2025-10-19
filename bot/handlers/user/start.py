# bot/handlers/user/start.py

import asyncio
import logging
from aiogram import F, Router, Bot
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from aiogram.types import (Message, ReplyKeyboardMarkup, KeyboardButton,
                           InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery)
from aiogram.exceptions import TelegramBadRequest

# --- Импорты вашего проекта ---
from bot.config.settings import settings
from bot.handlers.admin.admin_panel import admin_panel_keyboard
from bot.keyboards.common import (about_keyboard, language_keyboard, main_menu_keyboard)
from bot.services.gsheet import gsheet_service
from bot.states.language import LanguageState
from bot.states.support import SupportState
from bot.templates.messages import Locale, localization
from bot.utils.helpers import AuthUtils

logger = logging.getLogger(__name__)
router = Router()


async def save_user_in_background(user):
    """Сохраняет пользователя в Google Sheets в фоновом режиме."""
    await gsheet_service.add_user_if_not_exists(
        user_id=user.id,
        username=user.username or "скрыт",
        first_name=user.first_name
    )

@router.message(F.text == "/start")
async def start_handler(message: Message, state: FSMContext):
    """
    Обрабатывает /start, мгновенно отвечает и сохраняет юзера в фоне.
    """
    await state.clear()
    user = message.from_user

    if AuthUtils.is_admin(user.id):
        await message.answer(
            localization.get_message(Locale.RU, "admin_panel_welcome"),
            reply_markup=admin_panel_keyboard
        )
    else:
        await state.set_state(LanguageState.choosing_language)
        await message.answer(
            "🇺🇿 Iltimos, tilni tanlang:\n🇷🇺 Пожалуйста, выберите язык:",
            reply_markup=language_keyboard()
        )
    
    asyncio.create_task(save_user_in_background(user))


@router.message(LanguageState.choosing_language)
async def choose_language(message: Message, state: FSMContext):
    """После выбора языка предлагает подписаться на канал."""
    lang_code = None
    if "🇺🇿" in message.text: lang_code = Locale.UZ
    elif "🇷🇺" in message.text: lang_code = Locale.RU
    else:
        await message.answer("❗ Пожалуйста, выберите язык с помощью кнопок ниже.")
        return

    await state.update_data(language=lang_code.value)
    await state.set_state(LanguageState.waiting_for_subscription_check)
    
    subscribe_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=localization.get_message(lang_code, "subscribe_button"), url=f"https://t.me/{settings.CHANNEL_ID.replace('@', '')}")],
        [InlineKeyboardButton(text=localization.get_message(lang_code, "check_subscription_button"), callback_data="check_subscription")]
    ])
    
    await message.answer(
        localization.get_message(lang_code, "subscribe_prompt"),
        reply_markup=subscribe_keyboard
    )
    
    asyncio.create_task(gsheet_service.update_user_language(message.from_user.id, lang_code.value))


@router.callback_query(F.data == "check_subscription")
async def check_subscription_handler(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Проверяет, подписан ли пользователь на канал."""
    user_id = callback.from_user.id
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))

    try:
        member = await bot.get_chat_member(chat_id=settings.CHANNEL_ID, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            await callback.message.delete()
            await state.set_state(None)
            await callback.message.answer(
                localization.get_message(lang_code, "main_menu"),
                reply_markup=main_menu_keyboard(lang_code.value)
            )
            await callback.answer()
        else:
            await callback.answer(localization.get_message(lang_code, "not_subscribed_alert"), show_alert=True)
    except Exception as e:
        logger.error(f"Ошибка проверки подписки: {e}")
        await callback.answer("Произошла ошибка. Убедитесь, что бот является админом канала.", show_alert=True)


# --- Обработчики кнопок главного меню ---

@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "about_us_button"),
    localization.get_message(Locale.UZ, "about_us_button")
])
async def about_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    text = localization.get_message(lang_code, "about_us")
    await message.answer(text, reply_markup=about_keyboard(lang_code.value), parse_mode="HTML")


@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "price_button"),
    localization.get_message(Locale.UZ, "price_button")
])
async def price_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    text = localization.get_message(lang_code, "price_list")
    
    prices = await gsheet_service.get_all_prices(lang=lang_code.value)
    if prices:
        price_items = [f"• {service}: <b>{price}</b>" for service, price in prices.items()]
        text += "\n\n" + "\n".join(price_items)
    
    await message.answer(text, parse_mode="HTML")


# <<< ДОБАВЛЕН НОВЫЙ ОБРАБОТЧИК >>>
@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "faq_button"),
    localization.get_message(Locale.UZ, "faq_button")
])
async def faq_handler(message: Message, state: FSMContext):
    """Отправляет пользователю текст с часто задаваемыми вопросами."""
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    
    text = localization.get_message(lang_code, "faq_text")
    
    await message.answer(text, parse_mode="HTML")


@router.message(
    lambda msg: msg.text in [
        localization.get_message(Locale.RU, "back_button"),
        localization.get_message(Locale.UZ, "back_button")
    ],
    lambda msg: not AuthUtils.is_admin(msg.from_user.id),
    StateFilter(None)
)
async def back_to_main_menu_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    text = localization.get_message(lang_code, "main_menu")
    await message.answer(text, reply_markup=main_menu_keyboard(lang_code.value))


# --- Обработчики техподдержки ---
@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "support_button"),
    localization.get_message(Locale.UZ, "support_button")
])
async def handle_support_button(message: Message, state: FSMContext):
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    await state.set_state(SupportState.waiting_for_question)
    await message.answer(
        localization.get_message(lang_code, "ask_support_question"),
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text=localization.get_message(lang_code, "cancel_button"))]],
            resize_keyboard=True
        )
    )

@router.message(SupportState.waiting_for_question, F.text)
async def process_support_question(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    if message.text == localization.get_message(lang_code, "cancel_button"):
        await state.set_state(None)
        await message.answer(
            localization.get_message(lang_code, "main_menu"),
            reply_markup=main_menu_keyboard(lang_code.value)
        )
        return
    user_info = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"
    text_for_admin = localization.get_message(
        Locale.RU, "admin_support_notification",
        user_info=user_info, user_id=message.from_user.id, question=message.text
    )
    for admin_id in settings.ADMIN_IDS:
        try:
            await bot.send_message(admin_id, text_for_admin, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Не удалось отправить обращение в ТП админу {admin_id}: {e}")
    await message.answer(
        localization.get_message(lang_code, "support_question_sent"),
        reply_markup=main_menu_keyboard(lang_code.value)
    )
    await state.set_state(None)