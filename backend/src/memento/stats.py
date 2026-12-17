"""Figures derived from the birth date, the deadline and today. Pure functions."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from memento.insee import DAYS_PER_YEAR
from memento.weeks import age_on

SATURDAY = 5
# Summers are counted by their first day in the northern hemisphere.
SUMMER_START = (6, 21)


def count_weekday(after: date, until: date, weekday: int) -> int:
    """Number of days falling on `weekday` in (after, until]."""
    if until <= after:
        return 0
    days = (until - after).days
    first = (weekday - after.weekday() - 1) % 7 + 1  # days from `after` to the first match
    return 0 if first > days else (days - first) // 7 + 1


def count_annual(after: date, until: date, month: int, day: int) -> int:
    """Number of occurrences of the calendar day `month`/`day` in (after, until]."""
    if until <= after:
        return 0
    return sum(
        1 for year in range(after.year, until.year + 1) if after < date(year, month, day) <= until
    )


def occurrences_remaining(per_year: float, today: date, until: date) -> int:
    """Whole occurrences of something done `per_year` times a year, from today to `until`."""
    days = (until - today).days
    return 0 if days <= 0 else math.floor(per_year * days / DAYS_PER_YEAR + 1e-9)


@dataclass(frozen=True)
class Stats:
    days_lived: int
    days_remaining: int
    percent_elapsed: float
    birthdays_remaining: int
    summers_remaining: int
    weekends_remaining: int
    past_deadline: bool


def compute(birth: date, deadline: date, today: date) -> Stats:
    days_lived = (today - birth).days
    span = (deadline - birth).days
    # Birthdays strictly after today, up to the deadline included.
    birthdays = max(0, age_on(birth, deadline) - age_on(birth, today))
    return Stats(
        days_lived=days_lived,
        days_remaining=max(0, (deadline - today).days),
        percent_elapsed=min(100.0, days_lived / span * 100),
        birthdays_remaining=birthdays,
        summers_remaining=count_annual(today, deadline, *SUMMER_START),
        weekends_remaining=count_weekday(today, deadline, SATURDAY),
        past_deadline=today > deadline,
    )
