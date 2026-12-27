"""`ae start`: opening a project's lead, going back to it, and what may not happen to it."""

import json

import pytest

from ae import agents, briefing, owner, projects, tools, worktrees
from ae.commands import terminals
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
from ae.status import NEEDS_YOU, STARTING, STOPPED

pytestmark = pytest.mark.old

DOWN, ENTER = "\x1b[B", "\r"


@pytest.fixture
def terminal(standin_tool, standin_terminal):
    kinds = {
        "everyday": Choice("small", "high"),
        "risky": Choice("large"),
        "permissions": "auto",
    }
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings(**kinds)}))
    return standin_terminal


@pytest.fixture
def shop(repo, monkeypatch):
    """A project that stays on this laptop and has no `origin`, as the folder you're in."""
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    monkeypatch.chdir(repo)
    return repo


@pytest.fixture
def cafe(shop, git):
    """Another project like it, beside it."""
    git("clone", "--quiet", str(shop), str(shop.with_name("cafe")), cwd=shop)
    save_project("cafe", ProjectSettings(local_main="main", install_dependencies=False))
    return shop.with_name("cafe")


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    """The stand-in says nothing by itself, so there's nothing to wait for."""
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)


@pytest.fixture
def owner_here(owner_types):
    """At a terminal, and pressing nothing unless a test says so."""
    return owner_types


@pytest.fixture
def started(ae, shop, terminal, owner_here):
    """The lead of shop, which has begun a conversation."""
    assert ae("start").exit_code == 0
    _hear("started", session="talk-1")
    return "shop-lead"


def _hear(event, name="shop-lead", **said):
    agent = agents.get(name)
    report = tools.get(agent.tool).report(event, said)
    agents.hear(name, agent.run, report, agents.tick())


def _opened(terminal, name="shop-lead"):
    (opening,) = [opening for opening in terminal.opened.values() if opening.agent == name]
    return opening


# Opening it


def test_start_opens_the_lead_in_the_main_checkout_and_goes_to_it(ae, shop, terminal, owner_here):
    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert "Opened shop-lead in Stand-in terminal." in result.stdout
    opening = _opened(terminal)
    assert (opening.project, opening.launch.folder) == (shop, shop)
    assert opening.launch.command[-1] == briefing.first_message(tools.get("standin"), "shop", "lead")
    assert terminal.opened[terminal.focused] is opening
    agent = agents.get("shop-lead")
    assert (agent.role, agent.ticket, agent.folder) == ("lead", "", str(shop))


def test_the_lead_uses_the_everyday_model_and_the_owners_permissions(
    ae, shop, terminal, owner_here
):
    ae("start")

    assert _opened(terminal).launch.command[2:-1] == (
        *("shop-lead", "--model", "small", "--effort", "high", "--auto"),
    )


def test_start_takes_a_project_from_anywhere(ae, shop, cafe, terminal, owner_here, home, monkeypatch):
    monkeypatch.chdir(home)

    assert ae("start", "cafe").exit_code == 0

    assert _opened(terminal, "cafe-lead").launch.folder == cafe


def test_from_a_worktree_it_is_still_the_main_checkout(ae, shop, terminal, owner_here, monkeypatch):
    ae("open", "fix-login")
    monkeypatch.chdir(shop.with_name("shop-fix-login"))

    assert ae("start").exit_code == 0

    assert _opened(terminal).launch.folder == shop


def test_a_project_typed_in_other_capitals_is_the_same_project(ae, shop, terminal, owner_here):
    if not shop.with_name("SHOP").exists():
        pytest.skip("Capitals count in this system's folder names")

    assert ae("start", "SHOP").exit_code == 0

    assert agents.get("shop-lead").project_name == "shop"
    assert _opened(terminal).launch.folder.name == "shop"


