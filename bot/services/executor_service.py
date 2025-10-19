# bot/services/executor_service.py

import asyncio
from typing import List, Dict, Optional
from bot.services.gsheet import gsheet_service 

class ExecutorService:
    def __init__(self, gsheet_client):
        self.gsheet = gsheet_client
        self.sheet_name = "Executors"

    async def get_executors(self) -> List[Dict]:
        def _sync_get():
            try:
                sheet = self.gsheet._get_sheet(self.sheet_name)
                records = sheet.get_all_records()
                return [{key.lower(): value for key, value in record.items()} for record in records]
            except Exception as e:
                print(f"Ошибка при получении исполнителей: {e}")
                return []
        return await asyncio.to_thread(_sync_get)

    async def get_executor_id_by_name(self, name: str) -> Optional[int]:
        executors = await self.get_executors()
        for executor in executors:
            if executor.get("name", "").strip().lower() == name.strip().lower():
                return executor.get("id")
        return None

    async def add_executor(self, name: str, user_id: int) -> bool:
        def _sync_add():
            try:
                sheet = self.gsheet._get_sheet(self.sheet_name)
                records = sheet.get_all_records()
                if any(str(e.get('id')) == str(user_id) or e.get('name') == name for e in records):
                    return False
                sheet.append_row([user_id, name])
                return True
            except Exception as e:
                print(f"Ошибка добавления исполнителя: {e}")
                return False
        return await asyncio.to_thread(_sync_add)

    async def remove_executor(self, user_id: int) -> bool:
        def _sync_remove():
            try:
                sheet = self.gsheet._get_sheet(self.sheet_name)
                cell = sheet.find(str(user_id), in_column=1)
                if cell:
                    sheet.delete_rows(cell.row)
                    return True
                return False
            except Exception as e:
                print(f"Ошибка удаления исполнителя: {e}")
                return False
        return await asyncio.to_thread(_sync_remove)

executor_service = ExecutorService(gsheet_service)