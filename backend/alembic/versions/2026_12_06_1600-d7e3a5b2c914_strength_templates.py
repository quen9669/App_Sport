"""strength templates (séances types sent to the Garmin watch)

Revision ID: d7e3a5b2c914
Revises: c4d2a91e7b10
Create Date: 2026-12-06 16:00:00.000000

"""

from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d7e3a5b2c914"
down_revision: str | Sequence[str] | None = "c4d2a91e7b10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _ex(
    name: str, sets: int, reps: int | None = None, rest_s: int = 90, seconds: int | None = None
):
    """One exercise of a starting template (no load yet: FRANKS types his own)."""
    item = {"name": name, "sets": sets, "rest_s": rest_s, "weight_kg": None}
    if seconds is not None:
        return {**item, "reps": None, "duration_s": seconds}
    return {**item, "reps": reps, "duration_s": None}


# Five starting templates, all editable (or deletable) in the app afterwards.
STARTERS: list[tuple[str, list[dict]]] = [
    (
        "Full body",
        [
            _ex("Squat", 3, 10),
            _ex("Développé couché", 3, 10),
            _ex("Rowing barre", 3, 10),
            _ex("Développé militaire", 3, 10),
            _ex("Soulevé de terre roumain", 3, 10),
            _ex("Gainage", 3, rest_s=60, seconds=45),
        ],
    ),
    (
        "Haut du corps",
        [
            _ex("Développé couché haltères", 3, 10),
            _ex("Tractions", 3, 8),
            _ex("Développé épaules haltères", 3, 10),
            _ex("Tirage horizontal", 3, 12),
            _ex("Élévations latérales", 3, 15, 60),
            _ex("Curl biceps", 3, 12, 60),
            _ex("Extension triceps corde", 3, 12, 60),
        ],
    ),
    (
        "Bas du corps",
        [
            _ex("Squat", 4, 8, 120),
            _ex("Soulevé de terre roumain", 3, 10),
            _ex("Leg press linéaire", 3, 12),
            _ex("Fentes", 3, 10),
            _ex("Leg curl", 3, 12, 60),
            _ex("Mollets debout", 4, 15, 60),
        ],
    ),
    (
        "Abdos",
        [
            _ex("Crunch poulie", 3, 15, 45),
            _ex("Relevés de jambes", 3, 12, 45),
            _ex("Russian twist", 3, 20, 45),
            _ex("Dead bug", 3, 12, 45),
            _ex("Gainage", 3, rest_s=45, seconds=45),
            _ex("Gainage latéral", 2, rest_s=45, seconds=30),
        ],
    ),
    (
        "Spécial ski",
        [
            _ex("Squat", 4, 10),
            _ex("Fentes bulgares", 3, 10),
            _ex("Montées sur banc", 3, 12),
            _ex("Soulevé de terre roumain", 3, 10),
            _ex("Mountain climbers", 3, 20, 45),
            _ex("Gainage latéral", 3, rest_s=45, seconds=30),
            _ex("Mollets debout", 3, 15, 45),
        ],
    ),
]


def upgrade() -> None:
    table = op.create_table(
        "strength_template",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("exercises", sa.JSON(), nullable=False),
        sa.Column("garmin", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    now = datetime.now(UTC)
    op.bulk_insert(
        table,
        [
            {
                "name": name,
                "exercises": exercises,
                "garmin": None,
                "created_at": now,
                "updated_at": now,
            }
            for name, exercises in STARTERS
        ],
    )


def downgrade() -> None:
    op.drop_table("strength_template")
