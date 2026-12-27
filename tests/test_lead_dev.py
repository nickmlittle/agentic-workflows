"""Tidy up's lead dev: what it's asked, what it says, and the fixes that ae does.

Real git throughout, in temporary folders. The lead dev is a stand-in: what it answers is given
here, and it's asked and heard as a real one is.
"""

import json
import os
import re
import stat
import sys
from dataclasses import replace
from pathlib import Path

import pytest
from test_panel import Owner, hear, opened, quick_hands, terminal  # noqa: F401
from test_tidy_up import (  # noqa: F401
    LOCAL,
    branches,
    commit,
    flat,
    github,
    new_repo,
    new_tree,
    on_github,
    press,
    squash,
    task,
    tidy_up,
    under,
)

from ae import agents, lead_dev, overview, settings, tidy_lead, tools, worktrees
from ae.commands import worktrees as tidying
from ae.errors import AeError
from ae.plain import width
from ae.settings import save_project

pytestmark = pytest.mark.old

NAME = "ae-lead-dev"


class StandInDev:
    """Answers each question as told, by the name of the worktree it's about."""

    def __init__(self):
        self.answers = {}
        self.asked = []  # the names, in order
        self.facts = {}  # what ae gave it to read about each
        self.instead = None  # what happens in place of an answer

    def hear_question(self, question):
        number = re.search(r"Question (\w+):", question)[1]
        file = Path(re.search(r"First read (.+?), then", question)[1])
        facts = file.read_text(encoding="utf-8")
        name = re.search(r"Its branch: (.*)", facts)[1]
        self.asked.append(name)
        self.facts[name] = facts
        if self.instead:
            self.instead(number)
            return
        answer = {"question": number, "says": "your call", **self.answers.get(name, {})}
        hear(NAME, "asked")
        hear(NAME, "finished", said=f"I looked at it.\n{json.dumps(answer)}")


@pytest.fixture
def dev(monkeypatch, terminal, github):
    """The lead dev, who answers at once."""
    dev, really = StandInDev(), lead_dev.LeadDev._say

    def say(self, question):
        really(self, question)
        dev.hear_question(question)

    monkeypatch.setattr(lead_dev.LeadDev, "_say", say)
    monkeypatch.setattr(lead_dev, "LOOK_EVERY", 0.01)
    return dev


COPY = {"says": "fix", "env": "keep", "long": "Only its .env.local isn't in recipe-box yet.",
        "after": "Nothing is left that recipe-box hasn't got."}
CAN_GO = {"says": "can go", "long": "Merged, with nothing to lose."}


@pytest.fixture
def imports(new_repo, new_tree, squash):
    """Merged as a squash, with a .env.local that's only there."""
    tree = new_tree(new_repo("recipe-box"), "18-import", pushed=True)
    squash(tree, 23)
    (tree / ".env.local").write_text("KEY=hush\n", encoding="utf-8")
    return tree


@pytest.fixture
def one_at_a_time():
    """The lead dev's work waits until it's told to go on, as in a real panel."""

    def run(here):
        later, really = [], here.panel.apart
        here.panel.apart = lambda work, looks=False: later.append(work) if looks else really(work)
        return lambda: later.pop(0)()

    return run


# It's right when, as signed off by the owner on 26 December 2026. 1, 2 and 5 are in test_tidy_up.


def test_example_3_env_local_only_in_the_worktree_is_copied_with_f_and_then_d_deletes_it(
    dev, imports, git
):
    """The lead dev suggests copying it. `f` copies it to the main folder, then `d` deletes the
    worktree without a warning."""
    repo = imports.with_name("recipe-box")
    dev.answers["18-import"] = COPY
    here = tidy_up()
    here.choose("Ask a lead dev about it")

    here.to("18-import")
    here.panel.move(0)
    assert "! fix: copy .env.local to recipe-box" in under(here, "Merged into main")
    assert 'Lead dev: "Only its .env.local isn\'t in recipe-box yet."' in here.text
    assert "f copies .env.local to recipe-box. Then nothing is in the way." in here.text
    assert not (repo / ".env.local").exists()

    press(here, "f")

    assert (repo / ".env.local").read_text(encoding="utf-8") == "KEY=hush\n"
    assert here.panel.message == "Copied .env.local to recipe-box. It can go now, and is ticked."
    here.panel.move(0)
    assert "[x] recipe-box  18-import  can go: .env.local is in recipe-box now" in here.text
    assert "d deletes the folder and its branch, here and on GitHub." in here.text

    press(here, "d")

    assert not imports.exists()
    assert here.panel.message == "Deleted recipe-box 18-import and its branch."
    assert branches(git, repo) == on_github(git, repo) == ["main"]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows folders have no such permission")
@pytest.mark.parametrize("with_d", [False, True])
def test_example_4_if_that_copy_fails_nothing_is_deleted_and_it_says_so(dev, imports, with_d):
    repo = imports.with_name("recipe-box")
    dev.answers["18-import"] = COPY
    here = tidy_up().choose("Ask a lead dev about it")
    here.to("18-import")
    os.chmod(repo, 0o555)
    try:
        if with_d:
            press(here, "d").choose("Copy .env.local to recipe-box, then delete the folder")
        else:
            press(here, "f")
    finally:
        os.chmod(repo, 0o755)

    said = here.panel.message
    assert said.startswith("Couldn't copy .env.local: recipe-box's folder can't be written to. "
                           "Nothing was lost: it's still in recipe-box 18-import")
    assert (", which wasn't deleted" in said) == with_d and said.endswith("You can try again.")
    assert (imports / ".env.local").exists() and not (repo / ".env.local").exists()

    press(here, "f")
    assert (repo / ".env.local").exists()


def test_example_6_a_on_one_worktree_gives_advice_on_that_one_only_and_ticks_nothing(
    dev, imports, new_tree
):
    new_tree(imports.with_name("recipe-box"), "7-moon", commits=0)
    dev.answers = {"18-import": COPY, "7-moon": CAN_GO}
    here = tidy_up()

    press(here.to("7-moon"), "a")

    assert dev.asked == ["7-moon"]
    assert "can go" in next(row for row in here.rows() if "7-moon" in row)
    assert "! .env.local is only here" in next(row for row in here.rows() if "18-import" in row)
    assert "[x]" not in here.text
    assert "Ask a lead dev about the other one" in here.text

    press(here.to("18-import"), "a")
    press(here, "f")
    assert here.panel.message == "Copied .env.local to recipe-box. It can go now: d deletes it."
    assert "[x]" not in here.text


def test_example_7_a_on_a_second_one_while_the_first_is_being_read_puts_it_next_in_line(
    dev, new_repo, new_tree, one_at_a_time
):
    repo = new_repo("shop")
    for name in ("one", "two", "three"):
        new_tree(repo, name)
    here = tidy_up()
    go_on = one_at_a_time(here)

    press(here.to("two"), "a")
    press(here.to("three"), "a")
    press(here.to("one"), "a")

    row = {name: next(row for row in here.rows() if f" {name} " in row)
           for name in ("one", "two", "three")}
    assert "the lead dev is reading..." in row["two"]
    assert "the lead dev reads it next..." in row["three"]
    assert "a lead dev is reading 3" in here.text
    for _ in row:
        go_on()
    assert dev.asked == ["two", "three", "one"]
    assert "a lead dev is reading" not in here.text and "[x]" not in here.text


