"""`ae task`, `ae review` and `ae finish`, on a project that stays on the laptop unless a test says so."""

import json
import os

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from ae import agents, briefing, owner, process, tools
from ae.errors import AeError
from ae.settings import (
    Choice,
    ProjectSettings,
    Settings,
    ToolSettings,
    load_project,
    save_project,
    save_settings,
)

ENTER = "\r"
LOCAL = ProjectSettings(local_main="main", install_dependencies=False)


@pytest.fixture
def terminal(standin_tool, standin_terminal):
    kinds = {"everyday": Choice("small"), "reviews": Choice("large", "high")}
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings(**kinds)}))
    return standin_terminal


@pytest.fixture
def shop(repo, terminal, home, monkeypatch):
    save_project("shop", LOCAL)
    monkeypatch.chdir(home)
    return repo


@pytest.fixture
def cafe(shop, git):
    """Another project, used after shop."""
    folder = shop.with_name("cafe")
    git("clone", "--quiet", str(shop), str(folder), cwd=shop)
    save_project("cafe", LOCAL)
    for name in ("HEAD", "logs/HEAD"):
        os.utime(shop / ".git" / name, (1000, 1000))
        os.utime(folder / ".git" / name, (2000, 2000))
    return folder


@pytest.fixture
def pressed():
    return []


@pytest.fixture
def types(pressed):
    """What the owner presses during the next `ae`. Before and after it there's no terminal."""
    return lambda *keys: pressed.append("".join(keys))


@pytest.fixture
def ae(ae, pressed, monkeypatch):
    def run(*args):
        if not pressed:
            return ae(*args)
        with monkeypatch.context() as here, create_pipe_input() as keyboard:
            here.setattr(owner, "can_be_asked", lambda: True)
            with create_app_session(input=keyboard, output=DummyOutput()):
                # Ctrl-C at the end, so a test that expects too few questions stops.
                keyboard.send_text(pressed.pop() + "\x03")
                return ae(*args)

    return run


@pytest.fixture
def programs(monkeypatch):
    """Every program `ae` runs."""
    really_run, calls = process._execute, []

    def execute(args, *rest, **options):
        calls.append(args)
        return really_run(args, *rest, **options)

    monkeypatch.setattr(process, "_execute", execute)
    return calls


def _hear(name, event):
    agent = agents.get(name)
    report = tools.get(agent.tool).report(event, {})
    agents.hear(name, agent.run, report, agents.tick())


def _opened(terminal):
    return [opening.agent for opening in terminal.opened.values()]


def _message(terminal):
    (opening,) = terminal.opened.values()
    return opening.launch.command[-1]


@pytest.mark.parametrize("command", ["old", "work", "ctx", "clean"])
def test_the_old_commands_are_gone(ae, command):
    assert ae(command).exit_code == 2


# Quick task


