"""Создание приложения FastAPI и подключение маршрутов API."""

from fastapi import FastAPI

from app.tasks.router import router as task_router
from app.users.router import router as users_router

app = FastAPI()

app.include_router(users_router)
app.include_router(task_router)
