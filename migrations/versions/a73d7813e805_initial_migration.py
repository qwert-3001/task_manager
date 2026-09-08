"""Allow tasks without an owner.

Revision ID: a73d7813e805
Revises: 79505aa74d54
Create Date: 2026-08-28 15:46:47.380715

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a73d7813e805"
down_revision: str | Sequence[str] | None = "79505aa74d54"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint("tasks_user_id_fkey", "tasks", type_="foreignkey")
    op.alter_column(
        "tasks",
        "user_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.create_foreign_key(
        "tasks_user_id_fkey",
        "tasks",
        "users",
        ["user_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(sa.text("DELETE FROM tasks WHERE user_id IS NULL"))
    op.drop_constraint("tasks_user_id_fkey", "tasks", type_="foreignkey")
    op.alter_column(
        "tasks",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_foreign_key(
        "tasks_user_id_fkey",
        "tasks",
        "users",
        ["user_id"],
        ["id"],
    )
