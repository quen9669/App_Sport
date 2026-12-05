"""goal period (per day or per week)

Revision ID: c4d2a91e7b10
Revises: b1f819ee3e30
Create Date: 2026-12-05 20:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c4d2a91e7b10"
down_revision: str | Sequence[str] | None = "b1f819ee3e30"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add ``period``; every existing goal is weekly, except steps which were always daily."""
    # server_default fills the existing rows, so no goal is lost.
    with op.batch_alter_table("goal", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("period", sa.String(length=8), server_default="week", nullable=False)
        )
    op.execute("UPDATE goal SET period = 'day' WHERE kind = 'steps'")


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("goal", schema=None) as batch_op:
        batch_op.drop_column("period")
