# bot/handlers/user/order.py

import asyncio
import logging
import re
from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                           Message, ReplyKeyboardRemove)

from bot.config.settings import settings
from bot.keyboards.common import back_keyboard, main_menu_keyboard
from bot.keyboards.order import (antiplag_keyboard, confirm_order_keyboard,
                                 difficulty_keyboard, language_exec_keyboard,
                                 skip_file_keyboard, type_of_work_keyboard)
from bot.services.config_service import config_service
from bot.services.gsheet import gsheet_service
from bot.states.order import OrderState
from bot.templates.messages import Locale, localization
from bot.utils.helpers import OrderUtils

logger = logging.getLogger(__name__)
router = Router()


async def get_lang_code(state: FSMContext) -> Locale:
    data = await state.get_data()
    lang_str = data.get("language", "ru")
    return Locale(lang_str)

async def save_user_in_background(user):
    await gsheet_service.add_user_if_not_exists(
        user_id=user.id,
        username=user.username or "скрыт",
        first_name=user.first_name
    )

# --- Начало и управление анкетой ---
@router.message(lambda msg: msg.text in [
    localization.get_message(Locale.RU, "order_button"),
    localization.get_message(Locale.UZ, "order_button")
])
async def start_order(message: Message, state: FSMContext):
    user = message.from_user
    lang_str = "uz" if message.text == localization.get_message(Locale.UZ, "order_button") else "ru"
    lang_code = Locale(lang_str)

    # 1. Мгновенно отвечаем
    await state.clear()
    await state.update_data(
        user_id=user.id,
        username=user.username or "скрыт",
        language=lang_str
    )
    await state.set_state(OrderState.type)
    text = localization.get_message(lang_code, "ask_type_of_work")
    await message.answer(text, reply_markup=type_of_work_keyboard(lang_str))
    
    # 2. Запускаем сохранение в фоне
    asyncio.create_task(save_user_in_background(user))


# --- Шаги FSM ---
@router.message(OrderState.type)
async def choose_type(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(None)
        text = localization.get_message(lang_code, "main_menu")
        await message.answer(text, reply_markup=main_menu_keyboard(lang_code.value))
        return
        
    await state.update_data(type=message.text)
    await state.set_state(OrderState.subject)
    text = localization.get_message(lang_code, "ask_subject")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.subject)
async def enter_subject(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.type)
        text = localization.get_message(lang_code, "ask_type_of_work")
        await message.answer(text, reply_markup=type_of_work_keyboard(lang_code.value))
        return

    await state.update_data(subject=message.text)
    await state.set_state(OrderState.topic)
    text = localization.get_message(lang_code, "ask_topic")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.topic)
async def enter_topic(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.subject)
        text = localization.get_message(lang_code, "ask_subject")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    await state.update_data(topic=message.text)
    await state.set_state(OrderState.lang_exec)
    text = localization.get_message(lang_code, "ask_language")
    await message.answer(text, reply_markup=language_exec_keyboard(lang_code.value))


@router.message(OrderState.lang_exec)
async def choose_language_exec(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.topic)
        text = localization.get_message(lang_code, "ask_topic")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    await state.update_data(lang_exec=message.text)
    await state.set_state(OrderState.volume)
    text = localization.get_message(lang_code, "ask_volume")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.volume)
async def enter_volume(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.lang_exec)
        text = localization.get_message(lang_code, "ask_language")
        await message.answer(text, reply_markup=language_exec_keyboard(lang_code.value))
        return
    if not message.text.isdigit():
        await message.answer(localization.get_message(lang_code, "invalid_volume_format"))
        return    
    await state.update_data(volume=message.text)
    await state.set_state(OrderState.deadline)
    text = localization.get_message(lang_code, "ask_deadline")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.deadline)
async def enter_deadline(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.volume)
        text = localization.get_message(lang_code, "ask_volume")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    date_pattern = r"^\d{2}\.\d{2}\.\d{4}$"
    if not re.match(date_pattern, message.text):
        await message.answer(localization.get_message(lang_code, "invalid_date_format"))
        return

    try:
        datetime.strptime(message.text, "%d.%m.%Y")
    except ValueError:
        await message.answer(localization.get_message(lang_code, "invalid_date_format"))
        return

    await state.update_data(deadline=message.text)
    await state.set_state(OrderState.antiplag)
    text = localization.get_message(lang_code, "ask_antiplag")
    await message.answer(text, reply_markup=antiplag_keyboard(lang_code.value))