# Asking about all of them


@pytest.fixture
def shop(dev, new_repo, new_tree, squash):
    """One of each: merged, with files to commit, with another .env, and with leftovers."""
    repo = new_repo("shop")
    trees = {name: new_tree(repo, name, pushed=name == "done")
             for name in ("done", "cards", "units", "dark")}
    squash(trees["done"], 7)
    (trees["cards"] / "price.txt").write_text("1", encoding="utf-8")
    (trees["cards"] / "cards-0.txt").write_text("changed", encoding="utf-8")
    (repo / ".env").write_text("SAME=1\nUPLOADS=hush1\n", encoding="utf-8")
    (trees["units"] / ".env").write_text("SAME=1\nUPLOADS=hush2\n", encoding="utf-8")
    (trees["dark"] / "screen.txt").write_text("x", encoding="utf-8")
    dev.answers = {
        "done": CAN_GO,
        "cards": {"says": "fix", "files": "commit", "long": "The start of using a card."},
        "units": {"says": "fix", "env": "keep", "long": "Its .env differs in UPLOADS."},
        "dark": {"says": "fix", "files": "let go", "long": "A screenshot. A leftover."},
    }
    return trees


def test_it_reads_them_all_and_ticks_only_those_that_can_go_as_they_are(shop, dev):
    here = tidy_up().choose("Ask a lead dev about all 4")

    assert sorted(dev.asked) == ["cards", "dark", "done", "units"]
    assert flat(here).count("[x]") == 1
    assert ("The lead dev is done. It ticked the one it thinks can go, and suggests a fix for 3. "
            "Nothing is changed or deleted until you do it.") in flat(here)
    assert all(tree.exists() for tree in shop.values())
    assert "f fix" in here.text and "Ask a lead dev" not in here.text


def test_all_fixes_at_once_first_say_what_will_happen_to_each(shop, git, dev):
    repo = shop["done"].with_name("shop")
    here = tidy_up().choose("Ask a lead dev about all 4", "Fix the 3 with something in the way")

    for line in ("its 2 files are committed to its branch, which is kept",
                 "its .env is kept in shop as .env.from-units",
                 "its new file may go with the folder"):
        assert line in here.text
    assert "the repo's own commit checks don't run" in flat(here)
    assert not (repo / ".env.from-units").exists()

    here.choose("Do all 3")

    assert here.panel.message == "Fixed 3. They can go now, and are ticked."
    assert (repo / ".env").read_text(encoding="utf-8") == "SAME=1\nUPLOADS=hush1\n"
    assert (repo / ".env.from-units").read_text(encoding="utf-8") == "SAME=1\nUPLOADS=hush2\n"
    assert git("show", "cards:price.txt", cwd=repo) == "1"
    assert (shop["dark"] / "screen.txt").exists()
    here.panel.move(0)
    here.choose("Delete the 4 ticked")
    assert "its new file goes too" in here.text
    here.choose("Delete these 4")
    assert not any(tree.exists() for tree in shop.values())
    assert branches(git, repo) == ["cards", "dark", "main", "units"]


def test_the_owner_can_leave_while_it_reads(shop, dev, one_at_a_time):
    here = tidy_up()
    go_on = one_at_a_time(here)
    here.choose("Ask a lead dev about all 4")
    assert "a lead dev has read 0 of 4" in here.text
    here.panel.escape()
    for _ in shop:
        go_on()
    assert "lead dev" not in here.text

    here.choose("Tidy up")
    assert "Looking through" in here.text
    go_on()

    assert "The lead dev is done." in here.text and flat(here).count("[x]") == 1
    assert len(dev.asked) == 4


def test_a_moves_one_to_the_front_while_it_reads_them_all(shop, dev, one_at_a_time):
    here = tidy_up()
    go_on = one_at_a_time(here)
    here.choose("Ask a lead dev about all 4")
    last = [one for one in ("cards", "dark", "units") if one in here.rows()[3]][0]
    press(here.to(last), "a")
    assert "reads it next" in here.text

    go_on()
    go_on()

    assert dev.asked[1] == last


def test_if_it_stops_early_what_it_said_stays_and_the_page_says_so(shop, dev, one_at_a_time):
    here = tidy_up()
    go_on = one_at_a_time(here)
    here.choose("Ask a lead dev about all 4")
    go_on()
    dev.instead = lambda number: hear(NAME, "failed")
    go_on()

    assert ("The lead dev stopped before it was done: its AI tool had an error. What it said so "
            "far is here, and nothing was ticked.") in flat(here)
    here.panel.move(0)
    assert "can go" in here.text and "[x]" not in here.text
    dev.instead = None
    here.choose("Ask a lead dev about the other 3")
    for _ in range(3):
        go_on()
    assert "The lead dev is done." in flat(here)


@pytest.mark.parametrize("event, says", [
    ("ended", "its window was closed"), ("interrupted", "it was interrupted")])
def test_whatever_stops_it_is_said(imports, dev, event, says):
    def instead(number):
        hear(NAME, "asked")
        hear(NAME, event)

    dev.instead = instead
    here = tidy_up().choose("Ask a lead dev about it")

    assert f"The lead dev stopped before it was done: {says}." in flat(here)


def test_stop_closes_its_window_and_the_next_question_opens_another(
    shop, dev, terminal, one_at_a_time
):
    here = tidy_up()
    go_on = one_at_a_time(here)
    here.choose("Ask a lead dev about all 4")
    dev.instead = lambda number: here.choose("Stop the lead dev")
    go_on()
    assert opened(terminal) == [] and "Stopped the lead dev. Nothing was ticked." in flat(here)
    dev.instead = None

    press(here.to("cards"), "a")
    go_on()

    assert opened(terminal) == [NAME] and "fix: commit its 2 files" in here.text


def test_one_lead_dev_answers_every_question(shop, dev, terminal):
    here = tidy_up().choose("Ask a lead dev about all 4")
    press(here.to("done"), "a")

    (window,) = terminal.opened
    assert opened(terminal) == [NAME] and len(terminal.typed[window]) == 4
    assert terminal.typed[window][0].startswith("[message from ae] Question ")


def test_one_left_by_another_panel_is_closed_first(imports, dev, terminal):
    tidy_up().choose("Ask a lead dev about it")
    tidy_up().choose("Ask a lead dev about it")

    assert opened(terminal) == [NAME] and list(terminal.opened) == ["2"]


def test_asked_again_it_looks_again_first(imports, dev, git):
    dev.answers["18-import"] = COPY
    here = press(tidy_up().to("18-import"), "a")
    (imports / ".env.local").unlink()
    dev.answers["18-import"] = CAN_GO

    press(here, "a")

    assert "can go" in here.here and "!" not in here.here
    press(here, "d")
    assert not imports.exists()


def test_what_it_said_no_longer_counts_once_the_worktree_has_changed(shop, dev, github):
    github.is_out_of_reach()
    here = tidy_up().choose("Ask a lead dev about all 4")
    (shop["cards"] / "more.txt").write_text("x", encoding="utf-8")

    here.choose("Look again")

    here.panel.move(0)
    assert "! 3 files not committed" in here.text and "keep its .env beside shop's" in here.text
    assert "Ask a lead dev about the other one" in here.text


