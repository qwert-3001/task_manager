from typing import Any, TypeVar

from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.database import Base, async_session_maker
from app.tasks.models import Task

T = TypeVar("T", bound=Base)


class BaseDAO[T: Base]:
    """Базовый класс для DAO. Тут находятся все базовые операции."""

    model: type[T]

    @classmethod
    async def find_one_or_none(cls, **filter_by: Any) -> T | None:
        """Поиск одной записи по фильтрам или вернуть None, если ничего не найдено."""
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def add(cls, **user_data) -> int:
        """Добавляет запись в БД, возвращает id."""
        async with async_session_maker() as session:
            query = (
                insert(cls.model).values(**user_data).returning(cls.model.id)
            )
            res = await session.execute(query)
            await session.commit()
            return res.scalar_one()

    @classmethod
    async def update(cls, id: int, **data) -> T | None:
        """Обновление данных в БД."""
        async with async_session_maker() as session:
            query = (
                update(cls.model)
                .where(cls.model.id == id)
                .values(**data)
                .returning(cls.model)
            )
            try:
                res = await session.execute(query)
                await session.commit()
                return res.scalar_one_or_none()
            except IntegrityError:
                await session.rollback()
                raise

    @classmethod
    async def find_all(cls, **filter_by) -> list[T]:
        """Поиск всех записей по фильтру."""
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .filter_by(**filter_by)
                )
            res = await session.execute(query)
            return list(res.scalars().all())

    @classmethod
    async def find_by_id(cls, find_id: int) -> T | None:
        """Поиск записи по id."""
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .filter_by(id=find_id)
                )
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def delete(cls, model_id: int) -> None:
        """Удаление в БД."""
        async with async_session_maker() as session:
            query = (
                delete(cls.model)
                .where(cls.model.id == model_id))
            await session.execute(query)
            await session.commit()
