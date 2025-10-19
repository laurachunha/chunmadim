# bot/templates/messages.py

from enum import Enum
from typing import Dict, TypedDict, Any
from string import Formatter

class Locale(Enum):
    RU = "ru"
    UZ = "uz"

class MessageTemplates(TypedDict, total=False):
    # Этот блок теперь пуст, так как все ключи определены ниже,
    # но мы оставляем его для соответствия структуре
    pass

class Localization:
    _messages: Dict[Locale, MessageTemplates] = {
        Locale.RU: {
            # region ----- Основные и Пользовательские -----
            "main_menu": "📋 Главное меню:",
            "about_us": "ℹ️ <b>О нас:</b>\n\nChunmadim.uz — это место, где студенты находят помощь в учебе: курсовые, дипломы, статьи и проекты. Мы сделаем процесс подготовки проще, быстрее и удобнее для вас.",
            "price_list": "💰 <b>Наш актуальный прайс:</b>",
            "back_button": "⬅️ Назад",
            "skip_button": "Пропустить",
            "cancel_button": "❌ Отменить",
            "confirm_button": "✅ Подтвердить",
            "processing_order": "⏳ Обрабатываю ваш заказ, пожалуйста, подождите...",
            "order_button": "📋 Оформить заказ",
            "my_orders_button": "📋 Мои заказы",
            "ask_question_button": "🤖 Задать вопрос AI",
            "faq_button": "❓ Частые вопросы",
            "about_us_button": "ℹ️ О нас",
            "price_button": "💰 Прайс",
            "support_button": "👨‍💻 Техподдержка",
            "ask_type_of_work": "📝 Выберите тип работы:",
            "ask_subject": "📚 Введите название предмета:",
            "ask_topic": "📝 Введите тему работы:",
            "ask_language": "🌐 Выберите язык выполнения:",
            "ask_volume": "📄 Укажите объём работы (страниц или слов):",
            "invalid_volume_format": "❌ Пожалуйста, укажите объём только цифрами (например: 10).",
            "ask_deadline": "📆 Укажите крайний срок в формате ДД.ММ.ГГГГ (например, 23.09.2025):",
            "invalid_date_format": "❌ Неверный формат даты. Пожалуйста, введите дату строго в формате ДД.ММ.ГГГГ (например, 23.09.2025).",
            "ask_antiplag": "🛡️ Нужен ли антиплагиат?",
            "ask_file": "📎 Прикрепите файл задания (если есть), или нажмите 'Пропустить'.",
            "ask_file_error": "Пожалуйста, либо прикрепите документ, либо нажмите 'Пропустить'.",
            "ask_comment": "💬 Добавьте комментарий к заданию:",
            "ask_name": "👤 Введите ваше имя:",
            "invalid_name_format": "❌ Пожалуйста, введите имя, используя только буквы.",
            "ask_phone": "📱 Введите номер телефона в формате, пример (+998911234567):",
            "invalid_phone_format": "❌ Неверный формат номера. Пожалуйста, введите номер в формате +998XXXXXXXXX (например: +998911234567).",
            "ask_difficulty": "📊 Оцените сложность задания:",
            "calculating_price": "⏳ Рассчитываю стоимость вашего заказа...",
            "order_summary": "📋 <b>Ваш заказ</b>\n\n<b>Тип:</b> {type}\n<b>Предмет:</b> {subject}\n<b>Тема:</b> {topic}\n<b>Язык:</b> {lang_exec}\n<b>Объём:</b> {volume}\n<b>Срок:</b> {deadline}\n<b>Антиплагиат:</b> {antiplag}\n<b>Сложность:</b> {difficulty}\n\n<b>Услуги:</b>\n- Основная работа: {base_price} сум{antiplag_details}\n\n💰 <b>Итого к оплате: {total_price} сум</b>",
            "order_cancelled": "❌ Заказ отменён.",
            "please_confirm_order": "❗ Пожалуйста, подтвердите или отмените заказ.",
            "order_payment_details": "✅ <b>Заказ оформлен!</b>\n\n💳 Сумма: <b>{price} сум</b>\n<b>Карта:</b> <code>{card_number}</code>\n<b>Получатель:</b> {recipient_name}\n\n📝 В комментарии к переводу укажите: <b>{payment_comment}</b>\n\nПосле оплаты отправьте сюда скриншот чека в виде фото или в виде документа.",
            "sending_check_to_admin": "⏳ Отправляю чек администратору на проверку...",
            "final_thanks_admin_review": "✅ Ваш чек отправлен на проверку. Мы скоро с вами свяжемся.",
            "loading_orders": "⏳ Загружаю ваши заказы...",
            "no_orders_yet": "📂 У вас пока нет заказов.",
            "order_ready_summary": "✅ <b>Заказ готов!</b>\n\n🧾 <b>Номер заказа:</b> {order_id}\n💰 <b>Сумма:</b> {price} сум\n📌 <b>Тип работы:</b> {type}\n📝 <b>Тема:</b> {topic}",
            "send_for_revision_button": "📤 Отправить на правки",
            "order_not_found": "❌ Заказ не найден.",
            "revision_request_sent": "✅ Заказ отправлен на доработку.",
            "user_payment_approved": "✅ Оплата по заказу #{order_id} подтверждена!",
            "user_order_declined": "❌ Заказ <b>#{order_id}</b> отклонен.\nПричина: {reason}",
            "user_order_is_ready": "✅ <b>Ваш заказ готов!</b>\nНомер: {order_id}",
            "ask_revision_comment": "📝 Опишите, какие правки нужны:",
            "ask_support_question": "Пожалуйста, опишите ваш вопрос или проблему одним сообщением. Мы передадим его администратору.",
            "support_question_sent": "✅ Спасибо! Ваше сообщение отправлено администратору. Ожидайте ответа.",
            "support_reply_from_admin": "<b>✉️ Ответ от техподдержки:</b>\n\n<i>{answer}</i>",
            "ai_chat_welcome": "🤖 Вы вошли в режим чата с AI. Задайте свой вопрос. Чтобы выйти, нажмите кнопку ниже.",
            "ai_chat_processing": "⏳ Думаю...",
            "ai_chat_stop_button": "⬅️ Завершить чат",
            "ai_chat_stopped": "Вы вышли из режима чата с AI. Теперь вы в главном меню.",
            "subscribe_prompt": "Пожалуйста, подпишитесь на наш канал, чтобы продолжить.",
            "subscribe_button": "➡️ Перейти к каналу",
            "check_subscription_button": "✅ Я подписался",
            "not_subscribed_alert": "Вы еще не подписались. Пожалуйста, подпишитесь и попробуйте снова.",
            "faq_text": """<b>Часто задаваемые вопросы (FAQ)</b>

📌 <b>О заказах</b>
<b>1. Как сделать заказ?</b>
Нажмите кнопку «📋 Оформить заказ» и заполните короткую форму.

<b>2. Можно ли заказать только часть работы?</b>
Да, конечно. Мы можем выполнить любую часть работы, будь то одна глава, введение или только план.

<b>3. Можно ли доработать мою готовую работу?</b>
Да, мы можем проверить, исправить, дополнить или повысить уникальность вашей уже написанной работы.

<b>4. Можно ли заказать презентацию к дипломной работе?</b>
Да. Вы можете заказать презентацию и речь для защиты как вместе с основной работой, так и отдельно.

📌 <b>О сроках</b>
<b>5. За сколько времени выполняете работу?</b>
Стандартные сроки: реферат — от 2 дней, курсовая — от 3 дней, дипломная — от 10 дней. Всё зависит от сложности.

<b>6. Можно ли срочно (за 1–2 дня)?</b>
Да, срочные заказы возможны. Стоимость будет выше.

📌 <b>О ценах и оплате</b>
<b>7. Сколько стоит работа?</b>
Стоимость рассчитывается индивидуально. Заполните форму, и мы сделаем бесплатный расчет за 15 минут.

<b>8. Как формируется цена?</b>
Цена зависит от типа работы, предмета, количества страниц, уникальности и срочности.

<b>9. Можно ли оплатить частями?</b>
Нет, на данный момент мы принимаем 100% предоплату.

<b>10. Какие способы оплаты принимаете?</b>
Мы принимаем оплату банковским переводом (Click, Payme).

📌 <b>О качестве</b>
<b>11. Как я буду уверен, что работа уникальная?</b>
Мы предоставляем отчет о проверке на антиплагиат вместе с готовой работой.

<b>12. Можно ли внести правки после готовности?</b>
Да, все корректировки по требованиям вашего научного руководителя вносятся бесплатно.

📌 <b>О безопасности</b>
<b>13. Узнает ли мой преподаватель, что я заказывал работу?</b>
Нет, это исключено. Мы гарантируем 100% конфиденциальность.

<b>14. Кому будет видна моя информация?</b>
Информацию по заказу видит только ваш персональный менеджер. Автор получает только тему и требования.

📌 <b>О поддержке</b>
<b>15. К кому обратиться, если у меня есть вопросы?</b>
По любым вопросам вы можете связаться с нашей поддержкой, нажав кнопку «👨‍💻 Техподдержка».""",
            # endregion
            
            # region ----- Админские -----
# region ----- Админские -----
            "admin_no_access": "❌ Нет доступа.",
            "admin_panel_welcome": "👑 Добро пожаловать в админ-панель.\n\nВыберите действие:",
            "admin_unexpected_error": "⚙️ Ошибка. Проверьте логи.",
            "admin_payment_approved_next_step": "✅ Оплата подтверждена. Назначьте исполнителя.",
            "admin_support_notification": "...",
            "admin_reply_sent": "✅ Ваш ответ отправлен пользователю.",
            "admin_statistics_info": "<b>📊 Статистика</b>\n\nВсего заказов: <b>{total_orders}</b>\nСумма: <b>{total_sum:,} сум</b>",
            "admin_statistics_error": "❌ Ошибка при получении статистики.",
            "admin_search_prompt": "🔍 Введите номер заказа, тему или телефон:",
            "admin_search_not_found": "❌ Заказы не найдены.",
            "admin_search_results_title": "🔎 Найдено: {count}",
            "admin_order_info_detailed": "🧾 <b>Заказ:</b> {order_id}\n👤 <b>Имя:</b> {client_name}\n📞 <b>Телефон:</b> {phone}",
            "admin_order_info_short": "🧾 <b>Заказ:</b> {order_id}\n<b>Клиент:</b> {Имя клиента}",
            "admin_no_orders_today": "📦 Сегодня заказов нет.",
            "admin_today_orders_error": "❌ Ошибка получения заказов за сегодня.",
            "admin_select_start_date": "📅 Выберите дату начала:",
            "admin_select_end_date": "📅 Выберите дату конца:",
            "admin_search_not_found_in_range": "❌ В этом диапазоне заказов нет.",
            "admin_stats_button": "📊 Статистика",
            "admin_search_order_button": "🔎 Поиск заказа",
            "admin_today_orders_button": "📦 Заказы за сегодня",
            "admin_date_orders_button": "📆 Заказы по дате",
            "admin_broadcast_button": "📣 Рассылка",
            "admin_finances_button": "💰 Финансы",
            "admin_settings_button": "⚙️ Настройки",
            "back_to_settings_menu_button": "⬅️ Назад в настройки",
            "finances_menu": "💰 <b>Финансы</b>\n\nВыберите нужный отчет:",
            "income_today_button": "📅 Доход за сегодня",
            "income_period_button": "📆 Доход за период",
            "unpaid_orders_button": "🚨 Неоплаченные заказы",
            "today_income_report": "<b>Доход за сегодня ({date}):</b>\n\n💰 Итого: <b>{income:,} сум</b>".replace(',', ' '),
            "period_income_report": "<b>Доход за период с {start_date} по {end_date}:</b>\n\n💰 Итого: <b>{income:,} сум</b>".replace(',', ' '),
            "unpaid_orders_title": "<b>🚨 Неоплаченные заказы ({count} шт.):</b>",
            "unpaid_order_item": "• <code>{order_id}</code> - {client_name} - <b>{price}</b>",
            "no_unpaid_orders": "✅ Все заказы оплачены.",
            "select_period_start_date": "📅 Выберите начальную дату периода:",
            "select_period_end_date": "📅 Выберите конечную дату периода:",
            "broadcast_prompt": "Введите сообщение... (&lt;b&gt;, &lt;i&gt;, &lt;code&gt;).",
            "broadcast_message_received": "Ваше сообщение для рассылки:\n\n---\n\n{message_text}\n\n---\n\nНайдено <b>{user_count}</b> уникальных пользователей. Отправляем?",
            "broadcast_confirm_button": "✅ Да, отправить",
            "broadcast_cancel_button": "❌ Нет, отменить",
            "broadcast_started": "✅ Рассылка запущена! По окончании вы получите отчет.",
            "broadcast_cancelled": "❌ Рассылка отменена.",
            "broadcast_report": "📣 <b>Отчет по рассылке:</b>\n\nВсего пользователей: <b>{total_users}</b>\n✅ Успешно отправлено: <b>{successful_sends}</b>\n❌ Заблокировали бота: <b>{failed_sends}</b>",
            "settings_menu": "⚙️ <b>Настройки</b>\n\nВыберите раздел для управления:",
            "payment_details_button": "💳 Реквизиты для оплаты",
            "executors_button": "👥 Исполнители",
            "notifications_button": "🔔 Уведомления",
            "current_payment_details": "<b>Текущие реквизиты:</b>\n\nКарта: <code>{card_number}</code>\nПолучатель: {recipient_name}\n\nЧтобы изменить, отправьте новые реквизиты в формате:\n<code>[номер_карты] [Имя получателя]</code>",
            "payment_details_updated": "✅ Реквизиты успешно обновлены.",
            "payment_details_format_error": "❌ <b>Ошибка!</b> Неверный формат.",
            "admin_decline_reason_prompt": "📝 Укажите причину отклонения заказа #{order_id}:",
            "admin_decline_success": "❌ Заказ #{order_id} отклонен.",
            "admin_revision_notification_with_comment": "🔄 Заказ <b>#{order_id}</b> на доработке.\nОт: {user_info}\nКомментарий:\n{comment}",
            "executors_menu_title": "👥 <b>Управление исполнителями</b>",
            "executors_list": "\n\nТекущий список:\n",
            "no_executors": "Список исполнителей пуст.",
            "add_executor_button": "➕ Добавить",
            "remove_executor_button": "➖ Удалить",
            "ask_executor_name": "Введите имя нового исполнителя:",
            "ask_executor_id": "Отлично. Теперь отправьте Telegram ID для <b>{name}</b>.",
            "executor_added_success": "✅ Исполнитель <b>{name}</b> (ID: {user_id}) успешно добавлен.",
            "executor_already_exists": "❌ Ошибка: Исполнитель с таким именем или ID уже существует.",
            "select_executor_to_remove": "Выберите исполнителя, которого хотите удалить:",
            "executor_removed_success": "✅ Исполнитель удален.",
            "executor_not_found": "Исполнитель не найден.",
            "admin_assign_executor_prompt": "👤 Выберите исполнителя для заказа {order_id}:",
            "admin_executor_assigned_alert": "✅ Исполнитель {name} уведомлён.",
            "admin_manual_assign_button": "✍️ Ввести ID вручную",
            "admin_manual_id_prompt": "Введите ID исполнителя:",
            "admin_manual_assign_success": "✅ Уведомление отправлено на ID {executor_id}.",
            "admin_file_for_review": "<b>⚠️ Файл на проверку</b>\n\n<b>Заказ:</b> #{order_id}\n<b>Исполнитель:</b> {executor_name}\n\n<b>Комментарий:</b>\n{comment}",
            "file_sent_to_client_alert": "✅ Файл отправлен клиенту.",
            "file_rejected_alert": "✅ Файл отклонен. Исполнитель уведомлен.",
            "admin_ask_rejection_reason": "📝 Укажите причину отклонения файла для заказа #{order_id}:",
            "admin_send_to_client_button": "✅ Клиенту",
            "admin_reject_file_button": "❌ Отклонить",
            "file_not_in_buffer_alert": "❌ Файл не найден в памяти. Возможно, бот перезапускался.",
            # endregion
            
            # region ----- Исполнитель -----
            "executor_accepted_work_alert": "✅ Заказ принят.",
            "executor_accepted_work_message": "✅ Вы приняли заказ в работу.",
            "admin_executor_accepted_notification": "✅ Исполнитель {executor_name} принял заказ #{order_id}.",
            "executor_declined_work_alert": "🔁 Вы отказались.",
            "executor_declined_work_message": "🔁 Вы отказались от заказа.",
            "admin_executor_declined_notification": "🔁 Исполнитель {executor_name} отказался от #{order_id}.",
            "executor_ask_file_upload": "📎 Прикрепите готовый файл:",
            "executor_ask_file_comment": "💬 Добавьте комментарий (или 'нет'):",
            "file_not_found": "❌ Файл не найден.",
            "executor_new_order_notification": "📌 <b>Вам назначен новый заказ!</b>\n\n🧾 <b>ID заказа:</b> {order_id}\n<b>Тип работы:</b> {type}\n<b>Тема:</b> {topic}\n<b>Язык:</b> {lang_exec}\n<b>Объём:</b> {volume}\n<b>Дедлайн:</b> {deadline}\n\n💬 <b>Комментарий:</b> {comment}\n\n📄 <i>Файл от клиента (если есть) будет в следующем сообщении.</i>\n\nПожалуйста, подтвердите принятие заказа.",
            "executor_accept_button": "✅ Принять",
            "executor_decline_button": "❌ Отказаться",
            "executor_file_sent_for_approval": "✅ Файл отправлен на проверку.",
            "executor_file_rejected_with_reason": "❌ <b>Ваш файл по заказу #{order_id} отклонен</b>\n\n<b>Комментарий администратора:</b>\n<i>{reason}</i>\n\nПожалуйста, внесите правки и сдайте работу заново.",
            "finish_order_button": "📤 Сдать готовую работу",
            "executor_submit_revision_button": "📤 Отправить исправления",
            "executor_attach_revised_file_prompt": "📎 Прикрепите исправленный файл:",
            # endregion
        },
        Locale.UZ: {
            # region ----- Основные и Пользовательские -----
            "main_menu": "📋 Asosiy menyu:",
            "about_us": "ℹ️ <b>Biz haqimizda:</b>\n\nChunmadim.uz — talabalar uchun yordam: kurs ishlari, diplomlar, maqolalar, loyihalar. Tayyorgarlik jarayonini siz uchun oson, tez va qulay qilamiz.",
            "price_list": "💰 <b>Bizning amaldagi narxlarimiz:</b>",
            "back_button": "⬅️ Ortga",
            "skip_button": "O'tkazib yuborish",
            "cancel_button": "❌ Bekor qilish",
            "confirm_button": "✅ Tasdiqlash",
            "processing_order": "⏳ Buyurtmangiz qayta ishlanmoqda, iltimos, kuting...",
            "order_button": "📋 Buyurtma berish",
            "my_orders_button": "📋 Mening buyurtmalarim",
            "ask_question_button": "🤖 AIga savol berish",
            "faq_button": "❓ Ko'p beriladigan savollar",
            "about_us_button": "ℹ️ Biz haqimizda",
            "price_button": "💰 Narxlar",
            "support_button": "👨‍💻 Texnik yordam",
            "ask_type_of_work": "📝 Ish turini tanlang:",
            "ask_subject": "📚 Fan nomini kiriting:",
            "ask_topic": "📝 Ish mavzusini kiriting:",
            "ask_language": "🌐 Bajariladigan tilni tanlang:",
            "ask_volume": "📄 Ish hajmini ko'rsating (betlar yoki so'zlar):",
            "invalid_volume_format": "❌ Iltimos, hajmni faqat raqamlar bilan kiriting (masalan: 10).",
            "ask_deadline": "📆 Oxirgi muddatni KK.OO.YYYY formatida ko'rsating (masalan, 23.09.2025):",
            "invalid_date_format": "❌ Sana formati noto'g'ri. Iltimos, sanani KK.OO.YYYY formatida kiriting (masalan, 23.09.2025).",
            "ask_antiplag": "🛡️ Antiplagiat kerakmi?",
            "ask_file": "📎 Vazifa faylini biriktiring (agar mavjud bo'lsa), yoki 'O'tkazib yuborish' tugmasini bosing.",
            "ask_file_error": "Iltimos, hujjatni biriktiring yoki 'O'tkazib yuborish' tugmasini bosing.",
            "ask_comment": "💬 Vazifaga izoh qo'shing:",
            "ask_name": "👤 Ismingizni kiriting:",
            "invalid_name_format": "❌ Iltimos, ismni faqat harflar yordamida kiriting.",
            "ask_phone": "📱 Telefon raqamingizni formatda kiriting, misol (+998911234567):",
            "invalid_phone_format": "❌ Raqam formati noto'g'ri. Iltimos, raqamni +998XXXXXXXXX formatida kiriting (masalan: +998911234567).",
            "ask_difficulty": "📊 Vazifa murakkabligini baholang:",
            "calculating_price": "⏳ Buyurtmangiz narxi hisoblanmoqda...",
            "order_summary": "📋 <b>Sizning buyurtmangiz</b>\n\n<b>Ish turi:</b> {type}\n<b>Fan:</b> {subject}\n<b>Mavzu:</b> {topic}\n<b>Til:</b> {lang_exec}\n<b>Hajmi:</b> {volume}\n<b>Muddat:</b> {deadline}\n<b>Antiplagiat:</b> {antiplag}\n<b>Murakkabligi:</b> {difficulty}\n\n<b>Xizmatlar:</b>\n- Asosiy ish: {base_price} so'm{antiplag_details}\n\n💰 <b>Jami to'lov: {total_price} so'm</b>",
            "order_cancelled": "❌ Buyurtma bekor qilindi.",
            "please_confirm_order": "❗ Iltimos, buyurtmani tasdiqlang yoki bekor qiling.",
            "order_payment_details": "✅ <b>Buyurtma rasmiylashtirildi!</b>\n\n💳 Jami: <b>{price} so'm</b>\n<b>Karta:</b> <code>{card_number}</code>\n<b>Qabul qiluvchi:</b> {recipient_name}\n\n📝 To'lov o'tkazayotganingizda ushbu kodni izohida ko'rsating: <b>{payment_comment}</b>\n\nTo'lovdan so'ng, chek skrinshotini bu yerga rasm yoki hujjat ko'rinishida yuboring.",
            "sending_check_to_admin": "⏳ Chek administratorga tekshirish uchun yuborilmoqda...",
            "final_thanks_admin_review": "✅ Sizning chekingiz tekshirish uchun yuborildi. Tez orada siz bilan bog'lanamiz.",
            "loading_orders": "⏳ Buyurtmalaringiz yuklanmoqda...",
            "no_orders_yet": "📂 Sizda hali buyurtmalar yo'q.",
            "order_ready_summary": "✅ <b>Buyurtma tayyor!</b>\n\n🧾 <b>Buyurtma raqami:</b> {order_id}\n💰 <b>Summa:</b> {price} so'm\n📌 <b>Ish turi:</b> {type}\n📝 <b>Mavzu:</b> {topic}",
            "send_for_revision_button": "📤 Qayta ishlashga yuborish",
            "order_not_found": "❌ Buyurtma topilmadi.",
            "revision_request_sent": "✅ Buyurtma qayta ishlash uchun yuborildi.",
            "user_payment_approved": "✅ #{order_id} raqamli buyurtmangiz uchun to'lov tasdiqlandi!",
            "user_order_declined": "❌ #{order_id} raqamli buyurtmangiz rad etildi.\nSabab: {reason}",
            "user_order_is_ready": "✅ <b>Sizning buyurtmangiz tayyor!</b>\nRaqami: {order_id}",
            "ask_revision_comment": "📝 Qanday tuzatishlar kerakligini tavsiflang:",
            "ask_support_question": "Iltimos, savolingizni yoki muammoingizni bitta xabarda yozing. Biz uni administratorga yuboramiz.",
            "support_question_sent": "✅ Rahmat! Sizning xabaringiz administratorga yuborildi. Javobni kuting.",
            "support_reply_from_admin": "<b>✉️ Texnik yordamdan javob:</b>\n\n<i>{answer}</i>",
            "ai_chat_welcome": "🤖 Siz AI bilan suhbat rejimiga kirdingiz. Savolingizni bering. Chiqish uchun quyidagi tugmani bosing.",
            "ai_chat_processing": "⏳ O'ylayapman...",
            "ai_chat_stop_button": "⬅️ Suhbatni yakunlash",
            "ai_chat_stopped": "Siz AI bilan suhbat rejimidan chiqdingiz. Endi siz asosiy menyudasiz.",
            "subscribe_prompt": "Davom etish uchun, iltimos, kanalimizga obuna bo'ling.",
            "subscribe_button": "➡️ Kanalga o'tish",
            "check_subscription_button": "✅ Men obuna bo'ldim",
            "not_subscribed_alert": "Siz hali obuna bo'lmadingiz. Iltimos, obuna bo'ling va qayta urining.",
            "faq_text": """<b>Tez-tez so‘raladigan savollar (FAQ)</b>

📌 <b>Buyurtmalar haqida</b>

<b>1. Qanday qilib buyurtma berish mumkin?</b>
«📋 Buyurtma berish» tugmasini bosing va qisqa shaklni to‘ldiring.

<b>2. Faqat ishning bir qismini buyurtma qilish mumkinmi?</b>
Ha, albatta. Biz ishning xohlagan qismini bajarishimiz mumkin.

<b>3. Tayyor ishni qayta ishlash mumkinmi?</b>
Ha, biz ishingizni tekshirib, tuzatishlar kiritishimiz yoki unikaligini oshirishimiz mumkin.

<b>4. Diplom ishiga taqdimot ham buyurtma qilish mumkinmi?</b>
Ha. Siz taqdimot va himoya nutqini ham alohida buyurtma qilishingiz mumkin.

📌 <b>Muddatlar haqida</b>

<b>5. Ishlarni qancha vaqt ichida bajarasiz?</b>
Standart muddatlar: referat — 2 kundan, kurs ishi — 3 kundan, diplom ishi — 10 kundan. Hammasi murakkablikka bog‘liq.

<b>6. Shoshilinch (1–2 kunda) buyurtma berish mumkinmi?</b>
Ha, mumkin. Narxi biroz yuqoriroq bo‘ladi.

📌 <b>Narx va to‘lov haqida</b>

<b>7. Ish qancha turadi?</b>
Narx individual hisoblanadi. Shaklni to‘ldiring, biz 15 daqiqa ichida bepul hisob-kitob qilamiz.

<b>8. Narx qanday shakllanadi?</b>
Narx ish turiga, faniga, sahifa soniga, unikalik talabiga va muddatga bog‘liq.

<b>9. To‘lovni bo‘lib to‘lash mumkinmi?</b>
Yo‘q, hozircha biz faqat 100% oldindan to‘lovni qabul qilamiz.

<b>10. Qanday to‘lov usullarini qabul qilasiz?</b>
Biz bank o‘tkazmalari orqali (Click, Payme) to‘lovni qabul qilamiz.

📌 <b>Sifat haqida</b>

<b>11. Ishning unikaligiga qanday ishonch hosil qilaman?</b>
Biz tayyor ish bilan birga antiplagiat tekshiruv hisobotini ham taqdim etamiz.

<b>12. Ish tayyor bo‘lgandan keyin tuzatishlar kiritish mumkinmi?</b>
Ha, ilmiy rahbaringiz talabiga ko‘ra, bepul tuzatishlar kiritamiz.

📌 <b>Maxfiylik haqida</b>

<b>13. O‘qituvchim buyurtma qilganimni bilib qoladimi?</b>
Yo‘q, bu istisno. Biz 100% maxfiylikni kafolatlaymiz.

<b>14. Mening ma’lumotlarimni kim ko‘radi?</b>
Buyurtma haqidagi ma’lumotni faqat shaxsiy menejeringiz ko‘radi.

📌 <b>Qo‘llab-quvvatlash haqida</b>

<b>15. Savollarim bo‘lsa, kimga murojaat qilaman?</b>
Barcha savollar bo‘yicha «👨‍💻 Texnik yordam» tugmasini bosing.""",
            # endregion
        },
    }
    
    @classmethod
    def get_message(cls, locale: Locale, key: str, **kwargs: Any) -> str:
        try:
            locale_messages = cls._messages.get(locale)
            if not locale_messages or key not in locale_messages:
                locale_messages = cls._messages[Locale.RU]
            message_template = locale_messages.get(key, f"[NO TRANSLATION: {key}]")
            required_keys = {fn for _, fn, _, _ in Formatter().parse(message_template) if fn is not None}
            safe_kwargs = {**kwargs, **{k: f"{{{k}}}" for k in required_keys if k not in kwargs}}
            return message_template.format(**safe_kwargs)
        except Exception as e:
            print(f"Localization error: {str(e)}")
            return f"[ERROR: {key}]"

localization = Localization()