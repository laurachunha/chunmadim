# bot/handlers/admin/broadcast.py

import asyncio
import logging
from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.exceptions import TelegramBadRequest

from bot.states.admin import BroadcastState
from bot.services.gsheet import gsheet_service
from bot.templates.messages import localization, Locale
from bot.utils.helpers import AuthUtils
from bot.handlers.admin.admin_panel import admin_panel_keyboard

logger = logging.getLogger(__name__)
router = Router()


async def send_broadcast(admin_id: int, from_chat_id: int, message_id: int, user_ids: list, bot: Bot):
    """
    Асинхронная функция для отправки сообщений в фоновом режиме.
    """
    successful_sends = 0
    failed_sends = 0
    total_users = len(user_ids)
    
    for user_id in user_ids:
        try:
            await bot.copy_message(
                chat_id=user_id,
                from_chat_id=from_chat_id,
                message_id=message_id
            )
            successful_sends += 1
        except TelegramBadRequest:
            failed_sends += 1 # Пользователь заблокировал бота
        except Exception as e:
            failed_sends += 1
            logger.error(f"Ошибка при рассылке пользователю {user_id}: {e}")
        
        await asyncio.sleep(0.1) # Задержка для соблюдения лимитов Telegram
    
    report_text = localization.get_message(
        Locale.RU, "broadcast_report",
        total_users=total_users,
        successful_sends=successful_sends,
        failed_sends=failed_sends
    )
    await bot.send_message(admin_id, report_text)


@router.message(
    F.text == localization.get_message(Locale.RU, "admin_broadcast_button"), 
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def start_broadcast(message: Message, state: FSMContext):
    """Начало процесса рассылки."""
    await state.set_state(BroadcastState.waiting_for_message)
    cancel_keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=localization.get_message(Locale.RU, "cancel_button"))]],
        resize_keyboard=True
    )
    await message.answer(localization.get_message(Locale.RU, "broadcast_prompt"), reply_markup=cancel_keyboard)


@router.message(BroadcastState.waiting_for_message)
async def get_broadcast_message(message: Message, state: FSMContext, bot: Bot):
    """Получение сообщения для рассылки и запрос подтверждения."""
    if message.text == localization.get_message(Locale.RU, "cancel_button"):
        await state.clear()
        await message.answer("Рассылка отменена.", reply_markup=admin_panel_keyboard)
        return

    # <<< ИЗМЕНЕНИЕ: Добавлен await >>>
    all_users = await gsheet_service.get_all_users()
    user_ids = list(set(int(user['user_id']) for user in all_users if str(user.get('user_id')).isdigit()))
    
    if not user_ids:
        await message.answer("В базе данных нет пользователей для рассылки.", reply_markup=admin_panel_keyboard)
        await state.clear()
        return

    await state.update_data(
        admin_chat_id=message.chat.id,
        message_to_copy_id=message.message_id, 
        user_ids=user_ids
    )
    await state.set_state(BroadcastState.waiting_for_confirmation)
    
    confirmation_keyboard = ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(text=localization.get_message(Locale.RU, "broadcast_confirm_button")),
            KeyboardButton(text=localization.get_message(Locale.RU, "broadcast_cancel_button"))
        ]],
        resize_keyboard=True
    )
    
    await bot.copy_message(
        chat_id=message.chat.id,
        from_chat_id=message.chat.id,
        message_id=message.message_id
    )
    
    prompt_text = localization.get_message(
        Locale.RU, "broadcast_message_received",
        message_text=message.html_text,
        user_count=len(user_ids)
    )
    await message.answer(prompt_text, reply_markup=confirmation_keyboard)


@router.message(BroadcastState.waiting_for_confirmation, F.text)
async def confirm_broadcast(message: Message, state: FSMContext, bot: Bot):
    """Подтверждение и запуск рассылки."""
    if message.text == localization.get_message(Locale.RU, "broadcast_cancel_button"):
        await state.clear()
        await message.answer(localization.get_message(Locale.RU, "broadcast_cancelled"), reply_markup=admin_panel_keyboard)
        return

    if message.text == localization.get_message(Locale.RU, "broadcast_confirm_button"):
        data = await state.get_data()
        
        await state.clear()
        await message.answer(localization.get_message(Locale.RU, "broadcast_started"), reply_markup=admin_panel_keyboard)
        
        asyncio.create_task(send_broadcast(
            admin_id=message.from_user.id,
            from_chat_id=data['admin_chat_id'],
            message_id=data['message_to_copy_id'],
            user_ids=data['user_ids'],
            bot=bot
        ))