def test_from_the_page_that_d_shows_it_can_be_asked_about_that_one(imports, dev):
    dev.answers["18-import"] = COPY
    here = press(tidy_up().to("18-import"), "d")
    assert here.here == "Keep it"

    here.choose("Ask a lead dev about this one")

    assert "fix: copy .env.local to recipe-box" in here.here
    press(here, "d").choose("Copy .env.local to recipe-box, then delete the folder")
    assert not imports.exists()
    assert here.panel.message == "Deleted recipe-box 18-import and its branch."


def test_letting_go_is_no_second_way_to_delete_it_and_lose_them(shop, dev):
    here = press(tidy_up().choose("Ask a lead dev about all 4").to("dark"), "d")

    assert "Delete it, and lose the 1 file" in here.text
    assert "then delete the folder" not in here.text and "Ask a lead dev" not in here.text


@pytest.mark.parametrize("asked", [False, True])
def test_f_says_why_there_is_nothing_to_fix(imports, dev, asked):
    here = tidy_up().to("18-import")
    if asked:
        press(here, "a")
    press(here, "f")
    says = "suggests no fix for this one" if asked else "Press a first."
    assert says in here.panel.message

    for key in "af":
        press(here.to("Back"), key)
        assert "Move to a worktree first." in here.panel.message


# What it may do and see


def test_it_is_opened_to_read_only_and_not_as_one_of_the_developers(imports, dev, monkeypatch, standin_tool):
    started, really = [], standin_tool.start
    monkeypatch.setattr(standin_tool, "start", lambda start: (started.append(start), really(start))[1])
    tidy_up().choose("Ask a lead dev about it")

    (start,) = started
    assert start.reads.folder == settings.load_settings().projects_path
    assert ".env*" in start.reads.never and "*.pem" in start.reads.never
    assert list(start.folder.iterdir()) == []  # what it was given to read is gone too
    agent = agents.get(NAME)
    assert (agent.role, agent.ticket) == (agents.LEAD_DEV, "")
    assert agent.role not in ("developer", "designer")


@pytest.mark.parametrize("lacks", ["limits_allowed", "reports_allowed", "ability"])
def test_a_tool_that_cannot_be_held_to_that_is_not_opened(imports, dev, standin_tool, terminal, lacks):
    if lacks == "ability":
        standin_tool.cannot = {tools.READ_ONLY: "Look at the worktree yourself."}
    else:
        setattr(standin_tool, lacks, False)

    here = tidy_up().choose("Ask a lead dev about it")

    assert opened(terminal) == [] and dev.asked == []
    assert {"limits_allowed": "could open your .env files", "ability": "Look at the worktree",
            "reports_allowed": "from telling ae its answer"}[lacks] in flat(here)


def test_no_value_from_an_env_file_reaches_it_or_the_screen_or_any_file_of_ae(
    shop, dev, git, home, commit
):
    repo = shop["done"].with_name("shop")
    (shop["dark"] / ".env.new").write_text("ONLY=hush3\n", encoding="utf-8")
    commit(shop["cards"], ".env.committed")
    (shop["cards"] / ".env.committed").write_text("KEY=hush4\n", encoding="utf-8")
    git("add", "-f", ".env.committed", cwd=shop["cards"])
    git("commit", "-m", "Oops", cwd=shop["cards"])
    (shop["cards"] / ".env.committed").write_text("KEY=hush5\n", encoding="utf-8")
    (shop["cards"] / "server.pem").write_text("hush6\n", encoding="utf-8")
    git("add", "server.pem", cwd=shop["cards"])
    dev.answers["dark"] = {"says": "fix", "files": "let go", "env": "keep"}

    here = tidy_up((120, 40)).choose("Ask a lead dev about all 4")
    seen = here.text
    for name in shop:
        press(here.to(name), "f")
        seen += here.text + here.panel.message

    given = "".join(dev.facts.values())
    kept = "".join(file.read_text(encoding="utf-8") for file in settings.data_dir().rglob("*")
                   if file.is_file())
    assert "hush" not in given + seen + kept
    assert "in: UPLOADS" in given and ".env.new, not in shop" in given
    assert "server.pem" in given and "+changed" in given  # what else it needs is there
    assert (repo / ".env.new").exists()


EVIL = "\x1b[2Jrm -rf ~\nand more"


@pytest.mark.parametrize("answer, row", [
    ({"says": "delete it", "why": "x"}, "your call: no clear answer"),
    ({"says": ["can go"]}, "your call: no clear answer"),
    ({"says": "fix", "files": "git push", "env": "rm -rf ~"}, "your call: ae can't fix this one"),
    ({"says": "can go"}, "your call: ae can't fix this one"),  # it would lose something
    ({"says": "keep", "why": EVIL, "long": EVIL}, "keep: rm -rf ~ and more"),
    ({"says": "fix", "env": "commit"}, "your call: ae can't fix this one"),
])
def test_its_answer_is_only_text_and_one_of_the_known_fixes(imports, dev, answer, row):
    dev.answers["18-import"] = answer
    here = tidy_up().choose("Ask a lead dev about it")
    here.to("18-import")

    assert f"! {row}" in here.text and "[x]" not in here.text
    assert all(one == "\n" or one.isprintable() for one in here.text)
    press(here, "f")
    assert (imports / ".env.local").exists()


def test_an_answer_to_another_question_does_not_count(imports, dev):
    dev.answers["18-import"] = {**COPY, "question": "another"}
    assert "your call: no clear answer" in tidy_up().choose("Ask a lead dev about it").text


def test_one_with_an_agent_at_work_can_only_wait(task, dev, commit):
    commit(task, "a.txt")
    (task / "b.txt").write_text("x", encoding="utf-8")
    hear("shop-fix-login", "asked")
    dev.answers["fix-login"] = {"says": "can go", "files": "let go"}

    here = tidy_up().choose("Ask a lead dev about it")

    assert "! wait: its agent isn't done" in here.text and "[x]" not in here.text
    press(here.to("fix-login"), "f")
    assert "Wait until it's done." in here.panel.message


def test_an_agent_that_began_meanwhile_stops_the_fix(task, dev, commit, git):
    (task / "b.txt").write_text("x", encoding="utf-8")
    hear("shop-fix-login", "finished")
    dev.answers["fix-login"] = {"says": "fix", "files": "commit"}
    here = tidy_up().choose("Ask a lead dev about it")
    hear("shop-fix-login", "asked")
    tip = git("rev-parse", "HEAD", cwd=task)

    press(here.to("fix-login"), "f")

    assert "an agent has begun there since you looked" in here.panel.message
    assert git("rev-parse", "HEAD", cwd=task) == tip


