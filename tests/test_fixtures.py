"""Tests for the predefined habits."""

from datetime import date


def test_five_habits_with_both_periodicities(habits):
    assert len(habits) == 5
    assert {habit.periodicity.name for habit in habits} == {"daily", "weekly"}


def test_data_covers_four_full_weeks(habits):
    walk = habits[0].completions
    assert walk[0].date() == date(2026, 11, 9)
    assert walk[-1].date() == date(2026, 12, 6)
    assert len(walk) == 28


def test_no_check_off_before_creation(habits):
    assert all(habit.completions[0] > habit.created_at for habit in habits)
