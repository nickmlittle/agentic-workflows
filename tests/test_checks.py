"""What `ae` says about a laptop: only what it tried."""

import sys
from pathlib import Path

import pytest

from ae import checks, process
from ae.errors import AeError
from ae.modules import Found

pytestmark = [pytest.mark.old, pytest.mark.usefixtures("only_standins", "gh")]


@pytest.fixture(autouse=True)
def gh_answers(gh):
    gh.when("--version", stdout="gh version 2.90.0 (2030-01-01)\nhttps://example.com\n")


def the_tool():
    return checks.look().tools[0]


@pytest.mark.parametrize(
    ("version", "signed_in", "says"),
    [
        ("1.0", True, "ready"),
        ("1.0", None, "installed · sign-in not checked"),
        ("1.0", False, "installed · not signed in"),
        ("", None, "found · version unknown · sign-in not checked"),
        ("", True, "found · version unknown"),
    ],
)
def test_a_tool_is_ready_only_when_it_runs_and_is_signed_in(standin_tool, version, signed_in, says):
    standin_tool.found = Found(Path("standin"), version)
    standin_tool.signed_in = lambda: signed_in

    assert (the_tool().says, the_tool().usable) == (says, True)


def test_what_is_not_installed_says_how_to_install_it(standin_tool):
    standin_tool.found = None

    look = the_tool()

    assert (look.says, look.usable) == ("not installed", False)
    assert look.help == standin_tool.how_to_install


@pytest.mark.parametrize("error", [AeError("It broke.", "Mend it."), PermissionError("blocked")])
def test_one_that_cannot_be_checked_does_not_stop_the_rest(standin_tool, error):
    def find():
        raise error

    standin_tool.find = find
    laptop = checks.look()

    assert laptop.tools[0].says == "couldn't be checked"
    assert not laptop.tools[0].usable
    assert str(error) in laptop.tools[0].help
    assert laptop.terminals[0].usable


def test_a_terminal_for_another_system_is_not_looked_for(standin_terminal, monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    standin_terminal.runs_on = ("darwin",)
    standin_terminal.find = lambda: pytest.fail("looked for it")
    # Only the terminal, as the rest would really run as if on Windows.
    look = checks._look(standin_terminal)

    assert (look.says, look.usable) == ("not available on Windows", False)
    assert look.help == "It only runs on macOS."


def test_what_choosing_it_adds_is_said_first(standin_terminal, standin_tool):
    for module in (standin_terminal, standin_tool):
        module.setup_question = lambda: "Add the thing?"
        module.adds = "the thing"
    standin_terminal.cannot = {"dance": "Dance yourself."}
    laptop = checks.look()

    assert laptop.terminals[0].says == "found · some steps by hand · adds the thing"
    assert laptop.tools[0].notes == ("Adds the thing, and asks first.",)


def test_status_reports_turned_off_by_a_policy_are_said(standin_tool):
    assert the_tool().notes == ()

    standin_tool.reports_allowed = False

    assert "turned off" in the_tool().notes[0]


def test_rules_ignored_by_a_policy_are_said(standin_tool):
    standin_tool.setup_question = lambda: ""
    standin_tool.limits_allowed = False

    (note,) = the_tool().notes
    assert "company policy" in note and "merge" in note


def test_a_module_not_built_yet_is_left_out(monkeypatch):
    monkeypatch.setattr("ae.tools.NAMES", ("someday", "standin"))

    assert [look.name for look in checks.look().tools] == ["standin"]


def test_programs_that_run_say_their_version():
    laptop = checks.look()

    assert laptop.git.runs and laptop.git.says[0].isdigit()
    assert (laptop.gh.runs, laptop.gh.says) == (True, "2.90.0")


@pytest.mark.parametrize(
    ("error", "says"),
    [(AeError("gh isn't installed"), "not installed"), (PermissionError("blocked"), "blocked"), (process.NoAnswer("slow"), "didn't answer")],
)
def test_a_program_that_is_missing_or_blocked(monkeypatch, error, says):
    def execute(*_):
        raise error

    monkeypatch.setattr(process, "_execute", execute)

    gh = checks.look().gh
    assert not gh.runs and says in gh.says


def test_a_program_that_only_pretends_to_be_there(gh):
    gh.when("--version", code=1, stderr="install me first")

    assert checks.look().gh == checks.Program("gh", False, "found, but it doesn't run")
