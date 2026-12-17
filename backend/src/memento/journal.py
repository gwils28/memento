"""Weekly journal rules. Pure functions."""

from __future__ import annotations


def streak(written: set[int], current: int) -> int:
    """Number of consecutive written weeks, counted back from the current one.

    While the current week is not written yet, the run ending last week still counts:
    it is only broken once a whole week has gone by without an entry.
    """
    week = current if current in written else current - 1
    count = 0
    while week >= 0 and week in written:
        count += 1
        week -= 1
    return count
