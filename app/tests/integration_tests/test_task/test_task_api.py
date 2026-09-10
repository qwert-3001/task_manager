"""Интеграционные тесты tasks API."""

import pytest
from httpx import AsyncClient

from app.tasks.models import TaskStatus
from app.tests.constants import (
    ALICE_EMAIL,
    ALICE_ID,
    NOT_EXISTING_TASK_ID,
    NOT_EXISTING_USER_ID,
    ExistingTaskID,
)


@pytest.mark.parametrize(
    "name,description,status, expected_status",
    [
        ("New_task1", "Some description", TaskStatus.BACKLOG, 200),
        ("review PG", "To review this task", TaskStatus.REVIEW, 200),
        ("Make red color", "Need more info", TaskStatus.PAUSE, 200),
        ("New status", "Make new status", "Wrong_status", 422),
    ],
)
async def test_create_task_auth_user(
    name: str,
    description: str,
    status: str,
    expected_status: int,
    authenticated_ac: AsyncClient,
) -> None:
    """Тест создание задачи авторизированным пользователем."""
    client = authenticated_ac
    response = await client.post(
        "/tasks",
        json={
            "name": name,
            "description": description,
            "status": status,
        },
    )

    assert response.status_code == expected_status

    if expected_status == 200:
        task = response.json()

        assert task["id"] is not None
        assert task["name"] == name
        assert task["description"] == description
        assert task["status"] == status
        assert task["user"]["id"] is not None
        assert task["user"]["email"] == ALICE_EMAIL


@pytest.mark.parametrize(
    "name,description,status,user_id, expected_status",
    [
        ("Update_task", "Update task", TaskStatus.IN_PROGRESS, ALICE_ID, 200),
        ("Remove owner", "Update task", TaskStatus.IN_PROGRESS, None, 200),
        (
            "Update wrong user_id",
            "Update task",
            TaskStatus.IN_PROGRESS,
            NOT_EXISTING_USER_ID,
            404,
        ),
    ],
)
async def test_update_task_auth_user(
    name: str,
    description: str,
    status: str,
    user_id: int | None,
    expected_status: int,
    authenticated_ac: AsyncClient,
) -> None:
    """Тест присвоении задачи другому пользователю."""
    client = authenticated_ac

    create_task = await client.post(
        "/tasks",
        json={
            "name": "Task before update",
            "description": "description before update",
            "status": TaskStatus.TESTING,
        },
    )

    assert create_task.status_code == 200
    task_id = create_task.json()["id"]

    response = await client.put(
        f"/tasks/{task_id}",
        json={
            "name": name,
            "description": description,
            "status": status,
            "user_id": user_id,
        },
    )

    assert response.status_code == expected_status

    if expected_status == 200:
        task = response.json()

        assert task["name"] == name
        assert task["description"] == description
        assert task["status"] == status
        if user_id is None:
            assert task["user"] is None
        else:
            assert task["user"]["id"] == user_id
    if expected_status == 404:
        assert response.json()["detail"] == "Пользователь не найден."


async def test_get_all_owner_tasks(authenticated_ac: AsyncClient) -> None:
    """Тест проверки всех задач у пользователя."""
    response = await authenticated_ac.get("/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert isinstance(tasks, list)
    assert tasks

    for task in tasks:
        assert task["user"]["email"] == ALICE_EMAIL


async def test_get_all_project_tasks(
    admin_authenticated_ac: AsyncClient, authenticated_ac: AsyncClient
) -> None:
    """Тест доступа всех задач только для админа."""
    response_admin = await admin_authenticated_ac.get("/tasks/all")
    response_user = await authenticated_ac.get("/tasks/all")

    assert response_admin.status_code == 200
    assert response_user.status_code == 403

    user = response_user.json()

    assert user["detail"] == "Пользователь не является админом."


@pytest.mark.parametrize(
    "task_id,expected_status",
    [
        (ExistingTaskID.ADMIN_TASK_ID, 403),
        (ExistingTaskID.ALICE_TASK_ID, 200),
        (NOT_EXISTING_TASK_ID, 404),
    ],
)
async def test_get_task_by_id(
    task_id: int, expected_status: int, authenticated_ac: AsyncClient
) -> None:
    """Тест получить задачу по id."""
    response = await authenticated_ac.get(f"/tasks/{task_id}")

    assert response.status_code == expected_status

    task = response.json()
    response_code = response.status_code

    if response_code == 200:
        assert task["user"]["email"] == ALICE_EMAIL


@pytest.mark.parametrize(
    "task_id,expected_status",
    [
        (ExistingTaskID.ADMIN_TASK_ID, 403),
        (ExistingTaskID.ALICE_TASK_ID, 200),
        (NOT_EXISTING_TASK_ID, 404),
    ],
)
async def test_delete_task(
    task_id: int, expected_status: int, authenticated_ac: AsyncClient
) -> None:
    """Тест удаление своих задач."""
    response = await authenticated_ac.delete(f"tasks/{task_id}")

    assert response.status_code == expected_status
