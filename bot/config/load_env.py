import os
from dotenv import load_dotenv

def load_config():
    load_dotenv()
    return {
        "BOT_TOKEN": os.getenv("BOT_TOKEN"),
        "ADMIN_IDS": os.getenv("ADMIN_IDS", ""),
        "GSHEET_CREDS_PATH": os.getenv("GSHEET_CREDS_PATH"),
        "SPREADSHEET_NAME": os.getenv("SPREADSHEET_NAME"),
        "PRICE_SHEET_NAME": os.getenv("PRICE_SHEET_NAME"),
        "EXECUTOR_GROUP_ID": os.getenv("EXECUTOR_GROUP_ID"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "USE_FAKE_MODE": os.getenv("USE_FAKE_MODE", "False") == "True"
    }
