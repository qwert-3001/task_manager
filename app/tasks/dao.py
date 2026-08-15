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
    async def find_all(cls, **filter_by):
        """Поиск всех задач с подгруженным пользователем."""
        async with async_session_maker() as session:
            query = (
                select(Task)
                .options(joinedload(Task.user))
                .filter_by(**filter_by)
                )
            res = await session.execute(query)
            return list(res.scalars().all())

    @classmethod
    async def find_by_id_with_user(cls, task_id: int):
        """Поиск задачи по id."""
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .options(joinedload(Task.user))
                .where(Task.id == task_id))
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def update(cls, id: int, **data):
        """Обновление данных задачи в БД."""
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
