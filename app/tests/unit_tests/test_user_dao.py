"""Проверка поиска существующих и отсутствующих пользователей по ID."""

import pytest

from app.tests.constants import (
    ADMIN_EMAIL,
    ADMIN_ID,
    ALICE_EMAIL,
    ALICE_ID,
    NOT_EXISTING_USER_ID,
)
from app.users.dao import UserDAO


@pytest.mark.parametrize(
    "user_id,email,is_exist",
    [
        (ADMIN_ID, ADMIN_EMAIL, True),
        (ALICE_ID, ALICE_EMAIL, True),
        (NOT_EXISTING_USER_ID, "anyEmail@ex.com", False),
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
