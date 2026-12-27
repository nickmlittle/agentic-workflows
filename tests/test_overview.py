"""Who needs the owner, why, and what is said of each project."""

import os
import time
from dataclasses import replace
from pathlib import Path

import pytest

from ae import agents, overview
from ae.overview import Overview, Project
from ae.settings import ProjectSettings, Settings, save_project, save_settings
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING
from ae.tools import OPEN

pytestmark = pytest.mark.old

NOW = 1_900_000_000


@pytest.fixture(autouse=True)
def now(monkeypatch):
    monkeypatch.setattr(agents, "clock", lambda: NOW)


def agent(name, status=WORKING, minutes=0, role="developer", project="shop", **more):
    return agents.Agent(
        f"{project}-{name}", f"/work/{project}", f"/work/{project}-{name}", "standin", "standin",
        role=role, status=status, since=NOW - minutes * 60, needs_you_after=NOW + 8, **more,
    )


def lead(status=WORKING, minutes=0, project="shop", **more):
    return agent("lead", status, minutes, "lead", project, **more)


def project(*there, name="shop", days=0):
    return Project(name, Path("/work") / name, NOW - days * 86400, True, True, tuple(there))


def needing(*there):
    return [one.name for one in Overview((project(*there),)).needing]


def test_who_needs_the_owner():
    assert needing(agent("a", NEEDS_YOU)) == ["shop-a"]
    assert needing(agent("a", threads={"": {OPEN: 1}})) == ["shop-a"]
    assert needing(agent("a", UNKNOWN)) == ["shop-a"]
    assert needing(agent("a", WORKING), agent("b", READY), agent("c", STARTING)) == []
    assert needing(agent("a", STOPPED)) == []


@pytest.mark.parametrize(
    "one",
    [
        lead(DONE),
        agent("a", DONE, role="task"),
        agent("pr-45", DONE, role="reviewer"),
    ],
    ids=lambda one: one.role,
)
def test_one_that_works_with_the_owner_waits_for_them_when_its_turn_ends(one):
    others = [lead()] if one.role != "lead" else []
    assert needing(one, *others) == [one.name]
    assert needing(replace(one, visited=True), *others) == []


@pytest.mark.parametrize(
    "one",
    [
        agent("a", DONE),
        agent("a", DONE, role=""),  # from before roles were kept
        agent("a", DONE, role="designer"),
        agent("a", DONE, role="reviewer", ticket="12"),
        agent("pr-notes", DONE, role="reviewer"),
    ],
)
def test_one_that_works_for_the_lead_waits_for_the_owner_only_without_a_lead(one):
    assert needing(one, lead()) == []
    assert needing(one, lead(STOPPED)) == [one.name]
    assert needing(one) == [one.name]


def test_an_agent_whose_tool_cannot_report_is_not_there_all_day():
    assert needing(agent("a", UNKNOWN, reports=False)) == []
    shown = project(agent("a", UNKNOWN, reports=False))
    assert overview.status(shown) == "open, ae can't tell"
    assert overview.doing_words(shown.agents[0], shown) == "ae can't tell"


def test_those_that_cannot_go_on_come_first_and_the_longest_waiting_of_them():
    there = [
        lead(DONE, 60),
        agent("unknown", UNKNOWN, 50),
        agent("new", NEEDS_YOU, 1),
        agent("old", NEEDS_YOU, 9),
        agent("task", DONE, 70, role="task"),
    ]
    assert needing(*there) == [
        "shop-old", "shop-new", "shop-unknown", "shop-task", "shop-lead",
    ]


def test_each_has_a_reason():
    asks = {"threads": {"": {OPEN: 1}}}
    assert overview.why(agent("a", why="wants to run npm test", **asks)) == "wants to run npm test"
    assert overview.why(agent("a", **asks)) == "has a question for you"
    late = replace(agent("a", STARTING), needs_you_after=NOW - 1)
    assert overview.why(late) == "hasn't started. Look at its window"
    assert overview.why(agent("a", UNKNOWN)) == "ae can't tell. Go and look"
    assert overview.why(lead(DONE, said="Merge it?")) == '"Merge it?"'
    assert overview.why(lead(DONE)) == "has finished its turn"


@pytest.mark.parametrize(
    ("said", "room", "shown"),
    [
        ("The fix is **reviewed**.\n\nMerge `it`?", 60, '"The fix is reviewed. Merge it?"'),
        ("The fix is reviewed and all of it works. Merge it?", 20, '"Merge it?"'),
        ("Which harbour? I'd pick the last one you looked at.", 20, '"Which harbour?"'),
        ("All of it is merged and tidied up now", 20, '"All of it is me..."'),
        ("# Done\n- one\n- two", 60, '"Done one two"'),
        ("  \n ", 60, ""),
    ],
)
def test_the_question_is_what_shows_of_a_long_answer(said, room, shown):
    assert overview.quote(said, room) == shown


@pytest.mark.parametrize(
    ("there", "says"),
    [
        ([lead(NEEDS_YOU), agent("a"), agent("b", STARTING)], "1 needs you, 2 working"),
        ([lead(DONE), agent("a", NEEDS_YOU)], "2 need you"),
        ([lead(), agent("a", STOPPED)], "1 working"),
        ([lead(DONE, visited=True)], "open, nothing under way"),
        ([lead(STOPPED)], "closed, last used today"),
        ([], "closed, last used today"),
    ],
)
def test_what_is_said_of_a_project(there, says):
    assert overview.status(project(*there)) == says


