from fastapi import HTTPException, status

Exception_task_not_found = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Задача не найдена.",
)

Exception_access_denied = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Недостаточно прав для выполнение операции.",
)

Exception_user_not_found = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Пользователь не найден.",
)

Exception_authentication_error = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Ошибка аутентификации",
)

Exception_user_not_admin = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Пользователь не является админом.",
)
Exception_user_already_exists = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="Пользователь уже существует.",
)
Exception_email_already_exists = HTTPException(
    status_code=status.HTTP_409_CONFLICT, detail="Email уже занят."
)
Exception_update_user_information = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="Не удалось обновить пользователя.",
)
