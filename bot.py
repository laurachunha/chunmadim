# bot.py

import asyncio
import logging
from contextlib import suppress

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

# --- Импорты проекта ---
from bot.config.settings import settings
from bot.handlers.user import start, order, profile, ai_chat 
from bot.handlers.admin import (
    admin_panel, approval, assign_executor, file_approval, 
    broadcast, settings as settings_handler, finances
) 
from bot.handlers.executor import (confirm_assignment, delivery,
                                   send_result)

logger = logging.getLogger(__name__)

def register_all_routers(dp: Dispatcher) -> None:
    """Регистрирует все роутеры из обработчиков."""
    
    # Пользовательские обработчики  
    dp.include_router(start.router)
    dp.include_router(order.router)
    dp.include_router(profile.router)
    dp.include_router(ai_chat.router)
    
    # Обработчики администратора
    dp.include_router(admin_panel.router)
    dp.include_router(approval.router)
    dp.include_router(assign_executor.router)
    dp.include_router(file_approval.router)
    dp.include_router(broadcast.router)
    dp.include_router(settings_handler.router) 
    dp.include_router(finances.router)
    
    # Обработчики исполнителя
    dp.include_router(confirm_assignment.router)
    dp.include_router(delivery.router)
    dp.include_router(send_result.router)

    logger.info("Все обработчики успешно зарегистрированы.")

async def main():
    """Главная функция для запуска бота."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - [%(filename)s:%(lineno)d] - %(message)s",
    )
    logger.info("Starting bot...")

    bot = Bot(
        token=settings.BOT_TOKEN, 
        default=DefaultBotProperties(parse_mode="HTML")
    )
    
    dp = Dispatcher(storage=MemoryStorage())

    register_all_routers(dp)

    logger.info("Bot is running and ready to work!")
    
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.critical(f"An error occurred while running the bot: {e}", exc_info=True)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    with suppress(KeyboardInterrupt, SystemExit):
        asyncio.run(main())
            