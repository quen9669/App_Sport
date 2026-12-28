"""several plan goals: a table replaces the single goal of the profile

Revision ID: a9c2e5f7b136
Revises: f1b7c3d9a420
Create Date: 2026-12-28 19:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a9c2e5f7b136"
down_revision: str | Sequence[str] | None = "f1b7c3d9a420"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create ``plan_goal``, keep the goal already typed, drop the two profile columns."""
    op.create_table(
        "plan_goal",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("text", sa.String(length=300), nullable=False),
        sa.Column("goal_date", sa.Date(), nullable=True),
        sa.Column("priority", sa.String(length=16), server_default="main", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    # Nothing typed by FRANKS is lost: the single goal becomes the first (main) goal.
    op.execute(
        "INSERT INTO plan_goal (text, goal_date, priority, created_at) "
        "SELECT main_goal, main_goal_date, 'main', CURRENT_TIMESTAMP FROM user_profile "
        "WHERE main_goal IS NOT NULL AND TRIM(main_goal) <> ''"
    )
    with op.batch_alter_table("user_profile", schema=None) as batch_op:
        batch_op.drop_column("main_goal_date")
        batch_op.drop_column("main_goal")


def downgrade() -> None:
    with op.batch_alter_table("user_profile", schema=None) as batch_op:
        batch_op.add_column(sa.Column("main_goal", sa.String(length=300), nullable=True))
        batch_op.add_column(sa.Column("main_goal_date", sa.Date(), nullable=True))
    op.drop_table("plan_goal")