def test_when_its_window_needs_the_owner_the_page_says_so_and_goes_there(
    imports, dev, terminal, monkeypatch, one_at_a_time
):
    monkeypatch.setattr(agents, "STARTS_WITHIN", -1)
    here, seen = tidy_up(), []
    go_on = one_at_a_time(here)
    here.choose("Ask a lead dev about it")

    def instead(number):
        def look(*_):
            if not seen:
                seen.append(here.text)
                here.choose("Go to the lead dev")
                seen.append(terminal.focused)
            elif len(seen) == 2:
                hear(NAME, "asked")
                hear(NAME, "finished", said=json.dumps({"question": number, **COPY}))
                seen.append("")

        post = here.panel.post
        here.panel.post = lambda change: (post(change), look())

    dev.instead = instead
    # Only the lead dev's own. On Windows, Python itself waits for one as it reads what git says.
    stop = here.panel.kept["lead dev"]._stop
    monkeypatch.setattr(stop, "wait", lambda timeout=None: here.panel.post(lambda: None))
    go_on()

    assert "the lead dev needs you" in seen[0] and "The lead dev needs you first." in seen[0]
    assert seen[1] == "1" and "fix: copy .env.local" in here.text
    assert "needs you" not in here.text


def test_it_is_no_project_and_done_it_does_not_need_the_owner(imports, dev):
    tidy_up().choose("Ask a lead dev about it")

    seen = overview.look()

    assert seen.needing == [] and [one.name for one in seen.open] == [NAME]
    assert "ae" not in [project.name for project in seen.projects]
    hear(NAME, "question", why="wants something")
    assert [one.name for one in overview.look().needing] == [NAME]
    assert "ae lead-dev" in Owner().text


# The fixes


@pytest.fixture
def fix(github):
    """Has ae do a fix on a worktree, as f does."""

    def run(tree, files="", env=""):
        found = []
        worktrees.look_everywhere(lambda news: found.append(news.found))
        one = next(one for one in found if one and one.tree.folder == tree)
        chosen = worktrees.fix_for(one, files, env)
        assert chosen, "ae can't do that here"
        return worktrees.put_right(one, chosen)

    return run


def test_a_copy_is_never_over_anything_even_if_it_came_just_now(imports, dev, monkeypatch):
    repo = imports.with_name("recipe-box")
    dev.answers["18-import"] = COPY
    here = tidy_up().choose("Ask a lead dev about it")
    ignored = worktrees._is_ignored

    def just_before(folder, name):
        if not (repo / ".env.local").exists():
            (repo / ".env.local").write_text("KEY=theirs\n", encoding="utf-8")
        return ignored(folder, name)

    monkeypatch.setattr(worktrees, "_is_ignored", just_before)
    press(here.to("18-import"), "f")

    assert (repo / ".env.local").read_text(encoding="utf-8") == "KEY=theirs\n"
    assert "recipe-box has a file called .env.local now. Nothing was lost" in here.panel.message
    here.panel.move(0)
    assert "fix: keep its .env.local beside recipe-box's" in here.text
    press(here, "f")
    beside = repo / ".env.local.from-18-import"
    assert beside.read_text(encoding="utf-8") == "KEY=hush\n"
    assert (repo / ".env.local").read_text(encoding="utf-8") == "KEY=theirs\n"


def test_nothing_is_copied_where_git_would_not_ignore_it(shop, dev, git):
    repo = shop["done"].with_name("shop")
    (repo / ".gitignore").write_text(".env\n", encoding="utf-8")
    here = tidy_up().choose("Ask a lead dev about all 4").to("units")
    assert "git ignores it" not in here.text

    press(here, "f")

    assert not (repo / ".env.from-units").exists() and shop["units"].exists()
    assert ("Couldn't keep its .env in shop: git doesn't ignore .env.from-units in shop, so it "
            "could end up in a commit. Nothing was lost: it's still in shop units."
            ) in here.panel.message
    press(here, "d")
    assert "This would be lost:" in here.text


def test_one_beside_gets_another_name_if_that_is_taken(shop, fix):
    repo = shop["done"].with_name("shop")
    (repo / ".env.from-units").write_text("OLD=1\n", encoding="utf-8")

    now = fix(shop["units"], env="keep")

    assert not now.loses
    assert (repo / ".env.from-units").read_text(encoding="utf-8") == "OLD=1\n"
    assert "hush2" in (repo / ".env.from-units-2").read_text(encoding="utf-8")


def test_finishing_stays_as_strict_with_one_kept_beside(shop, fix):
    fix(shop["units"], env="keep")
    tree = worktrees.find("shop-units")

    with pytest.raises(AeError, match="files that would be lost: .env "):
        worktrees._nothing_left_over(tree)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has other permissions")
def test_a_copy_is_as_private_as_the_file_was(imports, fix):
    (imports / ".env.local").chmod(0o600)
    fix(imports, env="keep")
    assert stat.S_IMODE((imports.with_name("recipe-box") / ".env.local").stat().st_mode) == 0o600


def test_half_a_copy_does_not_stay(imports, fix, monkeypatch):
    def full(source, target):
        raise OSError("No space left on device")

    monkeypatch.setattr(worktrees.shutil, "copymode", full)
    with pytest.raises(worktrees.NotFixed, match="No space left"):
        fix(imports, env="keep")
    assert not (imports.with_name("recipe-box") / ".env.local").exists()


def test_a_merged_one_with_a_new_file_is_not_merged_any_more_once_that_is_committed(
    dev, new_repo, new_tree, squash, git
):
    repo = new_repo("shop")
    tree = new_tree(repo, "photos", pushed=True)
    squash(tree, 48)
    (tree / "sizes.md").write_text("x", encoding="utf-8")
    before = on_github(git, repo), git("rev-parse", "photos", cwd=git_dir(git, repo))
    dev.answers["photos"] = {"says": "fix", "files": "commit"}
    here = tidy_up().choose("Ask a lead dev about it").to("photos")
    assert "f commits it to its branch, which is then kept: no push, no commit checks." in here.text

    press(here, "f")

    assert "Committed sizes.md to the branch photos." in here.panel.message
    here.panel.move(0)
    assert "photos" in under(here, "Not merged: its branch is kept")
    press(here.to("photos"), "d")
    assert not tree.exists() and git("show", "photos:sizes.md", cwd=repo) == "x"
    assert (on_github(git, repo), git("rev-parse", "photos", cwd=git_dir(git, repo))) == before


def git_dir(git, repo):
    return git("config", "remote.origin.url", cwd=repo)


def test_a_commit_runs_none_of_the_repos_hooks(shop, fix, home):
    hooks = shop["done"].with_name("shop") / ".git" / "hooks"
    hooks.mkdir(exist_ok=True)
    ran = home / "ran.txt"
    for name in ("pre-commit", "prepare-commit-msg", "commit-msg", "post-commit"):
        (hooks / name).write_text(f'#!/bin/sh\necho {name} >> "{ran.as_posix()}"\nexit 1\n', encoding="utf-8")
        (hooks / name).chmod(0o755)

    now = fix(shop["cards"], files="commit")

    assert not now.state.files and not ran.exists()


def test_a_commit_that_fails_leaves_what_was_staged_as_it_was(shop, fix, git):
    tree = shop["cards"]
    git("add", "price.txt", cwd=tree)
    before = git("status", "--porcelain", cwd=tree)
    git("config", "commit.gpgsign", "true", cwd=tree)
    git("config", "gpg.program", "no-such-program", cwd=tree)

    with pytest.raises(worktrees.NotFixed):
        fix(tree, files="commit")

    assert git("status", "--porcelain", cwd=tree) == before


