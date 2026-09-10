"""ORM-модель задачи и перечень её статусов."""

from enum import StrEnum

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.users.models import User


class TaskStatus(StrEnum):
    """Описание какие статусы могут быть."""

    BACKLOG = "Backlog"
    IN_PROGRESS = "In_progress"
    REVIEW = "To_review"
    TESTING = "Testing"
    PAUSE = "Pause"
    READY = "Ready"


class Task(Base):
    """Описание модели Task."""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(70), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(
        nullable=False,
        default=TaskStatus.BACKLOG.value,
        server_default=TaskStatus.BACKLOG.value,
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    user: Mapped[User | None] = relationship(back_populates="tasks")
