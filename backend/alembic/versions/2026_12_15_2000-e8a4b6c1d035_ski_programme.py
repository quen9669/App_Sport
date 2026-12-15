"""ski programme 2027: ten accepted weekly plans (data only, no schema change)

Revision ID: e8a4b6c1d035
Revises: d7e3a5b2c914
Create Date: 2026-12-15 20:00:00.000000

"""

import json
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e8a4b6c1d035"
down_revision: str | Sequence[str] | None = "d7e3a5b2c914"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PROGRAMME = Path(__file__).resolve().parents[2] / "app" / "programs" / "ski_2027.json"

# Only the columns this migration writes: a migration must not import the app's models,
# they change over time while a migration is frozen.
coach_plan = sa.table(
    "coach_plan",
    sa.column("coach", sa.String),
    sa.column("week_start", sa.Date),
    sa.column("summary", sa.Text),
    sa.column("days", sa.JSON),
    sa.column("status", sa.String),
    sa.column("created_at", sa.DateTime),
    sa.column("decided_at", sa.DateTime),
)


def upgrade() -> None:
    bind = op.get_bind()
    now = datetime.now(UTC)
    for week in json.loads(PROGRAMME.read_text(encoding="utf-8")):
        monday = date.fromisoformat(week["week_start"])
        # A week where FRANKS already accepted a plan is left alone.
        taken = bind.execute(
            sa.select(sa.func.count())
            .select_from(coach_plan)
            .where(coach_plan.c.week_start == monday, coach_plan.c.status == "accepted")
        ).scalar_one()
        if taken:
            continue
        bind.execute(
            coach_plan.insert().values(
                coach="training",
                week_start=monday,
                summary=week["summary"],
                days=week["sessions"],
                status="accepted",
                created_at=now,
                decided_at=now,
            )
        )


def downgrade() -> None:
    # Only the plans this migration created (same weeks, summary from the programme file).
    bind = op.get_bind()
    for week in json.loads(PROGRAMME.read_text(encoding="utf-8")):
        bind.execute(
            coach_plan.delete().where(
                coach_plan.c.week_start == date.fromisoformat(week["week_start"]),
                coach_plan.c.summary == week["summary"],
            )
        )
