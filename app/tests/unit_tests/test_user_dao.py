"""Проверка поиска существующих и отсутствующих пользователей по ID."""

import pytest

from app.users.dao import UserDAO


@pytest.mark.parametrize(
    "user_id,email,is_exist",
    [
        (1, "admin@example.com", True),
        (2, "alice@example.com", True),
        (52, "anyEmail@ex.com", False),
    ],
)
async def test_user_find_by_id(
    user_id: int, email: str, is_exist: bool
) -> None:
    """Тест DAO, поиск пользователя по id."""
    user = await UserDAO.find_by_id(user_id)

    if is_exist:
        assert user
        assert user.id == user_id
        assert user.email == email
    else:
        assert not user