def test_adding_files_runs_no_hook_either(shop, fix, monkeypatch):
    """git has one for whenever what's staged changes."""
    seen, really = [], worktrees._ask

    def ask(folder, *args, **more):
        seen.append(args)
        return really(folder, *args, **more)

    monkeypatch.setattr(worktrees, "_ask", ask)
    fix(shop["cards"], files="commit")

    changing = [args for args in seen if {"add", "commit"} & set(args)]
    assert len(changing) == 2
    assert all(args[0] == "-c" and args[1].startswith("core.hooksPath=") for args in changing)


def test_a_commit_that_was_made_all_the_same_is_not_half_undone(shop, fix, git, monkeypatch):
    """Such as when git takes too long afterwards."""
    tree, really = shop["cards"], worktrees._ask

    def ask(folder, *args, **more):
        done = really(folder, *args, **more)
        if "commit" in args:
            raise AeError("git took too long.")
        return done

    monkeypatch.setattr(worktrees, "_ask", ask)
    with pytest.raises(worktrees.NotFixed, match="took too long"):
        fix(tree, files="commit")

    assert git("status", "--porcelain", cwd=tree) == ""
    assert git("show", "cards:price.txt", cwd=tree) == "1"


def test_without_a_name_git_asks_for_one_before_anything_is_changed(shop, dev, nameless, git):
    here = tidy_up().choose("Ask a lead dev about all 4")

    press(here.to("cards"), "f")

    assert "What's your name?" in here.text
    here.write("Robin Finch").write("robin@users.noreply.github.com")
    assert "Committed the 2 files to the branch cards." in here.panel.message
    assert git("log", "-1", "--format=%an", "cards", cwd=shop["cards"]) == "Robin Finch"


def _new_env(tree, git):
    (tree / ".gitignore").write_text("", encoding="utf-8")
    (tree / ".env").write_text("KEY=1\n", encoding="utf-8")


def _new_key(tree, git):
    (tree / "server.KEY").write_text("x", encoding="utf-8")


def _detached(tree, git):
    git("switch", "--detach", cwd=tree)


def _merging(tree, git):
    (tree / git("rev-parse", "--git-path", "MERGE_HEAD", cwd=tree)).write_text(
        git("rev-parse", "HEAD", cwd=tree), encoding="utf-8")


def _shared(tree, git):
    git("switch", "-c", "develop", cwd=tree)


@pytest.mark.parametrize("spoil", [_new_env, _new_key, _detached, _merging, _shared])
def test_ae_does_not_suggest_a_commit_that_it_should_not_make(shop, dev, git, spoil):
    spoil(shop["cards"], git)
    dev.answers = dict.fromkeys(
        ["cards", "develop", "(none is checked out)"], {"says": "fix", "files": "commit"})
    here = press(tidy_up((100, 40)).to("cards" if spoil not in (_shared,) else "develop"), "a")

    assert "your call: ae can't fix this one" in here.text
    assert "ae can't commit them: " in "".join(dev.facts.values())


def test_a_fix_for_two_things_does_both(imports, dev, git):
    (imports / "notes.txt").write_text("x", encoding="utf-8")
    dev.answers["18-import"] = {**COPY, "files": "commit"}
    here = tidy_up((100, 30)).choose("Ask a lead dev about it").to("18-import")
    assert "fix: copy .env.local to recipe-box and commit its new file" in here.text
    assert ("f copies .env.local to recipe-box and commits its new file: no push, no commit checks."
            ) in here.text

    press(here, "f")

    assert "It can go now, and is ticked." in here.panel.message
    assert (imports.with_name("recipe-box") / ".env.local").exists()
    assert git("show", "18-import:notes.txt", cwd=imports) == "x"


def test_files_let_go_stay_until_the_folder_goes_and_only_those(shop, dev):
    here = tidy_up().choose("Ask a lead dev about all 4").to("dark")
    press(here, "f")
    assert here.panel.message == ("Its new file goes when you delete the folder. "
                                  "It can go now, and is ticked.")
    assert (shop["dark"] / "screen.txt").exists()
    here.to("dark").panel.move(0)
    assert "d deletes the folder with its new file, and keeps the branch." in here.text
    (shop["dark"] / "more.txt").write_text("x", encoding="utf-8")

    press(here, "d")

    assert shop["dark"].exists() and "it has changed since you looked" in flat(here)
    here.panel.move(0)
    assert "! 2 files not committed" in here.text


@pytest.mark.parametrize("size", [(80, 20), (80, 24), (120, 40)])
def test_nothing_is_wider_or_higher_than_the_window(shop, dev, size):
    here = tidy_up(size)
    for step in ("Ask a lead dev about all 4", "Fix the 3"):
        here.choose(step)
        for _ in range(9):
            assert max(map(width, here.lines())) <= size[0] - 1 and len(here.lines()) <= size[1]
            here.panel.move(1)


@pytest.mark.parametrize("asked", [False, True])
def test_a_list_that_just_fits_does_not_scroll(new_repo, new_tree, github, dev, asked):
    repo = new_repo("shop")
    for number in range(13):  # with a heading, three choices and what's around it, that's 20 or 21
        new_tree(repo, f"{number}-x")
    here = tidy_up((80, 21 + asked))
    if asked:
        press(here, "a")
        here.panel.move(0)

    assert "more below" not in here.text and "Back" in here.text


def test_from_the_page_that_d_shows_files_can_be_committed_first(shop, dev, git):
    here = press(tidy_up().choose("Ask a lead dev about all 4").to("cards"), "d")
    assert "The repo's own commit checks don't run." in flat(here.to("Commit the 2 files"))

    here.choose("Commit the 2 files, then delete the folder")

    assert here.panel.message == "Deleted shop cards. Its branch is kept, with 2 commits."
    assert not shop["cards"].exists()
    assert git("show", "cards:price.txt", cwd=shop["done"].with_name("shop")) == "1"


def test_a_branch_in_two_folders_is_not_promised_to_go(new_repo, new_tree, squash, git):
    """git keeps it for the other one. The line at the bottom said that it goes."""
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 7)
    git("worktree", "add", "--force", str(repo.with_name("shop-again")), "fix", cwd=repo)

    here = tidy_up((100, 30)).to("fix")

    assert "keeps the branch, as another folder has it too." in here.text
    press(here, "d")
    assert "Its branch is kept" in here.panel.message and "fix" in branches(git, repo)


# What comes up while ae is at it


@pytest.fixture
def meanwhile(monkeypatch):
    """Something happens just after ae's fix, before it has looked again."""

    def run(happen):
        really = worktrees.put_right

        def put_right(found, fix):
            looks = worktrees.look_again
            monkeypatch.setattr(worktrees, "look_again", lambda found: (happen(), looks(found))[1])
            try:
                return really(found, fix)
            finally:
                monkeypatch.setattr(worktrees, "look_again", looks)

        monkeypatch.setattr(worktrees, "put_right", put_right)

    return run


