"""Request and response bodies."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator

from memento.weeks import MAX_AGE

Sex = Literal["F", "M"]
DeadlineMode = Literal["insee", "age", "date"]
# Keys of the charter palette; the frontend maps them to colours.
PeriodColor = Literal["moss", "leaf", "amber", "ochre", "brick", "clay", "stone"]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class Body(BaseModel):
    """Base of request bodies: PostgreSQL text cannot hold a NUL character."""

    @field_validator("*", mode="before")
    @classmethod
    def _no_nul(cls, value: object) -> object:
        if isinstance(value, str) and "\x00" in value:
            raise ValueError("text must not contain a NUL character")
        return value


class LoginIn(BaseModel):
    password: str = Field(min_length=1, max_length=1024)


class AuthOut(BaseModel):
    authenticated: bool


class ProfileIn(Body):
    birth_date: date
    sex: Sex | None = None
    deadline_mode: DeadlineMode
    deadline_age: float | None = Field(default=None, gt=0, le=MAX_AGE)
    deadline_date: date | None = None

    @model_validator(mode="after")
    def _mode_has_its_value(self) -> Self:
        if self.deadline_mode == "age" and self.deadline_age is None:
            raise ValueError("deadline_age is required when deadline_mode is 'age'")
        if self.deadline_mode == "date" and self.deadline_date is None:
            raise ValueError("deadline_date is required when deadline_mode is 'date'")
        return self


class ProfileOut(BaseModel):
    birth_date: date
    sex: Sex | None
    deadline_mode: DeadlineMode
    deadline_date: date
    deadline_age: float


class SuggestionOut(BaseModel):
    deadline_date: date
    deadline_age: float
    remaining_years: float
    table_year: int
    averaged: bool
    source_title: str
    source_url: str


class GridOut(BaseModel):
    today: date
    birth_date: date
    deadline_date: date
    weeks_per_year: int
    rows: int
    current_index: int
    deadline_index: int
    lived_weeks: int
    remaining_weeks: int
    bonus_weeks: int
    year_starts: list[date]
    periods: list[PeriodOut]
    milestones: list[MilestoneOut]
    journal: list[JournalMark]
    reminder: Reminder
    goals: list[GoalOut]


class CounterIn(Body):
    label: Label
    # Stored with two decimals: a smaller value would round to zero.
    per_year: float = Field(ge=0.01, le=10_000)
    end_date: date | None = None


class CounterOut(CounterIn):
    id: int
    # Occurrences left until the end date or the deadline, whichever comes first.
    remaining: int
    until: date


class StatsOut(BaseModel):
    today: date
    days_lived: int
    days_remaining: int
    weeks_lived: int
    weeks_remaining: int
    percent_elapsed: float
    birthdays_remaining: int
    summers_remaining: int
    weekends_remaining: int
    past_deadline: bool
    counters: list[CounterOut]
    next_milestones: list[MilestoneOut]


class PeriodIn(Body):
    label: Label
    color: PeriodColor
    start_date: date
    # Inclusive last day; none while the period is ongoing.
    end_date: date | None = None

    @model_validator(mode="after")
    def _ends_after_it_starts(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date is before start_date")
        return self


class PeriodOut(PeriodIn):
    id: int
    # First and last week of the grid covered by the period, both included.
    start_index: int
    end_index: int
    ongoing: bool


class MilestoneIn(Body):
    label: Label
    date: date
    note: str | None = Field(default=None, max_length=2000)


class MilestoneOut(MilestoneIn):
    id: int
    index: int
    # Negative once the milestone is behind.
    weeks_until: int
    days_until: int


class JournalIn(Body):
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=10_000)] = ""
    mood: int | None = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def _not_empty(self) -> Self:
        if not self.note and self.mood is None:
            raise ValueError("an entry needs a note or a mood")
        return self


class JournalOut(BaseModel):
    week_index: int
    note: str
    mood: int | None
    start: date
    # Last day of the week, inclusive.
    end: date
    updated_at: datetime


class JournalMark(BaseModel):
    """A written week, as the grid shows it."""

    index: int
    mood: int | None


class Reminder(BaseModel):
    current_week_done: bool
    # Consecutive written weeks up to the current one.
    streak: int


GoalStatus = Literal["open", "done", "dropped"]


class GoalIn(Body):
    title: Label
    note: str | None = Field(default=None, max_length=2000)
    target_date: date
    status: GoalStatus = "open"


class GoalOut(GoalIn):
    id: int
    index: int
    # Negative once the target date is behind.
    weeks_left: int
    days_left: int
    # Day the goal was marked done or dropped.
    closed_on: date | None
    overdue: bool


class QuoteOut(BaseModel):
    text: str
    author: str
    work: str
    ref: str
    translator: str
    year: int
    url: str
