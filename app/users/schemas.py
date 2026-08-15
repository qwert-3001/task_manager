from pydantic import BaseModel, ConfigDict, EmailStr

from app.users.models import UserRole


class SUserAuth(BaseModel):
    """Схема регистрации пользователя."""

    name: str
    email: EmailStr
    password: str


class SUserRead(BaseModel):
    """Базовое чтение пользователя."""

    id: int
    name: str
    email: EmailStr
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


class SUserUpdate(BaseModel):
    """Съема обновления пользователя."""

    name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
