# bot/handlers/admin/admin_panel.py

import logging
import re
from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, KeyboardButton, Message,
                           ReplyKeyboardMarkup)
# <<< ИЗМЕНЕНИЕ: Исправляем путь импорта >>>
from aiogram3_calendar.calendar_types import SimpleCalendarCallback

# --- Импорты вашего проекта ---
from bot.services.gsheet import gsheet_service
from bot.states.admin import DateRangeState, OrderSearchState
from bot.templates.messages import Locale, localization
from bot.utils.helpers import AuthUtils
from bot.utils.order_search import search_orders
from bot.utils.statistics import calculate_statistics
# <<< ИЗМЕНЕНИЕ: Импортируем наш новый универсальный календарь >>>
from bot.utils.calendar_helper import calendar

# Инициализация
logger = logging.getLogger(__name__)
router = Router()

# --- Клавиатура ---
admin_panel_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_stats_button")),
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_search_order_button"))
        ],
        [
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_today_orders_button")),
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_date_orders_button"))
        ],
        [
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_broadcast_button")),
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_settings_button"))
        ],
        [
            KeyboardButton(text=localization.get_message(Locale.RU, "admin_finances_button"))
        ]
    ],
    resize_keyboard=True
)

# <<< ИЗМЕНЕНИЕ: Старая проблемная инициализация календаря полностью удалена >>>


# --- Обработчики ---

@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "admin_stats_button"),
    localization.get_message(Locale.RU, "admin_search_order_button"),
    localization.get_message(Locale.RU, "admin_today_orders_button"),
    localization.get_message(Locale.RU, "admin_date_orders_button"),
])
async def handle_admin_buttons(message: Message, state: FSMContext):
    """Обработка базовых кнопок админ-панели."""
    if not AuthUtils.is_admin(message.from_user.id):
        return
    
    await state.set_state(None)
    text = message.text

    if text == localization.get_message(Locale.RU, "admin_stats_button"):
        try:
            stats = await calculate_statistics()
            stat_text = localization.get_message(Locale.RU, "admin_statistics_info", **stats)
            await message.answer(stat_text)
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            await message.answer(localization.get_message(Locale.RU, "admin_statistics_error"))

    elif text == localization.get_message(Locale.RU, "admin_search_order_button"):
        await message.answer(localization.get_message(Locale.RU, "admin_search_prompt"))
        await state.set_state(OrderSearchState.waiting_query)

    elif text == localization.get_message(Locale.RU, "admin_today_orders_button"):
        await send_today_orders(message)

    elif text == localization.get_message(Locale.RU, "admin_date_orders_button"):
        prompt_text = localization.get_message(Locale.RU, "admin_select_start_date")
        await message.answer(prompt_text, reply_markup=await calendar.start_calendar())
        await state.set_state(DateRangeState.start_date)


@router.message(OrderSearchState.waiting_query)
async def process_order_search(message: Message, state: FSMContext):
    """Поиск заказа по ID, теме или телефону."""
    await state.clear()
    query = message.text.strip()
    results = await search_orders(query)
    
    if not results:
        await message.answer(localization.get_message(Locale.RU, "admin_search_not_found"))
    else:
        await message.answer(localization.get_message(Locale.RU, "admin_search_results_title", count=len(results)))
        for order in results[:10]:
            order_info = {
                "order_id": order.get("ID заказа"),
                "client_name": order.get("Имя клиента"),
                "phone": order.get("Телефон")
            }
            order_text = localization.get_message(Locale.RU, "admin_order_info_detailed", **order_info)
            await message.answer(order_text)


