"""Операции доступа к данным задач.

Модуль предоставляет запросы к базе данных для получения и обновления
задач с загрузкой связанных пользователей.
"""

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.dao.base import BaseDAO
from app.database import async_session_maker
from app.tasks.models import Task


class TaskDAO(BaseDAO[Task]):
    """Базовый DAO для задач."""

    model = Task

    @classmethod
    async def find_all(cls, **filter_by: str | int | None) -> list[Task]:
        """Получить задачи с загруженными владельцами.

        Args:
            **filter_by: Поля модели и значения для фильтрации задач.

        Returns:
            Список найденных задач.
        """
        async with async_session_maker() as session:
            query = (
                select(Task)
                .options(joinedload(Task.user))
                .filter_by(**filter_by)
            )
            res = await session.execute(query)
            return list(res.scalars().all())

    @classmethod
    async def find_by_id(cls, find_id: int) -> Task | None:
        """Получить задачу по ID вместе с её владельцем.

        Args:
            find_id: Идентификатор задачи.

        Returns:
            Найденная задача или `None`, если задача отсутствует.
        """
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .options(joinedload(Task.user))
                .where(cls.model.id == find_id)
            )
            res = await session.execute(query)
            return res.scalar_one_or_none()