@pytest.mark.parametrize("project", [[], ["nothing"], ["shop-fix-login"]])
def test_what_is_not_a_project_is_refused(
    ae, shop, terminal, owner_here, home, monkeypatch, project
):
    ae("open", "fix-login")
    monkeypatch.chdir(home)

    result = ae("start", *project)

    assert result.exit_code == 1
    assert "project" in result.stderr or "isn't a repo" in result.stderr
    assert [opening.agent for opening in terminal.opened.values()] == ["shop-fix-login"]


def test_before_setup_it_says_so(ae, shop, owner_here):
    result = ae("start")

    assert result.exit_code == 1
    assert "ae setup" in result.stderr


def test_a_new_project_is_asked_its_questions_first(
    ae, repo, terminal, owner_types, git, monkeypatch, gh
):
    """Or its lead would be told that it may push."""
    gh.when("--version", code=1)
    monkeypatch.chdir(repo)
    owner_types(ENTER * 5)  # stays on this laptop, on main, no check command, and so on

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert load_project("shop").local_main == "main"
    assert "Push nothing" in _opened(terminal).launch.command[-1]


def test_a_failed_focus_does_not_hide_that_it_opened(ae, shop, terminal, owner_here, monkeypatch):
    def fail(window):
        raise AeError("It won't come to the front.")

    monkeypatch.setattr(terminal, "focus", fail)

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert "Opened shop-lead" in result.stdout


def test_only_the_first_time_it_warns_of_one_opened_by_hand(ae, shop, terminal, owner_here):
    """ae can't see that one, so there would be two."""
    order = []
    really_open = terminal.open
    terminal.open = lambda opening: order.append("opened") or really_open(opening)

    first = ae("start").stdout
    again = ae("start").stdout
    ae("close", "lead")
    owner_here()  # which a question would take for Ctrl-C
    later = ae("start").stdout

    (line,) = [line for line in first.splitlines() if "by hand" in line]
    assert "close" in line and "shop" in line
    assert first.index("by hand") < first.index("Opened")
    assert "by hand" not in again + later


@pytest.mark.parametrize("who", ["an agent", "no terminal"])
def test_only_the_owner_can_start_a_lead(ae, shop, terminal, monkeypatch, who):
    if who == "an agent":
        monkeypatch.setattr(owner.sys, "stdin", _Tty())
        monkeypatch.setattr(owner.sys, "stdout", _Tty())
        assert owner.can_be_asked()
        monkeypatch.setenv("AE_AGENT", "shop-fix-login")
        assert not owner.can_be_asked()

    result = ae("start")

    assert result.exit_code == 1
    assert "Only the owner" in result.stderr
    assert terminal.opened == {}


class _Tty:
    def isatty(self):
        return True


# Going back to it


def test_one_that_died_while_opening_is_opened_again(ae, started, terminal, owner_types):
    terminal.opened.clear()
    with agents.changing("shop-lead") as agent:
        agent.window, agent.session, agent.status, agent.since = "", "", STARTING, 0
    owner_types()  # which a question would take for Ctrl-C

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert _opened(terminal)


def test_an_open_lead_is_gone_to_and_not_opened_twice(ae, started, terminal):
    ae("open", "fix-login")
    ae("focus", "fix-login")

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert len(terminal.opened) == 2
    assert terminal.opened[terminal.focused].agent == "shop-lead"


def test_a_lead_on_the_page_in_the_browser_is_the_only_one(ae, shop, terminal, owner_here):
    with agents.only_lead("shop"):
        result = ae("start")
    assert result.exit_code == 1 and terminal.opened == {}
    assert "in the browser" in result.stderr and "ae app" in result.stderr

    assert ae("start").exit_code == 0


def test_an_open_lead_is_gone_to_before_any_question(ae, started, terminal, monkeypatch):
    monkeypatch.setattr(projects, "settings_for", lambda project: pytest.fail("It asked"))

    assert ae("start").exit_code == 0


