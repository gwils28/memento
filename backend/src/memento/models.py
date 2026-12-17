"""Database tables."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from memento.db import Base

PROFILE_ID = 1


class Profile(Base):
    """The single owner of the instance. The table never holds more than one row."""

    __tablename__ = "profile"
    __table_args__ = (
        CheckConstraint("id = 1", name="profile_single_row"),
        CheckConstraint("deadline_date > birth_date", name="profile_deadline_after_birth"),
        CheckConstraint("sex in ('F', 'M')", name="profile_sex"),
        CheckConstraint("deadline_mode in ('insee', 'age', 'date')", name="profile_deadline_mode"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, default=PROFILE_ID)
    birth_date: Mapped[date]
    sex: Mapped[str | None] = mapped_column(String(1))
    deadline_mode: Mapped[str] = mapped_column(String(8))
    deadline_date: Mapped[date]
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
