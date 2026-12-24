"""Opening an agent that has stopped: when it gets its last conversation back, and what's said."""

import json

import pytest

from ae import agents, briefing, projects, terminals, tools
from ae.errors import AeError
from ae.settings import (
    Choice,
    ProjectSettings,
    Settings,
    ToolSettings,
    project_notes_path,
    save_project,
    save_settings,
)
from ae.status import STARTING, STOPPED

DOWN, ENTER = "\x1b[B", "\r"
RUNNING = DOWN * 2 + ENTER
KINDS = {
    "everyday": Choice("small"),
    "risky": Choice("large", "high"),
    "reviews": Choice("large"),
}


@pytest.fixture
def terminal(standin_tool, standin_terminal):
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings(**KINDS)}))
    return standin_terminal


@pytest.fixture(autouse=True)
def shop(repo, terminal, monkeypatch):
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    monkeypatch.chdir(repo)
    # The stand-in says nothing by itself, so there's nothing to wait for.
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    return repo


@pytest.fixture
def owner_presses(request):
    """From when it's called, the owner is at the terminal."""
    return lambda *keys: request.getfixturevalue("owner_types")(*keys)


@pytest.fixture
def stopped(ae):
    """Open an agent, let it have a conversation, and close it."""

    def run(*command):
        result = ae(*command)
        assert result.exit_code == 0, result.stderr
        name = f"shop-{command[1]}"
        _hear(name, "started", session="talk-1")
        _hear(name, "asked")
        agents.close(name)
        return name

    return run


def _hear(name, event, **said):
    agent = agents.get(name)
    report = tools.get(agent.tool).report(event, said)
    agents.hear(name, agent.run, report, agents.tick())


def _command(terminal):
    (opening,) = terminal.opened.values()
    return opening.launch.command


def _picked_up(terminal):
    command = _command(terminal)
    return command[command.index("--resume") + 1] if "--resume" in command else ""


# Picking it up


@pytest.mark.parametrize("role", ["developer", "designer"])
def test_an_agent_that_stopped_picks_up_its_conversation(ae, terminal, stopped, role):
    asked = ("open", "login", "--ticket", "12", "--role", role)
    stopped(*asked)

    result = ae(*asked)

    assert result.exit_code == 0, result.stderr
    assert (
        result.stdout
        == "Opened shop-login in Stand-in terminal, and picked up its conversation.\n"
    )
    assert _picked_up(terminal) == "talk-1"
    assert _command(terminal)[-1] == briefing.first_message(
        tools.get("standin"), "shop", role, "12", again=True
    )
    assert agents.get("shop-login").session == "talk-1"


def test_it_is_picked_up_after_the_whole_window_went(ae, terminal, stopped):
    ae("open", "login", "--ticket", "12")
    _hear("shop-login", "started", session="talk-1")
    terminal.opened.clear()

    assert ae("open", "login", "--ticket", "12").exit_code == 0

    assert _picked_up(terminal) == "talk-1"


def test_what_is_not_said_is_as_it_was(ae, terminal, stopped):
    stopped("open", "login", "--ticket", "12", "--role", "designer", "--level", "risky")

    assert ae("open", "login").exit_code == 0

    agent = agents.get("shop-login")
    assert (agent.role, agent.ticket, agent.level) == ("designer", "12", "risky")
    assert _picked_up(terminal) == "talk-1"
    assert "large" in _command(terminal)


def test_the_model_and_effort_are_todays_for_the_level_asked_for(ae, terminal, stopped):
    stopped("open", "login", "--ticket", "12")
    changed = {**KINDS, "risky": Choice("small", "high")}
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings(**changed)}))

    ae("open", "login", "--ticket", "12", "--level", "risky")

    assert _picked_up(terminal) == "talk-1"
    assert _command(terminal)[5:-1] == ("--model", "small", "--effort", "high")


def test_a_quick_task_picks_up_its_conversation(ae, terminal, stopped):
    stopped("task", "login")

    result = ae("task", "login")

    assert result.exit_code == 0, result.stderr
    assert "picked up its conversation" in result.stdout
    assert _picked_up(terminal) == "talk-1"
    assert _command(terminal)[-1] == briefing.quick_task("shop", "login", again=True)


