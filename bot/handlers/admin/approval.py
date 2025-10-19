# bot/handlers/admin/approval.py

import logging
import re
from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.templates.messages import Locale, localization
from bot.core.buffer import FileDeliveryBuffer

logger = logging.getLogger(__name__)
router = Router()

class DeclineState(StatesGroup):
    """Состояние для ожидания причины отклонения заказа."""
    waiting_reason = State()

async def _notify_user(bot: Bot, user_id: int, text: str):
    """Безопасно отправляет уведомление пользователю."""
    try:
        await bot.send_message(chat_id=user_id, text=text, parse_mode="HTML")
    except TelegramBadRequest as e:
        logger.error(f"Не удалось уведомить пользователя {user_id}: {e}")


@router.callback_query(F.data.startswith("approve:"))
async def approve_order(callback: CallbackQuery):
    """Обрабатывает подтверждение оплаты заказа админом."""
    await callback.answer("⏳ Обрабатываю подтверждение...")
    order_id = callback.data.split(":")[1]
    
    try:
        order_data = await gsheet_service.get_order(order_id)
        if not order_data:
            await callback.message.answer("Ошибка: Заказ не найден в таблице.")
            return

        user_id = int(order_data.get("user_id"))
        lang_code = Locale(order_data.get("lang_code", "ru"))
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Асинхронно обновляем все поля
        await gsheet_service.update_order_field(order_id, "Статус оплаты", "Одобрено")
        await gsheet_service.update_order_field(order_id, "Подтвердил ID", str(callback.from_user.id))
        await gsheet_service.update_order_field(order_id, "Дата подтверждения", now_str)
        
        if user_id:
            user_notification = localization.get_message(lang_code, "user_payment_approved", order_id=order_id)
            await _notify_user(callback.bot, user_id, user_notification)
        
        new_caption = f"{callback.message.caption or ''}\n\n✅ <b>Оплата подтверждена админом @{callback.from_user.username}</b>"
        await callback.message.edit_caption(caption=new_caption[:1024], reply_markup=None)
        
        executor_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="👤 Назначить исполнителя", callback_data=f"assign_executor:{order_id}")
        ]])
        
        await callback.message.answer(
            text=localization.get_message(Locale.RU, "admin_payment_approved_next_step", order_id=order_id),
            reply_markup=executor_keyboard
        )
    except Exception as e:
        logger.error(f"Ошибка подтверждения заказа {order_id}: {e}", exc_info=True)
        await callback.message.answer("Произошла ошибка при обновлении статуса.")


@router.callback_query(F.data.startswith("decline:"))
async def decline_order_start(callback: CallbackQuery, state: FSMContext):
    """Начинает процесс отклонения заказа, запрашивая причину."""
    order_id = callback.data.split(":")[1]
    await state.update_data(
        declined_order_id=order_id, 
        admin_id=callback.from_user.id
    )
    await state.set_state(DeclineState.waiting_reason)
    prompt_text = localization.get_message(Locale.RU, "admin_decline_reason_prompt", order_id=order_id)
    await callback.message.answer(prompt_text)
    await callback.answer()


@router.message(DeclineState.waiting_reason)
async def decline_order_process(message: Message, state: FSMContext):
    """Получает причину, обновляет статус заказа и уведомляет пользователя на его языке."""
    data = await state.get_data()
    order_id = data["declined_order_id"]
    reason = message.text
    
    try:
        order_data = await gsheet_service.get_order(order_id)
        if not order_data:
            await message.answer("Ошибка: Заказ не найден в таблице.")
            await state.clear()
            return

        user_id = int(order_data.get("user_id"))
        lang_code = Locale(order_data.get("lang_code", "ru"))
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        await gsheet_service.update_order_field(order_id, "Статус оплаты", "Отклонено")
        await gsheet_service.update_order_field(order_id, "Причина отказа", reason)
        await gsheet_service.update_order_field(order_id, "Подтвердил ID", str(data["admin_id"]))
        await gsheet_service.update_order_field(order_id, "Дата подтверждения", now_str)
        
        if user_id:
            user_notification = localization.get_message(lang_code, "user_order_declined", order_id=order_id, reason=reason)
            await _notify_user(message.bot, user_id, user_notification)
            
        await message.answer(localization.get_message(Locale.RU, "admin_decline_success", order_id=order_id))
    except Exception as e:
        logger.error(f"Ошибка отклонения заказа {order_id}: {e}")
        await message.answer("Произошла ошибка.")
    finally:
        await state.clear()


@router.callback_query(F.data.startswith("forward_revision:"))
async def forward_revision_to_executor(callback: CallbackQuery, bot: Bot):
    await callback.answer("Пересылаю исполнителю...")
    
    try:
        _, order_id, executor_id_str = callback.data.split(":")
        executor_id = int(executor_id_str)
        
        admin_message = callback.message
        file_to_forward = admin_message.document.file_id
        comment_from_client = admin_message.caption

        # <<< ИЗМЕНЕНИЕ: Снова добавляем файл в буфер перед отправкой на доработку >>>
        order_data = await gsheet_service.get_order(order_id)
        if order_data:
            FileDeliveryBuffer.add(order_id, {
                "file_id": file_to_forward,
                "user_id": order_data.get("user_id"),
                "executor_id": executor_id,
                "executor_name": order_data.get("👤 Исполнитель")
            })

        revision_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text=localization.get_message(Locale.RU, "executor_submit_revision_button"),
                callback_data=f"submit_revision:{order_id}"
            )
        ]])
        
        await bot.send_document(
            chat_id=executor_id,
            document=file_to_forward,
            caption=comment_from_client,
            reply_markup=revision_keyboard
        )

        await callback.message.edit_caption(
            caption=f"{comment_from_client}\n\n✅ <b>Отправлено на доработку исполнителю.</b>",
            reply_markup=None
        )
    except Exception as e:
        logging.error(f"Ошибка при пересылке на доработку: {e}", exc_info=True)
        await callback.message.answer(f"❌ Ошибка при пересылке заказа #{order_id} на доработку.")