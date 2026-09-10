"""Доступ к данным пользователей через базовые операции DAO."""

from app.dao.base import BaseDAO
from app.users.models import User


class UserDAO(BaseDAO[User]):
    """Базовый DAO для User."""

    model = User