def test_open_knows_a_quick_task(ae, terminal, stopped):
    """Whoever opens it again needn't know how it was opened."""
    stopped("task", "login")

    ae("open", "login")

    assert (_picked_up(terminal), agents.get("shop-login").role) == ("talk-1", "task")


def test_a_ticket_makes_a_developer_of_a_quick_task(ae, terminal, stopped):
    stopped("task", "login")

    result = ae("open", "login", "--ticket", "12")

    assert "quick task" in result.stdout
    agent = agents.get("shop-login")
    assert (_picked_up(terminal), agent.role, agent.ticket) == ("", "developer", "12")


def test_messages_from_while_it_was_stopped_arrive_after_its_first_once_each(
    ae, terminal, stopped
):
    stopped("open", "login", "--ticket", "12")
    for text in ("one", "two"):
        assert "Held" in ae("send", "login", text).stdout

    ae("open", "login")
    window = agents.get("shop-login").window
    _hear("shop-login", "started", session="talk-1")
    agents.deliver("shop-login")
    assert terminal.typed[window] == []  # its first message is still on its way in
    _hear("shop-login", "asked")
    agents.deliver("shop-login")
    agents.deliver("shop-login")

    assert [text.rpartition(" ")[2] for text in terminal.typed[window]] == ["one", "two"]


# Starting afresh


def test_new_starts_a_new_conversation(ae, terminal, stopped):
    stopped("open", "login", "--ticket", "12", "--level", "risky")

    result = ae("open", "login", "--new")

    assert result.stdout == "Opened shop-login in Stand-in terminal, with a new conversation.\n"
    assert _picked_up(terminal) == ""
    assert _command(terminal)[-1] == briefing.first_message(
        tools.get("standin"), "shop", "developer", "12"
    )
    agent = agents.get("shop-login")
    assert (agent.session, agent.ticket, agent.level) == ("", "12", "risky")


def test_new_starts_a_quick_task_afresh_too(ae, terminal, stopped):
    stopped("task", "login")

    assert "with a new conversation" in ae("task", "login", "--new").stdout
    assert _picked_up(terminal) == ""


def test_a_first_opening_says_nothing_of_a_conversation(ae):
    assert ae("open", "login").stdout.endswith("Opened shop-login in Stand-in terminal.\n")


def test_a_reviewer_is_always_new_to_the_work(ae, terminal, stopped):
    asked = ("open", "login-review", "--ticket", "12", "--role", "reviewer")
    stopped(*asked)

    result = ae(*asked)

    assert "a reviewer must be new to the work" in result.stdout
    assert "with a new conversation" in result.stdout
    assert _picked_up(terminal) == ""


@pytest.mark.parametrize(
    "changed, why",
    [
        ({"ticket": "13"}, "about ticket 13"),
        ({"ticket": ""}, "about no ticket"),
        ({"role": "designer"}, "with a designer"),
        ({"role": "reviewer"}, "with a reviewer"),
        ({"tool": "claude"}, "another AI tool"),
        ({"session": ""}, "doesn't know"),
        ({"folder": "/elsewhere"}, "isn't there any more"),
    ],
    ids=["ticket", "no ticket", "role", "reviewer", "tool", "session", "folder"],
)
def test_only_its_own_conversation_is_picked_up(ae, terminal, stopped, changed, why):
    asked = ("open", "login", "--ticket", "12", "--role", "developer")
    name = stopped(*asked)
    with agents.changing(name) as agent:
        for key, value in changed.items():
            setattr(agent, key, value)

    result = ae(*asked)

    assert result.exit_code == 0, result.stderr
    assert why in result.stdout
    assert "with a new conversation" in result.stdout
    assert _picked_up(terminal) == ""


def test_a_worktree_made_again_is_a_new_start(ae, terminal, stopped, shop, git):
    """The conversation is about work that has gone, and maybe about another task."""
    stopped("open", "login", "--ticket", "12", "--role", "designer")
    git("worktree", "remove", str(shop.with_name("shop-login")), cwd=shop)
    git("branch", "-D", "login", cwd=shop)

    result = ae("open", "login")

    assert "isn't there any more" in result.stdout
    agent = agents.get("shop-login")
    assert (_picked_up(terminal), agent.role, agent.ticket) == ("", "developer", "")


