
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.tasks.dao import TaskDAO
from app.tasks.models import Task
from app.tasks.schemas import STaskCreate, STaskRead, STaskUpdate
from app.users.dao import UserDAO

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
    )


@router.get("", response_model=list[STaskRead])
async def get_all_task() -> list[Task]:
    """Получить все задачи."""
    return await TaskDAO.find_all()


@router.get("/{task_id}", response_model=STaskRead)
async def get_task(task_id: int) -> Task | None:
    """Получить задачу по id."""
    task = await TaskDAO.find_by_id_with_user(task_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Запись не найдена"
            )  # TODO перенести и exceptions
    return task


@router.post("", response_model=STaskRead)
async def create_task(task_data: STaskCreate) -> Task | None:
    """Создание новой задачи."""
    existing_user = await UserDAO.find_one_or_none(id=task_data.user_id)

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден.",
        )  # TODO Вынести в отдельный модуль ошибки

    new_task_id = await TaskDAO.add(**task_data.model_dump())

    return await TaskDAO.find_by_id_with_user(task_id=new_task_id)


@router.put("/{task_id}", response_model=STaskRead)
async def update_task(
    task_id: int,
    task_data: STaskUpdate,) -> Task | None:
    """Обновление задачи."""
    exciting_task = await TaskDAO.find_one_or_none(id=task_id)
    exciting_user = await UserDAO.find_one_or_none(id=task_data.user_id)

    if not exciting_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена.",
        )  # TODO Вынести в отдельный модуль ошибки

    if not exciting_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден.",
        )  # TODO Вынести в отдельный модуль ошибки

    update_data = task_data.model_dump(exclude_unset=True)

    try:
        await TaskDAO.update(id=task_id, **update_data)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ошибка записи")  # TODO  вынесте в отдельный файл ошибки

    return await TaskDAO.find_by_id_with_user(task_id=task_id)
