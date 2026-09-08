"""Схемы валидации и сериализация данных задач."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.tasks.models import TaskStatus
from app.users.schemas import SUserRead

TaskName = Annotated[str, Field(min_length=2, max_length=70)]
TaskDescription = Annotated[str, Field(max_length=500)]


class STaskRead(BaseModel):
    """Данные задачи для ответа API с поддержкой чтения ORM-объектов.

    Attributes:
        id: Идентификатор задачи.
        name: Название длиной от 2 до 70 символов.
        description: Описание до 500 символов или `None`.
        status: Текущий статус задачи.
        user: Данные владельца или `None`, если владелец отсутствует.

    """

    id: int
    name: TaskName
    description: TaskDescription | None
    status: TaskStatus
    user: SUserRead | None

    model_config = ConfigDict(
        from_attributes=True
    )


class STaskCreate(BaseModel):
    """Данные для создания задачи.

    Attributes:
        name: Название длиной от 2 до 70 символов.
        description: Описание до 500 символов, по умолчанию `None`.
        status: Обязательный начальный статус задачи.

    """

    name: TaskName
    description: TaskDescription | None = None
    status: TaskStatus


class STaskUpdate(BaseModel):
    """Данные для частичного обновления задачи.

    Все поля можно пропустить. Явный `None` запрещён для названия
    и статуса, но допустим для описания и владельца.

    Attributes:
        name: Новое название длиной от 2 до 70 символов.
        description: Новое описание до 500 символов или `None` для очистки.
        status: Новый статус задачи.
        user_id: Идентификатор владельца или `None` для снятия назначения.

    """

    name: TaskName | None = None
    description: TaskDescription | None = None
    status: TaskStatus | None = None
    user_id: int | None = None

    @field_validator('name', 'status')
    @classmethod
    def reject_null(cls, value: str | None) -> str:
        """Отклонить явно переданный `None` для названия или статуса.

        Args:
            value: Значение поля после проверки его типа.

        Returns:
            Переданное значение, если оно не равно `None`.

        Raises:
            ValueError: Если значение поля равно `None`.

        """
        if value is None:
            raise ValueError("Поле не может быть null")
        return value
