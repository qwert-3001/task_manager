"""Интеграционные тесты users API."""

import pytest
from httpx import AsyncClient

from app.tests.constants import (
    ALICE_EMAIL,
    ALICE_ID,
    ALICE_NAME,
    BOB_EMAIL,
    CORRECT_PASSWORD,
)


@pytest.mark.parametrize(
    "name,email,password,status_code",
    [
        ("newUserReg", "test@mail.com", CORRECT_PASSWORD, 200),
        ("newUserReg2", BOB_EMAIL, CORRECT_PASSWORD, 409),
        ("TestMan2", BOB_EMAIL, "test0987", 409),
        ("Scottish", "wrongEmail", "somePass123", 422),
    ],
)
async def test_user_register(
    name: str, email: str, password: str, status_code: int, ac: AsyncClient
) -> None:
    """Тест регистрации нового пользователя."""
    response = await ac.post(
        "/users/register",
        json={"name": name, "email": email, "password": password},
    )

    assert response.status_code == status_code


@pytest.mark.parametrize(
    "email,password,status_code",
    [
        (ALICE_EMAIL, CORRECT_PASSWORD, 200),
        (BOB_EMAIL, CORRECT_PASSWORD, 200),
        (BOB_EMAIL, "wrong_pass", 401),
    ],
)
async def test_user_login(
    email: str, password: str, status_code: int, ac: AsyncClient
) -> None:
    """Тест логина пользователя."""
    response = await ac.post(
        "/users/login", json={"email": email, "password": password}
    )

    assert response.status_code == status_code


@pytest.mark.parametrize(
    "email,password,status_code",
    [
        (ALICE_EMAIL, CORRECT_PASSWORD, 200),
        (BOB_EMAIL, CORRECT_PASSWORD, 200),
    ],
)
async def test_logout_user(
    email: str, password: str, status_code: int, ac: AsyncClient
) -> None:
    """Проверка выхода пользователя."""
    login_response = await ac.post(
        "/users/login", json={"email": email, "password": password}
    )
    login_access_token = "login_access_token"

    assert login_response.status_code == status_code
    assert login_access_token in ac.cookies

    logout_user = await ac.post("/users/logout")

    assert logout_user.status_code == status_code
    assert login_access_token not in ac.cookies

    user_response = await ac.get("/users/me")
    assert user_response.status_code == 401
    assert user_response.json()["detail"] == "Ошибка аутентификации"


@pytest.mark.parametrize(
    "user_id,name,email,password,expected_status",
    [
        (ALICE_ID, ALICE_NAME, ALICE_EMAIL, CORRECT_PASSWORD, 200),
        (ALICE_ID, ALICE_NAME, "alice_change@mail.com", CORRECT_PASSWORD, 200),
        (ALICE_ID, ALICE_NAME, "alice_change@email.com", "new_pass_123!", 200),
        (ALICE_ID, ALICE_NAME, BOB_EMAIL, "new_pass_123!", 409),
        (3, "Libovski", ALICE_EMAIL, CORRECT_PASSWORD, 403),
    ],
)
async def test_user_update(
    user_id: int,
    name: str,
    email: str,
    password: str,
    expected_status: int,
    authenticated_ac: AsyncClient,
) -> None:
    """Тест обновления пользователя."""
    response = await authenticated_ac.put(
        f"/users/{user_id}",
        json={
            "name": name,
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == expected_status

    if response.status_code == 200:
        user = response.json()

        assert user["name"] == name
        assert user["email"] == email
