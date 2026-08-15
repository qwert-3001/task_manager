from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.users.auth import get_password_hash
from app.users.dao import UserDAO
from app.users.schemas import SUserAuth, SUserRead, SUserUpdate

router = APIRouter(prefix="/users", tags=["Users & auth"])


@router.post("")
async def user_register(user_data: SUserAuth) -> SUserRead | None:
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


@router.put("/{user_id}")
async def user_update(
    user_id: int,
    user_data: SUserUpdate) -> SUserRead | None:
    """Обновление данных пользователя."""
    existing_user = await UserDAO.find_by_id(user_id)
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT
        )  # TODO вынести в отдельный файл ошибки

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
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)  # TODO  вынесте в отдельный файл ошибки

    return update_user


@router.delete("{user_id}")
async def delete_user(user_id: int) -> dict:  # TODO добавить проверку админа
    """Удаление пользователя по ID."""
    existing_user = await UserDAO.find_by_id(user_id)

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь не найден.")  # TODO вынести в отдельный файл ошибки

    await UserDAO.delete(user_id)
    return {"message": f"Пользователь {user_id} успешно удален"}


@router.get("")
async def get_all_users() -> list[SUserRead]:  # TODO add проверку на админа
    """Получить список всех пользователей."""
    return await UserDAO.find_all()


@router.get("/{user_id}")
async def get_user_by_id(
    user_id: int) -> SUserRead | None:  # TODO добавить проверку на админа
    """Возвращает одного пользователя по id."""
    return await UserDAO.find_by_id(user_id)
