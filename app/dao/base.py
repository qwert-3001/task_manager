"""Базовый DAO для получения, создания, обновления и удаления записей."""
from typing import TypeVar

from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.database import Base, async_session_maker

T = TypeVar("T", bound=Base)


class BaseDAO[T: Base]:
    """Базовый класс для DAO. Тут находятся все базовые операции."""

    model: type[T]

    @classmethod
    async def find_one_or_none(cls, **filter_by: object) -> T | None:
        """Найти одну запись по указанным фильтрам.

        Args:
            **filter_by: Имена полей модели и значения для фильтрации.

        Returns:
            Найденная запись или `None`, если совпадений нет.

        Raises:
            MultipleResultsFound: Если фильтрам соответствует больше одной
                записи.

        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def add(cls, **user_data: object) -> int:
        """Создать запись и сохранить изменения в БД.

        Args:
            **user_data: Поля модели и значения для новой записи.

        Returns:
            Идентификатор созданной записи.

        Raises:
            IntegrityError: Если данные нарушают ограничения БД.

        """
        async with async_session_maker() as session:
            query = (
                insert(cls.model).values(**user_data).returning(cls.model.id)
            )
            res = await session.execute(query)
            await session.commit()
            return res.scalar_one()

    @classmethod
    async def update(cls, id: int, **data: object) -> T | None:
        """Обновить запись по идентификатору и сохранить изменения в БД.

        Args:
            id: Идентификатор обновляемой записи.
            **data: Поля записи и их новые значения.

        Returns:
            Обновлённая запись или `None`, если запись отсутствует.

        Raises:
            IntegrityError: Если данные нарушают ограничения БД.
                Перед повторным выбросом исключения транзакция откатывается.

        """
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
    async def find_all(cls, **filter_by: object) -> list[T]:
        """Найти все записи по указанным фильтрам.

        Args:
            **filter_by: Имена полей модели и значения для фильтрации.
                Если фильтры не переданы, выбираются все записи.

        Returns:
            Список найденных записей. Если совпадений нет, список пуст.

        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            res = await session.execute(query)
            return list(res.scalars().all())

    @classmethod
    async def find_by_id(cls, find_id: int) -> T | None:
        """Найти запись по идентификатору.

        Args:
            find_id: Идентификатор искомой записи.

        Returns:
            Найденная запись или `None`, если запись отсутствует.

        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(id=find_id)
            res = await session.execute(query)
            return res.scalar_one_or_none()

    @classmethod
    async def delete(cls, model_id: int) -> None:
        """Удалить запись по идентификатору и сохранить изменения в БД.

        Если запись отсутствует, операция не изменяет данные.

        Args:
            model_id: Идентификатор удаляемой записи.

        Raises:
            IntegrityError: Если удаление нарушает ограничения БД.

        """
        async with async_session_maker() as session:
            query = delete(cls.model).where(cls.model.id == model_id)
            await session.execute(query)
            await session.commit()