@pytest.mark.parametrize("name, answer", [
    ("dark", {}),  # let go of its file
    ("cards", {}),  # commit
    ("units", {}),  # keep its .env
    ("cards", {"files": "commit", "env": "let go"}),
    ("units", {"files": "let go", "env": "keep"}),
])
@pytest.mark.parametrize("key", ["f", "d"])
def test_a_file_saved_during_a_fix_is_never_deleted_unasked(shop, dev, meanwhile, name, answer, key):
    tree = shop[name]
    if "env" in answer and name == "cards":
        (tree / ".env.local").write_text("KEY=1\n", encoding="utf-8")
    if "files" in answer and name == "units":
        (tree / "old.txt").write_text("x", encoding="utf-8")
    dev.answers[name] = {**dev.answers[name], **answer}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to(name)
    meanwhile(lambda: (tree / "precious.txt").write_text("x", encoding="utf-8"))

    if key == "d" and name != "dark":
        press(here, "d")
        here.to(", then delete the folder").panel.enter()
    else:
        press(here, "f")

    assert (tree / "precious.txt").exists()
    assert f"shop {name} changed while ae was fixing it." in here.panel.message
    here.panel.move(0)
    row = next(row for row in here.rows() if f" {name} " in row)
    assert row.startswith("[ ]") and "not committed" in row
    press(here.to(name), "d")
    assert "precious.txt, new" in here.text


def test_two_with_the_same_env_file_can_both_go_after_one_fix(new_repo, new_tree, dev):
    repo = new_repo("shop")
    for name in ("one", "two"):
        (new_tree(repo, name) / ".env.local").write_text("KEY=1\n", encoding="utf-8")
        dev.answers[name] = COPY
    here = tidy_up().choose("Ask a lead dev about all 2", "Fix the 2", "Do all 2")

    assert here.panel.message == "Fixed 2. They can go now, and are ticked."
    assert flat(here).count("[x]") == 2 and "can go: nothing is in the way now" in here.text


# What it's kept from


@pytest.mark.parametrize("name", [
    ".envs/.production/.postgres", ".env/live", "app/.ENV.d/live", "keys/server.pem", "Secrets/a.txt"])
def test_a_file_in_a_folder_for_secrets_is_one_too(shop, dev, git, name):
    tree = shop["cards"]
    (tree / name).parent.mkdir(parents=True)
    (tree / name).write_text("PASSWORD=hush7\n", encoding="utf-8")
    git("add", "-f", name, cwd=tree)
    dev.answers["cards"] = {"says": "fix", "files": "commit"}
    assert worktrees.holds_secrets(name)

    here = press(tidy_up((120, 40)).to("cards"), "a")
    assert "your call: ae can't fix this one" in here.text  # it isn't committed yet

    git("commit", "-m", "Oops", cwd=tree)
    press(here, "a")
    assert "hush7" not in dev.facts["cards"] and "price.txt" in dev.facts["cards"]


def test_a_change_in_an_env_file_that_git_follows_is_not_committed(shop, dev, git):
    tree = shop["cards"]
    (tree / ".env").write_text("KEY=1\n", encoding="utf-8")
    git("add", "-f", ".env", cwd=tree)
    git("commit", "-m", "Oops", cwd=tree)
    (tree / ".env").write_text("KEY=hush8\n", encoding="utf-8")

    here = press(tidy_up().to("cards"), "a")

    assert "your call: ae can't fix this one" in here.text
    assert "ae can't commit them: .env may hold secrets" in dev.facts["cards"]
    (tree / ".env").unlink()  # taking it out puts no secret in
    assert "fix: commit its 3 files" in press(here, "a").text


def test_without_github_it_does_not_say_that_one_can_go(new_repo, new_tree, squash, github, dev):
    squash(new_tree(new_repo("shop"), "fix", pushed=True), 41)
    github.is_out_of_reach()
    dev.answers["fix"] = {"says": "can go", "why": "merged in #41"}

    here = tidy_up().choose("Ask a lead dev about it").to("fix")

    assert "[ ] shop  fix  your call: can't tell if it's merged" in here.text
    assert 'Lead dev: "Only GitHub can say whether it\'s merged. Look again later."' in here.text
    github.is_back()
    here.choose("Look again")
    assert "Ask a lead dev about it" in here.text  # it can tell now


def test_one_that_ae_cannot_tell_is_merged_is_never_ticked(new_repo, new_tree, dev):
    save_project("shop", replace(LOCAL, local_main="main"))
    new_tree(new_repo("shop"), "fix", pushed=True)
    dev.answers["fix"] = {"says": "can go", "why": "redone since"}

    here = tidy_up().choose("Ask a lead dev about it")

    assert "[ ] shop  fix  can go: redone since" in here.text
    assert "It found none that can go as they are." in flat(here)


def test_what_was_left_to_read_by_a_panel_that_was_closed_is_gone(imports, dev):
    left = settings.data_dir() / "lead-dev" / "ae" / "abc123.txt"
    left.parent.mkdir(parents=True)
    left.write_text("a diff", encoding="utf-8")

    tidy_up().choose("Ask a lead dev about it")

    assert not left.exists()


@pytest.mark.parametrize("long", ["Only the {id} page.", "It ends with }.", 'It says {"a": 1}.'])
def test_an_answer_may_have_brackets_in_its_text(imports, dev, long):
    dev.answers["18-import"] = {**COPY, "long": long}
    assert f'Lead dev: "{long}"' in tidy_up().choose("Ask a lead dev about it").to("18-import").text


# From the second review


def test_a_commit_runs_no_hook_from_gits_settings_either(shop, fix, git, home, monkeypatch):
    """git runs those since 2.54, also with another hooks folder. An older one runs none anyway."""
    tree, ran, seen, really = shop["cards"], home / "ran.txt", [], worktrees._ask
    for name, event in (("share.it", "post-commit"), ("Check", "pre-commit"), ("x", "post-index-change")):
        git("config", f"hook.{name}.event", event, cwd=tree)
        git("config", f"hook.{name}.command", f'echo {name} >> "{ran.as_posix()}"', cwd=tree)

    def ask(folder, *args, **more):
        seen.append(args)
        return really(folder, *args, **more)

    monkeypatch.setattr(worktrees, "_ask", ask)
    fix(tree, "commit")

    assert not ran.exists()
    assert git("status", "--porcelain", cwd=tree) == ""
    changing = [args for args in seen if "add" in args or "commit" in args]
    assert len(changing) == 2
    for args in changing:
        for name in ("share.it", "Check", "x"):
            assert f"hook.{name}.enabled=false" in args


def test_a_hook_that_cannot_be_switched_off_stops_the_commit(shop, fix, git):
    """git takes what's before the first = for the setting's name."""
    tree = shop["cards"]
    git("config", "hook.a=b.event", "post-commit", cwd=tree)
    git("config", "hook.a=b.command", "true", cwd=tree)
    before = git("rev-parse", "HEAD", cwd=tree)

    with pytest.raises(AeError, match="switch off"):
        fix(tree, "commit")

    assert git("rev-parse", "HEAD", cwd=tree) == before