@router.message(OrderState.antiplag)
async def choose_antiplag(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.deadline)
        text = localization.get_message(lang_code, "ask_deadline")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return
    await state.update_data(antiplag=message.text)
    await state.set_state(OrderState.file)
    text = localization.get_message(lang_code, "ask_file")
    await message.answer(text, reply_markup=skip_file_keyboard(lang_code.value))


@router.message(OrderState.file)
async def process_file_step(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    skip_button_text = localization.get_message(lang_code, "skip_button")
    back_button_text = localization.get_message(lang_code, "back_button")

    if message.text == skip_button_text:
        await state.update_data(task_file_id=None)
        await state.set_state(OrderState.comment)
        text = localization.get_message(lang_code, "ask_comment")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    if message.document:
        await state.update_data(task_file_id=message.document.file_id)
        await state.set_state(OrderState.comment)
        text = localization.get_message(lang_code, "ask_comment")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    if message.text == back_button_text:
         await state.set_state(OrderState.antiplag)
         text = localization.get_message(lang_code, "ask_antiplag")
         await message.answer(text, reply_markup=antiplag_keyboard(lang_code.value))
         return

    await message.answer(
        localization.get_message(lang_code, "ask_file_error"),
        reply_markup=skip_file_keyboard(lang_code.value)
    )

@router.message(OrderState.comment)
async def enter_comment(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.file)
        text = localization.get_message(lang_code, "ask_file")
        await message.answer(text, reply_markup=skip_file_keyboard(lang_code.value))
        return
    await state.update_data(comment=message.text)
    await state.set_state(OrderState.name)
    text = localization.get_message(lang_code, "ask_name")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.name)
async def enter_name(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.comment)
        text = localization.get_message(lang_code, "ask_comment")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return
    if any(char.isdigit() for char in message.text):
        await message.answer(localization.get_message(lang_code, "invalid_name_format"))
        return
    await state.update_data(name=message.text)
    await state.set_state(OrderState.phone)
    text = localization.get_message(lang_code, "ask_phone")
    await message.answer(text, reply_markup=back_keyboard(lang_code.value))


@router.message(OrderState.phone)
async def enter_phone(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.name)
        text = localization.get_message(lang_code, "ask_name")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return

    phone_pattern = r"^\+?998\d{9}$"
    if not re.match(phone_pattern, message.text):
        await message.answer(localization.get_message(lang_code, "invalid_phone_format"))
        return
    
    await state.update_data(phone=message.text)
    await state.set_state(OrderState.difficulty)
    text = localization.get_message(lang_code, "ask_difficulty")
    await message.answer(text, reply_markup=difficulty_keyboard(lang_code.value))


