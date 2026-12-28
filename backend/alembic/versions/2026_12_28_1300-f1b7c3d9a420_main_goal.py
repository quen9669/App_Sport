"""main goal (text + date) on the profile

Revision ID: f1b7c3d9a420
Revises: e8a4b6c1d035
Create Date: 2026-12-28 13:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f1b7c3d9a420"
down_revision: str | Sequence[str] | None = "e8a4b6c1d035"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Nullable goal columns, and ``plan_weeks`` whose server default fills existing rows."""
    with op.batch_alter_table("user_profile", schema=None) as batch_op:
        batch_op.add_column(sa.Column("main_goal", sa.String(length=300), nullable=True))
        batch_op.add_column(sa.Column("main_goal_date", sa.Date(), nullable=True))
        batch_op.add_column(
            sa.Column("plan_weeks", sa.Integer(), server_default="3", nullable=False)
        )


def downgrade() -> None:
    with op.batch_alter_table("user_profile", schema=None) as batch_op:
        batch_op.drop_column("plan_weeks")
        batch_op.drop_column("main_goal_date")
        batch_op.drop_column("main_goal")
