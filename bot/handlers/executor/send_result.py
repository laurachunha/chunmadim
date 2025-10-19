# bot/handlers/executor/send_result.py

import logging
from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from bot.states.executor import ExecutorRevisionState
from bot.services.gsheet import gsheet_service, OrderNotFoundError
from bot.templates.messages import localization, Locale
from bot.config.settings import settings
from bot.core.buffer import FileDeliveryBuffer
from bot.keyboards.admin import get_file_approval_keyboard # <<< ИСПРАВЛЕННЫЙ ИМПОРТ

logger = logging.getLogger(__name__)
router = Router()

@router.callback_query(F.data.startswith("submit_revision:"))
async def set_revision_state(callback: CallbackQuery, state: FSMContext):
    """Готовит FSM к приему исправленного файла от исполнителя."""
    await callback.answer()
    order_id = callback.data.split(":")[1]
    
    try:
        if not await gsheet_service.get_order(order_id):
            raise OrderNotFoundError
        
        await state.set_state(ExecutorRevisionState.awaiting_revision_file)
        await state.update_data(order_id=order_id)
        
        await callback.message.answer(localization.get_message(Locale.RU, "executor_attach_revised_file_prompt"))

    except OrderNotFoundError:
        await callback.answer(localization.get_message(Locale.RU, "order_not_found"), show_alert=True)
    except Exception as e:
        logger.error(f"Error in set_revision_state for order {order_id}: {e}")


@router.message(ExecutorRevisionState.awaiting_revision_file, F.document | F.photo)
async def handle_revision_upload(message: Message, state: FSMContext, bot: Bot):
    """Обрабатывает отправку исправленного файла от исполнителя."""
    data = await state.get_data()
    order_id = data.get("order_id")
    if not order_id:
        await state.clear()
        return

    file_data = FileDeliveryBuffer.get(order_id)
    if not file_data:
        await message.answer(localization.get_message(Locale.RU, "file_not_found"))
        await state.clear()
        return

    try:
        new_file_id = message.document.file_id if message.document else message.photo[-1].file_id
        file_data["file_id"] = new_file_id
        file_data["is_photo"] = bool(message.photo) # Обновляем тип файла

        await gsheet_service.update_order_field(order_id, "Статус оплаты", "На повторной проверке")
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Сдал на проверку")

        caption_for_admin = localization.get_message(
            Locale.RU, "admin_file_for_review",
            order_id=order_id,
            executor_name=message.from_user.full_name,
            comment="Файл исправлен и отправлен на повторную проверку."
        )

        for admin_id in settings.ADMIN_IDS:
            if file_data.get("is_photo"):
                await bot.send_photo(
                    chat_id=admin_id, photo=new_file_id,
                    caption=caption_for_admin, reply_markup=get_file_approval_keyboard(order_id)
                )
            else:
                await bot.send_document(
                    chat_id=admin_id, document=new_file_id,
                    caption=caption_for_admin, reply_markup=get_file_approval_keyboard(order_id)
                )
        
        await message.answer(localization.get_message(Locale.RU, "executor_file_sent_for_approval"))

    except Exception as e:
        logger.error(f"Failed to handle revision upload for order {order_id}: {e}", exc_info=True)
        await message.answer("Произошла ошибка при отправке исправленного файла.")
    finally:
        await state.clear()