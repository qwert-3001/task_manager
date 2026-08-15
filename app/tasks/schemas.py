
from pydantic import BaseModel, ConfigDict

from app.tasks.models import TaskStatus
from app.users.schemas import SUserRead


class STaskRead(BaseModel):
    """Схема чтения записей задач."""

    id: int
    name: str
    description: str | None
    status: TaskStatus
    user: SUserRead

    model_config = ConfigDict(from_attributes=True)  # Нужно везде, где Pyndantic схема используется для сериализации ORM-объекта, то есть в SUserRead


class STaskCreate(BaseModel):
    """Схема создания задачи."""

    name: str
    description: str
    status: TaskStatus
    user_id: int  # TODO сделать возможность прикреплять несколько id


class STaskUpdate(BaseModel):
    """Схема обновления данных в задаче."""

    name: str
    description: str
    status: TaskStatus
    user_id: int  # TODO сделать возможность прикреплять несколько id
