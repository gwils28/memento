"""Life-in-weeks calendar: pure date arithmetic, no I/O.

A life year starts on the birthday and holds exactly 52 weeks. Weeks 0 to 50 last
7 days; week 51 absorbs the remainder (8 or 9 days) so that every row of the grid is
one age. All ranges are half-open: [start, end).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

WEEKS_PER_YEAR = 52
LAST_WEEK = WEEKS_PER_YEAR - 1
MAX_AGE = 130


def birthday(birth: date, year: int) -> date:
    """First day of life year `year`. Leap-day births fall back to 28 February."""
    try:
        return birth.replace(year=birth.year + year)
    except ValueError:
        return date(birth.year + year, 2, 28)


def age_on(birth: date, day: date) -> int:
    """Completed years of life on `day`."""
    if day < birth:
        raise ValueError("date is before birth")
    years = day.year - birth.year
    if day < birthday(birth, years):
        years -= 1
    return years


def exact_age(birth: date, day: date) -> float:
    """Age in years, with the fraction of the current life year."""
    years = age_on(birth, day)
    start, end = birthday(birth, years), birthday(birth, years + 1)
    return years + (day - start).days / (end - start).days


def date_at_age(birth: date, age: float) -> date:
    """Inverse of `exact_age`: the day on which `age` is reached."""
    if not 0 <= age <= MAX_AGE:
        raise ValueError(f"age must be between 0 and {MAX_AGE}")
    years = int(age)
    start, end = birthday(birth, years), birthday(birth, years + 1)
    return start + timedelta(days=round((age - years) * (end - start).days))


def week_of(birth: date, day: date) -> int:
    """Global index (life year * 52 + week) of the week containing `day`."""
    years = age_on(birth, day)
    week = min((day - birthday(birth, years)).days // 7, LAST_WEEK)
    return years * WEEKS_PER_YEAR + week


def week_range(birth: date, index: int) -> tuple[date, date]:
    """Half-open [start, end) date range of the week with global index `index`."""
    if index < 0:
        raise ValueError("week index must be positive")
    years, week = divmod(index, WEEKS_PER_YEAR)
    start = birthday(birth, years) + timedelta(days=7 * week)
    end = birthday(birth, years + 1) if week == LAST_WEEK else start + timedelta(days=7)
    return start, end


@dataclass(frozen=True)
class GridSummary:
    """Everything the grid needs, for one birth date, deadline and current day."""

    current_index: int
    deadline_index: int
    lived_weeks: int
    remaining_weeks: int
    bonus_weeks: int
    rows: int
    # One entry per row plus the end of the last row: rows + 1 dates.
    year_starts: list[date]


def summarize(birth: date, deadline: date, today: date) -> GridSummary:
    """Count weeks around `today`.

    The deadline is exclusive: the last week of the grid is the one holding the day
    before it, so a deadline on the 85th birthday gives exactly 85 rows. Every week
    before the current one is either lived (up to the last week of the grid) or bonus
    (after it); the current week is counted in none of lived, bonus and remaining.
    """
    if birth > today:
        raise ValueError("birth date is in the future")
    if deadline <= birth:
        raise ValueError("deadline must be after the birth date")
    current = week_of(birth, today)
    last = week_of(birth, deadline - timedelta(days=1))
    bonus = max(0, current - last - 1)
    rows = max(current, last) // WEEKS_PER_YEAR + 1
    return GridSummary(
        current_index=current,
        deadline_index=last,
        lived_weeks=current - bonus,
        remaining_weeks=max(0, last - current),
        bonus_weeks=bonus,
        rows=rows,
        year_starts=[birthday(birth, year) for year in range(rows + 1)],
    )
