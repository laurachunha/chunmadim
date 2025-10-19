# bot/services/config_service.py

import json
import asyncio
from bot.config.settings import settings

class ConfigService:
    def __init__(self, config_path):
        self.config_path = config_path

    def _load_config(self):
        """Синхронная функция для чтения файла."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Если файл не найден или пуст, возвращаем пустую структуру
            return {"payment_details": {}}

    def _save_config(self, data):
        """Синхронная функция для записи файла."""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    async def get_payment_details(self) -> dict:
        """Асинхронно получает реквизиты для оплаты."""
        # Выполняем блокирующую операцию чтения в отдельном потоке
        config = await asyncio.to_thread(self._load_config)
        return config.get("payment_details", {
            "card_number": "Не указано",
            "recipient_name": "Не указано"
        })

    async def set_payment_details(self, new_details: str):
        """Асинхронно обновляет реквизиты для оплаты."""
        def _sync_set():
            """Внутренняя синхронная функция для всей логики."""
            parts = new_details.split(' ', 1)
            if len(parts) < 2:
                return False, "Неверный формат."

            card_number = parts[0]
            recipient_name = parts[1]
            
            # Проверяем, что номер карты состоит из цифр
            if not card_number.isdigit():
                return False, "Номер карты должен состоять только из цифр."

            config = self._load_config()
            config["payment_details"] = {
                "card_number": card_number,
                "recipient_name": recipient_name
            }
            self._save_config(config)
            return True, "Реквизиты успешно обновлены."

        # Выполняем всю блокирующую логику в отдельном потоке
        return await asyncio.to_thread(_sync_set)

# Создаем экземпляр сервиса
config_service = ConfigService(settings.BASE_DIR / "data" / "config.json")