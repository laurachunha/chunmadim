# bot/handlers/executor/delivery.py

import logging
from aiogram import Router, F, Bot
from aiogram.types import (
    CallbackQuery,
    Message
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.templates.messages import localization, Locale
from bot.config.settings import settings
from bot.core.buffer import FileDeliveryBuffer
from bot.keyboards.admin import get_file_approval_keyboard # <<< ИСПРАВЛЕННЫЙ ИМПОРТ

logger = logging.getLogger(__name__)
router = Router()

class ExecutorDeliveryState(StatesGroup):
    """Состояния для процесса отправки файла исполнителем."""
    waiting_file = State()
    waiting_comment = State()


@router.callback_query(F.data.startswith("finish:"))
async def handle_finish_order(callback: CallbackQuery, state: FSMContext):
    """Обработка начала процесса сдачи готового заказа исполнителем."""
    await callback.answer()
    _, order_id, executor_id = callback.data.split(":")
    
    await state.update_data(
        order_id=order_id,
        executor_id=executor_id,
        executor_name=callback.from_user.full_name
    )
    await state.set_state(ExecutorDeliveryState.waiting_file)
    
    await callback.message.answer(localization.get_message(Locale.RU, "executor_ask_file_upload"))


@router.message(ExecutorDeliveryState.waiting_file, F.document | F.photo)
async def handle_file_upload(message: Message, state: FSMContext):
    """Обработка загруженного исполнителем файла."""
    data = await state.get_data()
    order_id = data.get("order_id")
    if not order_id:
        await state.clear()
        return

    file_id = message.document.file_id if message.document else message.photo[-1].file_id
    
    FileDeliveryBuffer.add(order_id, {
        "file_id": file_id,
        "executor_id": data.get("executor_id"),
        "executor_name": data.get("executor_name"),
        "is_photo": bool(message.photo) # Запоминаем, был ли файл фотографией
    })
    
    await state.set_state(ExecutorDeliveryState.waiting_comment)
    await message.answer(localization.get_message(Locale.RU, "executor_ask_file_comment"))

@router.message(ExecutorDeliveryState.waiting_comment)
async def handle_file_comment(message: Message, state: FSMContext, bot: Bot):
    """Обработка комментария к файлу и отправка его на проверку админам."""
    data = await state.get_data()
    order_id = data.get("order_id")
    
    file_data = FileDeliveryBuffer.get(order_id)
    if not file_data:
        await message.answer(localization.get_message(Locale.RU, "file_not_found"))
        await state.clear()
        return
    
    try:
        caption = localization.get_message(Locale.RU, "admin_file_for_review",
            order_id=order_id,
            executor_name=file_data.get("executor_name", "Неизвестный"),
            comment=message.text
        )
        
        keyboard = get_file_approval_keyboard(order_id)
        
        for admin_id in settings.ADMIN_IDS:
            try:
                if file_data.get("is_photo"):
                     await bot.send_photo(
                        chat_id=admin_id,
                        photo=file_data["file_id"],
                        caption=caption,
                        reply_markup=keyboard,
                    )
                else:
                    await bot.send_document(
                        chat_id=admin_id,
                        document=file_data["file_id"],
                        caption=caption,
                        reply_markup=keyboard,
                    )
            except TelegramBadRequest as e:
                logger.error(f"Failed to send to admin {admin_id}: {e}")
        
        await gsheet_service.update_order_field(order_id, "Статус оплаты", "На проверке у админа")
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Сдал на проверку")
        
        await message.answer(localization.get_message(Locale.RU, "executor_file_sent_for_approval"))
    except Exception as e:
        logger.error(f"File submission error for order {order_id}: {e}", exc_info=True)
        await message.answer(localization.get_message(Locale.RU, "admin_unexpected_error"))
    finally:
        await state.clear()