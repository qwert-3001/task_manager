# Task Manager

REST API для управления пользователями и задачами на FastAPI.
Поддерживает регистрацию, вход по JWT (в HttpOnly cookie), редактирование
профиля и CRUD задач с правами владельца и администратора.

Стек: Python 3.12+, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Pytest, uv.

Команды выполняются из корня проекта. Для запуска потребуется `make`.

## Запуск через Docker

В файле `.env-non-dev` настройте параметры подключения:

- `DB_HOST=db`, `DB_PORT=5432`;
- `DB_NAME`, `DB_USER`, `DB_PASS` должны совпадать с `POSTGRES_DB`,
  `POSTGRES_USER`, `POSTGRES_PASSWORD`;
- `TEST_DB_USER` и `TEST_DB_PASS` должны совпадать с учётными данными PostgreSQL;
- задайте свой `SECRET_KEY` для подписи JWT.

```bash
make docker-up
```

PostgreSQL и API запустятся автоматически, миграции применятся при старте.
Документация API: [Swagger UI](http://localhost:8000/docs).

Остановка:

```bash
make docker-down
```

## Локальный запуск

Установите Python 3.12+, uv и PostgreSQL. Создайте базу `task_manager_db`
и укажите подключение в `.env.example` — приложение читает именно этот файл.
Переменные окружения имеют приоритет. Задайте свой `SECRET_KEY`.

```bash
uv sync --frozen
uv run alembic upgrade head
make start
```

API доступен по адресу [localhost:8000](http://localhost:8000/docs).
Для работы с задачами выполните `POST /users/register`, затем
`POST /users/login` в Swagger UI. Cookie авторизации сохранится в браузере.

## Тесты

В Docker (с отдельной тестовой БД):

```bash
make docker-test
```

Локально создайте отдельную базу `test_task_manager_db` и настройте
`TEST_DB_*` в `.env.example`, затем выполните:

```bash
make test
```

Тесты автоматически включают режим `TEST` и пересоздают таблицы в тестовой БД.

Покрытие тестами и проверка стиля кода:

```bash
make test-cov
make check
```
