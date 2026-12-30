"""`ae open`, `ae focus`, `ae close`, and `ae finish` closing the agent, with stand-ins."""

import json
import shutil

import pytest

from ae import agents, briefing, tools
from ae.errors import AeError
from ae.settings import Choice, Settings, ToolSettings, save_settings
from ae.status import STOPPED

pytestmark = pytest.mark.old


@pytest.fixture
def shop(repo, origin, monkeypatch):
    """The project, with an `origin`, as the folder you're in."""
    monkeypatch.chdir(repo)
    return repo


@pytest.fixture
def terminal(standin_tool, standin_terminal):
    kinds = {
        "everyday": Choice("small"),
        "risky": Choice("large", "high"),
        "reviews": Choice("large"),
        "permissions": "auto",
    }
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings(**kinds)}))
    return standin_terminal


def _opened(terminal):
    (opening,) = terminal.opened.values()
    return opening


def test_open_makes_a_worktree_and_an_agent_in_it(ae, shop, terminal, home):
    result = ae("open", "fix-login", "--ticket", "12")

    assert result.exit_code == 0, result.stderr
    assert "Opened shop-fix-login in Stand-in terminal." in result.stdout
    opening = _opened(terminal)
    folder = home / "Projects" / "shop-fix-login"
    assert (folder / "readme.txt").exists()
    assert (opening.agent, opening.project, opening.launch.folder) == ("shop-fix-login", shop, folder)
    agent = agents.get("shop-fix-login")
    assert (agent.role, agent.ticket, agent.terminal) == ("developer", "12", "standin")


@pytest.mark.parametrize(
    "asked, expected",
    [
        ([], ["--model", "small", "--auto"]),
        (["--level", "risky"], ["--model", "large", "--effort", "high", "--auto"]),
        (["--role", "reviewer", "--level", "risky"], ["--model", "large", "--effort", "high", "--auto"]),
    ],
    ids=["everyday", "risky", "a review"],
)
def test_role_and_level_pick_the_model_effort_and_permissions(ae, shop, terminal, asked, expected):
    ae("open", "fix-login", "--ticket", "12", *asked)

    name, *chosen, message = _opened(terminal).launch.command[2:]
    assert chosen == expected
    role = asked[1] if "--role" in asked else "developer"
    level = "risky" if "risky" in asked else "everyday"
    assert message == briefing.first_message(tools.get("standin"), "shop", role, "12", level=level)


def test_open_answers_in_json(ae, shop, terminal, home):
    answer = json.loads(ae("open", "fix-login", "--json").stdout)

    assert answer["name"] == "shop-fix-login"
    assert answer["folder"] == str(home / "Projects" / "shop-fix-login")
    assert answer["status"] == "starting"


def test_open_works_from_a_worktree_too(ae, shop, terminal, home, monkeypatch):
    ae("open", "one")
    monkeypatch.chdir(home / "Projects" / "shop-one")

    assert ae("open", "two").exit_code == 0
    assert [opening.project for opening in terminal.opened.values()] == [shop, shop]


def test_open_outside_a_project_is_refused(ae, terminal, home, monkeypatch):
    monkeypatch.chdir(home)

    result = ae("open", "fix-login")

    assert result.exit_code == 1
    assert "project's folder" in result.stderr


def test_open_before_setup_says_so(ae, shop):
    result = ae("open", "fix-login")

    assert result.exit_code == 1
    assert "ae setup" in result.stderr


def test_open_without_the_skill_leaves_nothing_behind(ae, shop, terminal, home, standin_tool):
    shutil.rmtree(standin_tool.skill_folder)

    result = ae("open", "fix-login")

    assert result.exit_code == 1
    assert "ae setup" in result.stderr
    assert not (home / "Projects" / "shop-fix-login").exists()
    assert terminal.opened == {}


def test_a_message_to_a_lead_ae_did_not_open_says_where_to_put_it(ae, shop, terminal, monkeypatch):
    ae("open", "fix-login", "--ticket", "12")
    monkeypatch.setenv("AE_AGENT", "shop-fix-login")

    result = ae("send", "lead", "12 is ready", "--json")

    assert result.exit_code == 1
    refusal = json.loads(result.stdout)
    assert "no agent called lead" in refusal["error"]
    assert "ae ticket comment" in refusal["next_step"]


def test_a_failed_open_keeps_the_worktree_and_can_be_run_again(
    ae, shop, terminal, home, monkeypatch
):
    def fail(opening):
        raise AeError("The terminal is broken.", "Mend it.")

    with monkeypatch.context() as broken:
        broken.setattr(terminal, "open", fail)
        failed = ae("open", "fix-login")
    folder = home / "Projects" / "shop-fix-login"
    assert failed.exit_code == 1
    assert "The terminal is broken." in failed.stderr
    assert "Mend it." in failed.stderr and str(folder) in failed.stderr
    assert folder.is_dir()
    assert agents.everyone() == []

    assert ae("open", "fix-login").exit_code == 0
    assert _opened(terminal).launch.folder == folder


def test_nothing_is_made_when_the_terminal_is_not_ready(ae, shop, terminal, home, monkeypatch):
    def fail():
        raise AeError("The terminal is broken.", "Mend it.")

    monkeypatch.setattr(terminal, "get_ready", fail)

    result = ae("open", "fix-login")

    assert result.exit_code == 1 and "Mend it." in result.stderr
    assert not (home / "Projects" / "shop-fix-login").exists() and agents.everyone() == []


