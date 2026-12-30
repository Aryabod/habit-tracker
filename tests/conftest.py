"""Fixtures that are shared by all test files."""

from datetime import date

import pytest

from habit_tracker.fixtures import predefined_habits


@pytest.fixture
def habits():
    """The predefined habits from Monday, 9 November to Sunday, 6 December 2026."""
    return predefined_habits(date(2026, 12, 9))
