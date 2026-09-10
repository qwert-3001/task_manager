"""Проверка создания и получения задачи через DAO."""

from app.tasks.dao import TaskDAO
from app.tasks.models import TaskStatus
from app.tests.constants import EXISTING_USER_ID


async def test_add_and_get_task() -> None:
    """Тест создании задачи и получение ее."""
    new_task_id = await TaskDAO.add(
        name="new_task",
        description="Some description",
        status=TaskStatus.BACKLOG,
        user_id=EXISTING_USER_ID,
    )
    new_task = await TaskDAO.find_by_id(find_id=new_task_id)

    assert new_task is not None
    assert new_task.user is not None

    assert new_task.name == "new_task"
    assert new_task.description == "Some description"
    assert new_task.status == TaskStatus.BACKLOG
    assert new_task.user.id == EXISTING_USER_ID