@router.message(OrderState.difficulty)
async def choose_difficulty(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    if message.text == localization.get_message(lang_code, "back_button"):
        await state.set_state(OrderState.phone)
        text = localization.get_message(lang_code, "ask_phone")
        await message.answer(text, reply_markup=back_keyboard(lang_code.value))
        return
        
    await state.update_data(difficulty=message.text)
    await show_price(message, state)


async def show_price(message: Message, state: FSMContext):
    data = await state.get_data()
    lang_code = await get_lang_code(state)
    lang_str = lang_code.value
    calculating_msg = await message.answer(localization.get_message(lang_code, "calculating_price"))

    work_type = data.get("type", "")
    base_price_str = await gsheet_service.get_price(work_type, lang_str)
    try: base_price = int(base_price_str.replace(" ", ""))
    except (ValueError, TypeError): base_price = 0

    antiplag_price = 0
    antiplag_details = ""
    if data.get("antiplag") in {"✅ Да", "✅ Ha"}:
        antiplag_key = "Антиплагиат" if lang_str == "ru" else "Antiplagiat"
        antiplag_price_str = await gsheet_service.get_price(antiplag_key, lang_str)
        try:
            antiplag_price = int(antiplag_price_str.replace(" ", ""))
            if lang_str == 'uz': antiplag_details = f"\n- Antiplagiat: {antiplag_price_str} so'm"
            else: antiplag_details = f"\n- Антиплагиат: {antiplag_price_str} сум"
        except (ValueError, TypeError): antiplag_price = 0

    total_price = base_price + antiplag_price
    
    await state.update_data(
        base_price=base_price_str, antiplag_details=antiplag_details,
        total_price=str(total_price), price=str(total_price) 
    )
    
    await calculating_msg.delete()
    final_data = await state.get_data()
    summary_text = localization.get_message(lang_code, "order_summary", **final_data)
    await state.set_state(OrderState.confirm_order)
    await message.answer(text=summary_text, reply_markup=confirm_order_keyboard(lang_code.value))


@router.message(OrderState.confirm_order, F.text)
async def handle_order_confirmation(message: Message, state: FSMContext):
    lang_code = await get_lang_code(state)
    
    if message.text == localization.get_message(lang_code, "cancel_button"):
        await state.set_state(None)
        await message.answer(localization.get_message(lang_code, "order_cancelled"), reply_markup=main_menu_keyboard(lang_code.value))
        return

    if message.text == localization.get_message(lang_code, "confirm_button"):
        processing_msg = await message.answer(localization.get_message(lang_code, "processing_order"))
        
        order_id = await gsheet_service.generate_order_id()
        payment_code = OrderUtils.generate_payment_code()
        await state.update_data(order_id=order_id, payment_comment=payment_code, status="Ожидает оплаты")
        data = await state.get_data()
        
        payment_details = await config_service.get_payment_details()
        data.update(payment_details)
        
        try:
            await gsheet_service.insert_order(data)
            logger.info(f"Создан предварительный заказ #{order_id}.")
        except Exception as e:
            logger.error(f"Ошибка при записи предварительного заказа #{order_id}: {e}")
            await processing_msg.edit_text(localization.get_message(lang_code, "admin_unexpected_error"))
            return
        
        await processing_msg.delete()
        
        payment_details_text = localization.get_message(lang_code, "order_payment_details", **data)
        await state.set_state(OrderState.payment_proof)
        await message.answer(payment_details_text, reply_markup=ReplyKeyboardRemove())
        return
    
    await message.answer(localization.get_message(lang_code, "please_confirm_order"))


@router.message(OrderState.payment_proof, F.photo | F.document)
async def process_payment_proof(message: Message, state: FSMContext, bot: Bot):
    lang_code = await get_lang_code(state)
    await message.answer(localization.get_message(lang_code, "sending_check_to_admin"))
    
    payment_file_id, payment_file_type = "", ""
    if message.photo:
        payment_file_id = message.photo[-1].file_id
        payment_file_type = "photo"
    elif message.document:
        payment_file_id = message.document.file_id
        payment_file_type = "document"
    else: return

    data = await state.get_data()
    order_id = data.get("order_id")
    if not order_id:
        await message.answer("Произошла ошибка, попробуйте начать заново.")
        await state.set_state(None)
        return

    try:
        await gsheet_service.update_order_field(order_id, "file_id скриншота", payment_file_id)
        await gsheet_service.update_order_field(order_id, "Статус оплаты", "На проверке")
        logger.info(f"Заказ #{order_id} обновлен после оплаты.")
    except Exception as e:
        logger.error(f"Ошибка при обновлении заказа #{order_id} после оплаты: {e}")

    await state.update_data(payment_file_id=payment_file_id, payment_file_type=payment_file_type)
    final_data = await state.get_data()
    
    admin_notification_text = OrderUtils.format_admin_notification(final_data)
    admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"approve:{order_id}"),
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"decline:{order_id}")
    ]])

    for admin_id in settings.ADMIN_IDS:
        try:
            if final_data.get("payment_file_type") == "photo":
                await bot.send_photo(
                    chat_id=int(admin_id), photo=payment_file_id,
                    caption=admin_notification_text, reply_markup=admin_keyboard
                )
            else:
                await bot.send_document(
                    chat_id=int(admin_id), document=payment_file_id,
                    caption=admin_notification_text, reply_markup=admin_keyboard
                )

            if task_file_id := final_data.get("task_file_id"):
                await bot.send_document(
                    chat_id=int(admin_id), document=task_file_id,
                    caption=f"📄 Файл от клиента к заказу #{order_id}"
                )
        except Exception as e:
            logger.error(f"Не удалось отправить уведомление админу {admin_id}: {e}")

    await message.answer(
        localization.get_message(lang_code, "final_thanks_admin_review"),
        reply_markup=main_menu_keyboard(lang_code.value)
    )
    await state.set_state(None)