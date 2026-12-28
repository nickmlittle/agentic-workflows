"""Several pieces of work with real threads, while the owner does all kinds of things at the same time, and nothing
but time goes by."""

import os
import random
import threading
import time
import traceback

import patience
import pytest
from simulated_work import AGENTS, AGREED, switched_on
from test_service_engine_together import bench, lively  # noqa: F401
from test_service_merging import commit, github, programs, ran  # noqa: F401

from ae import settings, tickets
from ae.errors import AeError
from ae.service import work as engine
from ae.service.desk import tickets_of
from ae.service.work import Works

pytestmark = pytest.mark.git


@pytest.fixture
def live(bench):  # noqa: F811
    """It goes on by itself. An agent goes on until a test ends its turn."""
    bench.works.close()
    bench.works = Works(bench.store, bench.tools, lambda: bench.now)
    return bench


def proposed(bench, title, project="shop"):  # noqa: F811
    row = next(one for one in bench.store.state()["projects"] if one["name"] == project)
    ticket = tickets_of(row).new(tickets.Draft(title)).id
    made = bench.store.propose(bench.chats[project], ticket=ticket, title=title, agents=AGENTS, agreed={**AGREED, "repo": project})
    bench.works.wake()
    bench.until(lambda: bench.asks(made["id"], "work"))
    return made["id"]


def test_more_places_count_at_once_though_nothing_else_happens(live, monkeypatch):
    monkeypatch.setattr(engine, "NUMBER_AGAIN", 0.05)
    settings.save_settings(settings.Settings(agents_at_once=1))
    one, two = proposed(live, "Gate"), proposed(live, "Pond", "pond")
    live.says_yes(one)
    live.until(lambda: one in live.at)
    live.says_yes(two)
    live.until(lambda: live.why(two))
    settings.save_settings(settings.Settings(agents_at_once=2))
    live.until(lambda: two in live.at)
    live.until(lambda: not live.why(two))


def test_a_ticket_that_could_not_be_changed_is_tried_again_though_nothing_else_happens(live, monkeypatch):
    tried, really = [], engine.tickets_of

    class Down:
        def __init__(self, tickets):
            self.show = tickets.show
            self.really = tickets.set_status

        def set_status(self, *given):
            tried.append(given)
            if len(tried) == 1:
                raise AeError("No network")
            return self.really(*given)

    monkeypatch.setattr(engine, "tickets_of", lambda project: Down(really(project)))
    monkeypatch.setattr(engine, "TICKET_AGAIN", 0.5)
    live.works.clock = time.time
    one = proposed(live, "Gate")
    live.says_yes(one)
    live.until(lambda: one in live.at)
    live.until(lambda: live.store.work(one).task["ticket_is"] == "in progress")
    assert len(tried) == 2


def is_over(agent):
    session = agent._worker and agent._worker._session
    return bool(session and session._over.is_set())


SEEDS = [int(os.environ["AE_SEED"])] if "AE_SEED" in os.environ else range(int(os.environ.get("AE_BUSY", 3)))


