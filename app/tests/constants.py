"""Константы для тестов."""

from enum import IntEnum

CORRECT_PASSWORD = "superpass123"

ALICE_EMAIL = "alice@example.com"
ALICE_ID = 2
ALICE_NAME = "Alice Libovski"

BOB_EMAIL = "bob@example.com"

ADMIN_EMAIL = "admin@example.com"
ADMIN_ID = 1

EXISTING_USER_ID = 1

NOT_EXISTING_USER_ID = 999
NOT_EXISTING_TASK_ID = 999


class ExistingTaskID(IntEnum):
    """ID задач из тестовой БД."""

    ALICE_TASK_ID = 4
    ADMIN_TASK_ID = 1
