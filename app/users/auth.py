"""Хеширование паролей, аутентификация и создание токенов доступа."""

from datetime import UTC, datetime, timedelta

import jwt
from fastapi import HTTPException, status
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from pydantic import EmailStr

from app.config import settings
from app.users.dao import UserDAO

password_hash = PasswordHash((
    Argon2Hasher(),
    BcryptHasher(),
))


def get_password_hash(password: str) -> str:
    """Хеширует пароль и возвращает его."""
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверь пароль."""
    return password_hash.verify(plain_password, hashed_password)


async def authenticate_user(email: EmailStr, password: str):
    """Аутентификация пользователя."""
    user = await UserDAO.find_one_or_none(email=email)
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ошибка аутентификации, проверьте логин и пароль.",
        )  # TODO Вынести в отдельный модуль ошибки
    return user


def create_access_token(
    data: dict, expires_delta: timedelta | None = None
) -> str:
    """Создать токен."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encode_jwt
