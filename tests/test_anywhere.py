"""Starting `ae` from any terminal: where it's offered, and that only a yes changes anything.

The terminal here is a stand-in that may refuse. What cmux itself does is in `test_cmux.py`.
"""

import json
from types import SimpleNamespace

import pytest
from test_panel import (  # noqa: F401, fixtures too
    LOCAL,
    Owner,
    message,
    nothing_yet,
    opened,
    quick_hands,
    shop,
    start,
    terminal,
)
from test_setup_pages import ENTER, first, value  # noqa: F401, a fixture too

from ae import checks, terminals
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.settings import load_settings, settings_path
from ae.terminals import Anywhere, ShutOut

QUESTION = "It only listens to itself. Other apps could then control it too.\nStart ae from any terminal?"


@pytest.fixture(autouse=True)
def gh_answers(gh):
    gh.when("--version", stdout="gh version 2.90.0\n")


@pytest.fixture
def gate(standin_terminal, monkeypatch):
    """What was done to the terminal's own setting. Unless it's on, it refuses `ae`."""
    done, really_open = [], standin_terminal.open
    standin_terminal.now = Anywhere("a terminal in it", QUESTION)

    def refuse_or(do):
        def act(*args):
            if standin_terminal.now.question:
                raise ShutOut("It only listens to itself.", "Run this in it.", "standin", QUESTION)
            return do(*args)

        return act

    def start():
        done.append("on")
        standin_terminal.now = Anywhere("any terminal", was="a terminal in it")
        return "ae can now be started from any terminal."

    def stop():
        done.append("off")
        standin_terminal.now = Anywhere("a terminal in it", QUESTION)
        return "Its setting is as it was before."

    standin_terminal.open = refuse_or(really_open)
    standin_terminal.get_ready = refuse_or(standin_terminal.get_ready)
    standin_terminal.focus = refuse_or(standin_terminal.focus)
    standin_terminal.close = refuse_or(standin_terminal.close)
    standin_terminal.anywhere = lambda: standin_terminal.now
    standin_terminal.start_anywhere, standin_terminal.stop_anywhere = start, stop
    return done


# A command that's refused


@pytest.fixture
def in_shop(shop, monkeypatch):
    monkeypatch.chdir(shop)
    return shop


def test_yes_changes_it_and_the_command_goes_on(ae, in_shop, terminal, gate, owner_types):
    owner_types("y")

    result = ae("open", "door")

    assert result.exit_code == 0, result.output
    assert gate == ["on"] and opened(terminal) == ["shop-door"]
    assert "ae can now be started from any terminal." in result.stdout
    assert "Other apps could then control it too." in result.stdout


@pytest.mark.parametrize("answer", ["n", ENTER])
def test_no_changes_nothing_and_says_where_to_run_it(
    ae, in_shop, terminal, gate, owner_types, answer
):
    owner_types(answer)

    result = ae("open", "door")

    assert result.exit_code == 1 and gate == [] and opened(terminal) == []
    assert "It only listens to itself." in result.stderr and "Run this in it." in result.stderr


def test_nobody_is_asked_without_a_terminal_or_with_json(
    ae, in_shop, gate, owner_types, monkeypatch
):
    owner_types("y")
    result = ae("open", "door", "--json")
    assert json.loads(result.stdout)["error"] == "It only listens to itself."

    monkeypatch.setattr("ae.owner.can_be_asked", lambda: False)
    assert "Run this in it." in ae("open", "door").stderr
    assert gate == []


def test_one_that_still_refuses_is_not_asked_about_twice(
    ae, in_shop, terminal, gate, owner_types, monkeypatch
):
    monkeypatch.setattr(terminal, "start_anywhere", lambda: gate.append("on") or "Later.")
    owner_types("y", "y")

    result = ae("open", "door")

    assert result.exit_code == 1 and gate == ["on"]


def test_a_refused_task_is_asked_what_to_do_only_once(
    ae, in_shop, terminal, gate, owner_types, monkeypatch
):
    asked = []

    def text(question, **_):
        asked.append(question)
        return SimpleNamespace(unsafe_ask=lambda: "Mend the door")

    monkeypatch.setattr("ae.projects.text", text)
    owner_types("y")

    result = ae("task", "door")

    assert result.exit_code == 0, result.output
    assert len(asked) == 1 and gate == ["on"]
    (task,) = terminal.opened.values()
    assert "Mend the door" in task.launch.command[-1]


