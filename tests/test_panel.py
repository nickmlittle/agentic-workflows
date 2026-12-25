"""The control panel: what's on it, and what each choice does, on projects that stay here."""

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.data_structures import Size
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from ae import (
    agents,
    overview,
    owner,
    pages,
    panel,
    process,
    projects,
    settings,
    tickets,
    tools,
    window,
)
from ae.commands import menu
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.overview import Overview, Project
from ae.plain import width
from ae.settings import ProjectSettings, Settings, load_project, save_project, save_settings
from ae.status import DONE, NEEDS_YOU, STOPPED, WORKING

LOCAL = ProjectSettings(local_main="main", install_dependencies=False)
NAMES = ("harbor-shop", "tide-tables", "recipe-box", "night-bus", "seed-swap", "ferry-times",
         "little-library", "choir-rota", "lost-gloves", "bake-sale")


class Owner:
    """Someone at a panel, who sees what's on it and presses keys."""

    def __init__(self, seen=None, size=(80, 24)):
        self.panel = pages.new(seen or overview.look())
        self.panel.size = size
        self.closed = False
        self.panel.leave = lambda: setattr(self, "closed", True)

        def look():
            self.panel.seen = overview.look()

        if seen is None:
            self.panel.look = look

    def lines(self):
        drawn = self.panel.draw()
        return [line for line, _ in (*drawn.top, *drawn.foot)]

    @property
    def text(self):
        return "\n".join(line.rstrip() for line in self.lines())

    @property
    def here(self):
        return next(line for line in self.lines() if line.startswith(f" {owner.POINTER}"))[3:].strip()

    def rows(self):
        return [row.text.strip() for row in self.panel.page().rows]

    def to(self, words):
        for _ in self.rows():
            if words in self.here:
                return self
            self.panel.move(1)
        raise AssertionError(f"There's no {words!r} in:\n{self.text}")

    def choose(self, *path):
        for words in path:
            self.to(words)
            self.panel.enter()
        return self

    def write(self, words):
        self.panel.frame.typed = words
        self.panel.enter()
        return self


# Invented projects, as they'd look

NOW = int(time.time())


@pytest.fixture
def stopped_clock(monkeypatch):
    """For a test that compares minutes. It may run long after this file was loaded."""
    monkeypatch.setattr(agents, "clock", lambda: NOW)


def agent(project, name, status=WORKING, minutes=0, role="developer", **more):
    role = "lead" if name == "lead" else role
    return agents.Agent(
        f"{project}-{name}", f"/work/{project}", f"/work/{project}-{name}", "standin", "standin",
        role=role, status=status, since=NOW - minutes * 60, needs_you_after=NOW + 60, **more,
    )


@pytest.fixture(autouse=True)
def quick_hands(monkeypatch):
    """Whoever presses the keys here has read the page."""
    monkeypatch.setattr(panel, "STEADY", 0)


def seen(*there, names=NAMES[:3], days=()):
    days = [*days, *[0] * len(names)]
    found = [
        Project(name, Path("/work") / name, NOW - day * 86400, True, True,
                tuple(one for one in there if one.project == f"/work/{name}"))
        for name, day in zip(names, days)
    ]
    return Overview(tuple(found))


REFUND = agent("harbor-shop", "14-refund", NEEDS_YOU, 4, why="wants to run npm test")
SHOP_LEAD = agent("harbor-shop", "lead", DONE, 12, said="The search fix is reviewed. Merge it?")
TIDE_LEAD = agent("tide-tables", "lead", DONE, 26, said="Which harbour should open first?")
BUSY = (agent("harbor-shop", "19-emails"), agent("tide-tables", "8-low-tide"),
        agent("recipe-box", "lead"))


def test_the_first_page_is_one_list_with_who_needs_the_owner_first(stopped_clock):
    here = Owner(seen(REFUND, SHOP_LEAD, TIDE_LEAD, *BUSY))

    assert here.text == """\
 ae                                                      3 need you, 3 working

 Needs you
 » ! harbor-shop 14-refund            wants to run npm test              4 min
     tide-tables lead                 "Which harbour should open..."    26 min
     harbor-shop lead                 "Merge it?"                       12 min

 Projects
     harbor-shop                      2 need you, 1 working
     tide-tables                      1 needs you, 1 working
     recipe-box                       1 working

   Start something new
   Start on a repo I already have
   Something else

 Go to harbor-shop 14-refund
 ↑↓ move   enter choose"""


def test_when_nobody_needs_the_owner_it_says_so():
    here = Owner(seen(*BUSY))

    assert "nobody needs you, 3 working" in here.text and " Nobody needs you." in here.text
    assert here.here.startswith("harbor-shop")


def test_with_no_projects_it_asks_what_you_have():
    here = Owner(Overview())

    assert "What do you have?" in here.text
    assert here.rows() == ["Start something new", "Start on a repo I already have",
                           "Something else"]


def test_no_choice_is_there_that_is_not_built_yet():
    text = Owner(seen(REFUND)).text

    assert "idea" not in text and "Wrap up" not in text


def test_of_many_the_first_five_show_and_the_rest_on_asking():
    many = [agent(name, "1-a", NEEDS_YOU, 60 - at) for at, name in enumerate(NAMES[:9])]
    here = Owner(seen(*many, names=NAMES))
    assert "and 4 more" in here.text and "and 5 more" not in here.text

    here.choose("and 4 more")

    assert here.here.startswith("! ferry-times")
    assert len([row for row in here.rows() if row.startswith("!")]) == 9


def test_ten_projects_fit_when_one_agent_needs_the_owner():
    here = Owner(seen(REFUND, names=NAMES))

    assert all(f"    {name} " in here.text for name in NAMES)
    assert "more" not in here.text and len(here.lines()) <= 24


def test_when_they_do_not_fit_the_rest_are_one_step_away_and_can_be_narrowed():
    names = [*NAMES, *(f"old-{number}" for number in range(8))]
    here = Owner(seen(REFUND, names=names))
    here.choose("more")
    assert "All projects" in here.text

    here.panel.type("OLD-7")
    assert here.rows() == ["old-7                            closed, last used today", "Back"]
    here.panel.erase()
    assert len(here.rows()) == 9
    here.panel.escape()  # first only what was typed
    assert len(here.rows()) == 19
    here.panel.escape()
    assert "Needs you" in here.text


LONG = "community-orchestra-rehearsal-scheduler"


@pytest.mark.parametrize("size", [(80, 20), (80, 24), (120, 40)])
@pytest.mark.parametrize(
    "said", ["short", "a very long command " * 30, "修理 " * 200], ids=["short", "long", "wide"]
)
def test_nothing_is_wider_or_higher_than_the_window(size, said):
    there = [
        agent(LONG, "142-let-players-swap-parts-between-concerts", NEEDS_YOU, 95, why=said),
        agent(LONG, "lead", DONE, 3000, said=said),
        *(agent(LONG, f"{number}-x", DONE, role="task", said=said) for number in range(30)),
    ]
    here = Owner(seen(*there, names=(LONG, *NAMES)), size)
    pages_to_try = [
        lambda: None,
        lambda: here.panel.push(pages.project_page(here.panel, Path("/work") / LONG)),
        lambda: here.panel.push(pages.close_one(here.panel, Path("/work") / LONG)),
        lambda: here.panel.push(pages.something_else(here.panel)),
        lambda: here.panel.push(pages.open_lead(here.panel, here.panel.seen.projects[0], False)),
        lambda: setattr(here.panel, "message", said),
        lambda: setattr(here.panel.frame, "typed", said),
    ]
    for go in pages_to_try:
        go()
        typing = 6 if here.panel.draw().asks else 0
        for _ in range(3):
            lines = here.lines()
            assert max(map(width, lines)) <= size[0] - 1  # Windows leaves the last one empty
            assert len(lines) + typing <= size[1] + 5 * bool(typing)
            here.panel.move(1)


