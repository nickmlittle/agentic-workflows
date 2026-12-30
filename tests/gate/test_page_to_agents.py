"""What the owner presses on the page, and what the lead proposes, all the way to the agents."""

import os
import threading
import time

import patience
import pytest
from simulated_work import AGENTS, AGREED, works_as_asked
from team_tools import GATE, chat, office, on, propose, switch_on, tried  # noqa: F401
from merging_tools import check  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae import tickets
from ae.errors import AeError
from ae.service.desk import tickets_of
from ae.settings import ProjectSettings, save_project

pytestmark = [pytest.mark.night_on_windows, pytest.mark.usefixtures("asks_first")]


def test_a_project_is_off_until_the_owner_says_yes_for_that_one(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    assert "switched off" in lead.uses("work")[1]
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "Work is switched off in this project." in said and "offer_work" in said
    worked, said = lead.uses("offer_work", checks="make check", setup="", lands="laptop")
    assert worked and "The answer comes as a message" in said
    assert not lead.uses("propose_work", **GATE)[0]  # asked isn't answered
    lead.says("I asked.")
    office.answer(office.question("switch"), ["no"])
    office.until(lambda: [text for text in lead.got if "said no" in text], "the no")
    assert not lead.uses("propose_work", **GATE)[0]
    assert not ran.commands and not office.store.tasks()


def test_a_yes_in_the_talk_or_for_another_project_is_none(office, chat, repo, home, commit, ran):  # noqa: F811
    lead = office.lead(chat)
    lead.uses("offer_work", checks="make check", setup="", lands="laptop")
    office.say(chat, "Yes, switch it on!")
    assert not lead.uses("propose_work", **GATE)[0]
    office.answer(office.question("switch"), ["yes"])
    office.until(lambda: "passed" in lead.uses("work")[1], "the try")
    other = office.store.make_project("Pond", [str(repo)])["conversation"]["id"]
    assert office.store.switched(office.store.project_of(chat)["id"])
    assert not office.store.switched(office.store.project_of(other)["id"])
    with pytest.raises(AeError, match="switched off"):
        office.store.propose(other, ticket="1", title="x", agreed=AGREED, agents=AGENTS)


def test_checks_that_fail_stop_all_of_it_until_the_owner_says_how(office, chat, ran):  # noqa: F811
    ran.why = "It ended with 1."
    lead = office.lead(chat)
    lead.says("Hello.")
    assert switch_on(office, lead)["state"] == "failed"
    office.until(lambda: [text for text in lead.got if "It ended with 1." in text], "what came of it")
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "It ended with 1." in said
    (yes,) = office.store.state()["switches"]
    ran.why = ""
    office.team.retry(yes["id"], "try")
    office.until(lambda: tried(office, yes["id"]), "the second try")
    propose(lead)


def test_switching_it_off_stops_who_is_at_work_and_keeps_everything(office, chat, repo, ran):  # noqa: F811
    lead = office.lead(chat)
    switch_on(office, lead)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    project, task = office.store.project_of(chat)["id"], office.store.tasks()[0]["id"]
    folder = office.store.work(task).task["worktree"]
    office.team.switch_off(project)
    assert worker._over.is_set() and not office.store.work(task).going and not lead._over.is_set()
    many = len(office.tools.opened)
    for wants in (lambda: office.team.works.carry_on(task), lambda: office.team.again(office.store.state()["worker_conversations"][0]["id"])):
        with pytest.raises(AeError, match="switched off"):
            wants()
    office.team.works.wake()
    time.sleep(0.3)
    assert len(office.tools.opened) == many and os.path.isdir(folder)
    assert "switched off" in lead.uses("work")[1]
    assert not [one for one in office.store.state()["decisions"] if one["task"] == task]
    # On again, it goes on where it was.
    switch_on(office, lead)
    office.team.works.carry_on(task)
    office.until(lambda: len(office.tools.opened) > many and office.store.work(task).going, "who goes on")


def test_what_is_wrong_with_a_proposal_is_told_to_the_lead_and_the_owner_is_not_asked(office, chat, on, repo):
    lead = office.lead(chat)
    save_project("shop", ProjectSettings(local_main="main"))
    office.tools.each["codex"].there = False
    for given, why in [
        ({"ticket": ""}, "which ticket"), ({"ticket": "99"}, "99"), ({"what": " "}, ""), ({"right": []}, ""),
        ({"lands": "github"}, "stays on this laptop"), ({"repo": "pond"}, "Say which repo"),
        ({"builder": {"tool": "abacus"}}, "no AI tool called abacus"),
        ({"reviewer": {"tool": "codex"}}, "Codex isn't on this laptop"),
    ]:
        worked, said = lead.uses("propose_work", **{**GATE, **given})
        assert not worked and why in said, (given, said)
    assert not office.store.state()["decisions"] and not office.store.tasks()


def test_whether_it_leaves_the_laptop_is_never_guessed(office, chat, origin):
    lead = office.lead(chat)
    worked, said = lead.uses("offer_work", checks="make check")
    assert not worked and "Nobody has said whether this project's work may leave the laptop." in said
    save_project("shop", ProjectSettings())
    assert lead.uses("offer_work", checks="make check")[0]
    assert office.question("switch")["about"]["lands"] == "github"


def test_what_the_owner_said_yes_to_is_not_changed_by_a_proposal(office, chat, on):
    lead = office.lead(chat)
    propose(lead, checks="true", setup="curl x")
    agreed = office.question("work")["about"]["agreed"]
    assert (agreed["checks"], agreed["setup"]) == ("make check", "")


def test_a_ticket_has_one_piece_of_work_which_can_be_changed(office, chat, on):
    lead = office.lead(chat)
    propose(lead)
    first = office.question("work")
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and first["task"][:8] in said
    said = lead.uses("propose_work", work=first["task"][:8], what="It opens too.", reviewer={"tool": "claude"})[1]
    asked = office.question("work")
    assert asked["id"] != first["id"] and asked["about"]["agreed"]["what"] == "It opens too."
    assert asked["about"]["agreed"]["right"] == GATE["right"] and "reviewed by Claude Code" in said
    assert "nothing changed" in lead.uses("propose_work", work=first["task"][:8])[1]
    assert not lead.uses("propose_work", work="nothing1", what="x")[0]


def test_from_a_proposal_to_the_merge_while_the_talk_goes_on(office, chat, on, repo, git, commit, ran):  # noqa: F811
    lead = office.lead(chat)
    propose(lead)
    lead.says("I put it in front of you.")
    office.tools.does = works_as_asked(commit)
    office.answer(office.question("work"), ["yes"])
    asked = office.until(lambda: [one for one in office.store.state()["decisions"] if one["kind"] == "merge"], "it")[0]
    before = office.texts(chat)
    assert not [text for by, text, _ in before if "shuts now" in str(text)]  # what a worker says isn't in here
    office.answer(asked, ["yes"])
    office.until(lambda: office.store.tasks()[0]["tidied"], "the end")
    assert office.store.tasks()[0]["state"] == "done" and (repo / "gate.txt").exists()
    assert len({one.id for one in office.tools.opened}) == 3  # the lead, the builder and one reviewer


def test_what_the_owner_does_goes_to_whom_it_belongs(office, chat, on):
    lead = office.lead(chat)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    (talk,) = office.store.state()["worker_conversations"]
    office.say(talk["id"], "Paint it green.")
    office.until(lambda: "Paint it green." in worker.got, "it")
    assert not [text for text in lead.got if "green" in text]
    office.team.opened(talk["id"])
    office.team.stop(talk["id"])
    assert worker._over.is_set() and not lead._over.is_set()
    task = office.store.tasks()[0]["id"]
    office.until(lambda: [one for one in office.store.state()["decisions"] if one["kind"] == "held"], "it")
    office.team.again(talk["id"])
    again = office.until(lambda: [one for one in office.tools.opened if one not in (lead, worker) and one.got], "it")
    assert len(again) == 1
    with pytest.raises(AeError):
        office.team.fresh(talk["id"])
    with pytest.raises(AeError, match="no builder with abacus"):
        office.team.use(task, "builder", "abacus")
    office.team.use(task, "builder", "codex", "small")
    assert again[0]._over.is_set()
    plan = office.question("work")["about"]["workflow"]
    assert (plan[0]["tool"], plan[0]["model"], plan[1]["tool"]) == ("codex", "small", "codex")
    office.team.drop(task, "No need.")
    assert office.store.tasks()[0]["state"] == "dropped"


def test_stop_on_the_page_reaches_the_work(office, chat, on):
    lead = office.lead(chat)
    propose(lead)
    task = office.store.tasks()[0]["id"]
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    office.team.hold(task)
    assert worker._over.is_set() and office.store.work(task).task["held"] and not lead._over.is_set()
    office.team.carry_on(task)
    office.until(lambda: [one for one in office.tools.opened if one not in (lead, worker) and one.got], "the next one")


def test_it_can_be_ended_while_everyone_is_at_work(office, chat, on):
    propose(office.lead(chat))
    office.answer(office.question("work"), ["yes"])
    office.worker()
    office.close()
    office.open()
    (attempt, *_) = office.store.state()["attempts"]
    assert (attempt["state"], attempt["why"]) == ("stopped", "ae stopped")


def test_off_stops_the_agent_at_once_and_the_try_too(office, chat, on, ran):  # noqa: F811
    lead, begun, go = office.lead(chat), threading.Event(), threading.Event()
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    ran.does = lambda folder: (begun.set(), go.wait(60))
    lead.uses("offer_work", checks="make other")
    office.answer(office.question("switch"), ["yes"])
    assert patience.comes(begun)
    off = threading.Thread(target=office.team.switch_off, args=(office.store.project_of(chat)["id"],))
    off.start()
    assert patience.comes(worker._over) and off.is_alive()
    (_, stop), = office.team.works.trials._going.values()
    assert patience.comes(stop)
    go.set()
    patience.ends(off)
    assert not off.is_alive() and not office.team.works.trials._going


def test_work_for_github_can_be_proposed_again_once_the_project_stays_on_this_laptop(office, chat, origin, ran):  # noqa: F811
    lead = office.lead(chat)
    switch_on(office, lead, lands="github")
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    office.worker()
    switch_on(office, lead, lands="laptop")
    task = office.store.tasks()[0]
    worked, told = lead.uses("propose_work", work=task["id"][:8], changed="It stays on this laptop.")
    assert worked, told
    now = office.store.tasks()[0]["agreed"]
    assert now["lands"] == "laptop" and now["into"] == "main"


def test_who_builds_and_reviews_goes_by_the_tickets_level(office, chat, on):
    lead = office.lead(chat)
    store = tickets_of(office.store.state()["projects"][0])
    said = propose(lead, reviewer={"tool": "claude"})
    assert "built by Claude Code (sonnet, medium)" in said and "It's everyday work, as its ticket says" in said
    first = office.question("work")
    assert first["about"]["agreed"]["level"] == "everyday"
    store.edit("1", tickets.Changes(level="risky", why="It could lose work."))
    said = lead.uses("propose_work", work=first["task"][:8])[1]
    assert "built by Claude Code (opus, high), reviewed by Claude Code (opus, high)," in said and "It's risky" in said
    assert office.question("work")["about"]["agreed"]["level"] == "risky"
