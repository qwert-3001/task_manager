"""Проверка доступа текущего пользователя к задаче."""

from fastapi import Depends, HTTPException, status

from app.tasks.dao import TaskDAO
from app.tasks.models import Task
from app.users.dependencies import get_current_user
from app.users.models import User, UserRole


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
    task = await TaskDAO.find_by_id(task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена.",
        )  # TODO Вынести в отдельный модуль ошибки

    is_owner = task.user_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN

    if not is_owner and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для выполнение операции.",
        )  # TODO Вынести в отдельный модуль ошибки

    return task