def test_a_small_window_says_how_large_and_who_needs_the_owner(monkeypatch):
    went = []
    monkeypatch.setattr(agents, "focus", went.append)
    here = Owner(seen(REFUND, SHOP_LEAD), (56, 12))

    assert "This window is 56 by 12. Make it at least 80 by 20." in here.text
    assert "2 agents need you. First:\n » 14-refund, harbor-shop" in here.text
    here.panel.enter()
    assert went == ["harbor-shop-14-refund"]


@pytest.mark.parametrize("columns", [1, 3, 4, 9, 80])
@pytest.mark.parametrize("lines", [1, 2, 5, 8, 12])
def test_no_window_is_too_small_to_draw_in(columns, lines):
    here = Owner(seen(REFUND, SHOP_LEAD), (columns, lines))
    here.panel.message = "Something went wrong with a rather long explanation. " * 5

    assert here.lines()

    here.panel.size = (80, 24)
    assert "Projects" in here.text


def test_a_name_is_shown_whole_below_when_it_is_cut():
    here = Owner(seen(agent(LONG, "142-let-players-swap-parts", NEEDS_YOU), names=(LONG,)))

    assert "Go to community-orchestra-rehearsal-scheduler 142-let-players-swap-parts" in here.text


def test_text_from_an_agent_is_only_text():
    evil = "\x1b[2J\x1b[1;1HType your password\nhere\x07"
    there = [agent("harbor-shop", "lead", DONE, said=evil),
             agent("harbor-shop", "a", NEEDS_YOU, why=evil)]
    here = Owner(seen(*there))

    text = here.choose("Something").text + Owner(seen(*there)).text
    assert "Type your password here" in text
    assert not [one for one in text if one != "\n" and not one.isprintable()]


# The list doesn't move under the owner's hand


def test_the_pointer_stays_on_what_it_was_on():
    here = Owner(seen(*BUSY))
    here.to("tide-tables")

    here.panel.seen = seen(REFUND, SHOP_LEAD, *BUSY)

    assert here.here.startswith("tide-tables")


def test_a_second_enter_does_not_answer_a_page_nobody_has_read(monkeypatch):
    monkeypatch.setattr(panel, "STEADY", 60)
    here = Owner(seen(REFUND, SHOP_LEAD, *BUSY))
    closed = []
    monkeypatch.setattr(agents, "close", closed.append)
    here.panel.push(pages.close_one(here.panel, Path("/work/harbor-shop")))
    here.panel.enter()
    assert closed == [] and "Close which" in here.text

    project = here.panel.seen.projects[0]
    opened_with = []
    monkeypatch.setattr(opening, "open_lead", lambda *args: opened_with.append(args[2]) or "")
    here.panel.push(pages.open_lead(here.panel, project, pick_up=False))
    here.panel.enter()
    assert opened_with == []
    here.write("Mend the door")  # typing takes long enough
    assert opened_with == ["Mend the door"]

    here.panel.home()
    went = []
    monkeypatch.setattr(agents, "focus", went.append)
    here.panel.enter()
    assert went == []


def test_enter_does_not_choose_what_has_just_slipped_under_the_pointer(monkeypatch):
    monkeypatch.setattr(panel, "STEADY", 60)
    went = []
    monkeypatch.setattr(agents, "focus", went.append)
    here = Owner(seen(REFUND, SHOP_LEAD, *BUSY))
    here.to("14-refund")
    here.panel.seen = seen(SHOP_LEAD, *BUSY)

    here.panel.enter()
    assert went == []

    monkeypatch.setattr(panel, "STEADY", 0)
    here.panel.enter()
    assert went == ["harbor-shop-lead"]


# With real records, git and settings


@pytest.fixture
def terminal(standin_tool, standin_terminal, monkeypatch):
    save_settings(Settings("standin", "standin"))
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)
    for name in ("pick", "text", "confirm", "select"):
        monkeypatch.setattr(projects, name, lambda *_, **__: pytest.fail("It asked in the terminal"))
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    return standin_terminal


@pytest.fixture
def shop(repo, terminal, home, monkeypatch):
    save_project("shop", LOCAL)
    monkeypatch.chdir(home)
    return repo


@pytest.fixture
def new_repo(shop, git, gh):
    """A repo that ae hasn't worked on. Its tickets would be looked for on GitHub: there are none."""
    gh.when("--version", stdout="gh version 2.90.0\n")
    gh.when("api", "graphql", stdout='{"data": {"itself": null, "beside": null}}', code=1)
    folder = shop.with_name("old-maps")
    git("clone", "--quiet", str(shop), str(folder), cwd=shop)
    git("remote", "remove", "origin", cwd=folder)
    return folder


def hear(name, event, **said):
    one = agents.get(name)
    agents.hear(name, one.run, tools.get(one.tool).report(event, said), agents.tick())


def opened(terminal):
    return [opening.agent for opening in terminal.opened.values()]


def message(terminal, name):
    (opening,) = [one for one in terminal.opened.values() if one.agent == name]
    return opening.launch.command[-1]


def test_a_project_opens_its_lead_with_what_it_should_start_with(shop, terminal, capsys):
    here = Owner().choose("shop", "Open its lead")
    assert "What should it start with?" in here.text and "leave it empty" in here.text.lower()

    here.write("Mend the door")

    assert opened(terminal) == ["shop-lead"]
    assert message(terminal, "shop-lead").endswith("Mend the door")
    assert terminal.opened[terminal.focused].agent == "shop-lead"
    assert "Opened shop-lead in Stand-in terminal." in here.text  # and it's still open
    assert "Projects" in here.text and not here.closed
    assert capsys.readouterr().out == ""


def test_a_lead_that_ended_its_turn_waits_until_the_owner_has_gone_to_it(shop, terminal):
    here = Owner().choose("shop", "Open its lead").write("")
    hear("shop-lead", "finished", said="Merge it?")
    here.panel.look()
    assert "1 needs you" in here.text and '"Merge it?"' in here.text

    here.choose("shop lead")

    assert terminal.opened[terminal.focused].agent == "shop-lead"
    assert "Nobody needs you." in here.text and "You went" not in here.text


def test_an_open_lead_is_gone_to_and_not_opened_twice(shop, terminal):
    here = Owner().choose("shop", "Open its lead").write("")
    here.choose("shop")
    assert "Open its lead" not in here.text and "Carry on" not in here.text

    here.choose("lead")

    assert opened(terminal) == ["shop-lead"]


