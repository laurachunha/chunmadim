# bot/handlers/user/profile.py

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramAPIError

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.templates.messages import localization, Locale
from bot.config.settings import settings
from bot.states.revision import RevisionState
from bot.services.executor_service import executor_service

logger = logging.getLogger(__name__)
router = Router()

@router.message(lambda message: message.text in [
    localization.get_message(Locale.RU, "my_orders_button"),
    localization.get_message(Locale.UZ, "my_orders_button")
] or message.text == "/profile")
async def user_profile(message: Message, state: FSMContext):
    """
    Отображает последние 5 заказов пользователя на выбранном им языке.
    """
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    
    await message.answer(localization.get_message(lang_code, "loading_orders"))

    user_id = str(message.from_user.id)
    all_orders = await gsheet_service.get_all_orders()

    user_orders = [order for order in all_orders if str(order.get("user_id", "")).strip() == user_id]

    if not user_orders:
        await message.answer(localization.get_message(lang_code, "no_orders_yet"))
        return

    sent_orders = 0
    for order in reversed(user_orders):
        if sent_orders >= 5:
            break
        
        text = localization.get_message(lang_code, "order_ready_summary", **order)
        keyboard = None

        # <<< ИЗМЕНЕНИЕ: Условие стало более гибким >>>
        # Теперь кнопка появится, если статус содержит "готово", "завершен" или "выполнен"
        status = str(order.get("Статус оплаты", "")).lower()
        if any(s in status for s in ["готово", "завершен", "выполнен"]):
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[[
                    InlineKeyboardButton(
                        text=localization.get_message(lang_code, "send_for_revision_button"),
                        callback_data=f"revise:{order.get('order_id', 'NO_ID')}"
                    )
                ]]
            )
        
        await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
        sent_orders += 1


@router.callback_query(F.data.startswith("revise:"))
async def request_revision_comment(callback: CallbackQuery, state: FSMContext):
    """
    Ловит нажатие на кнопку "Отправить на правки" и запрашивает комментарий.
    """
    await callback.answer()
    
    data = await state.get_data()
    lang_code = Locale(data.get("language", "ru"))
    order_id = callback.data.split(":")[1]
    
    await state.set_state(RevisionState.waiting_for_comment)
    await state.update_data(revision_order_id=order_id, language=lang_code.value)
    
    await callback.message.answer(localization.get_message(lang_code, "ask_revision_comment"))


@router.message(RevisionState.waiting_for_comment)
async def process_revision_comment(message: Message, state: FSMContext, bot: Bot):
    """
    Получает комментарий, находит заказ, исполнителя, готовый файл
    и отправляет всё это админу с кнопкой для пересылки.
    """
    data = await state.get_data()
    order_id = data.get("revision_order_id")
    comment = message.text
    user_info = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"
    lang_code = Locale(data.get("language", "ru"))

    await state.set_state(None)

    order_data = await gsheet_service.get_order(order_id)
    if not order_data:
        await message.answer(localization.get_message(lang_code, "order_not_found"))
        return

    finished_file_id = order_data.get("file_id готового файла")
    executor_name = order_data.get("👤 Исполнитель")
    
    if not finished_file_id or not executor_name or executor_name == "—":
        error_msg = "Не удалось отправить на доработку: не найден файл или исполнитель в заказе."
        logger.warning(f"Revision failed for order {order_id}: {error_msg}")
        await message.answer(error_msg)
        return

    executor_id = await executor_service.get_executor_id_by_name(executor_name)
    if not executor_id:
        error_msg = f"Не удалось найти ID для исполнителя '{executor_name}'."
        logger.warning(error_msg)
        await message.answer(error_msg)
        return

    admin_caption = localization.get_message(
        Locale.RU, "admin_revision_notification_with_comment",
        order_id=order_id, user_info=user_info, comment=comment
    )

    forward_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="📤 Отправить исполнителю на доработку",
            callback_data=f"forward_revision:{order_id}:{executor_id}"
        )
    ]])

    for admin_id in settings.ADMIN_IDS:
        try:
            await bot.send_document(
                chat_id=int(admin_id),
                document=finished_file_id,
                caption=admin_caption,
                reply_markup=forward_keyboard,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Не удалось отправить файл на правку админу {admin_id}: {e}")
    
    await message.answer(localization.get_message(lang_code, "revision_request_sent"))