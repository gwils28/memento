from datetime import date

import pytest

from memento.insee import load_table, remaining_years, suggest_deadline


def test_table_matches_the_published_2022_figures():
    table = load_table()
    assert table.year == 2022
    assert table.female[0] == 85.23
    assert table.male[0] == 79.35
    assert len(table.female) == len(table.male) == 101
    assert table.source["sha256"].startswith("cf22e9d5")


def test_remaining_years_interpolates_between_exact_ages():
    table = load_table()
    assert remaining_years(35.0, "M") == table.male[35]
    midway = remaining_years(35.5, "M")
    assert midway == pytest.approx((table.male[35] + table.male[36]) / 2)


def test_remaining_years_without_sex_is_the_mean_of_both_tables():
    table = load_table()
    assert remaining_years(40.0, None) == pytest.approx((table.female[40] + table.male[40]) / 2)


def test_remaining_years_is_clamped_beyond_the_last_age():
    table = load_table()
    assert remaining_years(104.3, "F") == table.female[100]


def test_suggestion_adds_the_remaining_expectancy_to_today():
    today = date(2026, 12, 17)
    suggestion = suggest_deadline(date(1990, 5, 15), "M", today)
    assert suggestion.table_year == 2022
    # Exact age 36 + 216/365; the table gives 44.56 years left at 36 and 43.61 at 37.
    expected = 44.56 * (1 - 216 / 365) + 43.61 * (216 / 365)
    assert suggestion.remaining_years == pytest.approx(expected, abs=0.005)
    assert suggestion.deadline == date(2070, 12, 16)
    assert suggestion.age_at_deadline == pytest.approx(36 + 216 / 365 + expected, abs=0.01)


def test_suggestion_is_later_for_women_than_for_men():
    today = date(2026, 12, 17)
    birth = date(1990, 5, 15)
    assert (
        suggest_deadline(birth, "F", today).deadline > suggest_deadline(birth, "M", today).deadline
    )