def test_a_break_that_cannot_open_a_new_lead_leaves_the_last_one(
    shop, gate, terminal, monkeypatch
):
    was, terminal.now = terminal.now, Anywhere("any terminal", was="a terminal in it")
    opening.open_lead("shop", lambda line: None, pick_up=False)
    terminal.now = was
    terminal.close = lambda window: pytest.fail("It closed the last lead")
    monkeypatch.setattr(opening, "_must_have_handed_over", lambda lead: None)

    with pytest.raises(ShutOut):
        opening.change_lead("shop", lambda line: None)


def test_nothing_is_asked_for_what_ae_would_refuse_anyway(
    ae, in_shop, gate, terminal, owner_types
):
    was, terminal.now = terminal.now, Anywhere("any terminal", was="a terminal in it")
    opening.open_lead("shop", lambda line: None, pick_up=False)
    opening.quick_task("shop", "door", lambda line: None)
    terminal.now = was
    owner_types("y")

    assert "so it has no pull requests" in ae("review", "5").stderr
    assert "shop-lead" in ae("break").stderr
    assert "already open" in ae("open", "door").stderr
    assert gate == []


def test_the_refusal_is_found_behind_other_words():
    first = ShutOut("No.", "", "standin", QUESTION)
    try:
        try:
            raise first
        except AeError as error:
            raise AeError("It's in shop-door.") from error
    except AeError as error:
        assert terminals.shut_out(error) is first
    assert terminals.shut_out(AeError("No.")) is None


# ae setup


def test_setup_asks_and_says_what_was_done(ae, only_standins, gate, owner_types):
    owner_types("s", "y")

    result = ae("setup")

    assert gate == ["on"] and load_settings().is_set_up
    assert "ae can now be started from any terminal." in result.stdout


@pytest.mark.parametrize("on", [False, True])
def test_enter_in_setup_leaves_it_as_it_is(
    ae, only_standins, gate, owner_types, standin_terminal, on
):
    if on:
        standin_terminal.now = Anywhere("any terminal", was="a terminal in it")
    owner_types("s", ENTER)

    assert ae("setup").exit_code == 0
    assert gate == [] and load_settings().is_set_up


def test_setup_can_turn_it_off(ae, only_standins, gate, owner_types, standin_terminal):
    standin_terminal.now = Anywhere("any terminal", was="a terminal in it")
    owner_types("s", "y")

    result = ae("setup")

    assert gate == ["off"]
    assert "ae starts from any terminal" in result.stdout and "as it was before" in result.stdout


def test_defaults_neither_ask_nor_change_it(ae, only_standins, gate, owner_types):
    owner_types("y")

    result = ae("setup", "--defaults")

    assert result.exit_code == 0 and gate == []
    assert "any terminal" not in result.stdout


def test_what_the_owner_chose_is_said_and_not_asked(
    ae, only_standins, gate, owner_types, standin_terminal
):
    standin_terminal.now = Anywhere("any terminal", why_not="You chose that, so ae leaves it.")
    owner_types("s", "y")

    for command in ("setup", "doctor"):
        text = " ".join(ae(command).stdout.split())
        assert "ae starts from any terminal. You chose that, so ae leaves it." in text
    assert gate == []


@pytest.mark.parametrize("system", ["darwin", "win32"])
def test_other_terminals_say_nothing_of_it(system, monkeypatch):
    monkeypatch.setattr("sys.platform", system)

    assert terminals.get("vscode").anywhere() is None
    if system == "win32":
        assert checks._look(terminals.get("cmux")).anywhere is None


# The panel


def test_the_first_run_asks_on_a_page_of_its_own(first, gate):
    here = first().choose("Use these and start")
    assert "Other apps could then control it too." in here.text
    assert here.here == "No, leave it as it is"
    assert not settings_path().exists() and gate == []

    here.choose("Yes, from any terminal")

    assert gate == ["on"] and load_settings().is_set_up
    assert here.panel.message.startswith("Set up.")
    assert "ae can now be started from any terminal." in here.panel.message


def test_no_on_the_first_run_still_saves_and_esc_goes_back(first, gate):
    here = first().choose("Use these and start")
    here.panel.escape()
    assert "for the first time" in here.text and not settings_path().exists()

    here.choose("Use these and start", "No, leave it as it is")

    assert gate == [] and load_settings().is_set_up


def test_setup_turns_it_on_when_saved(shop, gate):
    here = Owner().choose("Something else", "Setup")
    assert value(here, "Start ae from") == "a terminal in it"
    here.choose("Start ae from", "No, leave it as it is")
    assert value(here, "Start ae from") == "a terminal in it"

    here.choose("Start ae from", "Yes, once I save")
    assert value(here, "Start ae from") == "any terminal, once you save" and gate == []
    here.choose("Save")

    assert gate == ["on"] and "Saved. ae can now be started from any terminal." in here.text


