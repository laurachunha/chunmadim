# bot/handlers/admin/finances.py

import logging
from datetime import datetime
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, CallbackQuery
# <<< ИЗМЕНЕНИЕ: Исправляем путь импорта >>>
from aiogram3_calendar.calendar_types import SimpleCalendarCallback

from bot.templates.messages import localization, Locale
from bot.states.admin import FinanceDateRangeState
from bot.services.gsheet import gsheet_service
from bot.utils.helpers import AuthUtils
from bot.utils.finance_utils import calculate_income_for_period, get_unpaid_orders
# <<< ИЗМЕНЕНИЕ: Импортируем наш новый универсальный календарь >>>
from bot.utils.calendar_helper import calendar

logger = logging.getLogger(__name__)
router = Router()

# <<< ИЗМЕНЕНИЕ: Старая проблемная инициализация календаря полностью удалена >>>

finances_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=localization.get_message(Locale.RU, "income_today_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "income_period_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "unpaid_orders_button"))],
        [KeyboardButton(text=localization.get_message(Locale.RU, "back_button"))]
    ],
    resize_keyboard=True
)

@router.message(
    F.text == localization.get_message(Locale.RU, "admin_finances_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def finances_menu(message: Message):
    """Отображает меню финансов."""
    await message.answer(localization.get_message(Locale.RU, "finances_menu"), reply_markup=finances_keyboard)

@router.message(
    F.text == localization.get_message(Locale.RU, "income_today_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def income_today_handler(message: Message):
    """Показывает доход за сегодня."""
    today = datetime.now().date()
    income = await calculate_income_for_period(today, today)
    await message.answer(localization.get_message(Locale.RU, "today_income_report", date=today.strftime('%d.%m.%Y'), income=income))

@router.message(
    F.text == localization.get_message(Locale.RU, "unpaid_orders_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def unpaid_orders_handler(message: Message):
    """Показывает список неоплаченных заказов."""
    unpaid_orders = await get_unpaid_orders()
    if not unpaid_orders:
        await message.answer(localization.get_message(Locale.RU, "no_unpaid_orders"))
        return
        
    response = localization.get_message(Locale.RU, "unpaid_orders_title", count=len(unpaid_orders)) + "\n\n"
    for order in unpaid_orders:
        response += localization.get_message(Locale.RU, "unpaid_order_item", **order) + "\n"
    await message.answer(response)

@router.message(
    F.text == localization.get_message(Locale.RU, "income_period_button"),
    lambda msg: AuthUtils.is_admin(msg.from_user.id)
)
async def income_period_start(message: Message, state: FSMContext):
    """Начинает выбор периода для отчета по доходам."""
    await state.set_state(FinanceDateRangeState.start_date)
    await message.answer(
        localization.get_message(Locale.RU, "select_period_start_date"),
        reply_markup=await calendar.start_calendar()
    )

@router.callback_query(SimpleCalendarCallback.filter(), FinanceDateRangeState.start_date)
async def process_period_start_date(callback: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext):
    selected, date = await calendar.process_selection(callback, callback_data)
    if selected:
        await state.update_data(start_date=date.date())
        await state.set_state(FinanceDateRangeState.end_date)
        await callback.message.edit_text(
            localization.get_message(Locale.RU, "select_period_end_date"),
            reply_markup=await calendar.start_calendar()
        )

@router.callback_query(SimpleCalendarCallback.filter(), FinanceDateRangeState.end_date)
async def process_period_end_date(callback: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext):
    selected, date = await calendar.process_selection(callback, callback_data)
    if selected:
        data = await state.get_data()
        start_date = data['start_date']
        end_date = date.date()
        if start_date > end_date:
            await callback.answer("Дата начала не может быть позже даты окончания.", show_alert=True)
            return

        await state.clear()
        income = await calculate_income_for_period(start_date, end_date)
        
        await callback.message.delete()
        await callback.message.answer(
            localization.get_message(
                Locale.RU, "period_income_report",
                start_date=start_date.strftime('%d.%m.%Y'),
                end_date=end_date.strftime('%d.%m.%Y'),
                income=income
            ),
            reply_markup=finances_keyboard
        )