# bot/handlers/admin/settings.py

import logging
from aiogram import F, Router, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import (Message, ReplyKeyboardMarkup, KeyboardButton, 
                           InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery)

from bot.templates.messages import localization, Locale
from bot.states.admin import SettingsState, AddExecutorState
from bot.services.config_service import config_service
from bot.services.executor_service import executor_service
from bot.utils.helpers import AuthUtils
from bot.handlers.admin.admin_panel import admin_panel_keyboard

logger = logging.getLogger(__name__)
router = Router()

# --- Клавиатуры ---
settings_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=localization.get_message(Locale.RU, "payment_details_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "executors_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "notifications_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "back_button"))] # Эта кнопка ведет в главную админ-панель
    ],
    resize_keyboard=True
)

executor_actions_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text=localization.get_message(Locale.RU, "add_executor_button")),
            KeyboardButton(text=localization.get_message(Locale.RU, "remove_executor_button"))
        ],
        [KeyboardButton(text=localization.get_message(Locale.RU, "back_to_settings_menu_button"))] # Эта кнопка ведет в меню настроек
    ],
    resize_keyboard=True
)

# --- Обработчики меню ---
@router.message(
    F.text == localization.get_message(Locale.RU, "admin_settings_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def settings_menu(message: Message, state: FSMContext):
    """Отображает меню настроек."""
    await state.clear()
    await message.answer(localization.get_message(Locale.RU, "settings_menu"), reply_markup=settings_keyboard)

@router.message(
    F.text == localization.get_message(Locale.RU, "back_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def back_to_admin_panel(message: Message, state: FSMContext):
    """Возвращает из меню настроек в главную админ-панель."""
    await state.clear()
    await message.answer("Возвращаю в главную админ-панель...", reply_markup=admin_panel_keyboard)


# --- Логика для реквизитов ---
@router.message(
    F.text == localization.get_message(Locale.RU, "payment_details_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def payment_details_handler(message: Message, state: FSMContext):
    """Показывает текущие реквизиты и предлагает их изменить."""
    details = await config_service.get_payment_details()
    await state.set_state(SettingsState.waiting_for_payment_details)
    back_to_settings_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=localization.get_message(Locale.RU, "back_to_settings_menu_button"))]],
        resize_keyboard=True
    )
    await message.answer(
        localization.get_message(Locale.RU, "current_payment_details", **details),
        reply_markup=back_to_settings_kb
    )

@router.message(SettingsState.waiting_for_payment_details, F.text)
async def update_payment_details(message: Message, state: FSMContext):
    """Обновляет реквизиты и возвращает в меню настроек."""
    if message.text == localization.get_message(Locale.RU, "back_to_settings_menu_button"):
        await state.clear()
        await message.answer(localization.get_message(Locale.RU, "settings_menu"), reply_markup=settings_keyboard)
        return

    success, status_text = await config_service.set_payment_details(message.text)
    
    if success:
        await state.clear()
        await message.answer(localization.get_message(Locale.RU, "payment_details_updated"), reply_markup=settings_keyboard)
    else:
        await message.answer(localization.get_message(Locale.RU, "payment_details_format_error"))


# --- Логика для управления исполнителями ---
@router.message(
    F.text == localization.get_message(Locale.RU, "executors_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def executors_handler(message: Message, state: FSMContext):
    """Показывает меню управления исполнителями."""
    await state.set_state(None)
    executors = await executor_service.get_executors()
    
    text = localization.get_message(Locale.RU, "executors_menu_title")
    if executors:
        exec_list = "\n".join([f"• {e['name']} (<code>{e['id']}</code>)" for e in executors])
        text += localization.get_message(Locale.RU, "executors_list") + exec_list
    else:
        text += "\n" + localization.get_message(Locale.RU, "no_executors")
        
    await message.answer(text, reply_markup=executor_actions_keyboard, parse_mode="HTML")

# --- Логика добавления исполнителя ---
@router.message(
    F.text == localization.get_message(Locale.RU, "add_executor_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def add_executor_start(message: Message, state: FSMContext):
    await state.set_state(AddExecutorState.waiting_for_name)
    cancel_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=localization.get_message(Locale.RU, "cancel_button"))]],
        resize_keyboard=True
    )
    await message.answer(localization.get_message(Locale.RU, "ask_executor_name"), reply_markup=cancel_kb)

@router.message(AddExecutorState.waiting_for_name, F.text)
async def add_executor_name(message: Message, state: FSMContext):
    if message.text == localization.get_message(Locale.RU, "cancel_button"):
        await state.clear()
        await message.answer("Отменено.", reply_markup=executor_actions_keyboard)
        return
    
    await state.update_data(name=message.text)
    await state.set_state(AddExecutorState.waiting_for_id)
    await message.answer(localization.get_message(Locale.RU, "ask_executor_id", name=message.text), parse_mode="HTML")

@router.message(AddExecutorState.waiting_for_id, F.text)
async def add_executor_id(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("ID должен быть числом. Попробуйте еще раз.")
        return
        
    data = await state.get_data()
    name = data['name']
    user_id = int(message.text)

    if await executor_service.add_executor(name, user_id):
        await message.answer(localization.get_message(Locale.RU, "executor_added_success", name=name, user_id=user_id))
    else:
        await message.answer(localization.get_message(Locale.RU, "executor_already_exists"))
    
    await state.clear()
    await executors_handler(message, state)


# --- Логика удаления исполнителя ---
@router.message(
    F.text == localization.get_message(Locale.RU, "remove_executor_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def delete_executor_start(message: Message):
    executors = await executor_service.get_executors()
    if not executors:
        await message.answer(localization.get_message(Locale.RU, "no_executors"), reply_markup=executor_actions_keyboard)
        return

    buttons = [
        [InlineKeyboardButton(text=f"❌ Удалить: {e['name']}", callback_data=f"delete_executor:{e['id']}")]
        for e in executors
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(localization.get_message(Locale.RU, "select_executor_to_remove"), reply_markup=keyboard)

@router.callback_query(F.data.startswith("delete_executor:"))
async def delete_executor_callback(callback: CallbackQuery, state: FSMContext, bot: Bot):
    user_id = int(callback.data.split(":")[1])
    if await executor_service.remove_executor(user_id):
        await callback.answer(localization.get_message(Locale.RU, "executor_removed_success"))
        await callback.message.delete()
        # Вызываем основной обработчик, чтобы он заново построил и отправил список
        await executors_handler(callback.message, state)
    else:
        await callback.answer(localization.get_message(Locale.RU, "executor_not_found"), show_alert=True)


# --- Логика возврата в меню настроек ---
@router.message(
    F.text == localization.get_message(Locale.RU, "back_to_settings_menu_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def back_to_settings_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(localization.get_message(Locale.RU, "settings_menu"), reply_markup=settings_keyboard)