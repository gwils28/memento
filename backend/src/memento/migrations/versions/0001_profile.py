"""Profile: birth date and deadline of the single user."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "profile",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("birth_date", sa.Date, nullable=False),
        sa.Column("sex", sa.String(1)),
        sa.Column("deadline_mode", sa.String(8), nullable=False),
        sa.Column("deadline_date", sa.Date, nullable=False),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("id = 1", name="profile_single_row"),
        sa.CheckConstraint("deadline_date > birth_date", name="profile_deadline_after_birth"),
        sa.CheckConstraint("sex in ('F', 'M')", name="profile_sex"),
        sa.CheckConstraint(
            "deadline_mode in ('insee', 'age', 'date')", name="profile_deadline_mode"
        ),
    )


def downgrade() -> None:
    op.drop_table("profile")
