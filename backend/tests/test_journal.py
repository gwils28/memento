from memento.journal import streak


def test_streak_counts_back_from_the_current_week():
    assert streak({10, 9, 8, 6}, current=10) == 3


def test_streak_survives_until_the_current_week_is_written():
    # The current week is still open: the run ending last week is not broken yet.
    assert streak({9, 8, 7}, current=10) == 3


def test_streak_is_zero_after_a_missed_week():
    assert streak({8, 7}, current=10) == 0
    assert streak(set(), current=10) == 0


def test_streak_at_the_very_first_week():
    assert streak({0}, current=0) == 1
    assert streak(set(), current=0) == 0