@pytest.mark.parametrize("how", ["closed", "its window went"])
def test_a_stopped_lead_can_pick_up_its_conversation(ae, started, terminal, owner_types, how):
    if how == "closed":
        ae("close", "lead")
    else:
        terminal.opened.clear()
    owner_types(ENTER)

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    command = _opened(terminal).launch.command
    assert command[3:5] == ("--resume", "talk-1")
    # Today's settings, as those it was told then may have changed.
    assert command[-1] == briefing.first_message(tools.get("standin"), "shop", "lead")
    assert agents.get("shop-lead").session == "talk-1"


def test_or_start_afresh(ae, started, terminal, owner_types):
    ae("close", "lead")
    owner_types(DOWN, ENTER)

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert "--resume" not in _opened(terminal).launch.command
    assert agents.get("shop-lead").session == ""


def test_stopping_at_the_question_opens_nothing(ae, started, terminal, owner_types):
    ae("close", "lead")
    owner_types()

    result = ae("start")

    assert result.exit_code
    assert terminal.opened == {}
    assert agents.get("shop-lead").session == "talk-1"


@pytest.mark.parametrize("changed", ["session", "tool", "folder"])
def test_a_conversation_that_cannot_be_picked_up_is_not_offered(
    ae, started, terminal, owner_types, changed
):
    """Without its id, a tool would take the latest in the folder, which may be the owner's own."""
    ae("close", "lead")
    with agents.changing("shop-lead") as agent:
        setattr(agent, changed, {"session": "", "tool": "claude", "folder": "/elsewhere"}[changed])

    owner_types()  # which a question would take for Ctrl-C

    result = ae("start")

    assert result.exit_code == 0, result.stderr
    assert "--resume" not in _opened(terminal).launch.command


def test_a_conversation_that_has_gone_is_reported(ae, started, terminal, owner_types, monkeypatch):
    """The tool may have deleted it since. It then ends as soon as it starts."""
    monkeypatch.setattr(agents, "ENDS_WITHIN", 60)
    monkeypatch.setattr(agents, "LOOK_EVERY", 0)
    ae("close", "lead")
    looks = []

    def is_open(window):
        looks.append(window)
        return len(looks) < 5  # it ends a moment after it opened

    monkeypatch.setattr(terminal, "is_open", is_open)
    owner_types(ENTER)

    result = ae("start")

    assert result.exit_code == 1
    assert "Opened" not in result.stdout
    assert "ae start" in result.stderr and "new" in result.stderr
    assert agents.get("shop-lead").status == STOPPED


def test_a_lead_opened_while_the_owner_was_asked_is_left_alone(
    ae, started, shop, terminal, monkeypatch
):
    ae("close", "lead")

    def ask(*args):
        start = tools.Start("shop-lead", shop)
        agents.launch(tools.get("standin"), start, shop, terminal, "lead")
        _hear("started", session="talk-2")
        agents.close("shop-lead")
        return True

    monkeypatch.setattr(projects, "pick", ask)

    result = ae("start")

    assert result.exit_code == 1
    assert "opened again meanwhile" in result.stderr
    assert terminal.opened == {}


def test_messages_for_a_closed_lead_wait_for_it(ae, started, terminal, owner_types):
    ae("close", "lead")
    sent = ae("send", "lead", "12 is ready")
    assert "Held for shop-lead" in sent.stdout
    owner_types(DOWN, ENTER)

    ae("start")
    _hear("started")
    _hear("asked")
    agents.deliver("shop-lead")

    (typed,) = terminal.typed[agents.get("shop-lead").window]
    assert "12 is ready" in typed


# Reaching it


def test_an_agent_reaches_its_own_projects_lead(ae, started, terminal, cafe, monkeypatch):
    ae("start", "cafe")
    ae("open", "fix-login")
    _hear("asked")
    _hear("started", "cafe-lead")
    _hear("asked", "cafe-lead")
    monkeypatch.setenv("AE_AGENT", "shop-fix-login")

    result = ae("send", "lead", "12 is ready")

    assert result.stdout == "Sent to shop-lead.\n"
    assert terminal.typed[agents.get("shop-lead").window] == [
        "[message from shop-fix-login] 12 is ready"
    ]
    assert terminal.typed[agents.get("cafe-lead").window] == []


