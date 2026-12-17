from datetime import date

import pytest

from memento.stats import compute, count_annual, count_weekday, occurrences_remaining

BIRTH = date(1990, 5, 15)
TODAY = date(2026, 12, 17)  # a Thursday
DEADLINE = date(2075, 5, 15)


def test_count_weekday_is_half_open_on_the_left():
    # Saturdays after Thursday 2026-12-17, up to and including the end day.
    assert count_weekday(TODAY, date(2026, 12, 18), weekday=5) == 0
    assert count_weekday(TODAY, date(2026, 12, 19), weekday=5) == 1
    assert count_weekday(TODAY, date(2026, 12, 26), weekday=5) == 2
    assert count_weekday(date(2026, 12, 19), date(2026, 12, 25), weekday=5) == 0
    assert count_weekday(TODAY, TODAY, weekday=5) == 0


def test_count_annual_counts_a_calendar_day_after_today():
    assert count_annual(TODAY, date(2027, 6, 20), month=6, day=21) == 0
    assert count_annual(TODAY, date(2027, 6, 21), month=6, day=21) == 1
    assert count_annual(date(2027, 6, 21), date(2029, 6, 21), month=6, day=21) == 2
    assert count_annual(TODAY, date(2020, 1, 1), month=6, day=21) == 0


def test_compute_for_a_deadline_at_85():
    stats = compute(BIRTH, DEADLINE, TODAY)
    assert stats.days_lived == (TODAY - BIRTH).days == 13_365
    assert stats.days_remaining == (DEADLINE - TODAY).days == 17_681
    assert stats.percent_elapsed == pytest.approx(13_365 / 31_046 * 100)
    assert stats.birthdays_remaining == 49  # 2027 to 2075 included
    assert stats.summers_remaining == 48  # 21 June 2027 to 21 June 2074
    # 17 681 days = 2 525 weeks and 6 days, starting on a Friday: one more Saturday.
    assert stats.weekends_remaining == 2_526
    assert stats.past_deadline is False


def test_compute_past_the_deadline_has_nothing_remaining():
    stats = compute(BIRTH, date(2020, 5, 15), TODAY)
    assert stats.days_remaining == 0
    assert stats.percent_elapsed == 100
    assert stats.birthdays_remaining == stats.summers_remaining == stats.weekends_remaining == 0
    assert stats.past_deadline is True


def test_occurrences_remaining_scales_with_the_time_left():
    assert occurrences_remaining(6, TODAY, date(2036, 12, 17)) == 60
    assert occurrences_remaining(0.5, TODAY, date(2029, 12, 17)) == 1
    assert occurrences_remaining(12, TODAY, TODAY) == 0
    assert occurrences_remaining(12, TODAY, date(2020, 1, 1)) == 0
