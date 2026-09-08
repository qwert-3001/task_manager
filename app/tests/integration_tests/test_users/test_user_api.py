"""Интеграционные тесты users API."""
import pytest
from httpx import AsyncClient


@pytest.mark.parametrize(
    "name,email,password,status_code",
    [
        ("newUserReg", "test@mail.com", "superpass123", 200),
        ("newUserReg2", "bob@example.com", "superpass123", 409),
        ("TestMan2", "bob@example.com", "test0987", 409),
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
        ("alice@example.com", "superpass123", 200),
        ("bob@example.com", "superpass123", 200),
        ("carol@example.com", "wrong_pass", 401),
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
        ("alice@example.com", "superpass123", 200),
        ("bob@example.com", "superpass123", 200),
    ],
)
async def test_logout_user(
    email: str, password: str, status_code: int, ac: AsyncClient
) -> None:
    """Проверка выхода пользователя."""
    login_response = await ac.post(
        "/users/login", json={"email": email, "password": password}
    )

    assert login_response.status_code == status_code
    assert "login_access_token" in ac.cookies

    logout_user = await ac.post('/users/logout')

    assert logout_user.status_code == status_code
    assert "login_access_token" not in ac.cookies

    user_response = await ac.get('/users/me')
    assert user_response.status_code == 401
    assert user_response.json()['detail'] == "Необходимо авторизоваться, \
        отсутствие учетных данных."


@pytest.mark.parametrize('user_id,name,email,password,expected_status', [
    (2, "Alice Libovski", 'alice@example.com', 'superpass123', 200),
    (2, "Alice Libovski", 'alice_change@email.com', 'superpass123', 200),
    (2, "Alice Libovski", 'alice_change@email.com', 'new_pass_123!', 200),
    (2, "Alice Libovski", 'bob@example.com', 'new_pass_123!', 409),
    (3, "Libovski", 'alice@example.com', 'superpass123', 403),
])
async def test_user_update(
    user_id: int,
    name: str,
    email: str,
    password: str,
    expected_status: int,
    authenticated_ac: AsyncClient
    ) -> None:
    """Тест обновления пользователя."""
    response = await authenticated_ac.put(
        f'/users/{user_id}',
        json={
            'name': name,
            'email': email,
            'password': password,
        })

    assert response.status_code == expected_status

    if response.status_code == 200:
        user = response.json()

        assert user['name'] == name
        assert user['email'] == email
