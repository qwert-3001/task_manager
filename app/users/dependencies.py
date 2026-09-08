"""Получение текущего пользователя и проверка прав администратора."""

import jwt
from fastapi import Depends, HTTPException, Request, status

from app.config import settings
from app.users.dao import UserDAO
from app.users.models import User, UserRole


def get_token(request: Request) -> str:
    """Получить токен пользователя."""
    token = request.cookies.get("login_access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Необходимо авторизоваться, отсутствие учетных данных.",
        )  # TODO Вынести в отдельный модуль ошибки

    return token


async def get_current_user(token: str = Depends(get_token)) -> User:
    """Получить пользователя по проверенному токену доступа.

    Args:
        token: JWT из cookie, предоставленный зависимостью `get_token`.

    Returns:
        Пользователь, указанный в поле `sub` токена.

    Raises:
        HTTPException: С кодом 401, если токен недействителен, поле `sub`
            отсутствует или не преобразуется в ID, либо пользователь не найден.

    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не получилось подтвердить учетные данные.",
    )
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise credentials_error from None

    user = await UserDAO.find_by_id(user_id)
    if user is None:
        raise credentials_error

    return user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Проверка роли пользователя на админа."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь не является админом.",
        )  # TODO вынести в отдельный файл ошибки

    return current_user