@pytest.mark.parametrize("how", ["ae could not open it", "by hand"])
def test_a_worktree_made_again_is_still_a_new_start_the_next_time(
    ae, terminal, stopped, shop, git, monkeypatch, how
):
    """The folder is there again, but it's another worktree."""
    stopped("open", "login", "--ticket", "12", "--role", "designer")
    folder = str(shop.with_name("shop-login"))
    git("worktree", "remove", folder, cwd=shop)
    git("branch", "-D", "login", cwd=shop)

    def fail(opening):
        raise AeError("No room.")

    if how == "by hand":
        git("worktree", "add", "--no-track", "-b", "login", folder, cwd=shop)
    else:
        with monkeypatch.context() as broken:
            broken.setattr(terminal, "open", fail)
            assert ae("open", "login").exit_code == 1

    result = ae("open", "login")

    assert "isn't there any more" in result.stdout
    agent = agents.get("shop-login")
    assert (_picked_up(terminal), agent.role, agent.ticket) == ("", "developer", "")


def test_an_agent_from_before_worktrees_were_told_apart_is_picked_up(ae, terminal, stopped):
    name = stopped("open", "login")
    with agents.changing(name) as agent:
        assert agent.worktree
        agent.worktree = ""

    ae("open", "login")

    assert _picked_up(terminal) == "talk-1"


def test_other_work_in_the_same_worktree_inherits_nothing(ae, terminal, stopped):
    risky = ("--role", "designer", "--level", "risky")
    stopped("open", "login", "--ticket", "12", *risky)
    ae("open", "login", "--ticket", "13")
    agent = agents.get("shop-login")
    assert (agent.role, agent.level) == ("developer", "everyday")

    stopped("open", "search", "--ticket", "12", *risky)
    ae("task", "search")
    assert agents.get("shop-search").level == "everyday"


def test_a_branch_opened_by_name_alone_is_never_for_a_reviewer(ae, stopped):
    """It would change nothing, and whoever opened it would wait."""
    stopped("open", "login", "--ticket", "12", "--role", "reviewer")

    result = ae("open", "login", "--ticket", "12")

    assert "with a reviewer, and this is a developer" in result.stdout
    assert agents.get("shop-login").role == "developer"


def test_a_reviewer_opened_from_the_menu_is_one_again(ae, terminal, stopped, owner_presses):
    stopped("open", "login", "--ticket", "12", "--role", "reviewer")
    owner_presses(RUNNING, ENTER)

    result = ae()

    assert "a reviewer must be new to the work" in result.stdout
    assert (agents.get("shop-login").role, _picked_up(terminal)) == ("reviewer", "")


def test_what_was_opened_while_the_owner_was_asked_is_not_picked_up(
    ae, terminal, stopped, owner_presses, monkeypatch
):
    """Its conversation is another one."""
    stopped("open", "login", "--ticket", "12")
    owner_presses()

    def ask(*args):
        assert ae("open", "login", "--ticket", "13", "--json").exit_code == 0
        _hear("shop-login", "started", session="talk-2")
        agents.close("shop-login")
        return True

    monkeypatch.setattr(projects, "pick", ask)

    result = ae("open", "login")

    assert result.exit_code == 1
    assert "opened again meanwhile" in result.stderr
    assert terminal.opened == {}


def test_in_json_its_status_is_the_latest(ae, stopped, monkeypatch):
    """Seeing whether the conversation is still there can take seconds."""
    stopped("open", "login")
    monkeypatch.setattr(agents, "ended_at_once", lambda name: bool(_hear(name, "started")))

    assert json.loads(ae("open", "login", "--json").stdout)["status"] == "ready"


def test_in_json_it_says_which_and_why(ae, stopped, owner_presses):
    stopped("open", "login", "--ticket", "12")
    owner_presses()  # which a question would take for Ctrl-C

    again = json.loads(ae("open", "login", "--json").stdout)
    agents.close("shop-login")
    other = json.loads(ae("open", "login", "--ticket", "13", "--json").stdout)

    assert again["conversation"] == "picked up"
    assert other["conversation"] == "new"
    assert any("about ticket 12" in note for note in other["notes"])


