"""Pure functions that analyse habits."""

from collections.abc import Iterable
from datetime import date, timedelta
from functools import reduce

from habit_tracker.models import Habit

ONE_DAY = timedelta(days=1)


def list_habits(habits: Iterable[Habit]) -> tuple[Habit, ...]:
    """Return all habits in alphabetical order."""
    return tuple(sorted(habits, key=lambda habit: habit.name.lower()))

def filter_by_periodicity(
        habits: Iterable[Habit], periodicity: str
) -> tuple[Habit, ...]:
    """Return only the habits with the given periodicity."""
    return tuple(
        filter(lambda habit: habit.periodicity.name == periodicity, list_habits(habits))
    )

def longest_streak(habit : Habit) -> int:
    """Return the highest number of completed periods in a row."""
    period_start = habit.periodicity.period_start

    def add_period(state: tuple, period:date) -> tuple:
        previous, current, best = state
        follows = period_start(period - ONE_DAY) == previous
        current = current + 1 if follows else 1
        return period, current, max(best, current)
    
    return reduce(add_period, sorted(completed_periods(habit)), (None, 0, 0)) [2]

def longest_streak_of_all(habits: Iterable[Habit]) -> tuple[str, int] | None:
    """Return the name and length of the longest streak of all habits."""
    streaks = map(
        lambda habit: (habit.name, longest_streak(habit)), list_habits(habits)
    )
    return max(streaks, key=lambda streak: streak[1], default=None)

def struggled_habits(
        habits: Iterable[Habit], start: date, end: date
) -> tuple[tuple[str, int], ...]:
    """Return the habits with missed periods, most missed first."""
    counts = map(
        lambda habit: (habit.name, missed_periods(habit, start, end)),
        list_habits(habits)
    )
    struggled = filter(lambda count: count[1] > 0, counts)
    return tuple(sorted(struggled, key=lambda count: count[1], reverse=True))

def completed_periods(habit: Habit) -> set[date]:
    """Return the first day of every completed period."""
    return set(map(habit.periodicity.period_start, habit.completions))


def missed_periods(habit: Habit, start: date, end: date) -> int:
    """Count the whole periods between start and end without a check-off."""
    period_start = habit.periodicity.period_start
    first_day = max(start, habit.created_at.date() + ONE_DAY)
    days = map(lambda n: start + n * ONE_DAY, range((end - start).days + 1))
    cut_off = period_start(end + ONE_DAY)
    whole = filter(lambda p: first_day <= p < cut_off, map(period_start, days))
    return len(set(whole) - completed_periods(habit))

