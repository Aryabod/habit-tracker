"""Tests for the repository with a temporary database."""

from contextlib import closing
from datetime import datetime

import pytest

from habit_tracker.models import Habit
from habit_tracker.storage import HabitRepository

CREATED = datetime(2026, 11, 2, 8, 0)
DONE = datetime(2026, 11, 3, 18, 0)


@pytest.fixture
def path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def repository(path):
    """A database that contains one habit with one check-off."""
    with closing(HabitRepository(path)) as repository:
        repository.save(Habit("Long run", "weekly", "At least 10 km", CREATED, [DONE]))
        yield repository


def test_data_is_still_there_after_reopening(repository, path):
    with closing(HabitRepository(path)) as reopened:
        habit = reopened.get("Long run")
    assert habit.name == "Long run"
    assert habit.periodicity.name == "weekly"
    assert habit.description == "At least 10 km"
    assert habit.created_at == CREATED
    assert habit.completions == (DONE,)


def test_list_all(repository, habits):
    repository.delete("Long run")
    for habit in habits:
        repository.save(habit)
    loaded = repository.list_all()
    assert [h.name for h in loaded] == [h.name for h in habits]
    assert [h.completions for h in loaded] == [h.completions for h in habits]


def test_names_are_unique(repository):
    with pytest.raises(ValueError, match="already exists"):
        repository.save(Habit("LONG RUN", "daily"))
    assert len(repository.list_all()) == 1


def test_add_completion(repository):
    later = datetime(2026, 11, 10, 9, 0)
    repository.add_completion("long run", later)
    assert repository.get("Long run").completions == (DONE, later)


def test_delete_also_removes_the_check_offs(repository):
    repository.delete("Long run")
    assert repository.list_all() == []
    repository.save(Habit("Long run", "weekly"))
    assert repository.get("Long run").completions == ()


def test_unknown_names_are_reported(repository):
    with pytest.raises(LookupError):
        repository.get("Nothing")
    with pytest.raises(LookupError):
        repository.delete("Nothing")
    with pytest.raises(LookupError):
        repository.add_completion("Nothing", DONE)
