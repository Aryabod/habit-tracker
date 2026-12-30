"""Tests for every command with click's test runner."""

from datetime import date, timedelta

import pytest
from click.testing import CliRunner

from habit_tracker.cli import cli


@pytest.fixture
def run(tmp_path):
    """Return a function that runs a command on a temporary database."""

    def run_command(*arguments):
        database = str(tmp_path / "test.db")
        return CliRunner().invoke(cli, ["--db", database, *arguments])

    return run_command


def test_new_database_contains_the_examples(run):
    output = run("list").output
    assert "Walk 8,000 steps" in output
    assert "Long run" in output


def test_list_one_periodicity(run):
    output = run("list", "--periodicity", "weekly").output
    assert "Long run" in output
    assert "Walk 8,000 steps" not in output


def test_add_and_show(run):
    result = run("add", "Read", "--periodicity", "daily", "--description", "10 pages")
    assert "Added 'Read' (daily)." in result.output
    assert "Description: 10 pages" in run("show", "Read").output


def test_check_now_and_in_the_past(run):
    yesterday = date.today() - timedelta(days=1)
    assert "Checked off 'Long run'" in run("check", "Long run").output
    run("check", "Long run", "--at", f"{yesterday} 10:00")
    output = run("show", "Long run").output
    assert "Check-offs: 5" in output
    assert f"{yesterday} 10:00" in output


def test_delete_and_seed(run):
    run("check", "Long run")
    assert "Deleted 'Meal prep'." in run("delete", "Meal prep").output
    assert "Meal prep" not in run("list").output
    run("seed")
    assert "Meal prep" in run("list").output
    assert "Check-offs: 4" in run("show", "Long run").output  # unchanged


def test_longest_streak(run):
    output = run("analyse", "longest-streak").output
    assert "Walk 8,000 steps  28" in output
    output = run("analyse", "longest-streak", "Long run").output
    assert "Long run  2" in output


def test_struggled(run):
    assert "Sleep before 23:00  8" in run("analyse", "struggled").output


def test_struggled_with_dates_ends_yesterday(run):
    yesterday = date.today() - timedelta(days=1)
    result = run("analyse", "struggled", "--from", "2026-01-01", "--to", "2999-01-01")
    assert f"From 2026-01-01 to {yesterday}" in result.output


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["add", "Long run", "--periodicity", "daily"], "already exists"),
        (["add", " ", "--periodicity", "daily"], "must not be empty"),
        (["add", "Read", "--periodicity", "yearly"], "yearly"),
        (["check", "Nothing"], "no habit named"),
        (["check", "Long run", "--at", "2999-01-01 10:00"], "in the future"),
        (["check", "Long run", "--at", "yesterday"], "yesterday"),
        (["delete", "Nothing"], "no habit named"),
        (["show", "Nothing"], "no habit named"),
        (["list", "--periodicity", "yearly"], "yearly"),
        (["analyse", "longest-streak", "Nothing"], "no habit named"),
        (["analyse", "struggled", "--from", "2999-01-01"], "must start before"),
    ],
)
def test_invalid_input_gives_a_message(run, arguments, message):
    result = run(*arguments)
    assert result.exit_code != 0
    assert message in result.output


def test_no_habits_at_all(run):
    names = [
        "Walk 8,000 steps",
        "Stretch 10 minutes",
        "Sleep before 23:00",
        "Meal prep",
        "Long run",
    ]
    for name in names:
        run("delete", name)
    assert "no habits yet" in run("analyse", "longest-streak").output
