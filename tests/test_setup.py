"""`ae setup` and `ae doctor`."""

import io
import json
import sys
from pathlib import Path

import pytest

from ae import owner, tools
from ae.errors import AeError
from ae.modules import Found
from ae.settings import Choice, Settings, ToolSettings, load_settings, save_settings, settings_path

pytestmark = [pytest.mark.old, pytest.mark.usefixtures("only_standins")]
DOWN, ENTER = "\x1b[B", "\r"


@pytest.fixture(autouse=True)
def gh_answers(gh):
    gh.when("--version", stdout="gh version 2.90.0\n")


@pytest.fixture
def asks(standin_terminal):
    """A terminal that needs something added, and a list of when it was."""
    added = []
    standin_terminal.adds = "the thing"
    standin_terminal.setup_question = lambda: "" if added else "Add the thing to it?"
    standin_terminal.set_up = lambda: added.append("thing")
    return added


def test_defaults_choose_what_is_there(ae):
    result = ae("setup", "--defaults")

    assert result.exit_code == 0, result.output
    saved = load_settings()
    assert (saved.tool, saved.terminal) == ("standin", "standin")
    assert saved.tools == {"standin": ToolSettings()}


def test_defaults_keep_what_was_chosen_before(ae):
    mine = ToolSettings(everyday=Choice("large"), permissions="auto")
    before = Settings("standin", "standin", "~/Code", 5, {"standin": mine, "other": ToolSettings()})
    save_settings(before)

    assert ae("setup", "--defaults").exit_code == 0
    assert load_settings() == before


def test_a_choice_that_cannot_be_found_just_now_is_kept_and_said(ae, standin_tool):
    save_settings(Settings("standin", "standin"))
    standin_tool.found = None

    result = ae("setup", "--defaults")

    assert result.exit_code == 1
    assert "Stand-in tool: not installed" in result.stdout
    assert load_settings().tool == "standin"


def test_with_no_ai_tool_the_rest_is_saved_and_it_says_what_is_missing(ae, standin_tool):
    standin_tool.found = None

    result = ae("setup", "--defaults")

    assert result.exit_code == 1
    assert "No AI tool is chosen" in result.stdout
    assert load_settings().terminal == "standin"
    assert not load_settings().is_set_up


def test_an_effort_the_tool_does_not_have_is_not_suggested(ae, standin_tool):
    standin_tool.efforts = ("auto",)

    ae("setup", "--defaults")

    assert load_settings().for_tool("standin").risky == Choice()


def test_old_settings_are_backed_up(ae):
    settings_path().parent.mkdir(parents=True)
    settings_path().write_text(json.dumps({"repos_root": "~/Code"}), encoding="utf-8")

    ae("setup", "--defaults")

    assert load_settings().projects_folder == "~/Code"
    assert settings_path().with_name("config.old.json").exists()


def test_defaults_add_nothing_when_nobody_can_be_asked(ae, asks):
    result = ae("setup", "--defaults")

    assert asks == []
    assert result.exit_code == 1
    assert "Stand-in terminal still needs the thing. Run `ae setup` to add it." in result.stdout
    assert load_settings().is_set_up


def test_a_tool_that_is_signed_in_is_suggested_first(ae, standin_tool, monkeypatch):
    other = type(standin_tool)()
    other.name, other.signed_in = "other", lambda: False
    monkeypatch.setattr("ae.checks._built", lambda kind: [other, standin_tool] if kind is tools else [])

    ae("setup", "--defaults")

    assert load_settings().tool == "standin"


def test_a_tool_that_is_signed_out_is_still_to_do(ae, standin_tool):
    standin_tool.signed_in = lambda: False

    result = ae("setup", "--defaults")

    assert result.exit_code == 1
    assert "isn't signed in" in result.stdout


def test_without_gh_it_says_what_changes(ae, gh):
    gh.when("--version", code=1)

    result = ae("setup", "--defaults")

    assert result.exit_code == 0
    assert "confirm squash merges by hand" in result.stdout


def test_defaults_ask_an_owner_who_is_there(ae, asks, owner_types):
    owner_types("y")

    ae("setup", "--defaults")

    assert asks == ["thing"]


