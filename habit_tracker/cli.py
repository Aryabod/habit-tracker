"""The commands of the habit tracker."""

import sqlite3
from collections.abc import Callable
from contextlib import closing
from datetime import date, timedelta
from functools import wraps
from pathlib import Path

import click

from habit_tracker import analytics
from habit_tracker.fixtures import predefined_habits
from habit_tracker.models import Habit, Weekly
from habit_tracker.storage import HabitRepository

PERIODICITY = click.Choice(["daily", "weekly"])
DAY = click.DateTime(["%Y-%m-%d"])
DAY_AND_TIME = click.DateTime(["%Y-%m-%d %H:%M"])

def add_examples(repository: HabitRepository) -> None:
    """Save the example habits that are missing."""
    names = [habit.name.lower() for habit in repository.list_all()]
    for habit in predefined_habits(date.today()):
        if habit.name.lower() not in names:
            repository.save(habit)

def uses_repository(command: Callable) -> Callable:
    """Give a command the database and show errors as short messages."""

    @wraps(command)
    @click.pass_obj
    def wrapper(path, *args, **kwargs):
        is_new = not path.exists()
        try:
            with closing(HabitRepository(path)) as repository:
                if is_new:
                    add_examples(repository)
                command(repository, *args, **kwargs)   
        except (ValueError, LookupError, sqlite3.Error) as error:
            raise click.ClickException(str(error)) from error
    return wrapper

def print_table(*rows: tuple) -> None:
    widths = [max(len(str(cell)) for cell in column) for column in zip(*rows)]
    for row in rows:
        cells = [str(cell).ljust(width) for cell, width in zip(row, widths)]
        click.echo("  ".join(cells).rstrip())

@click.group()
@click.option(
    "--db",
    type=click.Path(path_type=Path),
    default=Path.home() / ".habit_tracker.db",
    help="Use a different database file.",
)
@click.pass_context
def cli(context, db):
    """Create habits, check them off and analyse your progress."""
    context.obj = db

@cli.command()
@click.argument("name")
@click.option("--periodicity", type=PERIODICITY, required=True)
@click.option("--description", default="")
@uses_repository
def add(repository, name, periodicity, description):
    """Create a new habit."""
    habit = Habit(name, periodicity, description)
    repository.save(habit)
    click.echo(f"Added '{habit.name}' ({periodicity}).")

@cli.command()
@click.argument("name")
@click.option("--at", type=DAY_AND_TIME, help='For example "2026-12-20 18:00".')
@uses_repository
def check(repository, name, at):
    """Check off a habit, now or at a past time."""
    habit = repository.get(name)
    moment = habit.check_off(at)
    repository.add_completion(name, moment)
    click.echo(f"Checked off '{habit.name}' for {moment:%Y-%m-%d %H:%M}.")


@cli.command()
@click.argument("name")
@uses_repository
def delete(repository, name):
    """Delete a habit and its check-offs."""
    repository.delete(name)
    click.echo(f"Deleted '{name}'.")


@cli.command("list")
@click.option("--periodicity", type=PERIODICITY)
@uses_repository
def list_command(repository, periodicity):
    """List all habits, or only daily or weekly ones."""
    habits = analytics.list_habits(repository.list_all())
    if periodicity:
        habits = analytics.filter_by_periodicity(habits, periodicity)
    rows = [(h.name, h.periodicity.name, len(h.completions)) for h in habits]
    print_table(("Habit", "Periodicity", "Check-offs"), *rows)


@cli.command()
@click.argument("name")
@uses_repository
def show(repository, name):
    """Show one habit and all its check-offs."""
    habit = repository.get(name)
    click.echo(f"{habit.name} ({habit.periodicity.name})")
    click.echo(f"Description: {habit.description}")
    click.echo(f"Created: {habit.created_at:%Y-%m-%d %H:%M}")
    click.echo(f"Check-offs: {len(habit.completions)}")
    for moment in habit.completions:
        click.echo(f"  {moment:%a %Y-%m-%d %H:%M}")


@cli.command()
@uses_repository
def seed(repository):
    """Add back missing example habits."""
    add_examples(repository)
    click.echo("All example habits are available.")


@cli.group()
def analyse():
    """Analyse your habits."""


@analyse.command("longest-streak")
@click.argument("name", required=False)
@uses_repository
def longest_streak(repository, name):
    """Show the longest streak of one habit or of all habits."""
    if name:
        habit = repository.get(name)
        result = (habit.name, analytics.longest_streak(habit))
    else:
        result = analytics.longest_streak_of_all(repository.list_all())
    if result is None:
        raise LookupError("There are no habits yet.")
    print_table(("Habit", "Longest streak"), result)


@analyse.command()
@click.option("--from", "start", type=DAY, help="First day, e.g. 2026-12-01.")
@click.option("--to", "end", type=DAY, help="Last day, e.g. 2026-12-20.")
@uses_repository
def struggled(repository, start, end):
    """Show the most missed habits, by default in the last four full weeks."""
    today = date.today()
    last_day = end.date() if end else Weekly().period_start(today) - timedelta(days=1)
    last_day = min(last_day, today - timedelta(days=1))  # today is not over yet
    first_day = start.date() if start else last_day - timedelta(days=27)
    if first_day > last_day:
        raise ValueError("The range must start before today and before it ends.")
    result = analytics.struggled_habits(repository.list_all(), first_day, last_day)
    click.echo(f"From {first_day} to {last_day}")
    print_table(("Habit", "Missed periods"), *result)
