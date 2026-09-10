"""Настройка тестового окружения и фикстур."""

import json
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import insert

from app.config import settings
from app.database import Base, async_session_maker, engine
from app.main import app as fastapi_app
from app.tasks.models import Task
from app.users.models import User


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    """Движок для асинхронных тестов."""
    return "asyncio"


@pytest.fixture(scope="function", autouse=True)
async def prepare_database(anyio_backend: str) -> None:
    """Подготовка базы данных."""
    assert settings.MODE == "TEST"

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    def open_moc_json(model: str) -> Any:
        """Загрузить тестовые данные из JSON-файла для указанной модели.

        Args:
            model: Часть имени файла `app/tests/moc_{model}.json`,
                например `users` или `tasks`.

        Returns:
            Python-объект, полученный при разборе JSON-файла.

        Raises:
            OSError: Если файл не удалось открыть или прочитать.
            json.JSONDecodeError: Если содержимое не является корректным JSON.
        """
        with open(f"app/tests/moc_{model}.json") as file:
            return json.load(file)

    users = open_moc_json("users")
    tasks = open_moc_json("tasks")

    async with async_session_maker() as session:
        add_user = insert(User).values(users)
        add_tasks = insert(Task).values(tasks)

        await session.execute(add_user)
        await session.execute(add_tasks)

        await session.commit()


@pytest.fixture(scope="function")
async def ac() -> AsyncIterator[AsyncClient]:
    """Подготовка сессии для тестов без кук."""
    transport = ASGITransport(fastapi_app)

    async with AsyncClient(transport=transport, base_url="https://test") as ac:
        yield ac


@pytest.fixture(scope="function")
async def authenticated_ac() -> AsyncIterator[AsyncClient]:
    """Подготовка сессии для тестов с куками."""
    transport = ASGITransport(fastapi_app)

    async with AsyncClient(transport=transport, base_url="https://test") as ac:
        response = await ac.post(
            "/users/login",
            json={"email": "alice@example.com", "password": "superpass123"},
        )
        assert response.status_code == 200
        assert "login_access_token" in ac.cookies
        yield ac


@pytest.fixture(scope="function")
async def admin_authenticated_ac() -> AsyncIterator[AsyncClient]:
    """Подготовка сессии админа для тестов с куками."""
    transport = ASGITransport(fastapi_app)

    async with AsyncClient(transport=transport, base_url="https://test") as ac:
        response = await ac.post(
            "/users/login",
            json={"email": "admin@example.com", "password": "superpass123"},
        )
        assert response.status_code == 200
        assert "login_access_token" in ac.cookies
        yield ac
