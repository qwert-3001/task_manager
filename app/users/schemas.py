"""Схемы валидации и сериализация данных пользователя."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.users.models import UserRole

UserEmail = Annotated[EmailStr, Field(min_length=6, max_length=70)]
UserPassword = Annotated[str, Field(min_length=6, max_length=60)]
UserName = Annotated[str, Field(min_length=2, max_length=70)]


class SUserRegister(BaseModel):
    """Схема регистрации пользователя."""

    name: UserName
    email: UserEmail
    password: UserPassword


class SUserAuth(BaseModel):
    """Схема логина пользователя."""

    email: UserEmail
    password: UserPassword


class SUserRead(BaseModel):
    """Базовое чтение пользователя."""

    id: int
    name: UserName
    email: UserEmail
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


class SUserUpdate(BaseModel):
    """Схема обновления пользователя."""

    name: UserName | None = None
    email: UserEmail | None = None
    password: UserPassword | None = None

    @field_validator('name', 'email', 'password')
    @classmethod
    def reject_null(cls, value: str | None) -> str:
        """Проверка поля на null."""
        if value is None:
            raise ValueError("Поле не может быть null")
        return value