@pytest.mark.parametrize("name", [
    "service_account.json", "gcp-service-account.json", "client_secret_123.apps.json",
    "app.env.local", "prod.env.bak", "aws-credentials.csv", "credentials-live.yml",
    "app-secrets.yaml", "sam_accessKeys.csv", "rootkey.csv", "deploy_rsa", "office.ovpn",
    ".vault_pass", ".my.cnf", ".s3cfg"])
def test_other_usual_names_of_secret_files_are_known(name):
    assert worktrees.holds_secrets(name) and worktrees.holds_secrets(f"config/{name.upper()}")


@pytest.mark.parametrize("name", [
    "price.txt", "src/environment.ts", "src/env.py", "keys.md", "accounts.json", "secretary.txt",
    "src/service.py", "package.json", "vite-env.d.ts"])
def test_ordinary_files_are_not_taken_for_secrets(name):
    assert not worktrees.holds_secrets(name)


def test_without_github_a_fix_does_not_make_it_can_go(new_repo, new_tree, github, dev):
    repo = new_repo("shop")
    for name in ("one", "two"):
        (new_tree(repo, name, pushed=True) / ".env.local").write_text("KEY=1\n", encoding="utf-8")
        dev.answers[name] = COPY
    github.is_out_of_reach()
    here = tidy_up().choose("Ask a lead dev about all 2", "Fix the 2", "Do all 2")

    assert here.panel.message == (
        "Fixed 2. ae can't tell if they're merged, and didn't tick them.")
    assert "[x]" not in here.text and "can go" not in under(here, "Can't tell")
    assert flat(here).count("your call: can't tell if it's merged") == 2


def test_without_github_one_that_is_fixed_by_itself_says_so_too(new_repo, new_tree, github, dev):
    tree = new_tree(new_repo("shop"), "one", pushed=True)
    (tree / ".env.local").write_text("KEY=1\n", encoding="utf-8")
    dev.answers["one"] = COPY
    github.is_out_of_reach()

    here = press(tidy_up().choose("Ask a lead dev about it").to("one"), "f")

    assert here.panel.message == (
        "Copied .env.local to shop. ae can't tell if it's merged, and didn't tick it.")
    press(here.to("one"), "d")
    assert not tree.exists()  # nothing was in the way


def test_a_branch_that_two_worktrees_have_is_not_committed_to(shop, dev, git):
    """The other one would then show what was committed as deleted."""
    tree = shop["cards"]
    git("worktree", "add", "--force", tree.with_name("again"), "cards", cwd=tree)
    dev.answers["cards"] = {"says": "fix", "files": "commit"}

    here = press(tidy_up((120, 40)).to("shop  cards"), "a")

    assert "your call: ae can't fix this one" in here.text
    assert "another worktree has cards too" in dev.facts["cards"]


def test_one_that_was_deleted_by_hand_is_not_said_to_be_there(imports, dev):
    dev.answers["18-import"] = COPY
    here = tidy_up().choose("Ask a lead dev about it").to("18-import")
    worktrees.shutil.rmtree(imports)

    press(here, "f")

    assert "Couldn't copy .env.local" in here.panel.message
    assert "Nothing was lost" not in here.panel.message
    assert "try again" not in here.panel.message


def test_what_was_done_is_said_too_if_it_changed_meanwhile(shop, dev, meanwhile):
    tree = shop["cards"]
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("cards")
    meanwhile(lambda: (tree / "late.txt").write_text("x", encoding="utf-8"))

    press(here, "f")

    assert here.panel.message == (
        "Committed the 2 files to the branch cards. But shop cards changed while ae was fixing "
        "it. Nothing was lost: it's still in shop cards.")


def test_two_with_env_files_that_differ_can_both_be_kept(new_repo, new_tree, dev):
    """The second one can't have the name any more, so ae first says what it would be called."""
    repo = new_repo("shop")
    for name in ("one", "two"):
        (new_tree(repo, name) / ".env.local").write_text(f"KEY={name}\n", encoding="utf-8")
        dev.answers[name] = COPY
    here = tidy_up().choose("Ask a lead dev about all 2", "Fix the 2", "Do all 2")

    assert "Fixed 1. It can go now, and is ticked." in here.panel.message
    assert "Couldn't copy .env.local: shop has another one now." in here.panel.message
    assert "You can try again." in here.panel.message
    assert "! fix: keep its .env.local beside shop's" in here.text
    here.to("fix: keep its")
    press(here, "f")
    kept = sorted(file.name for file in repo.glob(".env.local*"))
    assert len(kept) == 2 and kept[1].startswith(".env.local.from-")
    assert {(repo / one).read_text(encoding="utf-8") for one in kept} == {"KEY=one\n", "KEY=two\n"}


# From the last review


@pytest.mark.parametrize("env", ["let go", "keep"])
def test_advice_on_an_env_file_is_dropped_if_the_main_folders_own_has_gone(shop, dev, env):
    """It was given because there was another one. Now this is the only one."""
    main = shop["units"].with_name("shop") / ".env"
    dev.answers["units"] = {**dev.answers["units"], "env": env}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("units")
    main.unlink()

    press(here, "f")

    assert "has another one now" not in here.panel.message and "try again" not in here.panel.message
    assert "fix:" not in next(row for row in here.rows() if " units " in row)
    press(here.to("units"), "d")
    assert (shop["units"] / ".env").exists() and "would be lost" in flat(here)


def test_one_that_was_deleted_by_hand_does_not_stop_the_other_fixes(shop, dev):
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4", "Fix the 3")
    worktrees.shutil.rmtree(shop["cards"])

    here.choose("Do all 3")

    assert "Fixed 2." in here.panel.message and "Couldn't commit the 2 files" in here.panel.message
    assert "Errno" not in here.panel.message and "Something went wrong" not in here.panel.message


def test_a_hook_without_a_name_does_not_run_either(shop, fix, home):
    tree, ran = shop["cards"], home / "ran.txt"
    config = tree.with_name("shop") / ".git" / "config"
    with config.open("a", encoding="utf-8") as file:
        file.write(f'[hook ""]\n\tevent = post-commit\n\tcommand = echo x >> \\"{ran.as_posix()}\\"\n'
                   "[hook]\n\tjobs = 2\n")

    off = worktrees._without_hooks(tree, tree)
    assert "hook..enabled=false" in off and not any("jobs" in one for one in off)
    fix(tree, "commit")

    assert not ran.exists()


def test_a_hook_whose_name_ae_cannot_read_stops_the_commit(shop, fix, git):
    tree = shop["cards"]
    with (tree.with_name("shop") / ".git" / "config").open("ab") as file:
        file.write(b'[hook "caf\xe9"]\n\tevent = post-commit\n\tcommand = true\n')
    before = git("rev-parse", "HEAD", cwd=tree)

    with pytest.raises(AeError, match="switch off"):
        fix(tree, "commit")

    assert git("rev-parse", "HEAD", cwd=tree) == before


def test_a_second_worktree_of_the_branch_made_since_stops_the_commit(shop, dev, git):
    tree = shop["cards"]
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("cards")
    before = git("rev-parse", "HEAD", cwd=tree)
    git("worktree", "add", "--force", tree.with_name("again"), "cards", cwd=tree)

    press(here, "f")

    assert "another worktree has cards too" in here.panel.message
    assert git("rev-parse", "HEAD", cwd=tree) == before


