"""Операции доступа к данным задач.

Модуль предоставляет запросы к базе данных для получения и обновления
задач с загрузкой связанных пользователей.
"""
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.dao.base import BaseDAO
from app.database import async_session_maker
from app.tasks.models import Task


class TaskDAO(BaseDAO):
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
    async def find_by_id_with_user(cls, task_id: int) -> Task | None:
        """Получить задачу по ID вместе с её владельцем.

        Args:
            task_id: Идентификатор задачи.

        Returns:
            Найденная задача или `None`, если задача отсутствует.

        """
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .options(joinedload(Task.user))
                .where(Task.id == task_id)
            )
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def update(cls, id: int, **data: str | int | None) -> Task | None:
        """Обновить задачу и вернуть её актуальные данные.

        Args:
            id: Идентификатор обновляемой задачи.
            **data: Поля задачи и их новые значения.

        Returns:
            Обновлённая задача или `None`, если задача отсутствует.

        Raises:
            IntegrityError: Если новые данные нарушают ограничения БД.

        """
        async with async_session_maker() as session:
            query = (
                update(cls.model)
                .where(cls.model.id == id)
                .values(**data)
                .options(joinedload(Task.user))
                .returning(cls.model)
            )
            try:
                res = await session.execute(query)
                await session.commit()
                return res.scalar_one_or_none()
            except IntegrityError:
                await session.rollback()
                raise
