"""Tests for the periodicities and the Habit class."""

from datetime import date, datetime, timedelta

import pytest

from habit_tracker.models import Daily, Habit, Periodicity, Weekly

CREATED = datetime(2026, 11, 2, 8, 0)


@pytest.fixture
def habit():
    return Habit("Walk 8,000 steps", "daily", created_at=CREATED)


def test_periodicity_is_abstract():
    with pytest.raises(TypeError):
        Periodicity()


def test_daily_period_is_the_day_itself():
    assert Daily().period_start(datetime(2026, 11, 4, 23, 59)) == date(2026, 11, 4)


@pytest.mark.parametrize(
    ("moment", "monday"),
    [
        (datetime(2026, 11, 2, 0, 0), date(2026, 11, 2)),  # Monday
        (datetime(2026, 11, 8, 23, 59), date(2026, 11, 2)),  # Sunday
        (datetime(2026, 11, 9, 0, 0), date(2026, 11, 9)),  # next Monday
        (datetime(2027, 1, 1, 12, 0), date(2026, 12, 28)),  # new year
    ],
)
def test_weekly_period_starts_on_monday(moment, monday):
    assert Weekly().period_start(moment) == monday


def test_habit_stores_its_data():
    done = datetime(2026, 11, 3, 18, 0)
    habit = Habit("Long run", "weekly", "At least 10 km", CREATED, [done])
    assert habit.name == "Long run"
    assert habit.description == "At least 10 km"
    assert isinstance(habit.periodicity, Weekly)
    assert habit.created_at == CREATED
    assert habit.completions == (done,)


def test_each_habit_owns_its_periodicity():
    first, second = Habit("Stretch", "daily"), Habit("Read", "daily")
    assert first.periodicity is not second.periodicity


@pytest.mark.parametrize(("name", "periodicity"), [(" ", "daily"), ("Read", "yearly")])
def test_invalid_habits_are_rejected(name, periodicity):
    with pytest.raises(ValueError):
        Habit(name, periodicity)


def test_check_off_uses_the_current_time(habit):
    moment = habit.check_off()
    assert datetime.now() - moment < timedelta(minutes=1)
    assert habit.completions == (moment,)


def test_all_check_offs_are_kept_in_order(habit):
    evening, morning = datetime(2026, 11, 3, 18), datetime(2026, 11, 3, 9)
    habit.check_off(evening)
    habit.check_off(morning)
    assert habit.completions == (morning, evening)


@pytest.mark.parametrize(
    "moment", [CREATED - timedelta(minutes=1), datetime(2999, 1, 1)]
)
def test_check_off_before_creation_or_in_the_future_is_rejected(habit, moment):
    with pytest.raises(ValueError):
        habit.check_off(moment)
    assert habit.completions == ()
