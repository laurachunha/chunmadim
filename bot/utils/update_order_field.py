# bot/utils/update_order_field.py

import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

def update_order_field(order_id: str, field_name: str, new_value: str):
    """
    Обновляет указанное поле в строке заказа по ID заказа в Google Sheets.
    """
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(os.getenv("GSHEET_CREDS_PATH"), scope)
    client = gspread.authorize(creds)

    spreadsheet = client.open(os.getenv("ORDERS_SHEET_FILE"))
    sheet = spreadsheet.worksheet(os.getenv("ORDERS_SHEET_NAME"))

    records = sheet.get_all_records()
    header = sheet.row_values(1)

    try:
        col_index = header.index(field_name) + 1
    except ValueError:
        print(f"❌ Колонка '{field_name}' не найдена.")
        return

    for idx, row in enumerate(records, start=2):
        if str(row.get("ID заказа", "")).strip() == str(order_id).strip():
            try:
                sheet.update_cell(idx, col_index, new_value)
                print(f"✅ Поле '{field_name}' обновлено для заказа {order_id}.")
            except Exception as e:
                print(f"❌ Ошибка обновления Google Sheets: {e}")
            return

    print(f"❌ Заказ с ID {order_id} не найден.")