def test_task_asks_nothing_without_a_terminal(ae, shop, terminal, monkeypatch):
    monkeypatch.chdir(shop)

    result = ae("task", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert "the owner will tell you what to do" in _message(terminal)
    (opening,) = terminal.opened.values()
    assert opening.launch.command[3:5] == ("--model", "small")


def test_a_task_needs_no_skill(ae, shop, terminal, standin_tool):
    """There's no lead, and it's told all it needs."""
    standin_tool.skill_folder = standin_tool.skill_folder / "nowhere"

    assert ae("task", "fix-login", "--project", "shop").exit_code == 0


@pytest.mark.parametrize("name", ["lead", "Lead", "-x", "a:b", "", "main"])
def test_a_name_that_cannot_be_used_leaves_nothing_behind(ae, shop, terminal, name):
    before = sorted(shop.parent.iterdir())

    result = ae("task", "--project", "shop", "--", name)

    assert result.exit_code == 1
    assert terminal.opened == {}
    assert sorted(shop.parent.iterdir()) == before


def test_a_task_outside_a_project_is_refused(ae, shop, terminal):
    result = ae("task", "fix-login")

    assert result.exit_code == 1
    assert "project" in result.stderr


def test_a_new_project_is_asked_its_questions_before_a_task(
    ae, repo, terminal, types, gh, home, monkeypatch
):
    """Or work that must stay here could be taken from origin."""
    gh.when("--version", code=1)
    monkeypatch.chdir(home)
    types(ENTER * 5, "Do it", ENTER)

    result = ae("task", "fix-login", "--project", "shop")

    assert result.exit_code == 0, result.stderr
    assert load_project("shop").local_main == "main"
    assert "Push nothing" in _message(terminal)


def test_an_agent_cannot_answer_a_new_projects_questions(ae, repo, terminal):
    result = ae("task", "fix-login", "--project", "shop")

    assert result.exit_code == 1
    assert "Only the owner" in result.stderr
    assert not repo.with_name("shop-fix-login").exists()


def test_what_a_quick_task_is_told(home):
    save_project("shop", ProjectSettings(check_command="npm test"))
    said = briefing.quick_task("shop", "fix-login", "Mend\nthe door")
    assert "`npm test`" in said and "only when the owner asks" in said
    assert said.endswith("The task: Mend the door")

    save_project("shop", LOCAL)
    said = briefing.quick_task("shop", "fix-login")
    assert "Push nothing" in said and "not as a squash" in said
    assert "pull request" not in said


# Finishing


@pytest.fixture
def make_task(ae, shop, git):
    """A task whose agent has finished its turn. Its work is on main if `merged`."""

    def run(name, merged=True):
        assert ae("task", name, "--project", "shop").exit_code == 0
        folder = shop.with_name(f"shop-{name}")
        (folder / f"{name}.txt").write_text("x\n", encoding="utf-8")
        git("add", ".", cwd=folder)
        git("commit", "-m", name, cwd=folder)
        if merged:
            git("merge", "--no-ff", "--no-edit", name, cwd=shop)
        _hear(f"shop-{name}", "finished")
        return folder

    return run


@pytest.mark.parametrize("where", ["shop", ""])
def test_finish_takes_the_name_that_lists_show(ae, make_task, shop, home, monkeypatch, where):
    one = make_task("one")
    monkeypatch.chdir(shop if where else home)

    result = ae("finish", "shop-one")

    assert result.exit_code == 0, result.stderr
    assert not one.exists()


def test_a_name_that_fits_two_worktrees_is_refused(ae, make_task, shop, terminal, monkeypatch):
    """Finishing closes an agent, so it mustn't be another one than was meant."""
    one, longer = make_task("one"), make_task("shop-one")
    monkeypatch.chdir(shop)

    result = ae("finish", "shop-one")

    assert result.exit_code == 1
    assert "shop-shop-one" in result.stderr
    assert one.is_dir() and longer.is_dir() and len(terminal.opened) == 2
    assert ae("finish", "shop-shop-one").exit_code == 0
    assert one.is_dir() and not longer.exists()


def test_nor_is_one_taken_from_another_project(ae, make_task, shop, cafe, terminal):
    make_task("fix")
    ae("task", "shop-fix", "--project", "cafe")

    result = ae("finish", "shop-fix")

    assert result.exit_code == 1
    assert "cafe-shop-fix" in result.stderr
    assert sorted(_opened(terminal)) == ["cafe-shop-fix", "shop-fix"]


# With an origin


@pytest.fixture
def shared(shop, home, git, gh, monkeypatch):
    """shop with an `origin` that has pull request 45, from a colleague."""
    origin = home / "origin.git"
    git("init", "--bare", "-b", "main", str(origin), cwd=home)
    git("remote", "add", "origin", str(origin), cwd=shop)
    git("push", "-u", "origin", "main", cwd=shop)
    git("switch", "-c", "theirs", cwd=shop)
    git("commit", "--allow-empty", "-m", "Theirs", cwd=shop)
    commit = git("rev-parse", "HEAD", cwd=shop)
    git("push", "origin", "HEAD:refs/pull/45/head", cwd=shop)
    git("switch", "main", cwd=shop)
    git("branch", "-D", "theirs", cwd=shop)
    save_project("shop", ProjectSettings(install_dependencies=False))
    answer = json.dumps({"headRefOid": commit, "baseRefName": "main"})
    gh.when("pr", "view", "45", stdout=answer)
    monkeypatch.chdir(shop)
    return commit


# Reviewing a pull request


def test_review_opens_an_agent_that_has_the_pull_requests_commits(ae, shared, shop, terminal, git):
    result = ae("review", "45")

    assert result.exit_code == 0, result.stderr
    (opening,) = terminal.opened.values()
    folder = shop.with_name("shop-pr-45")
    assert (opening.agent, opening.launch.folder) == ("shop-pr-45", folder)
    message = opening.launch.command[-1]
    # On its own, --comments leaves out the description.
    assert "`gh pr view 45`, and again with `--comments`" in message
    assert f"`git diff origin/main...{shared}`" in message
    git("switch", "--detach", shared, cwd=folder)
    assert opening.launch.command[3:7] == ("--model", "large", "--effort", "high")
    assert agents.get("shop-pr-45").role == "reviewer"


def test_a_finished_review_can_be_tidied_up_though_the_pull_request_is_open(
    ae, shared, shop, terminal
):
    ae("review", "45")

    result = ae("finish", "pr-45")

    assert result.exit_code == 0, result.stderr
    assert not shop.with_name("shop-pr-45").exists()


def test_a_pull_request_that_is_not_there_leaves_nothing_behind(ae, shared, shop, terminal, gh):
    gh.when("pr", "view", "46", code=1, stderr="no pull requests found")

    result = ae("review", "46")

    assert result.exit_code == 1
    assert "no pull requests found" in result.stderr
    assert not shop.with_name("shop-pr-46").exists()
    assert terminal.opened == {}


def test_review_without_gh_says_what_it_needs(ae, shared, terminal, monkeypatch):
    really_run = process._execute

    def execute(args, *rest):
        if args[0] == "gh":
            raise AeError("gh isn't installed, or isn't on the PATH.")
        return really_run(args, *rest)

    monkeypatch.setattr(process, "_execute", execute)

    result = ae("review", "45")

    assert result.exit_code == 1
    assert "gh isn't installed" in result.stderr and "cli.github.com" in result.stderr


def test_a_project_that_stays_here_has_no_pull_requests(ae, shop, terminal, programs, monkeypatch):
    monkeypatch.chdir(shop)

    result = ae("review", "45")

    assert result.exit_code == 1
    assert "stays on this laptop" in result.stderr
    assert not {"gh", "fetch", "ls-remote"} & {word for args in programs for word in args[:2]}