def test_an_open_agent_is_not_opened_twice(ae, shop, terminal):
    ae("open", "fix-login")

    again = ae("open", "fix-login")

    assert again.exit_code == 1
    assert "ae focus shop-fix-login" in again.stderr
    assert len(terminal.opened) == 1


def test_focus_goes_to_the_agent(ae, shop, terminal):
    ae("open", "one")
    ae("open", "two")

    assert ae("focus", "one").exit_code == 0
    assert terminal.opened[terminal.focused].agent == "shop-one"


def test_close_closes_only_that_agent_and_keeps_its_folder(ae, shop, terminal, home):
    ae("open", "one")
    ae("open", "two")

    result = ae("close", "one")

    assert result.exit_code == 0
    assert [opening.agent for opening in terminal.opened.values()] == ["shop-two"]
    assert agents.get("shop-one").status == STOPPED
    assert (home / "Projects" / "shop-one").is_dir()
    assert ae("open", "one").exit_code == 0


def test_only_agents_ae_opened_can_be_closed(ae, shop, terminal):
    result = ae("close", "someone")

    assert result.exit_code == 1
    assert "no agent called someone" in result.stderr


# ae finish


@pytest.fixture
def finished(ae, shop, terminal, git, home):
    """An agent whose work is on main."""
    ae("open", "fix-login")
    folder = home / "Projects" / "shop-fix-login"
    (folder / "login.txt").write_text("x\n", encoding="utf-8")
    git("add", ".", cwd=folder)
    git("commit", "-m", "Fix", cwd=folder)
    git("push", "origin", "fix-login:main", cwd=folder)
    return folder


def test_finish_closes_the_agent_and_forgets_it(ae, terminal, finished):
    result = ae("finish", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert terminal.opened == {}
    assert not finished.exists()
    assert agents.everyone() == []


@pytest.mark.parametrize("left", ["uncommitted", "unmerged"])
def test_finish_closes_nothing_when_work_could_be_lost(ae, terminal, finished, git, left):
    (finished / "more.txt").write_text("x\n", encoding="utf-8")
    if left == "unmerged":
        git("add", ".", cwd=finished)
        git("commit", "-m", "More", cwd=finished)

    result = ae("finish", "fix-login")

    assert result.exit_code == 1
    assert [opening.agent for opening in terminal.opened.values()] == ["shop-fix-login"]
    assert agents.get("shop-fix-login").status != STOPPED
    assert finished.is_dir()


def test_finish_removes_nothing_when_the_agent_cannot_be_closed(
    ae, terminal, finished, monkeypatch
):
    def fail(window):
        raise AeError("It won't close.")

    monkeypatch.setattr(terminal, "close", fail)

    result = ae("finish", "fix-login")

    assert result.exit_code == 1
    assert "It won't close." in result.stderr
    assert finished.is_dir()


def test_finish_leaves_an_agent_of_that_name_somewhere_else_alone(ae, terminal, finished, home):
    """It isn't this worktree's, whatever it's called."""
    with agents.changing("shop-fix-login") as agent:
        agent.folder = str(home)

    result = ae("finish", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert len(terminal.opened) == 1
    assert agents.get("shop-fix-login").folder == str(home)


def test_a_new_message_that_is_too_long_is_refused_and_not_kept(shop, terminal, ae):
    ae("open", "fix-login")

    result = ae("send", "fix-login", "x" * (agents.LONGEST + 1))

    assert result.exit_code == 1
    assert "ticket" in result.stderr
    assert agents.get("shop-fix-login").held == []


def test_finish_closes_the_agent_whatever_capitals_its_name_is_typed_in(ae, terminal, finished):
    if not finished.with_name("Shop-Fix-Login").exists():
        pytest.skip("Capitals count in this system's folder names")

    result = ae("finish", "Fix-Login")

    assert result.exit_code == 0, result.stderr
    assert terminal.opened == {}
    assert agents.everyone() == []


def test_finish_closes_every_agent_in_the_folder(ae, terminal, finished, home):
    ae("open", "other")
    with agents.changing("shop-other") as agent:
        agent.folder = str(finished)

    result = ae("finish", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert terminal.opened == {}


@pytest.mark.parametrize("role", ["developer", "designer"])
@pytest.mark.parametrize(
    "of_ticket, asked, model",
    [
        ([], [], "small"),
        ([], ["--level", "risky"], "small"),
        (["--level", "risky", "--why", "It deletes files."], [], "large"),
        (["--level", "risky", "--why", "It deletes files."], ["--level", "everyday"], "large"),
    ],
    ids=["everyday", "only the ticket raises it", "risky", "nothing lowers it here"],
)
def test_an_agent_on_a_ticket_goes_by_the_tickets_level(ae, shop, terminal, role, of_ticket, asked, model):
    ae("ticket", "new", "Old files", *of_ticket)

    result = ae("open", "old-files", "--ticket", "1", "--role", role, *asked)

    assert result.exit_code == 0, result.stderr
    assert _opened(terminal).launch.command[3:5] == ("--model", model)