def test_another_projects_lead_is_never_taken_for_ones_own(ae, started, cafe, terminal, monkeypatch):
    monkeypatch.chdir(cafe)
    ae("open", "menu")
    monkeypatch.setenv("AE_AGENT", "cafe-menu")

    result = ae("send", "lead", "12 is ready")

    assert result.exit_code == 1
    assert "no agent called lead" in result.stderr
    assert "ae ticket comment" in result.stderr
    assert agents.get("shop-lead").held == []


def test_an_agent_nobody_knows_reaches_no_lead(ae, started, monkeypatch):
    """There's no telling whose lead it means."""
    monkeypatch.setenv("AE_AGENT", "cafe-gone")

    assert ae("send", "lead", "12 is ready").exit_code == 1
    assert agents.get("shop-lead").held == []


def test_for_the_owner_lead_means_the_project_they_are_in(
    ae, started, cafe, terminal, home, monkeypatch
):
    monkeypatch.chdir(cafe)
    none_here = ae("close", "lead")
    ae("start")
    here = ae("close", "lead")

    assert none_here.exit_code == 1 and "no agent called lead" in none_here.stderr
    assert "Closed cafe-lead" in here.stdout
    assert [opening.agent for opening in terminal.opened.values()] == ["shop-lead"]

    monkeypatch.chdir(home)
    outside = ae("close", "lead")
    assert outside.exit_code == 1
    assert "cafe-lead, shop-lead" in outside.stderr


def test_a_projects_folder_written_in_other_capitals_is_the_same(
    ae, started, shop, terminal, monkeypatch
):
    other = shop.parent.with_name("PROJECTS")
    if not other.exists():
        pytest.skip("Capitals count in this system's folder names")
    save_settings(Settings("standin", "standin", projects_folder=str(other)))
    ae("open", "fix-login")
    monkeypatch.setenv("AE_AGENT", "shop-fix-login")

    assert "shop-lead" in ae("send", "lead", "12 is ready").stdout


def test_list_shows_the_lead(ae, started):
    (shown,) = json.loads(ae("list", "--json").stdout)["agents"]

    assert (shown["name"], shown["project"], shown["role"]) == ("shop-lead", "shop", "lead")


# What may not happen to it


@pytest.mark.parametrize("name", ["lead", "shop-lead", "shop", ".", "..", "main", "Lead", ""])
def test_finish_never_touches_the_main_checkout(ae, started, shop, terminal, git, name):
    before = (git("rev-parse", "HEAD", cwd=shop), sorted(shop.rglob("*")))

    result = ae("finish", name)

    assert result.exit_code == 1
    assert (git("rev-parse", "HEAD", cwd=shop), sorted(shop.rglob("*"))) == before
    assert git("branch", "--show-current", cwd=shop) == "main"
    assert _opened(terminal)
    assert agents.get("shop-lead").status != STOPPED


@pytest.mark.parametrize("name", ["lead", "Lead", "shop-lead"])
def test_finish_says_that_a_lead_is_closed_instead(ae, started, name):
    result = ae("finish", name)

    assert "ae close shop-lead" in result.stderr


def test_finish_never_points_to_another_projects_lead(ae, started, cafe, monkeypatch):
    monkeypatch.chdir(cafe)
    none_here = ae("finish", "lead").stderr
    ae("start")
    here = ae("finish", "lead").stderr

    assert "no worktree called lead" in none_here and "ae close" not in none_here
    assert "ae close cafe-lead" in here