def test_leaving_setup_changes_nothing(shop, gate):
    here = Owner().choose("Something else", "Setup", "Start ae from", "Yes, once I save")
    here.choose("Start ae from")
    assert value(here, "Start ae from") == "a terminal in it"

    here.choose("Start ae from", "Yes, once I save", "Leave without saving")

    assert gate == []


def test_setup_turns_it_off_when_saved(shop, gate, terminal):
    terminal.now = Anywhere("any terminal", was="a terminal in it")
    here = Owner().choose("Something else", "Setup")
    assert value(here, "Start ae from") == "any terminal"

    here.choose("Start ae from")
    assert value(here, "Start ae from") == "a terminal in it, once you save" and gate == []
    here.choose("Save")

    assert gate == ["off"] and "Its setting is as it was before." in here.text


def test_setup_says_why_it_leaves_what_the_owner_chose(shop, gate, terminal):
    terminal.now = Anywhere("any terminal", why_not="You chose that, so ae leaves it.")

    here = Owner().choose("Something else", "Setup", "Start ae from")

    assert "You chose that, so ae leaves it." in here.text
    here.choose("Save")
    assert gate == []


def test_when_it_cannot_be_changed_nothing_is_saved(shop, gate, terminal, monkeypatch):
    def refuse():
        raise AeError("You chose Password mode.")

    monkeypatch.setattr(terminal, "start_anywhere", refuse)
    before = load_settings()
    here = Owner().choose("Something else", "Setup", "Permissions", "Start ae from",
                          "Yes, once I save", "Save")

    assert "Not saved yet. You chose Password mode." in here.text
    assert load_settings() == before


def test_a_refused_choice_asks_and_then_goes_on_with_what_was_typed(shop, gate, terminal):
    here = Owner().choose("shop", "Open its lead").write("Mend the door")
    assert "Start ae from any terminal?" in here.text and gate == []

    here.choose("Yes, from any terminal")

    assert gate == ["on"] and opened(terminal) == ["shop-lead"]
    (lead,) = terminal.opened.values()
    assert lead.launch.command[-1].endswith("Mend the door")
    assert "Opened shop-lead" in here.text


def test_a_refused_quick_task_makes_one_worktree(shop, gate, terminal):
    here = Owner().choose("Something else", "Quick task", "shop").write("Fix login")
    assert "Stand-in terminal didn't let ae in" in here.text
    assert not shop.with_name("shop-fix-login").exists()

    here.choose("Yes, from any terminal")

    assert opened(terminal) == ["shop-fix-login"]
    assert not shop.with_name("shop-fix-login-2").exists()


def test_no_to_a_refused_choice_says_where_to_run_it(shop, gate, terminal):
    here = Owner().choose("shop", "Open its lead").write("Mend the door")

    here.choose("No, leave it as it is")

    assert gate == [] and opened(terminal) == []
    assert "Run this in it." in here.text and here.panel.frame.typed == "Mend the door"


def test_going_to_an_agent_is_offered_too(shop, gate, terminal):
    was, terminal.now = terminal.now, Anywhere("any terminal", was="a terminal in it")
    opening.quick_task("shop", "door", lambda line: None)
    terminal.now, terminal.focused = was, ""

    here = Owner().choose("shop", "door", "Yes, from any terminal")

    assert gate == ["on"] and terminal.focused


@pytest.mark.parametrize("no_first", [False, True])
def test_a_name_for_git_and_a_refusal_are_asked_one_after_the_other(
    nothing_yet, gate, terminal, nameless, git, no_first
):
    """Neither question may lose what was typed, or have the other asked again."""
    here = start("bird-log", "Which birds came")
    here.write("Robin Finch").write("robin@users.noreply.github.com")
    assert "didn't let ae in" in here.text and opened(terminal) == []
    if no_first:
        here.choose("No, leave it as it is")
        assert "What's the idea" in here.text and here.panel.frame.typed == "Which birds came"
        here.panel.enter()
        assert "didn't let ae in" in here.text  # and git's name isn't asked for again

    here.choose("Yes, from any terminal")

    assert gate == ["on"] and opened(terminal) == ["bird-log-lead"]
    assert message(terminal, "bird-log-lead").endswith("Which birds came")
    assert git("log", "--format=%an", cwd=nothing_yet / "bird-log") == "Robin Finch"
