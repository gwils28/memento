"""Counters: occurrences left of something done a few times a year."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.create_table(
        "counter",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("label", sa.String(120), nullable=False),
        sa.Column("per_year", sa.Numeric(7, 2), nullable=False),
        sa.Column("end_date", sa.Date),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("per_year > 0", name="counter_per_year_positive"),
    )


def downgrade() -> None:
    op.drop_table("counter")