def test_finishing_a_task_leaves_the_lead_open(ae, started, terminal):
    ae("open", "fix-login")

    result = ae("finish", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert [opening.agent for opening in terminal.opened.values()] == ["shop-lead"]


def test_closing_the_lead_leaves_its_folder_as_it_was(ae, started, shop, terminal, git):
    (shop / "mine.txt").write_text("x", encoding="utf-8")

    result = ae("close", "lead")

    assert result.exit_code == 0, result.stderr
    assert "ae start" in result.stdout
    assert terminal.opened == {}
    assert (shop / "mine.txt").exists()
    assert git("branch", "--show-current", cwd=shop) == "main"


@pytest.mark.parametrize("who", ["shop-fix-login", "shop-lead"])
def test_an_agent_cannot_close_the_lead(ae, started, terminal, monkeypatch, who):
    """It couldn't open it again."""
    ae("open", "fix-login")
    monkeypatch.setenv("AE_AGENT", who)

    result = ae("close", "lead")

    assert result.exit_code == 1
    assert "owner" in result.stderr
    assert len(terminal.opened) == 2


@pytest.mark.parametrize("name", ["lead", "Lead"])
def test_no_task_can_take_the_leads_name(ae, started, shop, terminal, name):
    result = ae("open", name)

    assert result.exit_code == 1
    assert "another name" in result.stderr
    assert not shop.with_name(f"shop-{name}").exists()
    assert len(terminal.opened) == 1


@pytest.fixture
def shop_new(shop, git):
    """Its lead has the name that the task `new-lead` of `shop` would have."""
    git("clone", "--quiet", str(shop), str(shop.with_name("shop-new")), cwd=shop)
    save_project("shop-new", ProjectSettings(local_main="main", install_dependencies=False))
    return shop.with_name("shop-new")


def test_a_task_does_not_take_the_name_of_another_projects_lead(ae, started, shop_new, terminal):
    ae("start", "shop-new")
    before = agents.get("shop-new-lead")

    result = ae("open", "new-lead")

    assert result.exit_code == 1
    assert "another name" in result.stderr
    assert not shop_new.with_name("shop-new-lead").exists()
    assert agents.get("shop-new-lead") == before


def test_nor_a_lead_the_name_of_a_task(ae, shop, shop_new, terminal, owner_here):
    ae("open", "new-lead")
    before = agents.get("shop-new-lead")

    refused = ae("start", "shop-new")

    assert refused.exit_code == 1
    assert "ae finish new-lead" in refused.stderr and "shop" in refused.stderr
    assert agents.get("shop-new-lead") == before

    assert ae("finish", "new-lead").exit_code == 0
    assert ae("start", "shop-new").exit_code == 0


def test_a_task_removed_by_hand_does_not_keep_its_name(
    ae, shop, shop_new, terminal, owner_here, git
):
    ae("open", "new-lead")
    ae("close", "new-lead")
    ae("send", "new-lead", "meant for the task")
    git("worktree", "remove", str(shop.with_name("shop-new-lead")), cwd=shop)

    assert ae("start", "shop-new").exit_code == 0
    lead = agents.get("shop-new-lead")
    assert (lead.role, lead.held) == ("lead", [])


@pytest.mark.parametrize("first, second", [("lead", "developer"), ("developer", "lead")])
def test_the_names_are_kept_apart_even_at_the_same_moment(
    terminal, home, first, second
):
    tool, start = tools.get("standin"), tools.Start("shop-lead", home)
    agents.launch(tool, start, home, terminal, first)
    agents.close("shop-lead")

    with pytest.raises(AeError, match="shop-lead"):
        agents.launch(tool, start, home, terminal, second)

    assert agents.get("shop-lead").role == first


def test_a_lead_with_a_question_needs_the_owner(ae, started):
    _hear("question")

    assert "needs you" in ae("list").stdout
    assert agents.get("shop-lead").doing == NEEDS_YOU


# From the panel, which asks its questions itself


@pytest.fixture
def nobody_asks(monkeypatch):
    """At a terminal, but asking there would draw over the panel."""
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)
    for name in ("pick", "text", "confirm", "select"):
        monkeypatch.setattr(projects, name, lambda *_, **__: pytest.fail("It asked"))


@pytest.fixture
def told(capsys):
    """What was said, none of which may be printed over the panel."""
    lines = []
    yield lines
    assert capsys.readouterr().out == ""


