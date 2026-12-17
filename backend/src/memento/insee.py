"""Deadline suggestion from the INSEE life expectancy table.

The packaged table gives, for one calendar year and each sex, the mean number of years
left to live at each exact age from 0 to 100 (period life expectancy). It is built by
scripts/build_insee_table.py from the raw INSEE workbook.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from importlib import resources
from typing import Literal

from memento.weeks import exact_age

Sex = Literal["F", "M"]
DAYS_PER_YEAR = 365.25


@dataclass(frozen=True)
class LifeTable:
    year: int
    female: list[float]
    male: list[float]
    source: dict[str, str]


@dataclass(frozen=True)
class Suggestion:
    deadline: date
    remaining_years: float
    age_at_deadline: float
    table_year: int
    averaged: bool


@lru_cache(maxsize=1)
def load_table() -> LifeTable:
    raw = resources.files("memento.data").joinpath("insee_life_expectancy.json").read_text("utf-8")
    payload = json.loads(raw)
    return LifeTable(payload["year"], payload["female"], payload["male"], payload["source"])


def _interpolate(values: list[float], age: float) -> float:
    last = len(values) - 1
    if age >= last:
        return values[last]
    lower = int(age)
    fraction = age - lower
    return values[lower] * (1 - fraction) + values[lower + 1] * fraction


def remaining_years(age: float, sex: Sex | None) -> float:
    """Expected years left at exact age `age`, linearly interpolated between ages.

    Without a sex, the plain mean of the female and male tables (not a population
    weighted figure). Ages beyond the table use its last value.
    """
    table = load_table()
    if sex == "F":
        return _interpolate(table.female, age)
    if sex == "M":
        return _interpolate(table.male, age)
    return (_interpolate(table.female, age) + _interpolate(table.male, age)) / 2


def suggest_deadline(birth: date, sex: Sex | None, today: date) -> Suggestion:
    """Today plus the life expectancy remaining at today's exact age."""
    age = exact_age(birth, today)
    remaining = remaining_years(age, sex)
    deadline = today + timedelta(days=round(remaining * DAYS_PER_YEAR))
    return Suggestion(
        deadline=deadline,
        remaining_years=round(remaining, 2),
        age_at_deadline=round(exact_age(birth, deadline), 2),
        table_year=load_table().year,
        averaged=sex is None,
    )
