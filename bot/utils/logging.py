from functools import wraps
import logging
from typing import Callable, Any
import traceback
import asyncio
def log_errors(func: Callable) -> Callable:
    """
    Декоратор для логирования ошибок в функциях.
    
    Пример использования:
    @log_errors
    async def my_handler(...):
        ...
    """
    @wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logging.error(
                f"Error in {func.__name__}: {str(e)}\n"
                f"Traceback: {traceback.format_exc()}"
            )
            raise  # Можно заменить на return None или обработку ошибки

    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logging.error(
                f"Error in {func.__name__}: {str(e)}\n"
                f"Traceback: {traceback.format_exc()}"
            )
            raise

    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper