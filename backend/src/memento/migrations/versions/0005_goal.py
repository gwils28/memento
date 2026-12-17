"""Goals placed on a future date."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"


def upgrade() -> None:
    op.create_table(
        "goal",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("note", sa.Text),
        sa.Column("target_date", sa.Date, nullable=False),
        sa.Column("status", sa.String(8), nullable=False, server_default="open"),
        sa.Column("closed_on", sa.Date),
        sa.CheckConstraint("status in ('open', 'done', 'dropped')", name="goal_status"),
        sa.CheckConstraint("(status = 'open') = (closed_on is null)", name="goal_closed_on"),
    )


def downgrade() -> None:
    op.drop_table("goal")
