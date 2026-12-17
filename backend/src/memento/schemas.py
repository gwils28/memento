"""Request and response bodies."""

from __future__ import annotations

from datetime import date
from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

from memento.weeks import MAX_AGE

Sex = Literal["F", "M"]
DeadlineMode = Literal["insee", "age", "date"]


class LoginIn(BaseModel):
    password: str = Field(min_length=1, max_length=1024)


class AuthOut(BaseModel):
    authenticated: bool


class ProfileIn(BaseModel):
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


class CounterIn(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    per_year: float = Field(gt=0, le=10_000)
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