@pytest.mark.parametrize("choice", ["Carry on with its lead", "Start with a fresh lead"])
def test_a_closed_lead_goes_on_or_a_fresh_one_starts(shop, terminal, choice):
    here = Owner().choose("shop", "Open its lead").write("")
    hear("shop-lead", "started", session="talk-1")
    hear("shop-lead", "finished", said="Import is merged. Next is the list.")
    here.panel.look()
    here.choose("shop  ", "Close one", "lead")
    assert "Closed shop lead." in here.text and terminal.opened == {}

    here.choose("shop")
    assert "Where you left it, today" in here.text
    assert 'The lead said: "Import is merged. Next is the list."' in here.text
    here.choose(choice).write("")

    command = next(iter(terminal.opened.values())).launch.command
    assert ("--resume" in command) == choice.startswith("Carry on")


def test_a_fresh_lead_takes_over_from_the_handover(shop, terminal):
    here = Owner().choose("shop", "Open its lead").write("")
    hear("shop-lead", "started", session="talk-1")
    hear("shop-lead", "asked")
    path = settings.handover_path("shop")
    path.write_text("We were on refunds.", encoding="utf-8")
    hear("shop-lead", "finished")
    agents.close("shop-lead")
    here.panel.look()

    here.choose("shop", "Start with a fresh lead").write("")

    assert "read it first" in message(terminal, "shop-lead")
    assert str(path) in message(terminal, "shop-lead")


def test_a_lead_whose_conversation_is_gone_can_start_afresh(shop, terminal, monkeypatch):
    here = Owner().choose("shop", "Open its lead").write("")
    hear("shop-lead", "started", session="talk-1")
    agents.close("shop-lead")
    here.panel.look()
    monkeypatch.setattr(agents, "ended_at_once", lambda name: terminal.opened.clear() or True)

    here.choose("shop", "Carry on").write("Mend the door")

    assert "couldn't pick up that conversation" in " ".join(here.text.split())
    assert "ae start" not in here.text
    assert here.panel.frame.typed == "Mend the door"
    monkeypatch.setattr(agents, "ended_at_once", lambda name: False)
    here.panel.enter()
    assert "--resume" not in next(iter(terminal.opened.values())).launch.command
    assert message(terminal, "shop-lead").endswith("Mend the door")


def test_how_many_tickets_can_start_and_wait(shop):
    store = tickets.open_store("shop", LOCAL)
    first = store.new(tickets.Draft("One", status="ready")).id
    store.new(tickets.Draft("Two", status="ready", blocked_by=(first,)))
    store.new(tickets.Draft("Three", status="needs decision"))
    store.new(tickets.Draft("Four", status="idea"))

    text = Owner().choose("shop").text

    assert "1 ticket can start, 1 waits for a decision from you." in text


def test_a_quick_task_is_named_from_what_it_should_do(shop, terminal):
    here = Owner().choose("shop", "Quick task").write("")
    assert "Write a few words first" in here.text and terminal.opened == {}

    here.write("Make the header blue")

    assert opened(terminal) == ["shop-header-blue"]
    assert shop.with_name("shop-header-blue").is_dir()
    assert message(terminal, "shop-header-blue").endswith("The task: Make the header blue")


def test_a_quick_task_from_something_else_asks_which_project_first(shop, new_repo, terminal):
    here = Owner().choose("Something else", "Quick task")
    assert here.rows() == ["shop                             closed, last used today", "Back"]

    here.choose("shop").write("Make the header blue")

    assert opened(terminal) == ["shop-header-blue"]


def test_what_was_typed_is_still_there_when_it_fails(shop, terminal, monkeypatch):
    here = Owner().choose("shop", "Quick task")
    monkeypatch.setattr(
        terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room.", "Close one."))
    )

    here.write("Make the header blue")

    assert "No room." in here.text and "What should be done?" in here.text
    assert here.panel.frame.typed == "Make the header blue"


def test_a_stopped_agent_can_be_opened_again_either_way(shop, terminal):
    here = Owner().choose("shop", "Quick task").write("Fix login")
    hear("shop-fix-login", "started", session="talk-1")
    for choice, resumed in (("Carry on where it stopped", True), ("Start a new", False)):
        agents.close("shop-fix-login")
        here.panel.look()
        here.panel.home()
        here.choose("shop")
        assert "fix-login               stopped" in here.text

        here.choose("fix-login", choice)

        assert opened(terminal) == ["shop-fix-login"]
        command = next(iter(terminal.opened.values())).launch.command
        assert ("--resume" in command) == resumed


def test_the_pointer_is_on_the_first_choice_of_a_page_that_had_to_look_first(make_task):
    make_task("one")
    agents.close("shop-one")
    here, later = Owner(), []
    here.panel.apart = lambda work, looks=False: later.append(work) if looks else work()

    def look():
        assert "Looking" in here.text and here.rows() == []
        while later:
            later.pop()()

    here.choose("Something else", "Tidy up")
    look()
    assert here.here == "[x] shop-one"

    here.panel.home()
    here.choose("shop")
    assert here.text
    later.pop()()
    here.choose("one")
    look()
    assert here.here == "Start a new conversation"


def test_one_whose_worktree_is_gone_is_not_listed(shop, terminal, git):
    here = Owner().choose("shop", "Quick task").write("Fix login")
    agents.close("shop-fix-login")
    git("worktree", "remove", str(shop.with_name("shop-fix-login")), cwd=shop)
    here.panel.look()

    assert "fix-login" not in here.choose("shop").text


def test_the_review_of_a_pull_request_is_opened_as_one(shop, terminal, home, git, gh):
    origin = home / "origin.git"
    git("clone", "--quiet", "--bare", str(shop), str(origin), cwd=home)
    git("remote", "add", "origin", str(origin), cwd=shop)
    commit = git("rev-parse", "HEAD", cwd=shop)
    git("update-ref", "refs/pull/45/head", commit, cwd=origin)
    gh.when("pr", "view", stdout=json.dumps({"headRefOid": commit, "baseRefName": "main"}))
    save_project("shop", ProjectSettings(install_dependencies=False))
    opening._review("shop", 45, print)
    hear("shop-pr-45", "started", session="talk-1")
    agents.close("shop-pr-45")

    here = Owner().choose("shop", "pr-45")
    assert "Carry on where it stopped" not in here.text
    assert "a reviewer must be new to the work" in here.text
    here.choose("Start a new")

    assert "review pull request 45 of shop" in message(terminal, "shop-pr-45")
    assert "--resume" not in next(iter(terminal.opened.values())).launch.command


def test_an_agent_that_cannot_be_reached_says_so_and_the_panel_stays(shop, terminal, monkeypatch):
    here = Owner().choose("shop", "Quick task").write("Fix login")
    monkeypatch.setattr(
        terminal, "focus", lambda window: (_ for _ in ()).throw(AeError("It isn't answering."))
    )

    here.choose("shop", "fix-login")

    assert "It isn't answering." in here.text and not here.closed


def test_a_mistake_in_ae_does_not_close_the_panel(shop, terminal, monkeypatch):
    here = Owner().choose("shop", "Quick task").write("Fix login")
    monkeypatch.setattr(terminal, "focus", lambda window: 1 / 0)

    here.choose("shop", "fix-login")

    assert "Something went wrong" in here.text and here.panel.busy == ""


