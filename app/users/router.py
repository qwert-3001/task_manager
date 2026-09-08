"""Маршруты API для регистрации и управления пользователями.

Модуль предоставляет регистрацию, аутентификацию, обновление профиля,
а также административное чтение и удаление пользователей.
"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.users.auth import (
    authenticate_user,
    create_access_token,
    get_password_hash,
)
from app.users.dao import UserDAO
from app.users.dependencies import get_current_admin_user, get_current_user
from app.users.models import User
from app.users.schemas import SUserAuth, SUserRead, SUserRegister, SUserUpdate

router = APIRouter(prefix="/users", tags=["Users & auth"])


@router.post("/register")
async def user_register(user_data: SUserRegister) -> SUserRead | None:
    """Создание пользователя."""
    existing_user = await UserDAO.find_one_or_none(email=user_data.email)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь уже существует.",
        )  # TODO Вынести в отдельный модуль ошибки

    hash_password = get_password_hash(user_data.password)

    user_id = await UserDAO.add(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password,
    )
    return await UserDAO.find_one_or_none(id=user_id)


@router.post("/login")
async def login_user(response: Response, user_data: SUserAuth) -> dict:
    """Залогиниться, с созданием нового токена."""
    user = await authenticate_user(user_data.email, user_data.password)

    access_token = create_access_token({"sub": str(user.id)})
    response.set_cookie(
        "login_access_token",
        access_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    return {"message": "Успешная авторизация."}


@router.post("/logout")
async def logout(response: Response) -> None:
    """Выйти из аккаунта."""
    response.delete_cookie(
        "login_access_token", httponly=True, secure=False, samesite="lax"
    )


@router.put("/{user_id}")
async def user_update(
    user_id: int,
    user_data: SUserUpdate,
    current_user: User = Depends(get_current_user),
) -> SUserRead | None:
    """Обновление данных пользователя."""
    existing_user = await UserDAO.find_by_id(user_id)

    if not existing_user:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )  # TODO  вынесте в отдельный файл ошибки

    if not user_data:
        return await UserDAO.find_by_id(user_id)

    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для изменения данных.",
        )  # TODO Вынести в отдельный модуль ошибки

    update_data = user_data.model_dump(exclude_unset=True)

    if "email" in update_data and update_data["email"] != existing_user.email:
        email_owner = await UserDAO.find_one_or_none(
            email=update_data["email"]
        )
        if email_owner:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email уже занят."
            )

    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(
            update_data.pop("password")
        )

    try:
        update_user = await UserDAO.update(id=user_id, **update_data)
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Не удалось обновить пользователя.'
        ) from exc  # TODO  вынести в отдельный файл ошибки

    return update_user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int, current_user: User = Depends(get_current_admin_user)
) -> dict:
    """Удаление пользователя по ID."""
    existing_user = await UserDAO.find_by_id(user_id)

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден.",
        )  # TODO вынести в отдельный файл ошибки

    await UserDAO.delete(user_id)
    return {"message": f"Пользователь {user_id} успешно удален"}


@router.get("")
async def get_all_users(
    current_user: User = Depends(get_current_admin_user),
) -> list[SUserRead]:
    """Получить список всех пользователей."""
    return await UserDAO.find_all()


@router.get("/me", response_model=SUserRead)
async def get_user_info(
    current_user: User = Depends(get_current_user),
) -> User:
    """Показать все данные об авторизированном пользователе."""
    return current_user


@router.get("/{user_id}")
async def get_user_by_id(
    user_id: int, current_user: User = Depends(get_current_admin_user)
) -> SUserRead | None:
    """Возвращает одного пользователя по id."""
    return await UserDAO.find_by_id(user_id)