@pytest.mark.slow
@pytest.mark.parametrize("seed", SEEDS)
def test_whatever_the_owner_does_meanwhile_each_gets_there_and_no_more_go_on_than_may(lively, git, seed):  # noqa: F811
    """Three of them press things at once. In the end all but what they dropped is merged."""
    dice, wrong, calm = random.Random(seed), [], threading.Event()
    most = dice.choice([1, 2, 3])
    settings.save_settings(settings.Settings(agents_at_once=most))
    log = [f"seed {seed}, {most} at once"]
    quick, did = lively.well, []

    def does(session, text):
        task = lively.task_of(session)
        how = "well" if calm.is_set() else dice.choice(["well"] * 4 + ["asks", "asks", "crashes", "failed", "waits"])
        work = lively.store.work(task)
        if session._stopping or not work.going or session in did:
            return
        log.append(f"{work.task['title']}: {how}")
        if how == "asks":
            session.asks("make water")
        elif how == "crashes":
            session.crashes()
        elif how == "failed":
            session.ends("failed", "So it is.", 0)
        elif how == "well":
            did.append(session)  # what it's told from here on is no reason to do it again
            if work.stage["name"].startswith("repair"):
                git("merge", "-X", "ours", "--no-edit", "main", cwd=session.start.folder)
            quick(session, task)

    lively.tools.does = does
    works = lively.works
    works._thread.start()
    mine = [proposed(lively, title, project) for title, project in (
        ("Gate", "shop"), ("Pond", "pond"), ("Shed", "shop"), ("Reed", "pond"), ("Wall", "shop"))]

    def watch():
        """An agent that asked something and then ends by itself is there for a moment more. A stage too many lasts.
        Once its session is over it does nothing, however long ae takes to put that on record."""
        since = None
        while not calm.wait(0.002):
            with works._deciding:
                now = [(one, one.agent) for one in works._all_lanes()]
                busy = [one for one, agent in now if one.in_step or agent and not agent.asks() and not agent._stopped
                        and not is_over(agent)]
            since = (since or time.monotonic()) if len(busy) > most else None
            if since and time.monotonic() > since + 0.1:
                wrong.append(f"{len(busy)} go on")
                wrong.append(lively.stood())

    def answers():
        for one in lively.open_questions():
            ids = [each["id"] for each in one["options"]]
            chose = next((id for id in ("yes", "again", "unreviewed", "round", "delete") if id in ids), None)
            try:
                works.answered(lively.store.answer(one["id"], [chose] if chose else None, "" if chose else "Green"))
            except AeError:  # it was answered or withdrawn just now
                pass

    def says(task):
        last = lively.store.work(task).last
        if last and last["role"] != "ae":
            talk = lively.store.talk_of(last["id"])["id"]
            lively.store.say(talk, "Mind the paint.", "")
            works.said(talk)

    def off_and_on(task, after):
        work = lively.store.work(task).task
        works.switch_off(work["project"])
        time.sleep(after)
        # A real yes, so ae tries the checks, and new work waits for that.
        works.switched_on(lively.store.answer(lively.store.offer(work["conversation"], {
            "repo": work["agreed"]["repo"], "setup": "", "checks": "make check", "leaves_out": "", "network": False,
            "into": "main", "lands": "laptop"})["id"], ["yes"]))

    def owner(number):
        dice, ends = random.Random(seed * 100 + number), time.monotonic() + 4
        does = {"answers": lambda task: answers(), "hold": works.hold, "carry on": works.carry_on, "say": says, "files": works.files,
                "change": lambda task: works.change(task, title=lively.store.work(task).task["title"]),
                "off": lambda task: off_and_on(task, dice.random() * 0.2)}
        while time.monotonic() < ends:
            time.sleep(dice.random() * 0.08)
            name = dice.choice(["answers"] * 6 + ["carry on"] * 3 + list(does))
            task = dice.choice(mine)
            if name in ("change", "off") and dice.random() > 0.3:
                continue
            try:
                does[name](task)
            except AeError:  # it can't be done just now
                pass
            except Exception:
                wrong.append(f"{name}: {traceback.format_exc()}")
        if number == 0:
            try:
                works.drop(mine[-1])
            except AeError:  # it's merged
                pass

    owners = [threading.Thread(target=owner, args=(number,), daemon=True) for number in range(3)]
    for one in (threading.Thread(target=watch, daemon=True), *owners):
        one.start()
    for one in owners:
        patience.ends(one)
    assert not any(one.is_alive() for one in owners), "what they asked for never ends"
    calm.set()
    for project, chat in lively.chats.items():
        on = lively.store.switched(lively.store.project_of(chat)["id"]).get(project)
        if on:  # it's tried by itself, and never stays half-way
            lively.until(lambda: lively.store.decision(on["id"])["outcome"].get("try", {}).get("state") == "passed")
        switched_on(lively.store, chat, {**AGREED, "repo": project})
    works.wake()
    for task in mine:  # an agent that waits for nothing would wait for ever
        if works._lane(task).agent:
            works.hold(task)

    def over():
        answers()
        asked = {lively.whose(one) for one in lively.open_questions()}
        for task in mine:
            now = lively.store.work(task).task
            if now["held"] and task not in asked and now["state"] not in ("done", "dropped"):
                works.carry_on(task)
        return all(lively.state(task) in ("done", "dropped") for task in mine)

    try:
        lively.until(over)
    except AssertionError as error:
        wrong.append(str(error))
    assert not wrong, "\n".join([*log[:1], *wrong[:5], *log[-40:]])
    assert all(lively.state(task) == "done" for task in mine[:-1])
    assert all(count == 1 for what, count in lively.overlaps.most.items() if isinstance(what, tuple)), lively.overlaps.most
    assert lively.overlaps.most["tests"] <= 2
