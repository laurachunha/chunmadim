# bot/handlers/admin/file_approval.py

import logging
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.templates.messages import localization, Locale
from bot.core.buffer import FileDeliveryBuffer
from bot.states.admin import RejectFileState

logger = logging.getLogger(__name__)
router = Router()

def get_finish_keyboard(order_id: str, executor_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для кнопки 'Завершить заказ' для исполнителя."""
    text = localization.get_message(Locale.RU, "finish_order_button")
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text=text, callback_data=f"finish:{order_id}:{executor_id}")
        ]]
    )

@router.callback_query(F.data.startswith("send_to_client:"))
async def send_file_to_client(callback: CallbackQuery, bot: Bot):
    """
    Отправляет готовый файл клиенту на его языке, обновляет статусы.
    """
    await callback.answer("⏳ Отправляю файл клиенту...")
    try:
        order_id = callback.data.split(":")[1]
        
        file_data = FileDeliveryBuffer.get(order_id)
        if not file_data:
            await callback.message.answer(localization.get_message(Locale.RU, "file_not_in_buffer_alert"))
            return

        order_data_from_sheet = await gsheet_service.get_order(order_id)
        if not order_data_from_sheet:
            await callback.message.answer(localization.get_message(Locale.RU, "order_not_found"))
            return
        
        user_id = order_data_from_sheet.get("user_id")
        if not user_id:
            await callback.message.answer(localization.get_message(Locale.RU, "user_not_found_alert"))
            return

        lang_code = Locale(order_data_from_sheet.get("lang_code", "ru"))
        caption_text = localization.get_message(lang_code, "user_order_is_ready", order_id=order_id)
        
        await bot.send_document(
            chat_id=user_id,
            document=file_data["file_id"],
            caption=caption_text
        )
        
        await gsheet_service.update_order_field(order_id, "file_id готового файла", file_data["file_id"])
        await gsheet_service.update_order_field(order_id, "Статус оплаты", "Готово")
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Завершил")
        
        FileDeliveryBuffer.remove(order_id)
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.answer(localization.get_message(Locale.RU, "file_sent_to_client_alert"))

    except Exception as e:
        logger.error(f"Ошибка в send_file_to_client: {e}", exc_info=True)
        await callback.message.answer(localization.get_message(Locale.RU, "admin_unexpected_error"))
        
@router.callback_query(F.data.startswith("reject_file:"))
async def reject_file_start(callback: CallbackQuery, state: FSMContext):
    """
    Начинает процесс отклонения файла: запрашивает у админа причину.
    """
    await callback.answer()
    order_id = callback.data.split(":")[1]
    
    file_data = FileDeliveryBuffer.get(order_id)
    if not file_data:
        if callback.message.caption:
            await callback.message.edit_caption(
                caption=localization.get_message(Locale.RU, "file_not_in_buffer_alert"),
                reply_markup=None
            )
        else:
            await callback.message.delete()
            await callback.message.answer(localization.get_message(Locale.RU, "file_not_in_buffer_alert"))
        return

    await state.update_data(
        order_id=order_id,
        executor_id=file_data.get("executor_id"),
        message_id_to_edit=callback.message.message_id
    )
    
    await state.set_state(RejectFileState.waiting_for_reason)
    prompt_text = localization.get_message(Locale.RU, "admin_ask_rejection_reason", order_id=order_id)
    await callback.message.answer(prompt_text)


@router.message(RejectFileState.waiting_for_reason, F.text)
async def process_rejection_reason(message: Message, state: FSMContext, bot: Bot):
    """
    Получает причину от админа, отправляет уведомление исполнителю и завершает процесс.
    """
    data = await state.get_data()
    reason = message.text
    
    order_id = data.get("order_id")
    executor_id = data.get("executor_id")
    message_id_to_edit = data.get("message_id_to_edit")

    if not all([order_id, executor_id, message_id_to_edit]):
        await message.answer("Произошла ошибка, данные были утеряны. Попробуйте снова.")
        await state.clear()
        return

    try:
        notification_text = localization.get_message(
            Locale.RU, 
            "executor_file_rejected_with_reason", 
            order_id=order_id, 
            reason=reason
        )
        await bot.send_message(
            chat_id=executor_id,
            text=notification_text,
            reply_markup=get_finish_keyboard(order_id, int(executor_id))
        )
        
        await bot.edit_message_reply_markup(
            chat_id=message.chat.id,
            message_id=message_id_to_edit,
            reply_markup=None
        )
        
        await message.answer(localization.get_message(Locale.RU, "file_rejected_alert"))

    except (TelegramBadRequest, KeyError, ValueError) as e:
        logger.error(f"Ошибка при отклонении файла: {e}")
        await message.answer("❌ Ошибка уведомления исполнителя. Возможно, его ID неверный.")
    finally:
        FileDeliveryBuffer.remove(order_id)
        await state.clear()