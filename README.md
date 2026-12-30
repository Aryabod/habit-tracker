# Habit Tracker

A command-line app to track daily and weekly habits, written in Python. It is my portfolio project for the IU course Object Oriented and Functional Programming with Python (DLBDSOOFPP01).

## Installation

You need Python 3.12 or newer.

```bash
git clone https://github.com/Aryabod/habit-tracker.git
cd habit-tracker
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
```

On Windows, use `py -m venv .venv` and `.venv\Scripts\activate` instead.

## Usage

The first command creates a database with five example habits and four weeks of data, so there is something to look at right away.

| Command | What it does |
|---|---|
| `habit list` | Lists all habits |
| `habit list --periodicity weekly` | Lists only weekly habits |
| `habit add "Read" --periodicity daily --description "10 pages"` | Creates a habit (the description is optional) |
| `habit check "Read"` | Checks a habit off now |
| `habit check "Long run" --at "2026-12-20 18:00"` | Adds a check-off from the past |
| `habit show "Long run"` | Shows a habit and all its check-offs |
| `habit analyse longest-streak` | Shows the longest streak of all habits |
| `habit analyse longest-streak "Long run"` | Shows the longest streak of one habit |
| `habit analyse struggled` | Shows the most missed habits of the last four full weeks |
| `habit analyse struggled --from 2026-12-01 --to 2026-12-20` | Does the same for other dates |
| `habit delete "Read"` | Deletes a habit |
| `habit seed` | Brings back deleted example habits |

Add `--help` to any command to see its options.

## How habits are counted

- A day is a calendar day, and a week runs from Monday to Sunday.
- Several check-offs in the same day or week count once.
- The current day or week can extend a streak but never break it.
- A period only counts as missed if the habit existed for the whole period and the period is over.

## Data

Everything is saved in the file `.habit_tracker.db` in your home folder. Delete this file to start again with the example data, or use another file with `habit --db other.db list`.

## Tests

```bash
python -m pytest
```

## Project structure

- `habit_tracker/models.py`: the classes `Periodicity`, `Daily`, `Weekly` and `Habit`
- `habit_tracker/analytics.py`: the analysis as pure functions
- `habit_tracker/storage.py`: saves and loads habits with SQLite
- `habit_tracker/fixtures.py`: the example habits, also used in the tests
- `habit_tracker/cli.py`: the commands