@pytest.mark.parametrize("name", [
    "myapp-firebase-adminsdk-x1.json", "client-secret.json", "credential.json", "deploy_ed25519"])
def test_more_usual_names_of_secret_files_are_known(name):
    assert worktrees.holds_secrets(name)


# When the main folder's own .env changes after the advice


@pytest.mark.parametrize("env", ["let go", "keep"])
@pytest.mark.parametrize("whose", ["shop", "units"])
def test_advice_on_an_env_file_is_dropped_if_either_has_changed(shop, dev, env, whose):
    file = shop["units"].with_name("shop") / ".env" if whose == "shop" else shop["units"] / ".env"
    dev.answers["units"] = {**dev.answers["units"], "env": env}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("units")
    file.write_text("SAME=1\n", encoding="utf-8")

    press(here, "f")

    assert "It has changed since you looked" in here.panel.message.replace(": it", ": It")
    assert "has another one now" not in here.panel.message and "try again" not in here.panel.message
    assert "fix:" not in next(row for row in here.rows() if " units " in row)
    assert not list(shop["units"].with_name("shop").glob(".env.from-*"))
    press(here.to("units"), "d")
    assert (shop["units"] / ".env").exists() and "would be lost" in flat(here)


@pytest.mark.parametrize("look_again", [False, True])
def test_one_let_go_stays_if_the_main_folders_own_changes_before_it_is_deleted(
    shop, dev, look_again
):
    dev.answers["units"] = {**dev.answers["units"], "env": "let go"}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("units")
    press(here, "f")
    assert "can go" in next(row for row in here.rows() if " units " in row)
    (shop["units"].with_name("shop") / ".env").write_text("SAME=1\n", encoding="utf-8")
    if look_again:
        here.panel.escape()
        here.choose("Tidy up")
        assert "can go" not in next(row for row in here.rows() if " units " in row)

    press(here.to("units"), "d")

    assert (shop["units"] / ".env").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
def test_a_change_behind_a_link_counts_too(shop, dev, home):
    main = shop["units"].with_name("shop") / ".env"
    main.rename(home / "kept.env")
    main.symlink_to(home / "kept.env")
    dev.answers["units"] = {**dev.answers["units"], "env": "let go"}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("units")
    (home / "kept.env").write_text("SAME=1\n", encoding="utf-8")

    press(here, "f")

    row = next(row for row in here.rows() if " units " in row)
    assert "fix:" not in row and "can go" not in row


def test_a_file_in_an_env_folder_is_copied_with_f_like_any_other(imports, dev):
    (imports / ".env.local").unlink()
    repo = imports.with_name("recipe-box")
    for folder in (imports, repo):
        (folder / ".envs").mkdir()
    (imports / ".envs" / "production").write_text("HUSH=hush\n", encoding="utf-8")
    dev.answers["18-import"] = COPY

    here = press(tidy_up().to("18-import"), "a")
    assert "! fix: copy .envs/production to recipe-box" in here.text
    assert "A .env file: .envs/production, not in recipe-box." in dev.facts["18-import"]
    press(here, "f")

    assert (repo / ".envs" / "production").read_text(encoding="utf-8") == "HUSH=hush\n"
    assert "Copied .envs/production to recipe-box." in here.panel.message
    assert "hush" not in f"{here.text}{dev.facts}".lower()


def test_a_copy_to_a_folder_that_is_not_there_is_not_suggested(imports, dev):
    (imports / ".envs" / ".local").mkdir(parents=True)
    for name in ("production", ".local/django"):
        (imports / ".envs" / name).write_text("KEY=1\n", encoding="utf-8")
    dev.answers["18-import"] = COPY

    here = press(tidy_up().to("18-import"), "a")

    assert "! your call: recipe-box has no folder .envs" in here.text
    facts = dev.facts["18-import"]
    assert "ae can't keep them: recipe-box has no folder .envs." in facts
    assert 'Choices for "env": "let go"' in facts
    press(here, "d")
    assert ("recipe-box has no folder .envs, so ae can't copy that there. To keep it, copy it by "
            "hand.") in flat(here)
    assert ".envs/production, which recipe-box's own folder doesn't have" in here.text


@pytest.mark.parametrize("env", ["let go", "keep"])
def test_no_fix_for_an_env_file_that_cannot_be_compared(shop, dev, env, monkeypatch):
    """Then nobody can say that it isn't needed. d still asks the owner."""
    really = Path.read_bytes

    def read_bytes(path):
        if path.name == ".env":
            raise PermissionError(13, "Permission denied", str(path))
        return really(path)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    dev.answers["units"] = {**dev.answers["units"], "env": env}

    here = press(tidy_up((100, 40)).to("units"), "a")

    assert "your call: ae can't fix this one" in here.text
    assert "ae can't compare them all" in dev.facts["units"]
    assert 'Choices for "env"' not in dev.facts["units"]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows only knows when a file was made")
def test_another_file_with_the_same_size_and_time_counts_as_a_change(shop, dev):
    main = shop["units"].with_name("shop") / ".env"
    dev.answers["units"] = {**dev.answers["units"], "env": "let go"}
    here = tidy_up((100, 40)).choose("Ask a lead dev about all 4").to("units")
    was = main.stat()
    main.write_text("SAME=1\nUPLOADS=hush3\n", encoding="utf-8")
    os.utime(main, ns=(was.st_atime_ns, was.st_mtime_ns))
    assert (main.stat().st_size, main.stat().st_mtime_ns) == (was.st_size, was.st_mtime_ns)

    press(here, "f")

    assert "changed since you looked" in here.panel.message and (shop["units"] / ".env").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
def test_a_copy_of_a_link_to_a_folder_is_not_suggested(imports, dev):
    (imports / ".env.local").unlink()
    (imports.with_name("recipe-box") / ".envs").mkdir()
    (imports / ".envs").mkdir()
    (imports / ".envs" / "current").symlink_to(imports.parent)
    dev.answers["18-import"] = COPY

    here = press(tidy_up().to("18-import"), "a")

    assert "your call: ae can't fix this one" in here.text
    assert "ae can't keep them: .envs/current is a link to a folder." in dev.facts["18-import"]
    assert ".envs/current, a link to a folder" in press(here, "d").text


def test_a_folder_with_very_many_env_files_is_listed_once_and_cut_short(shop, dev, monkeypatch):
    repo, listed, really = shop["units"].with_name("shop"), [], os.listdir
    for folder in (repo, shop["units"]):
        (folder / ".envs").mkdir()
        for number in range(250):
            (folder / ".envs" / f"{number}").write_text(folder.name, encoding="utf-8")

    def listdir(path="."):
        listed.append(Path(path))
        return really(path)

    monkeypatch.setattr(worktrees.os, "listdir", listdir)
    found = next(one for one in worktrees._worktrees_of(repo) if one.folder == shop["units"])
    listed.clear()
    state = worktrees._state(found, worktrees._around(repo))
    assert len(state.env) == 251 and listed.count(repo / ".envs") == 1

    press(tidy_up((100, 40)).to("units"), "a")
    assert dev.facts["units"].count("A .env file:") == 200
    assert "And 51 more .env files." in dev.facts["units"]
