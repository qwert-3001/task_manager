"""Проверка доступа текущего пользователя к задаче."""

from fastapi import Depends

from app.exception import Exception_access_denied, Exception_task_not_found
from app.tasks.dao import TaskDAO
from app.tasks.models import Task
from app.users.dependencies import get_current_user
from app.users.models import User, UserRole
from app.utils import find_or_404


async def get_owned_task_or_admin(
    task_id: int, current_user: User = Depends(get_current_user)
) -> Task:
    """Получить задачу, доступную владельцу или администратору.

    Args:
        task_id: Идентификатор запрошенной задачи.
        current_user: Текущий авторизованный пользователь.

    Returns:
        Задача, к которой пользователь имеет доступ.

    Raises:
        HTTPException: С кодом 404, если задача отсутствует, или 403,
            если пользователь не является владельцем или администратором.
    """
    task = await find_or_404(
        dao=TaskDAO, id=task_id, not_found_exc=Exception_task_not_found
    )

    is_owner = task.user_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN

    if not is_owner and not is_admin:
        raise Exception_access_denied

    return task
