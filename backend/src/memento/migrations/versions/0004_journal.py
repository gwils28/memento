"""Weekly journal."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"


def upgrade() -> None:
    op.create_table(
        "journal_entry",
        sa.Column("week_index", sa.Integer, primary_key=True, autoincrement=False),
        sa.Column("note", sa.Text, nullable=False, server_default=""),
        sa.Column("mood", sa.SmallInteger),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("week_index >= 0", name="journal_week_positive"),
        sa.CheckConstraint("mood is null or mood between 1 and 5", name="journal_mood_range"),
        sa.CheckConstraint("note <> '' or mood is not null", name="journal_not_empty"),
    )


def downgrade() -> None:
    op.drop_table("journal_entry")