async def send_today_orders(message: Message):
    """Отправка списка заказов за сегодня."""
    try:
        orders = await gsheet_service.get_all_orders()
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        today_orders = [
            order for order in orders 
            if str(order.get("Дата создания", "")).startswith(today_str)
        ]

        if not today_orders:
            await message.answer(localization.get_message(Locale.RU, "admin_no_orders_today"))
            return

        full_message = f"<b>Заказы за сегодня ({len(today_orders)} шт.):</b>\n\n"
        for order in today_orders:
            order_info = {
                "order_id": order.get("ID заказа"),
                "client_name": order.get("Имя клиента")
            }
            full_message += localization.get_message(Locale.RU, "admin_order_info_short", **order_info) + "\n---\n"
        
        for i in range(0, len(full_message), 4096):
            await message.answer(full_message[i:i + 4096])
            
    except Exception as e:
        logger.error(f"Ошибка при выводе заказов за сегодня: {e}")
        await message.answer(localization.get_message(Locale.RU, "admin_today_orders_error"))


@router.callback_query(SimpleCalendarCallback.filter(), DateRangeState.start_date)
async def process_start_date(callback_query: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext):
    """Обработка выбора начальной даты в календаре."""
    selected, date = await calendar.process_selection(callback_query, callback_data)
    if selected:
        await state.update_data(start_date=date.strftime("%Y-%m-%d"))
        prompt_text = localization.get_message(Locale.RU, "admin_select_end_date")
        await callback_query.message.edit_text(prompt_text, reply_markup=await calendar.start_calendar())
        await state.set_state(DateRangeState.end_date)


@router.callback_query(SimpleCalendarCallback.filter(), DateRangeState.end_date)
async def process_end_date(callback_query: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext):
    """Обработка выбора конечной даты и вывод результатов."""
    selected, date = await calendar.process_selection(callback_query, callback_data)
    if selected:
        data = await state.get_data()
        start_date = data.get("start_date")
        end_date = date.strftime("%Y-%m-%d")
        await callback_query.message.edit_text(f"🔍 Ищу заказы с {start_date} по {end_date}...")
        
        orders = await gsheet_service.get_all_orders()
        filtered_orders = [
            order for order in orders
            if (created_at := order.get("Дата создания", "")) and start_date <= created_at.split(" ")[0] <= end_date
        ]

        if not filtered_orders:
            await callback_query.message.answer(localization.get_message(Locale.RU, "admin_search_not_found_in_range"))
        else:
            await callback_query.message.answer(localization.get_message(Locale.RU, "admin_search_results_title", count=len(filtered_orders)))
            for order in filtered_orders:
                order_info = {
                    "order_id": order.get("ID заказа"),
                    "client_name": order.get("Имя клиента"),
                    "phone": order.get("Телефон")
                }
                order_text = localization.get_message(Locale.RU, "admin_order_info_detailed", **order_info)
                await callback_query.message.answer(order_text)
        
        await state.clear()


@router.message(F.reply_to_message, lambda msg: AuthUtils.is_admin(msg.from_user.id))
async def handle_admin_reply_to_support(message: Message, bot: Bot):
    """Обрабатывает ответ администратора на обращение в техподдержку."""
    if not message.reply_to_message or not message.reply_to_message.text:
        return

    replied_message_text = message.reply_to_message.text
    if "Новое обращение в техподдержку!" not in replied_message_text:
        return

    match = re.search(r"ID пользователя:\s*(\d+)", replied_message_text)
    if not match:
        await message.reply("Не удалось извлечь ID пользователя из исходного сообщения.")
        return

    user_id_to_reply = int(match.group(1))
    admin_answer = message.text

    try:
        user_data = await gsheet_service.get_user(user_id_to_reply)
        lang_code = Locale(user_data.get("lang_code", "ru")) if user_data else Locale.RU

        text_for_user = localization.get_message(
            lang_code, "support_reply_from_admin", answer=admin_answer
        )
        await bot.send_message(user_id_to_reply, text_for_user, parse_mode="HTML")
        await message.reply(localization.get_message(Locale.RU, "admin_reply_sent"))
    except Exception as e:
        logger.error(f"Не удалось отправить ответ от ТП пользователю {user_id_to_reply}: {e}")
        await message.reply(f"❌ Не удалось отправить ответ. Ошибка: {e}")