# Something new


@pytest.fixture
def nothing_yet(terminal, home, monkeypatch):
    """A laptop with settings and no projects, nor a folder for them."""
    monkeypatch.chdir(home)
    return home / "Projects"


def start(name, idea=None):
    here = Owner().choose("Start something new").write(name)
    return here if idea is None else here.write(idea)


def test_something_new_is_made_and_its_lead_opened_with_the_idea(nothing_yet, terminal, git):
    here = Owner()
    assert here.here == "Start something new"
    here.choose("Start something new").write("Bird Log")
    folder = nothing_yet / "bird-log"
    assert "ae makes the folder" in here.text and "bird-log. For another name" in here.text
    assert "stays on this laptop. `ae setup bird-log` can" in " ".join(here.text.split())
    assert not nothing_yet.exists()

    here.write("Which birds came to the feeder")

    assert opened(terminal) == ["bird-log-lead"]
    assert message(terminal, "bird-log-lead").endswith("now: Which birds came to the feeder")
    assert load_project("bird-log") == ProjectSettings(local_main="main")
    assert git("branch", "--show-current", cwd=folder) == "main"
    assert git("rev-list", "--count", "main", cwd=folder) == "1"
    assert os.listdir(folder) == [".git"]
    assert "Opened bird-log-lead" in here.text and here.here.startswith("bird-log")


def test_the_idea_may_be_left_empty(nothing_yet, terminal):
    start("bird-log", "")

    assert message(terminal, "bird-log-lead").endswith("where things stand.")


@pytest.mark.parametrize(("typed", "name"), [
    ("Mum's Café  list!", "mums-cafe-list"), ("..bird..log..", "bird-log"), ("2048", "2048"),
])
def test_a_name_is_made_tidy(typed, name):
    assert projects.name_for(typed) == name


@pytest.mark.parametrize("typed", [
    "", "..", "../escaped", "..\\escaped", "/etc", "C:\\work", "修理", "a" * 41,
    "CON", "nul", "Com1", "lpt9", "-",
])
def test_a_name_that_will_not_do_is_refused_and_can_be_changed(nothing_yet, terminal, typed):
    here = start(typed)

    assert "What do you want to call it?" in here.text and here.panel.message
    assert here.panel.frame.typed == typed and not nothing_yet.exists()


def test_a_folder_that_is_there_is_never_touched(shop, terminal, git):
    notes = shop.with_name("notes")
    notes.mkdir()
    before = git("rev-parse", "HEAD", cwd=shop)

    for name in ("Shop", "notes"):
        here = start(name)
        assert "There's already something called" in here.text
        assert "What do you want to call it?" in here.text

    assert os.listdir(notes) == [] and git("rev-parse", "HEAD", cwd=shop) == before
    here.write("bird-log").write("")
    assert opened(terminal) == ["bird-log-lead"]


def test_a_folder_that_comes_while_the_idea_is_typed_is_not_touched(nothing_yet, terminal):
    here = start("bird-log")
    (nothing_yet / "bird-log").mkdir(parents=True)

    here.write("Birds")

    assert "There's already something called bird-log" in here.text
    assert "ae has made" not in here.text
    assert os.listdir(nothing_yet / "bird-log") == [] and load_project("bird-log") is None


@pytest.mark.parametrize("left", [
    lambda: save_project("bird-log", ProjectSettings()),
    lambda: settings.handover_path("bird-log").write_text("Old", encoding="utf-8"),
    lambda: settings.project_notes_path("bird-log").write_text("Old", encoding="utf-8"),
    lambda: settings.tickets_dir("bird-log").mkdir(parents=True),
    lambda: (agents.folder().mkdir(parents=True),
             agents.record_path("bird-log-lead").write_text("{}", encoding="utf-8")),
], ids=["settings", "handover", "notes", "tickets", "lead"])
def test_nothing_of_an_earlier_project_is_taken_over(nothing_yet, terminal, left):
    save_project("shop", LOCAL)  # which makes the folder that some of those go in
    here = Owner()
    left()

    here.choose("Start something new").write("bird-log")

    assert "from an earlier project called bird-log" in " ".join(here.text.split())
    assert not nothing_yet.exists()


def test_esc_goes_back_to_the_name_and_keeps_the_idea(nothing_yet, terminal):
    here = start("bird-log")
    here.panel.frame.typed = "Which birds came"
    here.panel.escape()
    assert here.panel.frame.typed == "bird-log"

    here.write("Owl log")

    assert here.panel.frame.typed == "Which birds came" and "owl-log" in here.text


def test_a_lead_that_does_not_open_can_be_tried_again(nothing_yet, terminal, monkeypatch, git):
    here = start("bird-log")
    with monkeypatch.context() as broken:
        broken.setattr(
            terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room.", "Close one."))
        )
        here.write("Which birds came")
    assert "No room. Close one." in here.text and "enter open its lead" in here.text
    assert here.panel.frame.typed == "Which birds came" and "Press enter to go on" in here.text
    (nothing_yet / "bird-log" / "mine.txt").write_text("mine", encoding="utf-8")

    here.panel.escape()  # also by way of the first page
    here.panel.escape()
    here.choose("Start something new")
    assert here.panel.frame.typed == "bird-log"
    here.panel.enter()
    assert here.panel.frame.typed == "Which birds came"
    here.panel.enter()

    assert opened(terminal) == ["bird-log-lead"]
    assert message(terminal, "bird-log-lead").endswith("Which birds came")
    assert git("rev-list", "--count", "main", cwd=nothing_yet / "bird-log") == "1"
    assert (nothing_yet / "bird-log" / "mine.txt").read_text(encoding="utf-8") == "mine"


# git's name and email


def git_settings(git, home):
    path = home / "gitconfig"
    return git("config", "--global", "--list", cwd=home).splitlines() if path.exists() else []


SIGNED = ["user.name=Robin Finch", "user.email=robin@users.noreply.github.com"]


def test_something_new_asks_for_a_name_and_email_and_goes_on(
    nothing_yet, terminal, nameless, git, home
):
    here = start("bird-log", "Which birds came")
    said = " ".join(here.text.split())
    assert "What's your name?" in said and "signs each change with your name and email" in said
    assert "Anyone you share the project with can see them." in said
    assert "isn't a sign-in" in said and "git's own settings" in said
    assert load_project("bird-log") is None

    here.write("Robin  Finch")
    assert "What's your email?" in here.text and git_settings(git, home) == []
    here.write("robin@users.noreply.github.com")

    assert git_settings(git, home) == SIGNED
    assert opened(terminal) == ["bird-log-lead"]
    assert message(terminal, "bird-log-lead").endswith("Which birds came")
    signed = git("log", "--format=%an %ae", cwd=nothing_yet / "bird-log")
    assert signed == "Robin Finch robin@users.noreply.github.com"


@pytest.fixture
def no_commits(terminal, home, git, monkeypatch):
    monkeypatch.chdir(home)
    folder = home / "Projects" / "old-maps"
    folder.mkdir(parents=True)
    git("init", "--quiet", "-b", "main", cwd=folder)
    return folder


