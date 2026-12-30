"""Example habits for new databases and for the tests."""

from collections.abc import Iterable
from datetime import date, datetime, time, timedelta

from habit_tracker.models import Habit, Weekly

def predefined_habits(today: date) -> list[Habit]:
    """Return five habits with check-offs for the last four full weeks."""
    first_day = Weekly().period_start(today) - timedelta(weeks=4)
    created_at = datetime.combine(first_day - timedelta(days=1), time(18))

    def at(hour: int, days: Iterable[int]) -> list[datetime]:
        start = datetime.combine(first_day, time(hour))
        return [start + timedelta(days=day) for day in days]
    
    # days 0 to 27, day 0 is a Monday
    not_day_10 = [day for day in range(28) if day != 10]
    not_friday_or_saturday = [day for day in range(28) if day % 7 not in (4, 5)]

    examples = [
        ("Walk 8,000 steps", "daily", "Reach the step goal", at(20, range(28))),
        (
            "Stretch 10 minutes",
            "daily",
            "Morning routine",
            at(7, not_day_10) + at(19, [3]),
        ),
        (
            "Sleep before 23:00",
            "daily",
            "Lights out by 11 pm",
            at(22, not_friday_or_saturday),
        ),
        ("Meal prep", "weekly", "Cook for the work week", at(17, [6, 9, 13, 20, 27])),
        ("Long run", "weekly", "At least 10 km", at(9, [6, 7, 26])),
    ]
    return [
        Habit(name, periodicity, description, created_at, completions)
        for name, periodicity, description, completions in examples
    ]