# Asking the owner


@pytest.mark.parametrize("command", ["open", "task"])
@pytest.mark.parametrize("keys, expected", [((ENTER,), "talk-1"), ((DOWN, ENTER, ENTER), "")])
def test_at_a_terminal_the_owner_is_asked(
    ae, terminal, stopped, owner_presses, command, keys, expected
):
    stopped(command, "login")
    owner_presses(*keys)

    result = ae(command, "login")

    assert result.exit_code == 0, result.stderr
    assert _picked_up(terminal) == expected
    assert ("picked up" if expected else "new conversation") in result.stdout


def test_a_quick_task_started_afresh_can_be_told_what_to_do(
    ae, terminal, stopped, owner_presses
):
    stopped("task", "login")
    owner_presses(DOWN, ENTER, "Make it blue.", ENTER)

    ae("task", "login")

    assert _command(terminal)[-1].endswith("The task: Make it blue.")


def test_leaving_the_question_opens_nothing(ae, terminal, stopped, owner_presses):
    stopped("open", "login")
    owner_presses()

    assert ae("open", "login").exit_code
    assert terminal.opened == {}
    assert agents.get("shop-login").session == "talk-1"


# When it can't


def test_a_conversation_that_has_gone_is_reported(ae, terminal, stopped, monkeypatch):
    """The tool may have deleted it. It then ends as soon as it starts, and takes its tab along."""
    stopped("open", "login", "--ticket", "12")
    ae("send", "login", "hello")
    monkeypatch.setattr(agents, "ENDS_WITHIN", 60)
    really_open = terminal.open

    def open_and_end(opening):
        window = really_open(opening)
        del terminal.opened[window]
        return window

    with monkeypatch.context() as gone:
        gone.setattr(terminal, "open", open_and_end)
        result = ae("open", "login")

    assert result.exit_code == 1
    assert "Opened" not in result.stdout
    assert "couldn't pick up" in result.stderr and "ae open login --new" in result.stderr
    assert agents.get("shop-login").status == STOPPED

    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    assert ae("open", "login", "--new").exit_code == 0
    assert len(agents.get("shop-login").held) == 1  # still waiting for it


def test_one_that_is_open_is_not_opened_or_asked_about(ae, terminal, owner_presses):
    ae("open", "login")
    _hear("shop-login", "started", session="talk-1")
    owner_presses()  # which a question would take for Ctrl-C

    result = ae("open", "login")

    assert result.exit_code == 1
    assert "ae focus shop-login" in result.stderr
    assert len(terminal.opened) == 1


@pytest.mark.parametrize("options", [(), ("--new",)])
def test_one_that_may_still_be_open_is_not_opened_twice(
    ae, terminal, monkeypatch, options
):
    """Such as when VS Code has crashed and left it running."""

    def cannot_tell(window):
        raise AeError("It still runs, as process 123.", "End process 123.")

    ae("open", "login")
    _hear("shop-login", "started", session="talk-1")
    monkeypatch.setattr(terminal, "is_open", cannot_tell)

    result = ae("open", "login", *options)

    assert result.exit_code == 1
    assert "can't tell whether shop-login is still open" in result.stderr
    assert "It still runs, as process 123." in result.stderr
    assert "End process 123." in result.stderr
    assert len(terminal.opened) == 1


def test_where_ae_cannot_see_an_agent_its_conversation_is_left_alone(ae, terminal, monkeypatch):
    """It may still be open, and two agents in one conversation would mix it up."""
    ae("open", "login")
    _hear("shop-login", "started", session="talk-1")
    monkeypatch.setattr(terminal, "cannot", {terminals.SEE: "Look for its tab."})

    result = ae("open", "login")

    assert result.exit_code == 0, result.stderr
    assert "can't tell whether the last one is still open" in result.stdout
    assert "--resume" not in list(terminal.opened.values())[-1].launch.command


def test_one_that_died_while_opening_keeps_its_conversation(ae, terminal, stopped):
    stopped("open", "login")
    with agents.changing("shop-login") as agent:
        agent.window, agent.status, agent.since = "", STARTING, 0

    assert ae("open", "login").exit_code == 0

    assert _picked_up(terminal) == "talk-1"


# From the menu


