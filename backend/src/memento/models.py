"""Database tables."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Numeric, SmallInteger, String, Text, func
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


class Counter(Base):
    """Something done a few times a year: how many occurrences are left."""

    __tablename__ = "counter"
    __table_args__ = (CheckConstraint("per_year > 0", name="counter_per_year_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(120))
    per_year: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    # Last day it can happen, when that is earlier than the deadline.
    end_date: Mapped[date | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Period(Base):
    """A stretch of life shown as coloured weeks. `end_date` is inclusive; none = ongoing."""

    __tablename__ = "period"
    __table_args__ = (
        CheckConstraint(
            "end_date is null or end_date >= start_date", name="period_end_after_start"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(120))
    color: Mapped[str] = mapped_column(String(16))
    start_date: Mapped[date]
    end_date: Mapped[date | None]


class Milestone(Base):
    """A dated event, past or future."""

    __tablename__ = "milestone"

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(120))
    date: Mapped[date]
    note: Mapped[str | None] = mapped_column(Text)


class JournalEntry(Base):
    """One entry per week of life, keyed by the global week index."""

    __tablename__ = "journal_entry"
    __table_args__ = (
        CheckConstraint("week_index >= 0", name="journal_week_positive"),
        CheckConstraint("mood is null or mood between 1 and 5", name="journal_mood_range"),
        CheckConstraint("note <> '' or mood is not null", name="journal_not_empty"),
    )

    week_index: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    note: Mapped[str] = mapped_column(Text, default="")
    mood: Mapped[int | None] = mapped_column(SmallInteger)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Goal(Base):
    """Something to have done by a date. `closed_on` is set while it is done or dropped."""

    __tablename__ = "goal"
    __table_args__ = (
        CheckConstraint("status in ('open', 'done', 'dropped')", name="goal_status"),
        CheckConstraint("(status = 'open') = (closed_on is null)", name="goal_closed_on"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    note: Mapped[str | None] = mapped_column(Text)
    target_date: Mapped[date]
    status: Mapped[str] = mapped_column(String(8), default="open")
    closed_on: Mapped[date | None]
