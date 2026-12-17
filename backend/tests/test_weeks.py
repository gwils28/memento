from datetime import date, timedelta

import pytest

from memento.weeks import (
    WEEKS_PER_YEAR,
    age_on,
    birthday,
    date_at_age,
    exact_age,
    summarize,
    week_of,
    week_range,
)

BIRTH = date(1990, 5, 15)


def test_birthday_moves_to_feb_28_for_leap_day_births():
    leap_birth = date(1992, 2, 29)
    assert birthday(leap_birth, 1) == date(1993, 2, 28)
    assert birthday(leap_birth, 4) == date(1996, 2, 29)


def test_age_changes_on_the_birthday():
    assert age_on(BIRTH, date(2020, 5, 14)) == 29
    assert age_on(BIRTH, date(2020, 5, 15)) == 30


def test_first_week_starts_at_birth():
    assert week_of(BIRTH, BIRTH) == 0
    assert week_of(BIRTH, BIRTH + timedelta(days=6)) == 0
    assert week_of(BIRTH, BIRTH + timedelta(days=7)) == 1


def test_last_week_of_a_life_year_absorbs_the_remainder():
    # Days 357 to 364 (or 365) of a life year all belong to week 51.
    assert week_of(BIRTH, date(1991, 5, 7)) == 51
    assert week_of(BIRTH, date(1991, 5, 14)) == 51
    assert week_of(BIRTH, date(1991, 5, 15)) == WEEKS_PER_YEAR


def test_week_ranges_are_half_open_and_tile_the_life_without_gap_or_overlap():
    cursor = BIRTH
    for index in range(WEEKS_PER_YEAR * 6):
        start, end = week_range(BIRTH, index)
        assert start == cursor
        assert week_of(BIRTH, start) == index
        assert week_of(BIRTH, end - timedelta(days=1)) == index
        cursor = end
    assert cursor == birthday(BIRTH, 6)


def test_last_week_lasts_eight_or_nine_days():
    lengths = set()
    for year in range(8):
        start, end = week_range(BIRTH, year * WEEKS_PER_YEAR + 51)
        lengths.add((end - start).days)
    assert lengths == {8, 9}


def test_week_of_rejects_dates_before_birth():
    with pytest.raises(ValueError):
        week_of(BIRTH, date(1990, 5, 14))


def test_date_at_age_handles_whole_and_fractional_ages():
    assert date_at_age(BIRTH, 85) == date(2075, 5, 15)
    assert date_at_age(BIRTH, 85.5) == date(2075, 11, 14)  # 183 of 366 days


def test_exact_age_is_the_inverse_of_date_at_age():
    assert exact_age(BIRTH, date(2075, 5, 15)) == pytest.approx(85.0)
    assert exact_age(BIRTH, date_at_age(BIRTH, 82.25)) == pytest.approx(82.25, abs=0.002)


def test_summary_counts_lived_current_and_remaining_weeks():
    today = date(2026, 12, 17)  # age 36, 216 days after the birthday: week 30
    summary = summarize(BIRTH, deadline=date(2075, 5, 15), today=today)
    assert summary.current_index == 36 * 52 + 30 == 1902
    # The deadline is exclusive: 85 full rows, the last week is the 52nd of age 84.
    assert summary.deadline_index == 85 * 52 - 1 == 4419
    assert summary.rows == 85
    assert summary.lived_weeks == 1902
    assert summary.remaining_weeks == 2517
    assert summary.bonus_weeks == 0
    assert summary.year_starts[0] == BIRTH
    assert summary.year_starts[-2:] == [date(2074, 5, 15), date(2075, 5, 15)]
    assert len(summary.year_starts) == summary.rows + 1


def test_summary_deadline_inside_a_life_year_keeps_that_row():
    summary = summarize(BIRTH, deadline=date(2075, 5, 16), today=date(2026, 12, 17))
    assert summary.deadline_index == 85 * 52
    assert summary.rows == 86


def test_summary_two_weeks_past_the_deadline_counts_one_bonus_week():
    # Week 1900 runs from 27 November to 3 December 2026, week 1902 starts on the 11th.
    summary = summarize(BIRTH, deadline=date(2026, 12, 3), today=date(2026, 12, 17))
    assert summary.deadline_index == 1900
    assert summary.current_index == 1902
    assert summary.lived_weeks == 1901  # weeks 0 to 1900
    assert summary.bonus_weeks == 1  # week 1901 only: the current one is not counted
    assert summary.remaining_weeks == 0


def test_summary_far_past_the_deadline_splits_lived_and_bonus():
    summary = summarize(BIRTH, deadline=date(2020, 5, 15), today=date(2026, 12, 17))
    assert summary.deadline_index == 30 * 52 - 1 == 1559
    assert summary.lived_weeks == 1560
    assert summary.bonus_weeks == 1902 - 1560 == 342
    assert summary.remaining_weeks == 0
    assert summary.rows == 37


def test_summary_rejects_a_deadline_before_birth_or_a_future_birth():
    with pytest.raises(ValueError):
        summarize(BIRTH, deadline=BIRTH, today=date(2026, 1, 1))
    with pytest.raises(ValueError):
        summarize(date(2030, 1, 1), deadline=date(2100, 1, 1), today=date(2026, 1, 1))
