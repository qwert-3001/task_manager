import json

import pytest
from sqlalchemy import insert

from app.config import settings
from app.database import Base, async_session_maker, engine
from app.tasks.models import Task
from app.users.models import User

from httpx import AsyncClient, ASGITransport
from app.main import app as fasstapi_app


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(scope="session", autouse=True)
async def prepare_database(anyio_backend):
    assert settings.MODE == "TEST"

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    def open_moc_json(model: str):
        with open(f"app/tests/moc_{model}.json", "r") as file:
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
async def ac():
    transport = ASGITransport(fasstapi_app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