def test_the_screen_saves(ae, owner_types):
    owner_types("s")

    result = ae("setup")

    assert result.exit_code == 0, result.output
    assert load_settings().is_set_up


def test_quitting_saves_nothing(ae, owner_types):
    owner_types("q")

    result = ae("setup")

    assert "No settings were saved." in result.stdout
    assert not settings_path().exists()


def test_yes_adds_it_and_saves(ae, asks, owner_types):
    owner_types("s", "y")

    ae("setup")

    assert asks == ["thing"] and load_settings().is_set_up


@pytest.mark.parametrize("answer", ["n", ENTER])
def test_no_adds_nothing_and_still_saves(ae, asks, owner_types, answer):
    owner_types("s", answer)

    result = ae("setup")

    assert asks == [] and load_settings().is_set_up
    assert "still needs the thing" in result.stdout


def test_stopping_at_a_question_adds_and_saves_nothing(ae, asks, owner_types, standin_tool):
    set_up = []
    standin_tool.setup_question = lambda: "Add hooks?"
    standin_tool.set_up = lambda: set_up.append("hooks")
    owner_types("s", "y")  # and Ctrl-C at the second question

    result = ae("setup")

    assert result.exit_code != 0
    assert set_up == [] and asks == []
    assert not settings_path().exists()


def test_something_blocked_goes_back_to_the_screen_with_the_reason(
    ae, asks, owner_types, standin_terminal, monkeypatch
):
    def blocked():
        raise AeError("A policy blocks it.", "Choose another.")

    standin_terminal.set_up = blocked
    messages, really_ask = [], sys.modules["ae.screen"].ask

    def ask(laptop, settings, message, start):
        messages.append((message, start))
        return really_ask(laptop, settings, message, start)

    monkeypatch.setattr("ae.screen.ask", ask)
    owner_types("s", "y", "q")

    ae("setup")

    assert messages[1:] == [("Not saved yet. A policy blocks it. Choose another.", "terminal")]
    assert not settings_path().exists()


def test_without_a_terminal_it_says_how_to_go_on(ae):
    result = ae("setup")

    assert result.exit_code == 1
    assert "ae setup --defaults" in result.stderr


def test_an_agent_with_a_real_terminal_cannot_use_the_screen(monkeypatch):
    class Terminal(io.StringIO):
        def isatty(self):
            return True

    monkeypatch.setattr(sys, "stdin", Terminal())
    monkeypatch.setattr(sys, "stdout", Terminal())
    monkeypatch.delenv("AE_AGENT", raising=False)
    assert owner.can_be_asked()
    monkeypatch.setenv("AE_AGENT", "lead")
    assert not owner.can_be_asked()


# Doctor


def test_doctor_says_the_same_and_saves_nothing(ae, standin_tool):
    standin_tool.found = Found(Path("standin"), "1.0")

    result = ae("doctor")

    assert result.exit_code == 0
    assert "✓ Stand-in tool    1.0 · installed · sign-in not checked" in result.stdout
    assert "✓ gh               2.90.0" in result.stdout
    assert "not set up yet" in result.stdout
    assert not settings_path().exists()


def test_doctor_says_how_to_install_and_what_missing_gh_means(ae, gh, standin_tool):
    standin_tool.found = None
    gh.when("--version", code=1)

    result = ae("doctor")

    assert "✗ Stand-in tool    not installed" in result.stdout
    assert standin_tool.how_to_install in result.stdout
    assert "Without gh: tickets in files" in result.stdout


def test_doctor_lists_what_is_left_to_do_by_hand(ae, standin_terminal):
    standin_terminal.cannot = {"send a message": "Type it yourself."}

    assert "It can't send a message. Type it yourself." in ae("doctor").stdout


def test_an_old_projects_folder_that_makes_no_sense_is_explained(ae):
    save_settings(Settings(projects_folder="~nobody-by-that-name/x"))

    result = ae("doctor")

    assert result.exit_code == 0
    assert "no such user" in result.stdout


def test_doctor_marks_what_was_chosen(ae):
    save_settings(Settings("standin", "standin"))

    result = ae("doctor")

    assert result.stdout.count("(your choice)") == 2
    assert "not set up yet" not in result.stdout
