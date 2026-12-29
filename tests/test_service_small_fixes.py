"""A small fix is work on a ticket that's in no stream. The owner's typed yes starts it, without "let her rip"."""

import pytest
from outside import commit, programs, ran  # noqa: F401
from planning_tools import Talk
from simulated_work import AGENTS, AGREED
from team_tools import chat, office, on, propose  # noqa: F401

from ae import tickets
from ae.errors import AeError
from ae.rules import rip, workflow
from ae.service import streams
from ae.service.desk import tickets_of


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    talk.agreed, talk.agents = AGREED, AGENTS
    yield talk
    talk.store.close()


def starts(talk, ticket="1", yes="", **more):
    piece = {"ticket": ticket, "title": "The gate", "agreed": {**talk.agreed, **more}, "agents": talk.agents}
    (one,) = talk.store.propose_together(talk.chat, [piece], yes)
    return one["id"]


def test_their_typed_yes_starts_a_small_fix_with_let_her_rip_off(talk):
    said = talk.says("Yes, fix the gate.")
    task = starts(talk, yes=said[:8])
    work = talk.store.work(task)
    assert workflow.approved(work) and work.rips is None
    assert work.decisions[0]["outcome"]["yes"]["words"] == "Yes, fix the gate."
    with pytest.raises(AeError, match="already"):  # and only once
        talk.store.drop(task, "")
        starts(talk, yes=said)


def test_a_ticket_in_a_stream_takes_their_press(talk):
    epic = talk.in_the_backlog("Winter sale", type="epic")
    ticket = talk.in_the_backlog("Sale price", parent=epic)
    assert streams.look(talk.store, talk.project, talk.tracker) == ""  # its stream isn't agreed to
    said = talk.says("Yes, build the sale price.")
    piece = {"ticket": ticket, "title": "Sale price", "agreed": talk.agreed, "agents": talk.agents, "epic": epic}
    with pytest.raises(AeError, match="stream"):
        talk.store.propose_together(talk.chat, [piece], said)


def test_what_takes_a_press_anyway_still_does(talk):
    said = talk.says("Yes, fix the gate.")
    with pytest.raises(AeError, match="press"):
        starts(talk, yes=said, into="release")


def test_tickets_are_not_made_on_it(talk):
    said = talk.says("Yes, add it.")
    with pytest.raises(AeError, match="off"):
        talk.store.make_on(talk.chat, "A bell", {"changes": []}, [], said)


def test_the_lead_is_given_the_name_of_each_message_to_say_yes_with(office, chat, on, repo, commit, programs, ran):  # noqa: F811
    lead = office.lead(chat)
    said = office.until(lambda: next((one for each in office.tools.opened for one in each.got if "Hello" in one), None), "their message")
    lead = next(each for each in office.tools.opened if said in each.got)
    assert "[from the owner, message " in said and said.endswith("]\nHello")
    assert "small fix" in lead.start.instructions
    name = said.split("message ")[-1].split("]")[0]
    propose(lead, yes=name)
    (task,) = office.store.tasks()
    office.until(lambda: workflow.approved(office.store.work(task["id"])), "it to be approved")


def test_the_lead_is_told_of_the_one_yes_that_stays_once_let_her_rip_is_off():
    assert "in no stream" in rip.told(False)


def test_a_ticket_under_an_epic_that_ae_had_not_looked_at_is_no_small_fix(office, chat, on, repo, commit, programs, ran):  # noqa: F811
    tracker = tickets_of(office.store.state()["projects"][0])
    epic = tracker.new(tickets.Draft("Winter sale", type="epic")).id
    ticket = tracker.new(tickets.Draft("Sale price", parent=epic)).id
    lead = office.lead(chat)
    said = office.until(lambda: next((one for each in office.tools.opened for one in each.got if "Hello" in one), None), "their message")
    worked, why = lead.uses("propose_work", ticket=ticket, what="The price shows.", right=["It does."], yes=said.split("message ")[-1].split("]")[0])
    assert not worked and "stream" in why, why