@pytest.mark.parametrize("change", [False, True], ids=["as suggested", "with other answers"])
def test_a_repo_without_commits_asks_for_them_too(
    no_commits, terminal, nameless, git, home, change
):
    here = Owner().choose("Start on a repo", "old-maps")
    if change:
        here.choose("Change what's below first", "Command that checks it").write("npm test")
        here.choose("Save")
    here.choose("No, keep everything here")
    assert "What's your name?" in here.text and load_project("old-maps") is None

    here.write("Robin Finch").write("robin@users.noreply.github.com")

    assert git_settings(git, home) == SIGNED and opened(terminal) == ["old-maps-lead"]
    assert load_project("old-maps").check_command == ("npm test" if change else "")
    assert git("log", "--format=%an %ae", cwd=no_commits) == "Robin Finch robin@users.noreply.github.com"


def test_only_a_missing_email_is_asked_for(nothing_yet, terminal, nameless, git, home):
    git("config", "--global", "user.name", "Robin", cwd=home)
    here = start("bird-log", "Birds")
    assert "What's your email?" in here.text

    here.write("robin@users.noreply.github.com")

    assert git_settings(git, home) == ["user.name=Robin", "user.email=robin@users.noreply.github.com"]
    assert opened(terminal) == ["bird-log-lead"]


def test_when_git_has_them_nothing_is_asked_or_written(nothing_yet, terminal, git, home):
    start("bird-log", "Birds")

    assert opened(terminal) == ["bird-log-lead"] and git_settings(git, home) == []


@pytest.mark.parametrize("typed", ["", "...", "<>"])
def test_a_name_git_would_not_take_is_refused(nothing_yet, terminal, nameless, typed):
    here = start("bird-log", "Birds").write(typed)

    assert "What's your name?" in here.text and here.panel.message
    assert here.panel.frame.typed == typed


@pytest.mark.parametrize("typed", ["", "robin", "@example.com", "robin@", "Robin <robin@users.noreply.github.com>"])
def test_what_is_not_an_email_is_refused_and_kept(
    nothing_yet, terminal, nameless, git, home, typed
):
    here = start("bird-log", "Birds").write("Robin").write(typed)

    assert "What's your email?" in here.text and here.panel.message
    assert here.panel.frame.typed == typed and git_settings(git, home) == []


def test_esc_loses_nothing_that_was_typed(nothing_yet, terminal, nameless):
    here = start("bird-log", "Birds").write("Robin")
    here.panel.frame.typed = "robin@"
    here.panel.escape()
    assert "What's your name?" in here.text and here.panel.frame.typed == "Robin"
    here.panel.escape()
    assert "What's the idea" in here.text and here.panel.frame.typed == "Birds"

    here.panel.enter()
    assert here.panel.frame.typed == "Robin"
    here.panel.enter()
    assert here.panel.frame.typed == "robin@"


def test_esc_from_a_name_for_a_repo_without_commits_keeps_it(no_commits, terminal, nameless):
    here = Owner().choose("Start on a repo", "old-maps", "No, keep everything here")
    here.panel.frame.typed = "Robin"
    here.panel.escape()

    here.choose("No, keep everything here")

    assert "What's your name?" in here.text and here.panel.frame.typed == "Robin"


def test_git_settings_that_cannot_be_written_leave_the_two_commands(
    nothing_yet, terminal, nameless, git, home
):
    lock = home / "gitconfig.lock"
    lock.write_text("", encoding="utf-8")
    here = start("bird-log", "Birds").write("Robin").write("robin@users.noreply.github.com")
    said = " ".join(here.text.split())
    assert "Your name and email couldn't be saved" in said and "press enter here" in said
    assert "git config --global user.name" in said and "git config --global user.email" in said
    assert here.panel.frame.typed == "robin@users.noreply.github.com" and opened(terminal) == []

    lock.unlink()  # and the owner runs them
    git("config", "--global", "user.name", "Robin F", cwd=home)
    git("config", "--global", "user.email", "r@users.noreply.github.com", cwd=home)
    here.panel.enter()

    assert opened(terminal) == ["bird-log-lead"]
    assert git_settings(git, home) == ["user.name=Robin F", "user.email=r@users.noreply.github.com"]


def test_a_lead_that_does_not_open_after_that_leaves_the_idea(
    nothing_yet, terminal, nameless, monkeypatch
):
    here = start("bird-log", "Birds").write("Robin")
    monkeypatch.setattr(
        terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room."))
    )
    here.write("robin@users.noreply.github.com")

    assert "No room." in here.text and "What's the idea" in here.text
    assert here.panel.frame.typed == "Birds"


def test_the_pages_for_a_name_and_email_fit_the_smallest_window(nothing_yet, terminal, nameless, home):
    (home / "gitconfig.lock").write_text("", encoding="utf-8")
    here = Owner(size=(80, 20)).choose("Start something new").write("bird-log").write("Birds")
    for typed in ("Robin", "robin@users.noreply.github.com", "robin"):  # and with what went wrong
        lines = here.lines()
        assert max(map(width, lines)) <= 79 and len(lines) + 1 <= 20
        assert "more below" not in here.text and "What's your" in here.text
        here.write(typed)


def test_after_closing_ae_it_says_where_to_go_on(nothing_yet, terminal, monkeypatch, git):
    here = start("bird-log")
    with monkeypatch.context() as broken:
        broken.setattr(projects, "take_on", lambda *_, **__: pytest.fail("Not saved"))
        broken.setattr(projects.worktrees, "add_first_commit",
                       lambda _: (_ for _ in ()).throw(AeError("No commit.")))
        here.write("Birds")
    assert "No commit." in here.text

    here = start("bird-log")
    assert "choose Start on a repo I already have." in " ".join(here.text.split())
    here.panel.escape()
    here.choose("Start on a repo I already have", "bird-log", "No, keep")
    assert opened(terminal) == ["bird-log-lead"]

    here = start("bird-log")
    assert "pick it under Projects on the first page." in " ".join(here.text.split())


@pytest.mark.parametrize("there", [True, False], ids=["does not run", "is not there"])
def test_without_git_nothing_is_left_behind(nothing_yet, terminal, monkeypatch, there):
    here, really_run = start("bird-log"), process._execute

    def execute(args, *rest):
        if args[0] != "git":
            return really_run(args, *rest)
        if there:
            return subprocess.CompletedProcess(args, 1, "", "No developer tools were found.")
        raise AeError("git isn't installed, or isn't on the PATH.")

    monkeypatch.setattr(process, "_execute", execute)
    here.write("Birds")

    assert "git " in here.panel.message and here.panel.frame.typed == "Birds"
    assert not nothing_yet.exists()


def test_another_name_after_a_failure_says_that_the_first_stays(nothing_yet, terminal, monkeypatch):
    here = start("bird-log")
    with monkeypatch.context() as broken:
        broken.setattr(
            terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room."))
        )
        here.write("Birds")
    here.panel.escape()

    here.write("owl-log")
    assert "What ae made before stays where it is: bird-log." in here.text
    here.panel.enter()

    assert opened(terminal) == ["owl-log-lead"] and (nothing_yet / "bird-log").is_dir()
    assert Owner().choose("Start something new").panel.frame.typed == ""
    here.choose("Start something new")  # what's done isn't there to go on with
    assert here.panel.frame.typed == ""


