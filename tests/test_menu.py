"""The menu, `ae task` and `ae review`, on a project that stays on the laptop unless a test says so."""

import json
import os

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from ae import agents, briefing, owner, process, tools
from ae.commands import menu, setup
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
from ae.status import STOPPED

DOWN, ENTER, SPACE = "\x1b[B", "\r", " "
START, TASK, RUNNING, TIDY, SETUP = (DOWN * steps + ENTER for steps in range(5))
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


# The menu itself


def test_without_a_terminal_it_shows_the_help(ae, shop):
    result = ae()

    assert result.exit_code == 0
    assert "Usage:" in result.stdout


def test_an_agent_gets_the_help_even_with_a_terminal(ae, shop, monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.setattr(owner.sys, "stdin", Tty())
    monkeypatch.setattr(owner.sys, "stdout", Tty())
    monkeypatch.setenv("AE_AGENT", "shop-fix-login")
    monkeypatch.setattr(menu.projects, "pick", lambda *_: pytest.fail("It asked"))

    assert "Usage:" in ae().stdout


def test_the_first_time_it_opens_setup_instead(ae, types, monkeypatch):
    opened = []
    monkeypatch.setattr(setup, "setup", lambda *args: opened.append(args))
    types()

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert opened == [(None, False)]


def test_setup_can_be_opened_again(ae, shop, types, monkeypatch):
    opened = []
    monkeypatch.setattr(setup, "setup", lambda *args: opened.append(args))
    types(SETUP)

    assert ae().exit_code == 0
    assert opened == [(None, False)]


def test_a_refusal_in_the_menu_is_explained(ae, terminal, types):
    types(START)

    result = ae()

    assert result.exit_code == 1
    assert "There's no repo in" in result.stderr


def test_leaving_the_menu_opens_nothing(ae, shop, terminal, types):
    types()

    assert ae().exit_code
    assert terminal.opened == {}


def test_the_pointer_is_in_the_font_of_a_classic_windows_console():
    """Seen on Windows: a mark that isn't is drawn as a box. Its old alphabet is in the font."""
    assert owner.POINTER.encode("cp437")


@pytest.mark.parametrize("command", ["old", "work", "ctx", "clean"])
def test_the_old_commands_are_gone(ae, command):
    assert ae(command).exit_code == 2


# Start work


def test_start_work_opens_the_lead_of_the_project_used_last(ae, cafe, terminal, types):
    types(START, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert _opened(terminal) == ["cafe-lead"]


def test_worktrees_and_other_folders_are_not_projects(ae, cafe):
    ae("task", "fix-login", "--project", "cafe")
    (cafe.parent / "notes").mkdir()

    assert menu._projects() == ["cafe", "shop"]


def test_work_in_a_worktree_counts_as_using_the_project(ae, cafe):
    assert menu._projects() == ["cafe", "shop"]

    ae("task", "fix-login", "--project", "shop")

    assert menu._projects() == ["shop", "cafe"]


# Quick task


def test_quick_task_from_the_menu(ae, shop, terminal, types, git):
    types(TASK, ENTER, "tidy the header", ENTER, "Make it blue.", ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    (opening,) = terminal.opened.values()
    folder = shop.with_name("shop-tidy-the-header")
    assert (opening.agent, opening.launch.folder) == ("shop-tidy-the-header", folder)
    assert git("branch", "--show-current", cwd=folder) == "tidy-the-header"
    assert opening.launch.command[-1] == briefing.quick_task(
        "shop", "tidy-the-header", "Make it blue."
    )
    assert terminal.opened[terminal.focused] is opening
    assert agents.get("shop-tidy-the-header").role == "task"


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


# What's running


def test_whats_running_goes_to_an_agent(ae, shop, terminal, types):
    ae("task", "one", "--project", "shop")
    ae("task", "two", "--project", "shop")
    types(RUNNING, DOWN, ENTER, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert terminal.opened[terminal.focused].agent == "shop-two"


def test_whats_running_closes_an_agent_and_leaves_its_folder(ae, shop, terminal, types):
    ae("task", "one", "--project", "shop")
    types(RUNNING, ENTER, DOWN, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert terminal.opened == {}
    assert shop.with_name("shop-one").is_dir()


def test_one_that_needs_the_owner_comes_first(ae, shop, terminal, types):
    ae("task", "one", "--project", "shop")
    ae("task", "two", "--project", "shop")
    _hear("shop-two", "question")
    types(RUNNING, ENTER, ENTER)

    ae()

    assert terminal.opened[terminal.focused].agent == "shop-two"


def test_stopped_agents_are_not_running(ae, shop, terminal, types):
    ae("task", "one", "--project", "shop")
    terminal.opened.clear()
    types(RUNNING)

    result = ae()

    assert "Nothing is running. These have stopped" in result.stdout
    assert agents.get("shop-one").status == STOPPED
    assert terminal.opened == {}


# Tidy up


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


def test_tidy_up_removes_only_what_is_ticked(ae, make_task, terminal, types):
    one, two = make_task("one"), make_task("two")
    types(TIDY, DOWN, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert one.is_dir() and not two.exists()
    assert _opened(terminal) == ["shop-one"]
    assert [agent.name for agent in agents.everyone()] == ["shop-one"]


def test_nothing_is_ticked_beforehand(ae, make_task, types):
    one = make_task("one")
    types(TIDY, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "nothing was removed" in result.stdout
    assert one.is_dir()


def test_what_is_not_finished_is_not_offered(ae, make_task, shop, types):
    make_task("one", merged=False)
    changed = make_task("two")
    (changed / "notes.txt").write_text("x", encoding="utf-8")
    types(TIDY)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "shop-one: one isn't merged into main" in result.stdout
    assert "shop-two: has uncommitted" in result.stdout
    assert "nothing to tidy up" in result.stdout


def test_one_with_an_env_file_of_its_own_stays(ae, make_task, shop, types):
    (shop / ".git" / "info" / "exclude").write_text(".env\n", encoding="utf-8")
    (make_task("one") / ".env").write_text("KEY=hush\n", encoding="utf-8")
    types(TIDY)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "shop-one: has files that would be lost: .env (not in shop)" in result.stdout
    assert "nothing to tidy up" in result.stdout
    assert "hush" not in result.stdout + result.stderr


@pytest.mark.parametrize("event", ["asked", "question"])
def test_a_busy_agent_is_left_alone(ae, shop, terminal, types, event):
    """One that has only begun has no commits, so git would see nothing to lose."""
    ae("task", "one", "--project", "shop")
    _hear("shop-one", event)
    types(TIDY)

    result = ae()

    assert "shop-one: its agent" in result.stdout
    assert "nothing to tidy up" in result.stdout
    assert _opened(terminal) == ["shop-one"]


def test_an_agent_given_work_while_the_owner_chooses_is_left_alone(
    ae, make_task, terminal, types, monkeypatch
):
    one = make_task("one")
    really_ask = menu.projects.checkbox

    def ask(*args, **options):
        _hear("shop-one", "asked")
        return really_ask(*args, **options)

    monkeypatch.setattr(menu.projects, "checkbox", ask)
    types(TIDY, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 1
    assert "shop-one stays" in result.stderr
    assert one.is_dir() and _opened(terminal) == ["shop-one"]


def test_one_that_cannot_be_removed_does_not_stop_the_next(
    ae, make_task, terminal, types, monkeypatch
):
    one, two = make_task("one"), make_task("two")
    really_close = terminal.close

    def close(window):
        if terminal.opened[window].agent == "shop-one":
            raise AeError("It won't close.")
        really_close(window)

    monkeypatch.setattr(terminal, "close", close)
    types(TIDY, SPACE, DOWN, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 1
    assert "It won't close." in result.stderr
    assert one.is_dir() and not two.exists()


def test_worktrees_ae_did_not_make_are_never_listed(ae, shop, cafe, git, types):
    """The old version's, one somewhere else, and one of a project ae hasn't been used for."""
    old = shop / ".claude" / "worktrees" / "shop-fix"
    git("worktree", "add", str(old), "-b", "worktree-fix", cwd=shop)
    git("worktree", "add", str(shop.with_name("elsewhere")), "-b", "elsewhere", cwd=shop)
    git("worktree", "add", str(shop.with_name("cafe-new")), "-b", "new", cwd=cafe)
    (shop.parent.parent / ".config" / "ae" / "projects" / "cafe.json").unlink()
    types(TIDY)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert result.stdout == "There's nothing to tidy up.\n"
    assert old.is_dir()


def test_nothing_in_the_menu_contacts_a_remote_for_a_project_that_stays_here(
    ae, shop, terminal, git, types, programs, monkeypatch
):
    git("remote", "add", "origin", "https://example.invalid/shop.git", cwd=shop)
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    for keys in (
        (START, ENTER),
        (TASK, ENTER, "one", ENTER, ENTER),
        (RUNNING, ENTER, ENTER),
    ):
        types(*keys)
        ae()
    assert sorted(_opened(terminal)) == ["shop-lead", "shop-one"]
    _hear("shop-one", "finished")
    types(TIDY, SPACE, ENTER)
    ae()

    assert not shop.with_name("shop-one").exists()
    asked = {word for args in programs for word in (args[0], *args[1:2])}
    assert "worktree" in asked  # it was listening
    assert not asked & {"gh", "fetch", "pull", "push", "ls-remote", "remote"}


def test_an_agent_whose_status_is_unknown_is_left_alone(
    ae, shop, terminal, standin_tool, types
):
    """Such as when a policy turns reports off. It may be in the middle of something."""
    standin_tool.reports_allowed = False
    ae("task", "one", "--project", "shop")
    types(TIDY)

    result = ae()

    assert "shop-one: ae can't tell what its agent is doing" in result.stdout
    assert "nothing to tidy up" in result.stdout
    assert _opened(terminal) == ["shop-one"]


def test_a_worktree_without_an_agent_of_aes_is_not_offered(ae, shop, git, types):
    """Made by hand or by another program, and perhaps in use."""
    folder = shop.with_name("shop-mine")
    git("worktree", "add", str(folder), "-b", "mine", cwd=shop)
    types(TIDY)

    result = ae()

    assert "shop-mine: ae has no agent there" in result.stdout
    assert "nothing to tidy up" in result.stdout
    assert folder.is_dir()


@pytest.mark.parametrize("broken", ["settings", "main branch"])
def test_a_project_with_a_problem_does_not_stop_the_others(
    ae, cafe, make_task, home, git, types, broken
):
    make_task("one")
    path = home / ".config" / "ae" / "projects" / "cafe.json"
    if broken == "settings":
        path.write_text("{oops", encoding="utf-8")
    else:
        ae("task", "two", "--project", "cafe")
        save_project("cafe", ProjectSettings(local_main="gone"))
    types(TIDY, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "  cafe: " in result.stdout
    assert not cafe.with_name("shop-one").exists()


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


def test_a_squash_github_cannot_confirm_is_offered_and_asked_about(
    ae, shared, shop, git, gh, terminal, types, monkeypatch
):
    ae("task", "one")
    git("commit", "--allow-empty", "-m", "Mine", cwd=shop.with_name("shop-one"))
    _hear("shop-one", "finished")
    gh.when("pr", "list", code=1, stderr="not signed in")
    asked = []
    monkeypatch.setattr(owner, "confirm", lambda question, answer: asked.append(answer))
    shown, really_ask = [], menu.projects.checkbox

    def ask(*args, choices, **options):
        shown.extend(choice.title for choice in choices)
        return really_ask(*args, choices=choices, **options)

    monkeypatch.setattr(menu.projects, "checkbox", ask)
    types(TIDY, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert asked == ["one"]
    assert shown == ["shop-one   GitHub can't say whether it's merged"]
    assert not shop.with_name("shop-one").exists()


def test_an_agent_that_gets_work_while_the_owner_confirms_is_left_alone(
    ae, shared, shop, git, gh, terminal, types, monkeypatch
):
    ae("task", "one")
    git("commit", "--allow-empty", "-m", "Mine", cwd=shop.with_name("shop-one"))
    _hear("shop-one", "finished")
    gh.when("pr", "list", code=1, stderr="not signed in")
    monkeypatch.setattr(owner, "confirm", lambda *_: _hear("shop-one", "asked"))
    types(TIDY, SPACE, ENTER)

    result = ae()

    assert result.exit_code == 1
    assert "shop-one stays: its agent is working" in result.stderr
    assert shop.with_name("shop-one").is_dir()
    assert _opened(terminal) == ["shop-one"]


def test_a_project_whose_origin_cannot_be_reached_is_explained(ae, shared, shop, git, types):
    ae("task", "one")
    _hear("shop-one", "finished")
    git("remote", "set-url", "origin", str(shop / "gone"), cwd=shop)
    types(TIDY)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "  shop: git fetch failed" in result.stdout
    assert shop.with_name("shop-one").is_dir()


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