def test_a_lead_is_told_what_to_start_with(shop, terminal, nobody_asks, told):
    said = terminals.open_lead("shop", told.append, "Mend the\ndoor, please", pick_up=True)

    assert said == "Opened shop-lead in Stand-in terminal."
    message = _opened(terminal).launch.command[-1]
    assert message.endswith("The owner wants you to start with this: Mend the door, please")
    assert message == briefing.first_message(
        tools.get("standin"), "shop", "lead", about="Mend the\ndoor, please"
    )


def test_a_lead_told_nothing_says_where_things_stand(shop, terminal, nobody_asks, told):
    terminals.open_lead("shop", told.append)

    assert "where things stand" in _opened(terminal).launch.command[-1]


@pytest.mark.parametrize("pick_up", [True, False])
def test_a_lead_goes_on_or_starts_afresh_as_was_chosen(
    ae, started, terminal, nobody_asks, told, pick_up
):
    agents.close("shop-lead")

    terminals.open_lead("shop", told.append, "Mend the door", pick_up=pick_up)

    command = _opened(terminal).launch.command
    assert ("--resume" in command) == pick_up
    assert command[-1].endswith("Mend the door")


def test_what_was_written_is_not_lost_without_a_word_if_the_lead_is_open(
    ae, started, terminal, nobody_asks, told
):
    said = terminals.open_lead("shop", told.append, "Mend the door")

    assert "already open" in said and "Mend the door" in said
    assert len(terminal.opened) == 1


def test_a_conversation_that_is_gone_can_be_told_from_other_trouble(
    ae, started, terminal, nobody_asks, told, monkeypatch
):
    agents.close("shop-lead")
    monkeypatch.setattr(agents, "ended_at_once", lambda name: True)

    with pytest.raises(terminals.NoConversation):
        terminals.open_lead("shop", told.append, pick_up=True)


def test_a_quick_task_gets_a_name_of_its_own(ae, shop, terminal, nobody_asks, told, git):
    git("branch", "refund-screen", cwd=shop)

    said = terminals.quick_task("shop", "Make the refund screen ask twice", told.append)

    assert said == "Opened shop-refund-screen-2 in Stand-in terminal."
    message = _opened(terminal, "shop-refund-screen-2").launch.command[-1]
    assert message.endswith("The task: Make the refund screen ask twice")
    assert agents.get("shop-refund-screen-2").role == "task"
    assert terminal.opened[terminal.focused].agent == "shop-refund-screen-2"


def test_nor_does_it_take_the_name_of_an_agent_whose_worktree_is_gone(
    ae, shop, terminal, nobody_asks, told, git
):
    terminals.quick_task("shop", "Fix login", told.append)
    agents.close("shop-fix-login")
    git("worktree", "remove", str(shop.with_name("shop-fix-login")), cwd=shop)
    git("branch", "-D", "fix-login", cwd=shop)

    terminals.quick_task("shop", "Fix login", told.append)

    assert _opened(terminal, "shop-fix-login-2")


@pytest.mark.parametrize(
    ("about", "name"),
    [
        ("Make the header blue", "header-blue"),
        ("Tidy the CSS, then stop", "tidy-css"),
        ("Réparer l'écran", "reparer-lecran"),
        ("x" * 200, "x" * 30),
        ("修理", "quick-task"),
        ("the lead", "lead-task"),
        ("CON", "con-task"),
        ("--", "quick-task"),
    ],
)
def test_a_name_is_made_from_what_should_be_done(about, name):
    assert terminals.name_for(about) == name
    assert worktrees.can_be_named(name)


@pytest.mark.parametrize("new", [False, True])
def test_a_stopped_agent_is_opened_again_as_was_chosen(
    ae, shop, terminal, nobody_asks, told, new
):
    terminals.quick_task("shop", "Fix login", told.append)
    _hear("started", "shop-fix-login", session="talk-1")
    agents.close("shop-fix-login")

    said = terminals.open_again(agents.get("shop-fix-login"), told.append, new=new)

    assert ("--resume" in _opened(terminal, "shop-fix-login").launch.command) != new
    assert "Opened shop-fix-login" in said