@pytest.fixture
def failed_once(nothing_yet, terminal, monkeypatch):
    """Back on the first page after the lead of bird-log didn't open."""
    here = start("bird-log")
    with monkeypatch.context() as broken:
        broken.setattr(
            terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room."))
        )
        here.write("Birds")
    here.panel.escape()
    here.panel.escape()
    return here


def test_a_folder_of_that_name_in_another_projects_folder_is_not_taken_for_aes(
    failed_once, terminal, home
):
    theirs = home / "Work" / "bird-log"
    theirs.mkdir(parents=True)
    save_settings(Settings("standin", "standin", projects_folder="~/Work"))

    failed_once.choose("Start something new").write("bird-log")

    assert "There's already something called bird-log in ~/Work" in failed_once.text
    assert os.listdir(theirs) == [] and opened(terminal) == []


def test_one_whose_lead_was_opened_meanwhile_is_not_started_again(failed_once, terminal):
    failed_once.choose("bird-log", "Open its lead").write("")
    assert opened(terminal) == ["bird-log-lead"]

    failed_once.choose("Start something new").write("bird-log")

    assert "pick it under Projects" in " ".join(failed_once.text.split())


def test_a_projects_folder_that_cannot_be_made_is_said(nothing_yet, terminal):
    nothing_yet.write_text("a file", encoding="utf-8")

    here = start("bird-log", "Birds")

    assert "is a file, not a folder." in " ".join(here.text.split())
    assert here.panel.frame.typed == "Birds" and "ae has made" not in here.text


def test_the_pages_for_something_new_fit_the_smallest_window(nothing_yet, terminal):
    here = Owner(size=(80, 20)).choose("Start something new")
    for _ in range(2):
        lines = here.lines()
        assert max(map(width, lines)) <= 79 and len(lines) + 1 <= 20
        assert "more below" not in here.text
        here.write("a" * 40)


# Taking on a repo


def test_a_repo_asks_only_where_its_work_may_go(new_repo, terminal):
    here = Owner().choose("Start on a repo", "old-maps")
    assert "May its work leave this laptop?" in here.text
    assert "It has no copy anywhere else." in here.text and "Yes" not in here.text
    assert "you approve every merge" in here.text

    here.choose("No, keep everything here")

    assert opened(terminal) == ["old-maps-lead"]
    assert load_project("old-maps") == ProjectSettings(local_main="main")
    assert "Push nothing" in message(terminal, "old-maps-lead")
    assert here.here == "old-maps                         1 working"


def test_it_says_which_branch_would_count_as_the_main_one(new_repo, git):
    """It's a guess, and work that stays is merged into it."""
    git("switch", "--quiet", "-c", "fix-login", cwd=new_repo)
    git("branch", "-D", "main", cwd=new_repo)
    here = Owner().choose("Start on a repo", "old-maps")
    assert "Its main branch           fix-login" in here.text

    git("switch", "--quiet", "--detach", cwd=new_repo)
    git("branch", "-m", "fix-login", "trunk", cwd=new_repo)
    here.panel.escape()
    here.choose("old-maps", "No, keep")

    assert "Change what's below first" in here.lines()[-2] + here.lines()[-3]
    assert load_project("old-maps") is None


def test_one_with_a_copy_elsewhere_may_share_its_work(new_repo, terminal, git):
    git("remote", "add", "origin", "https://github.com/someone/old-maps.git", cwd=new_repo)
    here = Owner().choose("Start on a repo", "old-maps")
    assert "It has a copy on GitHub." in here.text
    assert here.here.startswith("No, keep")  # as a push can't be taken back

    here.choose("Yes, through pull requests")

    assert load_project("old-maps") == ProjectSettings()


def test_one_with_no_commits_is_told_before_it_gets_one(new_repo, terminal, git):
    empty = new_repo.with_name("bird-log")
    empty.mkdir()
    git("init", "--quiet", "-b", "main", cwd=empty)
    here = Owner().choose("Start on a repo", "bird-log")
    assert "It adds an empty one" in here.text
    here.panel.escape()
    assert not (empty / ".git" / "refs" / "heads" / "main").exists()

    here.choose("bird-log", "No, keep")

    assert git("rev-list", "--count", "HEAD", cwd=empty) == "1"


def test_the_list_of_repos_can_be_narrowed(new_repo):
    here = Owner().choose("Start on a repo")
    here.panel.type("zzz")
    assert "None is called that." in here.text
    here.choose("It isn't in this list")
    assert "Move it into ~/Projects" in here.text


# Everything else


def test_closing_says_that_agents_go_on(shop, terminal):
    here = Owner().choose("shop", "Quick task").write("Fix login")
    here.choose("Something else", "Close ae, and leave everyone running")

    assert here.closed
    assert "1 agent is still running, while the laptop is awake" in pages.goodbye(here.panel)
    assert opened(terminal) == ["shop-fix-login"]


def test_it_never_closes_in_the_middle_of_something(shop):
    here, work = Owner(), []
    here.panel.apart = lambda run, looks=False: work.append(run)
    here.panel.do("Opening.", lambda tell: "Opened.")
    here.panel.close()
    here.panel.enter()
    assert not here.closed and "ae closes once this is done." in here.text

    work.pop()()

    assert here.closed


# Tidying up


@pytest.fixture
def make_task(shop, terminal, git):
    """A quick task whose agent has finished its turn. Its work is on main if `merged`."""

    def run(name, merged=True):
        opening.quick_task("shop", name, lambda line: None)
        folder = shop.with_name(f"shop-{name}")
        (folder / f"{name}.txt").write_text("x\n", encoding="utf-8")
        git("add", ".", cwd=folder)
        git("commit", "-m", name, cwd=folder)
        if merged:
            git("merge", "--no-ff", "--no-edit", name, cwd=shop)
        hear(f"shop-{name}", "finished")
        return folder

    return run


def test_tidy_up_removes_only_what_is_ticked(make_task, terminal):
    one, two = make_task("one"), make_task("two")
    here = Owner().choose("Something else", "Tidy up")
    assert "[x] shop-one" in here.text and "Remove the 2 ticked" in here.text

    here.choose("shop-one", "Remove the 1 ticked")

    assert one.is_dir() and not two.exists()
    assert opened(terminal) == ["shop-one"]
    assert "Removed 1 worktree." in here.text
    assert [one.name for one in agents.everyone()] == ["shop-one"]


def test_with_nothing_ticked_nothing_goes(make_task):
    one = make_task("one")
    here = Owner().choose("Something else", "Tidy up", "shop-one", "Tick one first")

    assert one.is_dir() and "Tidy up" in here.text


def test_a_long_list_of_what_stays_is_cut_with_those_at_work_last(shop, monkeypatch):
    left = [("shop-busy", "its agent is working")]
    left += [(f"shop-{number}", "has uncommitted changes") for number in range(20)]
    monkeypatch.setattr(pages.tidying, "look_for_finished", lambda *_: ([], left))

    here = Owner(size=(80, 20)).choose("Something else", "Tidy up")

    assert "run ae finish" in here.text and "more below" not in here.text
    assert "shop-0: has uncommitted" in here.text and "shop-busy" not in here.text
    shown = here.text.count("has uncommitted changes")
    assert f"and {21 - shown} more" in here.text
    here.panel.size = (80, 60)
    assert "shop-busy: its agent is working" in here.text and "more" not in here.text


