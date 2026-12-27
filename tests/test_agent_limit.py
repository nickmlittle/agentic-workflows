"""How many developers and designers each project may have open, as chosen in Setup."""

import shutil
import threading
from dataclasses import replace

import pytest

from ae import agents, terminals, tools
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.panel import MOST_SAID, in_words
from ae.plain import wrap
from ae.settings import ProjectSettings, Settings, save_project, save_settings
from ae.status import STOPPED

pytestmark = pytest.mark.old


@pytest.fixture(autouse=True)
def shop(repo, standin_tool, standin_terminal, monkeypatch):
    _allow(2)
    _project("shop")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    return repo


def _allow(most):
    save_settings(Settings("standin", "standin", agents_at_once=most))


def _project(name):
    save_project(name, ProjectSettings(local_main="main", install_dependencies=False))


@pytest.fixture
def opened(ae):
    def run(*names, role="developer"):
        for name in names:
            result = ae("open", name, "--role", role)
            assert result.exit_code == 0, result.stderr

    return run


def _open_now():
    return [agent.name for agent in agents.everyone() if agent.status != STOPPED]


def test_one_too_many_is_refused_and_leaves_nothing_behind(ae, shop, opened, standin_terminal):
    opened("login")
    opened("header", role="designer")
    agent = agents.get("shop-header")
    agents.hear(agent.name, agent.run, tools.Report("done", first=True), agents.tick())

    result = ae("open", "search")

    assert result.exit_code == 1
    said = " ".join(result.stderr.split())
    assert (
        "shop has 2 developers and designers open, and Setup allows 2 for each project. "
        "First run `ae finish <name>` or `ae close <name>`, or the owner can allow more in Setup. "
        "Open now: shop-header (done), shop-login (starting)." in said
    )
    assert not (shop.parent / "shop-search").exists()
    assert len(standin_terminal.opened) == 2 and len(agents.everyone()) == 2


def test_a_narrow_panel_still_says_what_to_do(ae, opened):
    """It shows only the first lines of a long message, so the names come last."""
    _allow(5)
    opened(*(f"{number}-a-name-of-some-length" for number in range(5)))
    ae("close", "0-a-name-of-some-length")
    opened("another")

    with pytest.raises(AeError) as refused:
        opening.open_again(agents.get("shop-0-a-name-of-some-length"), print)

    lines = wrap(in_words(refused.value), 58)
    assert len(lines) > MOST_SAID
    assert "the owner can allow more in Setup." in " ".join(lines[: MOST_SAID - 1])


def test_a_limit_of_one_reads_well(ae, opened):
    _allow(1)
    opened("login")

    assert "shop has 1 developer or designer open, and Setup allows 1" in ae("open", "two").stderr


def test_a_lower_limit_closes_nobody(ae, opened):
    opened("one", "two")
    _allow(1)

    assert "shop has 2 developers and designers open, and Setup allows 1" in ae("open", "3").stderr
    assert _open_now() == ["shop-one", "shop-two"]


@pytest.mark.parametrize("how", ["ae close", "its window"])
def test_a_closed_one_makes_room(ae, opened, standin_terminal, how):
    opened("one", "two")
    if how == "ae close":
        ae("close", "one")
    else:
        standin_terminal.close(agents.get("shop-one").window)

    opened("three")

    assert ae("open", "four").exit_code == 1


def test_opening_a_stopped_one_again_counts(ae, opened):
    opened("one", "two")
    ae("close", "one")
    opened("three")

    assert "Setup allows 2" in ae("open", "one").stderr
    with pytest.raises(AeError, match="Setup allows 2"):  # the panel's
        opening.open_again(agents.get("shop-one"), print)

    ae("close", "two")
    opened("one")


def test_the_same_one_is_not_counted_twice(opened):
    """Its opening died halfway, so its record still says that it's open."""
    opened("one", "two")
    with agents.changing("shop-two") as agent:
        agent.window = ""
        agent.since -= agents.OPENS_WITHIN + 1

    opened("two")


def test_only_developers_and_designers_count(ae, opened):
    opened("one")
    opened("check", "check-too", role="reviewer")
    for name in ("quick", "quicker"):
        assert ae("task", name).exit_code == 0
    opening.open_lead("shop", print)

    opened("two")  # the last place

    opened("check-again", role="reviewer")
    assert ae("task", "quickest").exit_code == 0
    assert ae("open", "three").exit_code == 1


def test_each_project_has_its_own(ae, shop, opened, monkeypatch):
    other = shop.parent / "garden"
    shutil.copytree(shop, other)
    _project("garden")
    opened("one", "two")

    monkeypatch.chdir(other)
    opened("one", "two")

    assert "garden-one (starting), garden-two" in ae("open", "three").stderr


def test_one_that_cannot_be_seen_counts_until_it_is_closed(ae, opened, standin_terminal):
    """Such as in a terminal that can't tell ae what's open."""
    standin_terminal.cannot = {terminals.SEE: "Look for its tab."}
    opened("one", "two")
    standin_terminal.opened.clear()

    assert ae("open", "three").exit_code == 1
    ae("close", "one")
    opened("three")


def test_another_that_took_the_last_place_meanwhile(ae, opened, standin_tool, monkeypatch):
    opened("one")
    really_start = standin_tool.start

    def start_slowly(start):
        monkeypatch.setattr(standin_tool, "start", really_start)
        opened("quicker")
        return really_start(start)

    monkeypatch.setattr(standin_tool, "start", start_slowly)

    assert "Setup allows 2" in ae("open", "slower").stderr
    assert _open_now() == ["shop-one", "shop-quicker"]


def test_of_many_at_the_same_moment_only_as_many_as_allowed(shop, standin_tool, standin_terminal):
    ready, refused = threading.Barrier(6), []

    def launch(name):
        start = tools.Start(name=name, folder=shop, message="hello")
        ready.wait()
        try:
            agents.launch(standin_tool, start, shop, standin_terminal, "developer")
        except AeError as error:
            refused.append(str(error))

    workers = [threading.Thread(target=launch, args=(f"shop-{at}",)) for at in range(6)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()

    assert len(_open_now()) == len(standin_terminal.opened) == 2
    assert len(refused) == 4 and all("Setup allows 2" in why for why in refused)


def test_a_failed_start_gives_its_place_back(ae, opened, standin_terminal, monkeypatch):
    def fail(opening):
        raise AeError("The terminal is broken.")

    opened("one")
    with monkeypatch.context() as broken:
        broken.setattr(standin_terminal, "open", fail)
        assert "broken" in ae("open", "two").stderr

    opened("three")


def test_the_lead_dev_of_tidy_up_takes_no_place(shop, opened, standin_terminal):
    """It's on no ticket, and changes nothing."""
    opened("login")
    start = tools.Start("ae-lead-dev", shop.parent, "Hello")

    agents.launch(tools.get("standin"), start, shop.parent, standin_terminal, agents.LEAD_DEV)
    opened("header")  # the second of two
    assert sorted(_open_now()) == ["ae-lead-dev", "shop-header", "shop-login"]

    agents.launch(tools.get("standin"), replace(start, name="other-lead-dev"), shop.parent,
                  standin_terminal, agents.LEAD_DEV)  # also when it's full
