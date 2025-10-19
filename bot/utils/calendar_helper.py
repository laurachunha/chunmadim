from aiogram3_calendar import SimpleCalendar

class RussianCalendar(SimpleCalendar):
    async def start_calendar(self, *args, **kwargs):
        """
        Переопределяем календарь для ручного перевода текста кнопок.
        """
        markup = await super().start_calendar(*args, **kwargs)
        # Переводим кнопки интерфейса
        for row in markup.inline_keyboard:
            for btn in row:
                btn.text = (
                    btn.text
                    .replace("Next month", "➡️ Следующий месяц")
                    .replace("Previous month", "⬅️ Предыдущий месяц")
                    .replace("Cancel", "❌ Отмена")
                )
        return markup


# Создаём экземпляр календаря
calendar = RussianCalendar()