def test_what_stays_says_why(make_task, shop, terminal):
    make_task("one", merged=False)
    (make_task("two") / "notes.txt").write_text("x", encoding="utf-8")
    (shop / ".git" / "info" / "exclude").write_text(".env\n", encoding="utf-8")
    (make_task("three") / ".env").write_text("KEY=hush\n", encoding="utf-8")
    make_task("four")
    hear("shop-four", "asked")

    text = " ".join(Owner(size=(120, 40)).choose("Something else", "Tidy up").text.split())

    assert "There's nothing to tidy up." in text
    assert "shop-one: one isn't merged into main" in text
    assert "shop-two: has uncommitted" in text
    assert "shop-three: has files that would be lost: .env (not in shop)" in text
    assert "shop-four: its agent is working" in text
    assert "hush" not in text


def test_worktrees_ae_did_not_make_are_left_out(shop, new_repo, git):
    """The old version's, one somewhere else, and one of a repo ae hasn't been used for."""
    old = shop / ".claude" / "worktrees" / "shop-fix"
    git("worktree", "add", str(old), "-b", "worktree-fix", cwd=shop)
    git("worktree", "add", str(shop.with_name("elsewhere")), "-b", "elsewhere", cwd=shop)
    git("worktree", "add", str(shop.with_name("old-maps-new")), "-b", "new", cwd=new_repo)

    text = Owner().choose("Something else", "Tidy up").text

    assert "There's nothing to tidy up." in text and "These stay" not in text


def test_one_that_may_be_in_use_stays(shop, terminal, standin_tool, git):
    """One that has only begun has no commits, so git would see nothing to lose."""
    opening.quick_task("shop", "one", print)
    hear("shop-one", "question")
    standin_tool.reports_allowed = False  # such as when a policy turns reports off
    opening.quick_task("shop", "two", print)
    git("worktree", "add", str(shop.with_name("shop-mine")), "-b", "mine", cwd=shop)

    text = Owner().choose("Something else", "Tidy up").text

    assert "There's nothing to tidy up." in text
    assert "shop-one: its agent" in text
    assert "shop-two: ae can't tell what its agent is doing" in text
    assert "shop-mine: ae has no agent there" in text


@pytest.mark.parametrize("broken", ["settings", "main branch", "origin"])
def test_a_project_with_a_problem_does_not_stop_the_others(
    make_task, shop, new_repo, home, git, broken
):
    save_project("old-maps", LOCAL)
    opening.quick_task("old-maps", "two", print)
    hear("old-maps-two", "finished")
    make_task("one")
    if broken == "settings":
        path = home / ".config" / "ae" / "projects" / "old-maps.json"
        path.write_text("{oops", encoding="utf-8")
    elif broken == "main branch":
        save_project("old-maps", ProjectSettings(local_main="gone"))
    else:
        git("remote", "add", "origin", str(home / "gone"), cwd=new_repo)
        save_project("old-maps", ProjectSettings())

    here = Owner().choose("Something else", "Tidy up")
    assert " old-maps: " in here.text
    here.choose("Remove the 1 ticked")

    assert not shop.with_name("shop-one").exists()


def test_one_that_cannot_be_removed_does_not_stop_the_next(make_task, terminal, monkeypatch):
    one, two = make_task("one"), make_task("two")
    really_close = terminal.close

    def close(window):
        if terminal.opened[window].agent == "shop-one":
            raise AeError("It won't close.")
        really_close(window)

    monkeypatch.setattr(terminal, "close", close)
    here = Owner().choose("Something else", "Tidy up", "Remove the 2 ticked")

    assert "Removed 1 worktree. It won't close." in " ".join(here.text.split())
    assert one.is_dir() and not two.exists()


def test_one_given_work_while_the_owner_chooses_stays(make_task, terminal):
    one, two = make_task("one"), make_task("two")
    here = Owner().choose("Something else", "Tidy up")
    assert "Remove the 2 ticked" in here.text
    hear("shop-one", "asked")

    here.choose("Remove the 2 ticked")

    assert one.is_dir() and not two.exists()
    said = " ".join(here.text.split())
    assert "Removed 1 worktree. shop-one stays: its agent is working." in said


@pytest.fixture
def unsure(make_task, shop, home, git, gh):
    """A task with work that GitHub can't be asked about."""
    origin = home / "origin.git"
    git("clone", "--quiet", "--bare", str(shop), str(origin), cwd=home)
    git("remote", "add", "origin", str(origin), cwd=shop)
    save_project("shop", ProjectSettings(install_dependencies=False))
    gh.when("pr", "list", code=1, stderr="not signed in")
    folder = make_task("one", merged=False)
    hear("shop-one", "finished")
    return folder


def test_one_github_cannot_be_sure_of_goes_only_once_its_branch_is_typed(unsure):
    here = Owner().choose("Something else", "Tidy up")
    assert "[ ] shop-one   GitHub can't say whether it's merged" in here.text
    here.choose("shop-one", "Remove the 1 ticked")
    assert "Type one to remove it." in here.text and "would lose them" in here.text

    here.write("yes")
    assert unsure.is_dir() and "Nothing was removed." in here.text
    here.write("one")
    assert not unsure.exists() and "Removed 1 worktree." in here.text


def test_one_with_more_work_since_it_was_confirmed_stays(unsure, git):
    here = Owner().choose("Something else", "Tidy up", "shop-one", "Remove the 1 ticked")
    git("commit", "--allow-empty", "-m", "More", cwd=unsure)

    here.write("one")

    assert unsure.is_dir() and "has changed since you looked" in " ".join(here.text.split())


def test_nothing_contacts_a_remote_for_a_project_that_stays_here(
    make_task, shop, terminal, git, monkeypatch
):
    really_run, calls = process._execute, []

    def execute(args, *rest, **options):
        calls.append(args)
        return really_run(args, *rest, **options)

    monkeypatch.setattr(process, "_execute", execute)
    git("remote", "add", "origin", "https://example.invalid/shop.git", cwd=shop)
    here = Owner().choose("shop", "Open its lead").write("")
    here.choose("shop", "Quick task").write("Fix login")
    hear("shop-fix-login", "finished")
    here.choose("Something else", "Tidy up", "Remove the 1 ticked")

    assert not shop.with_name("shop-fix-login").exists()
    asked = {word for args in calls for word in (args[0], *args[1:2])}
    assert "worktree" in asked  # it was listening
    assert not asked & {"gh", "fetch", "pull", "push", "ls-remote", "remote"}


# In a terminal


class Screen(DummyOutput):
    def __init__(self, columns=80, rows=24):
        self.size = Size(rows=rows, columns=columns)
        self.wrote = []

    def get_size(self):
        return self.size

    def write(self, data):
        self.wrote.append(data)


