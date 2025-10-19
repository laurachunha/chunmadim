from typing import Dict, Any, Optional

class FileDeliveryBuffer:
    """Класс для управления временным буфером файлов от исполнителей."""
    _buffer: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def add(cls, order_id: str, file_data: Dict[str, Any]) -> None:
        cls._buffer[order_id] = file_data

    @classmethod
    def get(cls, order_id: str) -> Optional[Dict[str, Any]]:
        return cls._buffer.get(order_id)

    @classmethod
    def remove(cls, order_id: str) -> None:
        cls._buffer.pop(order_id, None)