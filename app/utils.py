"""Помогающие функции для проекта."""

from fastapi import HTTPException

from app.dao.base import BaseDAO
from app.database import Base


def reject_null(value: str | None) -> str:
    """Проверка поля на null."""
    if value is None:
        raise ValueError("Поле не может быть null")
    return value


async def find_or_404[T: Base](
    dao: type[BaseDAO[T]], id: int, not_found_exc: HTTPException
) -> T:
    """Найти запись или выкинуть ошибку 404."""
    res = await dao.find_by_id(id)

    if res is None:
        raise not_found_exc

    return res