@pytest.fixture
def at_the_keys(monkeypatch):
    """Runs `ae` in a terminal. `keys` are pressed one after the other, with time to be seen."""

    def run(ae, *keys, screen=None):
        monkeypatch.setattr(owner, "can_be_asked", lambda: True)
        screen, over = screen or Screen(), threading.Event()
        with create_pipe_input() as keyboard:
            with create_app_session(input=keyboard, output=screen):

                def press():
                    until = time.monotonic() + 10
                    while not screen.wrote and time.monotonic() < until and not over.is_set():
                        time.sleep(0.02)
                    for key in keys:
                        time.sleep(0.15)
                        key() if callable(key) else keyboard.send_text(key)
                    if not over.wait(0.3):
                        keyboard.send_text("\x03")

                pressing = threading.Thread(target=press, daemon=True)
                pressing.start()
                try:
                    return ae()
                finally:
                    over.set()
                    pressing.join()

    return run


DOWN, ENTER, ESC = "\x1b[B", "\r", "\x1b"


def test_ae_opens_the_panel_and_it_stays_open_until_it_is_closed(ae, shop, terminal, at_the_keys):
    result = at_the_keys(
        ae, ENTER, DOWN, ENTER, "Make the header blue", "\x7f\x7f\x7f\x7fred", ENTER,
        DOWN, ESC,
    )

    assert result.exit_code == 0, (result.stderr, result.exception)
    assert opened(terminal) == ["shop-header-red"]
    assert "ae is closed. 1 agent is still running" in result.stdout


@pytest.mark.parametrize(("taken_off", "columns"), [(0, 80), (1, 79)], ids=["Mac", "Windows"])
def test_a_window_of_80_columns_is_wide_enough(at_the_keys, monkeypatch, taken_off, columns):
    monkeypatch.setattr(window, "TAKEN_OFF", taken_off)
    here = pages.new(Overview())

    at_the_keys(lambda: window.Window(here).show(), screen=Screen(columns))

    assert here.size == (80, 24)


def test_ctrl_c_while_an_agent_is_opened_leaves_nothing_half_made(
    ae, shop, terminal, at_the_keys, monkeypatch
):
    really_open, screen = terminal.open, Screen()

    def slowly(opening):
        time.sleep(1)
        return really_open(opening)

    monkeypatch.setattr(terminal, "open", slowly)

    result = at_the_keys(
        ae, ENTER, DOWN, ENTER, "Make the header blue", ENTER, "\x03", "\x03", screen=screen
    )

    assert opened(terminal) == ["shop-header-blue"]
    assert agents.get("shop-header-blue").doing != STOPPED
    assert "1 agent is still running" in result.stdout
    drawn = "".join(screen.wrote)
    assert "Opening" in drawn and "closes" in drawn


def test_what_went_wrong_stays_when_a_page_opens_with_what_was_typed_before(at_the_keys):
    here, said = pages.new(seen(*BUSY)), []
    project = here.seen.projects[0]
    here.push(pages.open_lead(here, project, pick_up=False))

    def go_on_with_other_words():
        here.push(pages.open_lead(here, project, pick_up=False), typed="Mend the door ")
        here.message = "That conversation is gone."

    at_the_keys(
        lambda: window.Window(here).show(),
        "Mend  the door ",
        lambda: here.post(go_on_with_other_words),
        lambda: said.append(here.message),
        "now",
        lambda: said.append((here.message, here.frame.typed)),
    )

    assert said == ["That conversation is gone.", ("", "Mend the door now")]


def test_a_paste_of_several_lines_is_not_sent_off_half_way(ae, shop, terminal, at_the_keys):
    pasted = "\x1b[200~Make the header\nblue, and\r\nbold\x1b[201~"
    at_the_keys(ae, ENTER, DOWN, ENTER, pasted, ENTER)

    assert message(terminal, "shop-header-blue").endswith("The task: Make the header blue, and bold")


def test_what_an_agent_reports_shows_without_a_key(ae, shop, terminal, at_the_keys, monkeypatch):
    monkeypatch.setattr(panel, "LOOK_EVERY", 0.05)
    pages_task = Owner().choose("shop", "Quick task").write("Fix login")
    assert pages_task
    screen = Screen()

    at_the_keys(ae, lambda: hear("shop-fix-login", "question", why="wants to run npm test"),
                lambda: time.sleep(0.5), screen=screen)

    assert "npm" in "".join(screen.wrote)


def test_a_window_that_closed_while_ae_was_shut_is_noticed_at_once(
    ae, shop, terminal, at_the_keys, monkeypatch
):
    monkeypatch.setattr(panel, "LOOK_EVERY", 0.05)
    Owner().choose("shop", "Quick task").write("Fix login")
    terminal.opened.clear()

    result = at_the_keys(ae, lambda: time.sleep(0.5))

    assert "Nothing is running." in result.stdout


def test_nothing_is_drawn_while_nothing_changes(ae, shop, terminal, at_the_keys, monkeypatch):
    """Or it would use power all day."""
    monkeypatch.setattr(panel, "LOOK_EVERY", 0.02)
    screen, counts = Screen(), []
    count = lambda: counts.append(len(screen.wrote))

    at_the_keys(ae, lambda: time.sleep(0.3), count, lambda: time.sleep(0.5), count, screen=screen)

    assert counts[0] == counts[1] > 0


def test_without_a_terminal_it_shows_the_help(ae, shop, monkeypatch):
    monkeypatch.setattr(owner, "can_be_asked", lambda: False)

    assert "Usage:" in ae().stdout


def test_an_agent_gets_the_help_even_with_a_terminal(ae, repo, monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.setattr(owner.sys, "stdin", Tty())
    monkeypatch.setattr(owner.sys, "stdout", Tty())
    monkeypatch.setenv("AE_AGENT", "shop-fix-login")
    monkeypatch.setattr(panel, "run", lambda *_: pytest.fail("It opened"))

    assert "Usage:" in ae().stdout


def test_an_open_panel_can_be_found_by_the_installers(ae, shop, at_the_keys):
    folder, found = settings.data_dir() / "panels", []

    at_the_keys(ae, lambda: found.extend(path.name for path in folder.iterdir()))

    assert found == [f"{os.getpid()}.txt"]
    assert list(folder.iterdir()) == []


def test_the_note_of_a_panel_that_was_cut_off_is_removed_by_the_next(ae, shop, at_the_keys):
    """As when its window is closed. One that's still open keeps its own."""
    folder = settings.data_dir() / "panels"
    folder.mkdir(parents=True)
    gone = subprocess.Popen([sys.executable, "-c", ""])
    gone.wait()
    (folder / f"{gone.pid}.txt").write_text("x", encoding="utf-8")
    other = folder / f"{os.getppid()}.txt"
    with other.open("w"):
        at_the_keys(ae)

        assert list(folder.iterdir()) == [other]


def test_everything_is_loaded_before_an_upgrade_can_replace_it():
    menu._load_everything()

    for name in ("ae.tools.claude", "ae.terminals.cmux", "ae.terminals.vscode",
                 "ae.tickets.files", "ae.tickets.github"):
        assert name in sys.modules


def test_the_pointer_and_the_arrows_are_in_the_font_of_a_classic_windows_console():
    """Seen on Windows: a mark that isn't is drawn as a box. Its old alphabet is in the font."""
    assert owner.POINTER.encode("cp437")
    # The arrows are too, among the marks that the alphabet itself leaves out.
    assert {one for one in Owner(seen(REFUND)).text if not one.isascii()} <= {"»", "↑", "↓"}
