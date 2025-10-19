# bot/config/settings.py

import os
from dotenv import load_dotenv
from pathlib import Path
from typing import List

# Загрузка .env файла
BASE_DIR = Path(__file__).parent.parent.parent
env_path = BASE_DIR / '.env'
load_dotenv(env_path)

class Settings:
    BASE_DIR: Path = BASE_DIR

    # Telegram
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS: List[int] = [
        int(admin_id) for admin_id in os.getenv("ADMIN_IDS", "").split(",")
        if admin_id.strip().isdigit()
    ]
    CHANNEL_ID: str = os.getenv("CHANNEL_ID")

    # Google Sheets
    GSHEET_CREDS_PATH: str = os.getenv("GSHEET_CREDS_PATH", "creds.json")
    PRICE_SHEET_FILE: str = os.getenv("PRICE_SHEET_FILE")
    ORDERS_SHEET_FILE: str = os.getenv("ORDERS_SHEET_FILE")
    
    # Имена листов внутри файлов
    PRICE_SHEET_NAME: str = os.getenv("PRICE_SHEET_NAME", "Prices")
    ORDERS_SHEET_NAME: str = os.getenv("ORDERS_SHEET_NAME", "Orders")
    
    # Gemini AI
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")

    # Другие настройки
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

settings = Settings()