def test_whats_running_opens_a_stopped_agent_again(ae, terminal, stopped, owner_presses):
    stopped("open", "login", "--ticket", "12", "--role", "designer")
    owner_presses(RUNNING, ENTER, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "picked up its conversation" in result.stdout
    assert _picked_up(terminal) == "talk-1"
    assert agents.get("shop-login").role == "designer"
    assert terminal.opened[terminal.focused].agent == "shop-login"


def test_running_agents_come_before_stopped_ones(ae, terminal, stopped, owner_presses):
    stopped("open", "a-login")
    ae("open", "b-search")
    owner_presses(RUNNING, ENTER, ENTER)

    ae()

    assert terminal.opened[terminal.focused].agent == "shop-b-search"


def test_a_worktree_whose_branch_has_a_slash_is_opened_again(
    ae, terminal, stopped, owner_presses, git, shop
):
    ae("open", "fix/login")
    _hear("shop-fix-login", "started", session="talk-1")
    agents.close("shop-fix-login")
    owner_presses(RUNNING, ENTER, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert _picked_up(terminal) == "talk-1"


def test_the_review_of_a_pull_request_is_opened_as_one(
    ae, terminal, home, shop, git, gh, owner_presses
):
    origin = home / "origin.git"
    git("clone", "--quiet", "--bare", str(shop), str(origin), cwd=home)
    git("remote", "add", "origin", str(origin), cwd=shop)
    commit = git("rev-parse", "HEAD", cwd=shop)
    git("update-ref", "refs/pull/45/head", commit, cwd=origin)
    gh.when("pr", "view", stdout=json.dumps({"headRefOid": commit, "baseRefName": "main"}))
    save_project("shop", ProjectSettings(install_dependencies=False))
    assert ae("review", "45").exit_code == 0
    _hear("shop-pr-45", "started", session="talk-1")
    agents.close("shop-pr-45")
    owner_presses(RUNNING, ENTER)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert "with a new conversation" in result.stdout
    assert _picked_up(terminal) == ""
    assert "review pull request 45 of shop" in _command(terminal)[-1]


@pytest.mark.parametrize("gone", ["its worktree", "its project", "a lead"])
def test_what_cannot_be_opened_again_is_not_listed(
    ae, terminal, stopped, owner_presses, shop, git, home, gone
):
    if gone == "a lead":
        agents.launch(tools.get("standin"), tools.Start("shop-lead", shop), shop, terminal, "lead")
        agents.close("shop-lead")
    else:
        stopped("open", "login")
    if gone == "its worktree":
        git("worktree", "remove", str(shop.with_name("shop-login")), cwd=shop)
    if gone == "its project":
        (home / "Elsewhere").mkdir()
        chosen = Settings("standin", "standin", projects_folder=str(home / "Elsewhere"))
        save_settings(chosen)
    owner_presses(RUNNING)

    result = ae()

    assert result.exit_code == 0, result.stderr
    assert result.stdout == "Nothing is running.\n"


# What it's told


@pytest.mark.parametrize("role", ["developer", "designer"])
def test_an_agent_that_goes_on_is_told_to_look_at_what_changed(standin_tool, role):
    save_project("shop", ProjectSettings(check_command="npm test", local_main="main"))
    notes = project_notes_path("shop")
    notes.write_text("One at a time.", encoding="utf-8")

    said = briefing.first_message(standin_tool, "shop", role, "12", again=True)

    assert f"opened you again as the {role} for ticket 12 of shop" in said
    assert "ae ticket show 12" in said and "git status" in said
    assert f"{role}.md" in said and str(notes) in said
    assert "`npm test`" in said and "Push nothing" in said  # today's settings
    assert len(said.splitlines()) == 1


def test_without_a_ticket_there_is_none_to_read(standin_tool):
    said = briefing.first_message(standin_tool, "shop", "developer", again=True)

    assert "ae ticket show" not in said


def test_a_quick_task_that_goes_on_waits_for_the_owner():
    said = briefing.quick_task("shop", "login", again=True)

    assert "opened you again for a quick task in shop, called login" in said
    assert "Push nothing" in said
    assert said.endswith("Then wait for the owner.")
    assert len(said.splitlines()) == 1
