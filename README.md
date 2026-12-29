# Habit Tracker

A habit tracking backend in Python with a command-line interface. You create daily or weekly habits, check them off and analyse your streaks. All data is saved in a SQLite database on your computer.

Portfolio project for the IU course DLBDSOOFPP01, Object Oriented and Functional Programming with Python.

## Requirements

- Python 3.12 or newer (check with `python3 --version`)

## Installation

On macOS or Linux:

```bash
git clone https://github.com/Aryabod/habit-tracker.git
cd habit-tracker
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
```

On Windows, use `py -m venv .venv` and `.venv\Scripts\activate` instead of the third and fourth line.

Check that it works:

```bash
habit --help
```

Activate the virtual environment again whenever you open a new terminal.

## First steps

The first command creates the database and loads five example habits with four weeks of check-offs, so you can try everything at once.

```bash
habit list
```

```text
Habit               Periodicity  Created     Check-offs
------------------  -----------  ----------  ----------
Long run            weekly       2026-11-22  3
Meal prep           weekly       2026-11-22  5
Sleep before 23:00  daily        2026-11-22  20
Stretch 10 minutes  daily        2026-11-22  28
Walk 8,000 steps    daily        2026-11-22  28
```

The dates depend on the day you start, because the examples always cover the last four full weeks.

## Commands

| What you want to do | Command |
|---|---|
| Create a habit | `habit add "Read 10 pages" --periodicity daily` |
| Create a habit with a description | `habit add "Yoga" --periodicity weekly --description "One full class"` |
| Check a habit off now | `habit check "Read 10 pages"` |
| Record a past check-off | `habit check "Walk 8,000 steps" --at "2026-12-20 18:00"` |
| List all habits | `habit list` |
| List daily or weekly habits only | `habit list --periodicity weekly` |
| Show one habit and its history | `habit show "Long run"` |
| Longest streak of all habits | `habit analyse longest-streak` |
| Longest streak of one habit | `habit analyse longest-streak "Long run"` |
| Most missed habits, last four full weeks | `habit analyse struggled` |
| Most missed habits in a date range | `habit analyse struggled --from 2026-12-01 --to 2026-12-20` |
| Delete a habit and its check-offs | `habit delete "Read 10 pages"` |
| Add back missing example habits | `habit seed` |

Put names with spaces in quotation marks. Upper and lower case do not matter. Every command explains itself with `--help`, for example `habit check --help`.

## Rules

- A daily period is one calendar day. A weekly period runs from Monday to Sunday.
- A period is completed with at least one check-off. Extra check-offs are saved but count once.
- A streak is the number of completed periods in a row. The current period can extend a streak, but it cannot break one before it is over.
- Check-offs in the future or before the habit was created are rejected.
- For missed periods only whole periods count: the period must be completely inside the date range and must begin after the day the habit was created. Today is never included.
- If two habits share the longest streak, the first one in alphabetical order is shown.

## Where the data is saved

The database is the file `.habit_tracker.db` in your home folder. You can use a different file for one command with `habit --db other.db list`, or for all commands by setting the environment variable `HABIT_DB`. To start again with only the example data, delete the database file.

## Tests

```bash
python -m pytest
```

The tests use temporary databases and never touch your own data. The five example habits serve as the test fixture.

## Project structure

```text
habit_tracker/
    models.py      Periodicity (abstract), Daily, Weekly and Habit
    analytics.py   Pure functions for lists, streaks and missed periods
    storage.py     HabitRepository, the only class with SQL
    fixtures.py    Five predefined habits with four weeks of data
    cli.py         The commands, the only module that reads input or prints
tests/             One test file for each module
```

The object-oriented part is in `models.py` and `storage.py`, the functional part in `analytics.py`.

To add another periodicity, for example monthly, write one new subclass of `Periodicity` in `models.py` and add its name to `PERIODICITIES` in `cli.py`.
