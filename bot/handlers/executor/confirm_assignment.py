# bot/handlers/executor/confirm_assignment.py

import logging
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.templates.messages import localization, Locale
from bot.config.settings import settings

logger = logging.getLogger(__name__)
router = Router()

def get_finish_keyboard(order_id: str, executor_id: int) -> InlineKeyboardMarkup:
    """
    Создает кнопку "Сдать готовую работу" с необходимыми данными.
    """
    text = localization.get_message(Locale.RU, "finish_order_button")
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text=text, callback_data=f"finish:{order_id}:{executor_id}")
        ]]
    )

@router.callback_query(F.data.startswith("accept:"))
async def accept_assignment(callback: CallbackQuery, bot: Bot):
    """Обрабатывает нажатие исполнителя на кнопку 'Принять'."""
    await callback.answer(localization.get_message(Locale.RU, "executor_accepted_work_alert"))

    try:
        _, order_id, executor_id_str = callback.data.split(":")
        executor_id = int(executor_id_str)
        executor_name = callback.from_user.full_name

        # <<< ИЗМЕНЕНИЕ: Добавлен await для асинхронной работы с таблицей >>>
        await gsheet_service.update_order_field(order_id, "👤 Исполнитель", executor_name)
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "В процессе")

        message_text = localization.get_message(Locale.RU, "executor_accepted_work_message")
        
        try:
            await callback.message.edit_text(
                message_text,
                reply_markup=get_finish_keyboard(order_id, executor_id)
            )
        except TelegramBadRequest as e:
            if "message is not modified" in e.message:
                pass  # Безопасно игнорируем ошибку, если сообщение не изменилось
            else:
                raise

        # Уведомляем администраторов
        admin_notification_text = localization.get_message(
            Locale.RU, "admin_executor_accepted_notification",
            executor_name=executor_name, order_id=order_id
        )
        for admin_id in settings.ADMIN_IDS:
            try:
                await bot.send_message(chat_id=admin_id, text=admin_notification_text)
            except TelegramAPIError as e:
                logger.error(f"Error sending notification to admin {admin_id}: {e}")

    except Exception as e:
        logger.error(f"Error in accept_assignment: {e}", exc_info=True)
        await callback.message.answer("Произошла ошибка при принятии заказа.")


@router.callback_query(F.data.startswith("decline_exec:"))
async def decline_assignment(callback: CallbackQuery, bot: Bot):
    """Обрабатывает нажатие исполнителя на кнопку 'Отказаться'."""
    await callback.answer(localization.get_message(Locale.RU, "executor_declined_work_alert"))

    try:
        _, order_id, executor_id_str = callback.data.split(":")
        executor_name = callback.from_user.full_name

        # <<< ИЗМЕНЕНИЕ: Добавлен await для асинхронной работы с таблицей >>>
        await gsheet_service.update_order_field(order_id, "👤 Исполнитель", f"{executor_name} (отказался)")
        await gsheet_service.update_order_field(order_id, "📌 Статус исполнителя", "Отказался")

        message_text = localization.get_message(Locale.RU, "executor_declined_work_message")
        
        try:
            await callback.message.edit_text(message_text)
        except TelegramBadRequest as e:
             if "message is not modified" in e.message:
                pass
             else:
                raise

        # Уведомляем администраторов
        admin_notification_text = localization.get_message(
            Locale.RU, "admin_executor_declined_notification",
            executor_name=executor_name, order_id=order_id
        )
        for admin_id in settings.ADMIN_IDS:
            try:
                await bot.send_message(chat_id=admin_id, text=admin_notification_text)
            except TelegramAPIError as e:
                logger.error(f"Error sending notification to admin {admin_id}: {e}")

    except Exception as e:
        logger.error(f"Error in decline_assignment: {e}", exc_info=True)
        await callback.message.answer("Произошла ошибка при отказе от заказа.")