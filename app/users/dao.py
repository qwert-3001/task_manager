from app.dao.base import BaseDAO
from app.users.models import User


class UserDAO(BaseDAO):
    """Базовый DAO для User."""

    model = User
