# bot/services/gsheet.py

import asyncio
import datetime
import random
import re
import time
from functools import lru_cache
from typing import Any, Dict, List, Optional

import gspread
from oauth2client.service_account import ServiceAccountCredentials

from bot.config.settings import settings


class OrderNotFoundError(Exception):
    pass

class UpdateFailedError(Exception):
    pass


class GSheetService:
    SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

    def __init__(self, config: dict):
        self.config = config
        self._client = None
        self._price_cache = {}
        self._last_price_update = 0

    @property
    def client(self):
        if self._client is None:
            try:
                creds = ServiceAccountCredentials.from_json_keyfile_name(self.config['creds_path'], self.SCOPE)
                self._client = gspread.authorize(creds)
            except Exception as e:
                raise ConnectionError(f"Failed to initialize GSheet client: {e}")
        return self._client

    def _get_sheet(self, sheet_name: str):
        if sheet_name == self.config['price_sheet']:
            workbook = self.client.open(self.config['price_file'])
        else:
            workbook = self.client.open(self.config['orders_file'])
        return workbook.worksheet(sheet_name)

    @lru_cache(maxsize=3)
    def get_headers(self, sheet_name: str) -> List[str]:
        sheet = self._get_sheet(sheet_name)
        return sheet.row_values(1)

    @staticmethod
    def normalize_text(text: Any) -> str:
        if not text: return ""
        return re.sub(r'[^a-zA-Zа-яА-Я]', '', str(text)).lower()

    async def refresh_price_cache(self) -> None:
        def _sync_refresh():
            try:
                sheet = self._get_sheet(self.config['price_sheet'])
                records = sheet.get_all_records()
                ru_prices, uz_prices = {}, {}
                for record in records:
                    ru_work_type, ru_price = str(record.get("type_ru", "")).strip(), str(record.get("price_ru", "")).strip()
                    if ru_work_type and ru_price: ru_prices[self.normalize_text(ru_work_type)] = ru_price
                    uz_work_type, uz_price = str(record.get("type_uz", "")).strip(), str(record.get("price_uz", "")).strip()
                    if uz_work_type and uz_price: uz_prices[self.normalize_text(uz_work_type)] = uz_price
                self._price_cache = {"ru": ru_prices, "uz": uz_prices}
                self._last_price_update = time.time()
            except Exception as e:
                raise ValueError(f"Could not update price cache: {e}")
        await asyncio.to_thread(_sync_refresh)

    async def get_price(self, work_type: str, lang: str = "ru") -> str:
        if time.time() - self._last_price_update > 300: await self.refresh_price_cache()
        normalized_work_type = self.normalize_text(work_type)
        lang_prices = self._price_cache.get(lang, self._price_cache.get("ru", {}))
        if exact_match := lang_prices.get(normalized_work_type): return exact_match
        for key, price in lang_prices.items():
            if key.startswith(normalized_work_type): return price
        return "not found"

    async def get_all_prices(self, lang: str) -> dict:
        def _sync_get_all():
            try:
                sheet = self._get_sheet(self.config['price_sheet'])
                records = sheet.get_all_records()
                prices = {}
                for record in records:
                    name, price = record.get(f"type_{lang}"), record.get(f"price_{lang}")
                    if name and price:
                        try:
                            currency = "so'm" if lang == 'uz' else "сум"
                            prices[name] = f"{int(price):,} {currency}".replace(',', ' ')
                        except (ValueError, TypeError): continue
                return prices
            except Exception as e:
                print(f"Ошибка при получении прайс-листа: {e}")
                return {}
        return await asyncio.to_thread(_sync_get_all)

    async def generate_order_id(self) -> str:
        def _sync_generate():
            try:
                sheet = self._get_sheet(self.config['orders_sheet'])
                rows = sheet.get_all_values()
                today_str = datetime.datetime.now().strftime("%Y%m%d")
                today_prefix = f"ORD-{today_str}"
                count = sum(1 for row in rows[1:] if row and str(row[0]).startswith(today_prefix))
                return f"{today_prefix}-{str(count + 1).zfill(3)}"
            except Exception:
                today_str = datetime.datetime.now().strftime("%Y%m%d")
                return f"ORD-{today_str}-{str(random.randint(100, 999))}"
        return await asyncio.to_thread(_sync_generate)

    async def insert_order(self, data: Dict[str, Any]) -> None:
        def _sync_insert():
            try:
                sheet = self._get_sheet(self.config['orders_sheet'])
                headers = self.get_headers(self.config['orders_sheet'])
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                row_data = {
                    "ID заказа": data.get("order_id"), "Дата создания": now, "Имя клиента": data.get("name"), 
                    "Телефон": data.get("phone"), "username": data.get("username"), "user_id": data.get("user_id"),
                    "Предмет": data.get("type"), "Тема работы": data.get("topic"), "Комментарий": data.get("comment"), 
                    "Язык": data.get("lang_exec"), "Объём": data.get("volume"), "Дедлайн": data.get("deadline"),
                    "Антиплагиат": data.get("antiplag"), "Сложность": data.get("difficulty"), "Сумма": data.get('price', 'not found'),
                    "Статус оплаты": data.get("status", "Ожидает оплаты"), "Код комментария": data.get("payment_comment"),
                    "file_id скриншота": data.get("payment_file_id", ""), "lang_code": data.get("language"),
                    "file_id задания от клиента": data.get("task_file_id", "")
                }
                new_row = [row_data.get(header, "—") for header in headers]
                sheet.append_row(new_row)
            except Exception as e:
                raise UpdateFailedError(f"Failed to insert order: {e}")
        await asyncio.to_thread(_sync_insert)

    async def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        def _sync_get():
            try:
                sheet = self._get_sheet(self.config['orders_sheet'])
                cell = sheet.find(order_id)
                if not cell: return None
                headers = self.get_headers(self.config['orders_sheet'])
                values = sheet.row_values(cell.row)
                order_data = dict(zip(headers, values))
                
                order_data['order_id'] = order_data.get('ID заказа')
                order_data['type'] = order_data.get("Предмет")
                order_data['topic'] = order_data.get("Тема работы")
                order_data['comment'] = order_data.get("Комментарий")
                order_data['lang_exec'] = order_data.get("Язык")
                order_data['language'] = order_data.get("Язык")
                order_data['volume'] = order_data.get("Объём")
                order_data['deadline'] = order_data.get("Дедлайн")
                order_data['price'] = order_data.get("Сумма")
                return order_data
            except Exception as e:
                raise ConnectionError(f"Failed to get order: {e}")
        return await asyncio.to_thread(_sync_get)

    async def get_all_orders(self) -> List[Dict[str, Any]]:
        def _sync_get_all():
            try:
                sheet = self._get_sheet(self.config['orders_sheet'])
                all_records = sheet.get_all_records()
                for record in all_records:
                    record['order_id'] = record.get('ID заказа')
                    record['type'] = record.get("Предмет")
                    record['topic'] = record.get("Тема работы")
                    record['comment'] = record.get("Комментарий")
                    record['deadline'] = record.get("Дедлайн")
                    record['price'] = record.get("Сумма")
                return all_records
            except Exception as e:
                raise ConnectionError(f"Failed to get all orders: {e}")
        return await asyncio.to_thread(_sync_get_all)

    async def update_order_field(self, order_id: str, field_name: str, value: Any) -> bool:
        def _sync_update():
            time.sleep(1.1) # Защита от превышения квот API Google
            try:
                sheet = self._get_sheet(self.config['orders_sheet'])
                cell = sheet.find(order_id, in_column=1)
                if not cell: raise OrderNotFoundError(f"Order {order_id} not found.")
                headers = self.get_headers(self.config['orders_sheet'])
                col_index = headers.index(field_name) + 1
                sheet.update_cell(cell.row, col_index, str(value))
                return True
            except (ValueError, gspread.exceptions.CellNotFoundError):
                raise KeyError(f"Column '{field_name}' not found.")
            except Exception as e:
                raise UpdateFailedError(f"Failed to update '{field_name}' for {order_id}: {e}")
        return await asyncio.to_thread(_sync_update)

    async def add_user_if_not_exists(self, user_id: int, username: str, first_name: str):
        def _sync_add_user():
            try:
                sheet = self._get_sheet("Users")
                cell = sheet.find(str(user_id), in_column=1)
                if cell is None:
                    join_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    new_row = [user_id, username, first_name, join_date, 'ru']
                    sheet.append_row(new_row)
            except gspread.exceptions.WorksheetNotFound:
                print("ОШИБКА: Лист 'Users' не найден.")
            except Exception as e:
                print(f"Ошибка при добавлении пользователя: {e}")
        await asyncio.to_thread(_sync_add_user)

    async def update_user_language(self, user_id: int, lang_code: str):
        def _sync_update_lang():
            try:
                sheet = self._get_sheet("Users")
                cell = sheet.find(str(user_id), in_column=1)
                if cell:
                    headers = self.get_headers("Users")
                    lang_col_index = headers.index("lang_code") + 1
                    sheet.update_cell(cell.row, lang_col_index, lang_code)
            except gspread.exceptions.WorksheetNotFound:
                print("ОШИБКА: Лист 'Users' не найден.")
            except (ValueError, gspread.exceptions.CellNotFoundError):
                print("ОШИБКА: Колонка 'lang_code' не найдена.")
            except Exception as e:
                print(f"Ошибка при обновлении языка: {e}")
        await asyncio.to_thread(_sync_update_lang)

    async def get_all_users(self) -> List[Dict[str, Any]]:
        def _sync_get_all():
            try:
                sheet = self._get_sheet("Users")
                return sheet.get_all_records()
            except gspread.exceptions.WorksheetNotFound:
                print("ОШИБКА: Лист 'Users' не найден.")
                return []
            except Exception as e:
                print(f"Ошибка при получении списка пользователей: {e}")
                return []
        return await asyncio.to_thread(_sync_get_all)

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        def _sync_get():
            try:
                sheet = self._get_sheet("Users")
                cell = sheet.find(str(user_id), in_column=1)
                if not cell: return None
                headers = self.get_headers("Users")
                values = sheet.row_values(cell.row)
                return dict(zip(headers, values))
            except gspread.exceptions.WorksheetNotFound:
                print("ОШИБКА: Лист 'Users' не найден.")
                return None
            except Exception as e:
                print(f"Ошибка при получении пользователя {user_id}: {e}")
                return None
        return await asyncio.to_thread(_sync_get)


gsheet_service = GSheetService({
    "creds_path": settings.GSHEET_CREDS_PATH,
    "price_file": settings.PRICE_SHEET_FILE,
    "price_sheet": settings.PRICE_SHEET_NAME,
    "orders_file": settings.ORDERS_SHEET_FILE,
    "orders_sheet": settings.ORDERS_SHEET_NAME,
})