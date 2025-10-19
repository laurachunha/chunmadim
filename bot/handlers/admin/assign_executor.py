# bot/handlers/admin/assign_executor.py
import logging
from aiogram import F, Router, Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

# --- Импорты вашего проекта ---
from bot.services.executor_service import executor_service
from bot.services.gsheet import gsheet_service
from bot.templates.messages import Locale, localization

logger = logging.getLogger(__name__)
router = Router()

class AssignManualState(StatesGroup):
    awaiting_manual_id = State()

async def get_executor_keyboard(order_id: str) -> InlineKeyboardMarkup | None:
    """Создает клавиатуру со списком исполнителей."""
    executors = await executor_service.get_executors()
    if not executors:
        return None
    
    keyboard = [
        [InlineKeyboardButton(
            text=str(executor.get("name", "ИМЯ НЕ НАЙДЕНО")), 
            callback_data=f"assign_exec:{order_id}:{executor.get('id')}"
        )] 
        for executor in executors if executor.get('id') and executor.get('name')
    ]

    keyboard.append([InlineKeyboardButton(
        text=localization.get_message(Locale.RU, "admin_manual_assign_button"), 
        callback_data=f"assign_manual:{order_id}"
    )])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

@router.callback_query(F.data.startswith("assign_executor:"))
async def choose_executor(callback: CallbackQuery):
    """Показывает админу список исполнителей для назначения на заказ."""
    await callback.answer()
    _, order_id = callback.data.split(":")
    keyboard = await get_executor_keyboard(order_id)
    text = localization.get_message(Locale.RU, "admin_assign_executor_prompt", order_id=order_id)
    
    if not keyboard:
        await callback.message.edit_text(text + "\n\n" + localization.get_message(Locale.RU, "admin_no_executors_found"))
        return

    await callback.message.edit_text(text, reply_markup=keyboard)

@router.callback_query(F.data.startswith("assign_exec:"))
async def assign_executor(callback: CallbackQuery, bot: Bot):
    """Назначает выбранного исполнителя на заказ."""
    try:
        await callback.answer()
        _, order_id, executor_id_str = callback.data.split(":")
        executor_id = int(executor_id_str)
        
        all_executors = await executor_service.get_executors()
        executor = next((e for e in all_executors if e.get("id") == executor_id), None)
        if not executor:
            await callback.answer("Исполнитель не найден.", show_alert=True)
            return

        order = await gsheet_service.get_order(order_id)
        if not order:
            await callback.answer("Заказ не найден.", show_alert=True)
            return
            
        task_file_id = order.get("file_id задания от клиента") 
        if task_file_id and task_file_id not in ["—", "", None]:
            try:
                await bot.send_document(
                    chat_id=executor_id,
                    document=task_file_id,
                    caption=f"📄 Файл от клиента к заказу #{order_id}"
                )
            except Exception as e:
                await callback.message.answer(f"⚠️ Не удалось отправить файл задания исполнителю. Ошибка: {e}")

        notification_text = localization.get_message(Locale.RU, "executor_new_order_notification", **order)
        
        accept_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=localization.get_message(Locale.RU, "executor_accept_button"), callback_data=f"accept:{order_id}:{executor_id}"),
            InlineKeyboardButton(text=localization.get_message(Locale.RU, "executor_decline_button"), callback_data=f"decline_exec:{order_id}:{executor_id}")
        ]])

        await bot.send_message(
            chat_id=executor_id, text=notification_text,
            reply_markup=accept_keyboard, parse_mode="HTML"
        )

        await gsheet_service.update_order_field(order_id, "👤 Исполнитель", executor["name"])
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Назначен")
        
        alert_text = localization.get_message(Locale.RU, "admin_executor_assigned_alert", name=executor['name'])
        await callback.answer(alert_text, show_alert=True)
        await callback.message.edit_text(f"✅ Для заказа {order_id} назначен исполнитель: {executor['name']}")

    except Exception as e:
        logger.error(f"Ошибка в assign_executor: {e}", exc_info=True)
        await callback.answer("Произошла непредвиденная ошибка.", show_alert=True)


@router.callback_query(F.data.startswith("assign_manual:"))
async def assign_manual_prompt(callback: CallbackQuery, state: FSMContext):
    """Запрашивает ID исполнителя для ручного назначения."""
    await callback.answer()
    order_id = callback.data.split(":")[1]
    await state.update_data(order_id=order_id)
    
    text = localization.get_message(Locale.RU, "admin_manual_id_prompt")
    await callback.message.edit_text(text)
    await state.set_state(AssignManualState.awaiting_manual_id)


@router.message(AssignManualState.awaiting_manual_id, F.text.regexp(r"^\d{6,12}$"))
async def handle_manual_id(message: Message, state: FSMContext, bot: Bot):
    """Обрабатывает введенный вручную ID исполнителя."""
    data = await state.get_data()
    order_id = data.get("order_id")
    executor_id = int(message.text)
    await state.clear()

    try:
        order = await gsheet_service.get_order(order_id)
        if not order:
            await message.answer(localization.get_message(Locale.RU, "order_not_found"))
            return
            
        task_file_id = order.get("file_id задания от клиента")
        if task_file_id and task_file_id not in ["—", "", None]:
            try:
                await bot.send_document(
                    chat_id=executor_id,
                    document=task_file_id,
                    caption=f"📄 Файл от клиента к заказу #{order_id}"
                )
            except Exception as e:
                await message.answer(f"⚠️ Не удалось отправить файл задания исполнителю. Ошибка: {e}")

        notification_text = localization.get_message(Locale.RU, "executor_new_order_notification", **order)

        accept_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=localization.get_message(Locale.RU, "executor_accept_button"), callback_data=f"accept:{order_id}:{executor_id}")],
            [InlineKeyboardButton(text=localization.get_message(Locale.RU, "executor_decline_button"), callback_data=f"decline_exec:{order_id}:{executor_id}")]
        ])

        await bot.send_message(
            chat_id=executor_id, text=notification_text,
            reply_markup=accept_keyboard, parse_mode="HTML"
        )
        
        await gsheet_service.update_order_field(order_id, "👤 Исполнитель", f"ID: {executor_id}")
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Назначен")
        
        success_text = localization.get_message(Locale.RU, "admin_manual_assign_success", executor_id=executor_id)
        await message.answer(success_text)

    except TelegramAPIError:
        error_text = localization.get_message(Locale.RU, "admin_manual_assign_error")
        await message.answer(error_text)
    except Exception as e:
        logger.error(f"Ошибка в handle_manual_id: {e}", exc_info=True)
        await message.answer("Произошла непредвиденная ошибка.")