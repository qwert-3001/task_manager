"""Маршруты API для управления задачами.

Модуль предоставляет создание, чтение, обновление и удаление задач,
а также проверку прав владельца и администратора.
"""
from fastapi import APIRouter, Depends, HTTPException, status

from app.tasks.dao import TaskDAO
from app.tasks.dependencies import get_owned_task_or_admin
from app.tasks.models import Task
from app.tasks.schemas import STaskCreate, STaskRead, STaskUpdate
from app.users.dao import UserDAO
from app.users.dependencies import get_current_admin_user, get_current_user
from app.users.models import User

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=list[STaskRead])
async def get_all_owner_task(
    current_user: User = Depends(get_current_user),
) -> list[Task]:
    """Получить все свои задачи."""
    return await TaskDAO.find_all(user_id=current_user.id)


@router.get("/all", response_model=list[STaskRead])
async def get_all_project_task(
    current_user: User = Depends(get_current_admin_user),
) -> list[Task]:
    """Получить все задачи проекта."""
    return await TaskDAO.find_all()


@router.get("/{task_id}", response_model=STaskRead)
async def get_task(
    task: Task = Depends(get_owned_task_or_admin)
    ) -> Task | None:
    """Получить задачу по id."""
    return await TaskDAO.find_by_id_with_user(task.id)


@router.post("", response_model=STaskRead)
async def create_task(
    task_data: STaskCreate, current_user: User = Depends(get_current_user)
) -> Task | None:
    """Создание новой задачи."""
    new_task_id = await TaskDAO.add(
        **task_data.model_dump(), user_id=current_user.id
    )

    return await TaskDAO.find_by_id_with_user(task_id=new_task_id)


@router.put("/{task_id}", response_model=STaskRead)
async def update_task(
    task_data: STaskUpdate, task: Task = Depends(get_owned_task_or_admin)
) -> Task | None:
    """Обновление задачи."""
    update_data = task_data.model_dump(exclude_unset=True)

    if update_data:
        new_user_id = update_data.get('user_id')

        if new_user_id is not None:
            user = await UserDAO.find_by_id(new_user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Пользователь не найден.",
                )

        update_task = await TaskDAO.update(id=task.id, **update_data)

        if update_task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Задача не найдена.",
            )

    result = await TaskDAO.find_by_id_with_user(task_id=task.id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена.",
        )
    return result


@router.delete("/{task_id}")
async def delete_task(
    task: Task = Depends(get_owned_task_or_admin),
) -> dict[str, str]:
    """Удаление задачи по id."""
    await TaskDAO.delete(task.id)
    return {"detail": f"Задача с id {task.id} удалена"}
