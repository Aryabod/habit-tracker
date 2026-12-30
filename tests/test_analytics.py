"""Tests for the analytics. The expected results were worked out by hand."""

from datetime import date, datetime

import pytest

from habit_tracker import analytics
from habit_tracker.models import Habit

FIRST_DAY, LAST_DAY = date(2026, 11, 9), date(2026, 12, 6)


def make_habit(periodicity, *completions, name="Test"):
    """Return a habit that was created on Sunday, 1 November 2026."""
    return Habit(name, periodicity, "", datetime(2026, 11, 1), completions)


def test_list_habits(habits):
    names = [habit.name for habit in analytics.list_habits(habits)]
    assert names == [
        "Long run",
        "Meal prep",
        "Sleep before 23:00",
        "Stretch 10 minutes",
        "Walk 8,000 steps",
    ]


def test_filter_by_periodicity(habits):
    weekly = analytics.filter_by_periodicity(habits, "weekly")
    assert [habit.name for habit in weekly] == ["Long run", "Meal prep"]
    assert len(analytics.filter_by_periodicity(habits, "daily")) == 3


def test_longest_streak_of_predefined_habits(habits):
    streaks = {habit.name: analytics.longest_streak(habit) for habit in habits}
    assert streaks == {
        "Walk 8,000 steps": 28,  # every day
        "Stretch 10 minutes": 17,  # 10 days, one missed day, 17 days
        "Sleep before 23:00": 5,  # Sunday to Thursday
        "Meal prep": 4,  # every week
        "Long run": 2,  # weeks 1 and 2, then a gap
    }


def test_no_check_offs_means_no_streak():
    assert analytics.longest_streak(make_habit("daily")) == 0


def test_several_check_offs_on_one_day_count_once():
    habit = make_habit("daily", datetime(2026, 11, 3, 8), datetime(2026, 11, 3, 20))
    assert analytics.longest_streak(habit) == 1


def test_sunday_and_monday_are_different_weeks():
    habit = make_habit("weekly", datetime(2026, 11, 8, 23), datetime(2026, 11, 9, 1))
    assert analytics.longest_streak(habit) == 2


def test_weekly_streak_continues_in_the_new_year():
    habit = make_habit("weekly", datetime(2026, 12, 30), datetime(2027, 1, 5))
    assert analytics.longest_streak(habit) == 2


def test_open_period_extends_but_never_breaks_a_streak():
    monday, tuesday = datetime(2026, 11, 2, 9), datetime(2026, 11, 3, 9)
    wednesday = datetime(2026, 11, 4, 9)
    before = make_habit("daily", monday, tuesday)
    after = make_habit("daily", monday, tuesday, wednesday)
    assert analytics.longest_streak(before) == 2
    assert analytics.longest_streak(after) == 3


def test_longest_streak_of_all(habits):
    assert analytics.longest_streak_of_all(habits) == ("Walk 8,000 steps", 28)
    assert analytics.longest_streak_of_all([]) is None


def test_tie_is_decided_by_the_alphabet():
    done = datetime(2026, 11, 3)
    tied = [make_habit("daily", done, name=name) for name in ("Yoga", "Reading")]
    assert analytics.longest_streak_of_all(tied) == ("Reading", 1)


def test_struggled_habits(habits):
    assert analytics.struggled_habits(habits, FIRST_DAY, LAST_DAY) == (
        ("Sleep before 23:00", 8),
        ("Long run", 1),
        ("Stretch 10 minutes", 1),
    )


def test_struggled_habits_in_the_first_week(habits):
    result = analytics.struggled_habits(habits, FIRST_DAY, date(2026, 11, 15))
    assert result == (("Sleep before 23:00", 2),)


@pytest.mark.parametrize(
    ("start", "end", "missed"),
    [
        (date(2026, 11, 9), date(2026, 11, 15), 1),  # Monday to Sunday
        (date(2026, 11, 9), date(2026, 11, 14), 0),  # Sunday is cut off
        (date(2026, 11, 10), date(2026, 11, 15), 0),  # Monday is cut off
    ],
)
def test_only_whole_weeks_can_be_missed(start, end, missed):
    assert analytics.missed_periods(make_habit("weekly"), start, end) == missed


def test_days_until_creation_are_not_missed():
    habit = make_habit("daily")
    start, end = date(2026, 10, 1), date(2026, 11, 3)
    assert analytics.missed_periods(habit, start, end) == 2
