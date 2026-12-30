"""Saves habits in a SQLite database."""

import sqlite3
from datetime import datetime
from pathlib import Path

from habit_tracker.models import Habit

SCHEMA = """
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    periodicity TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS completions (
    habit_id INTEGER NOT NULL REFERENCES habits (id) ON DELETE CASCADE,
    completed_at TEXT NOT NULL
);
"""

class HabitRepository:
    """Saves Habit objects and loads them again."""

    def __init__(self, path: str | Path) -> None:
        self._db = sqlite3.connect(path)
        self._db.execute("PRAGMA foreign_keys = ON")  # needed for ON DELETE CASCADE
        self._db.executescript(SCHEMA)

    def close(self) -> None:
        self._db.close()

    def save(self, habit: Habit) -> None:
        """Save a new habit."""
        try:
            with self._db:
                self._db.execute(
                    "INSERT INTO habits (name, periodicity, description, created_at)"
                    " VALUES (?, ?, ?, ?)",
                    (
                        habit.name,
                        habit.periodicity.name,
                        habit.description,
                        habit.created_at.isoformat(),
                    ),
                )
        except sqlite3.IntegrityError as error:
            raise ValueError(f"A habit named '{habit.name}' already exists.") from error
        for moment in habit.completions:
            self.add_completion(habit.name, moment)

    def get(self, name: str) -> Habit:
        """Load one habit by its name."""
        return self._load(self._find_id(name))
    
    def list_all(self) -> list[Habit]:
        """Load all habits."""
        rows = self._db.execute("SELECT id FROM habits ORDER BY id").fetchall()
        return [self._load(habit_id) for (habit_id,) in rows]
    
    def delete(self, name: str) -> None:
        """Delete a habit and its check-offs."""
        habit_id = self._find_id(name)
        with self._db:
            self._db.execute("DELETE FROM habits WHERE id = ?", (habit_id,))

    def add_completion(self, name: str, moment: datetime) -> None:
        """Save one check-off for a habit."""
        habit_id = self._find_id(name)
        with self._db:
            self._db.execute(
                "INSERT INTO completions VALUES (?, ?)", (habit_id, moment.isoformat())
            )

    def _find_id(self, name: str) -> int:
        row = self._db.execute(
            "SELECT id FROM habits WHERE name = ?", (name.strip(),)
        ).fetchone()
        if row is None:
            raise LookupError(f"There is no habit named '{name}'.")
        return row[0]
    
    def _load(self, habit_id: int) -> Habit:
        name, periodicity, description, created_at = self._db.execute(
            "SELECT name, periodicity, description, created_at"
            " FROM habits WHERE id = ?",
            (habit_id,),
        ).fetchone()
        rows = self._db.execute(
            "SELECT completed_at FROM completions WHERE habit_id = ?", (habit_id,)
        )
        return Habit(
            name,
            periodicity,
            description,
            datetime.fromisoformat(created_at),
            [datetime.fromisoformat(completed_at) for (completed_at,) in rows],
        )

    