def test_when_a_project_was_last_used():
    assert overview.status(project(days=1)) == "closed, last used yesterday"
    assert overview.status(project(days=8)) == "closed, last used 8 days ago"


@pytest.mark.parametrize(
    ("minutes", "says"),
    [(0, "now"), (4, "4 min"), (59, "59 min"), (60, "1 h"), (1439, "23 h"),
     (1440, "yesterday"), (2880, "2 days"), (-5, "now")],
)
def test_how_long_ago(minutes, says):
    assert overview.ago(NOW - minutes * 60) == says


# Looking at the laptop


@pytest.fixture
def laptop(repo, git, standin_tool, standin_terminal, monkeypatch):
    """shop is in use, and old-maps is a repo that ae hasn't worked on."""
    monkeypatch.setattr(agents, "clock", time.time)
    save_settings(Settings("standin", "standin"))
    save_project("shop", ProjectSettings(local_main="main"))
    old = repo.with_name("old-maps")
    git("clone", "--quiet", str(repo), str(old), cwd=repo)
    (repo.parent / "notes").mkdir()
    return repo


def open_one(name, main, terminal, tool, folder=None):
    from ae import tools

    start = tools.Start(name, folder or main)
    return agents.launch(tool, start, main, terminal, "lead" if name.endswith("lead") else "")


def test_projects_are_the_repos_in_use_and_the_rest_can_be_taken_on(laptop):
    seen = overview.look()

    assert [one.name for one in seen.projects] == ["shop"]
    assert [one.name for one in seen.repos] == ["old-maps"]
    assert seen.problem == ""


def test_a_project_somewhere_else_shows_while_an_agent_is_open_there(
    laptop, home, standin_terminal, standin_tool
):
    open_one("other-lead", home / "Elsewhere" / "other", standin_terminal, standin_tool, home)

    assert {(one.name, one.here) for one in overview.look().projects} == {
        ("shop", True), ("other", False),
    }
    standin_terminal.opened.clear()
    assert [one.name for one in overview.look().projects] == ["shop"]


def test_the_project_used_last_comes_first(laptop, git, standin_terminal, standin_tool):
    save_project("old-maps", ProjectSettings(local_main="main"))
    for repo, when in ((laptop, 2000), (laptop.with_name("old-maps"), 1000)):
        for name in ("HEAD", "logs/HEAD"):
            os.utime(repo / ".git" / name, (when, when))
    assert [one.name for one in overview.look().projects] == ["shop", "old-maps"]

    open_one("old-maps-lead", laptop.with_name("old-maps"), standin_terminal, standin_tool)
    assert [one.name for one in overview.look().projects] == ["old-maps", "shop"]


def test_a_project_with_an_agent_open_is_above_the_closed_ones(
    laptop, standin_terminal, standin_tool, monkeypatch
):
    save_project("old-maps", ProjectSettings(local_main="main"))
    open_one("old-maps-lead", laptop.with_name("old-maps"), standin_terminal, standin_tool)
    monkeypatch.setattr(overview.worktrees, "last_changed", lambda main: 9e9 * (main == laptop))

    assert [one.name for one in overview.look().projects] == ["old-maps", "shop"]


def test_a_window_that_was_closed_is_noticed(laptop, standin_terminal, standin_tool):
    open_one("shop-lead", laptop, standin_terminal, standin_tool)
    standin_terminal.opened.clear()

    assert overview.look(ask_terminals=False).projects[0].lead
    assert overview.look().projects[0].lead is None


def test_a_record_that_cannot_be_read_does_not_hide_the_others(
    laptop, standin_terminal, standin_tool
):
    open_one("shop-lead", laptop, standin_terminal, standin_tool)
    (agents.record_path("x").parent / "broken.json").write_text("{oops", encoding="utf-8")

    seen = overview.look()

    assert seen.projects[0].lead
    assert "broken.json" in seen.problem


def test_settings_that_cannot_be_read_do_not_hide_the_project(laptop, home):
    (home / ".config" / "ae" / "projects" / "shop.json").write_text("{oops", encoding="utf-8")

    seen = overview.look()

    assert [one.name for one in seen.projects] == ["shop"]
    assert "shop.json" in seen.problem


def test_a_projects_folder_that_cannot_be_opened_is_said(
    laptop, standin_terminal, standin_tool, monkeypatch
):
    """Such as one that macOS keeps from the terminal."""
    open_one("shop-lead", laptop, standin_terminal, standin_tool)

    def refuse(folder):
        raise PermissionError(f"Not allowed: {folder}")

    monkeypatch.setattr(overview.worktrees.os, "listdir", refuse)

    seen = overview.look()

    assert "Not allowed" in seen.problem and seen.projects[0].lead


def test_it_can_tell_that_nothing_changed_without_reading_everything(
    laptop, standin_terminal, standin_tool
):
    before = overview.mark()
    assert overview.mark() == before
    open_one("shop-lead", laptop, standin_terminal, standin_tool)
    assert overview.mark() != before
