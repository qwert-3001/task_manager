"""Проверка создания и получения задачи через DAO."""

from app.tasks.dao import TaskDAO


async def test_add_and_get_task() -> None:
    """Тест создании задачи и получение ее."""
    new_task_id = await TaskDAO.add(
        name="new_task",
        description="Some description",
        status="Backlog",
        user_id=1,
    )
    new_task = await TaskDAO.find_by_id_with_user(task_id=new_task_id)

    assert new_task is not None

    assert new_task.name == "new_task"
    assert new_task.description == "Some description"
    assert new_task.status == "Backlog"
    assert new_task.user_id == 1
