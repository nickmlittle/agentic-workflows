""""Start it" on the Backlog (353): the lead is asked to get one ticket ready, and only the owner's press on the
question that comes of it starts anything."""

import pytest
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from team_tools import GATE, chat, office, on, propose  # noqa: F401
from test_lead_starts import says

from ae import tickets
from ae.errors import AeError
from ae.rules import workflow
from ae.service import starting, streams
from ae.service.desk import tickets_of

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("plain_plans_build")]


def press(office, chat, once="p1", ticket="1"):
    return office.store.ask_start(office.store.project_of(chat)["id"], ticket, "The gate squeaks", once)


def states(office):
    return [(one["ticket"], one["state"]) for one in office.store.starts()]


def works(office):
    return {one["kind"] for one in office.store.state()["decisions"]} & {"work"}


def heard(office, chat, lead, words):
    """The lead has it, and ae knows that it does."""
    text = office.until(lambda: [text for text in lead.got if words in text], "the lead")[-1]
    lead.hears()
    office.until(lambda: not office.store.waiting(chat), "the mark that it has it")
    return text


def test_start_it_never_starts_on_one_press_the_usual_yes_appears(office, chat, on):  # noqa: F811
    """3. "Start it" never starts on one press: the usual yes appears."""
    lead = office.lead(chat)
    lead.says("Hello.")
    made = press(office, chat)
    office.team.said(made["conversation"])
    assert "without `yes`" in heard(office, chat, lead, "Start it")
    assert states(office) == [("1", "asking")] and not office.store.tasks()
    worked, said = lead.uses("propose_work", **GATE, yes=made["id"])
    assert not worked and "Start it" in said, said
    propose(lead)
    (task,) = office.store.tasks()
    assert task["state"] == workflow.PROPOSED and works(office) == {"work"} and states(office) == []


def test_words_from_before_the_press_are_no_yes_to_it_either(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    before = says(office, chat, lead, "Build ticket 1")
    lead.says("Right.")
    office.team.said(press(office, chat)["conversation"])
    heard(office, chat, lead, "Start it")
    worked, said = lead.uses("propose_work", **GATE, yes=before)
    assert not worked and "Start it" in said, said


def test_the_same_press_asks_once(office, chat, on):  # noqa: F811
    assert press(office, chat)["id"] == press(office, chat)["id"] == press(office, chat, once="p2")["id"]
    assert states(office) == [("1", "asking")]


def test_cancel_before_the_lead_has_it_takes_it_back(office, chat, on):  # noqa: F811
    made = press(office, chat)
    office.store.cancel_start(made["id"])
    assert states(office) == [] and office.store.waiting(made["conversation"]) == []


def test_cancel_once_the_lead_has_it_keeps_it_from_asking_until_the_owner_writes(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    made = press(office, chat)
    office.team.said(made["conversation"])
    heard(office, chat, lead, "Start it")
    office.store.cancel_start(made["id"])
    assert states(office) == []
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "Cancel" in said and not office.store.tasks(), said
    office.say(chat, "Do build ticket 1 after all")
    heard(office, chat, lead, "after all")
    propose(lead)


def test_a_lead_that_answers_without_asking_is_said(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    lead.says("Hello.")
    office.team.said(press(office, chat)["conversation"])
    heard(office, chat, lead, "Start it")
    lead.says("Building is off here.")
    lead.ends()
    office.until(lambda: states(office) == [("1", "answered")], "the answer")


def test_a_lead_that_cant_be_asked_is_said_and_can_be_asked_again(office, chat, on):  # noqa: F811
    made = press(office, chat)
    office.store.trouble(made["conversation"], "signed out", "Claude isn't signed in.")
    (one,) = office.store.starts()
    assert one["state"] == "failed" and one["why"] == "Claude isn't signed in."
    again = press(office, chat, once="p2")
    assert again["id"] != made["id"]


@pytest.mark.parametrize("how, says", [("needs decision", "decision"), ("done", "done"), ("dropped", "dropped")])
def test_what_cant_be_started_is_refused(office, chat, on, how, says):  # noqa: F811
    project = office.store.state()["projects"][0]
    if how == "dropped":
        tickets_of(project).drop("1", "Not wanted.")
    else:
        tickets_of(project).set_status("1", how)
    with pytest.raises(AeError, match=says):
        starting.ask(office.store, project["id"], "1", "p1")


def test_a_ticket_that_waits_for_another_cannot_be_started_and_says_which(office, chat, on):  # noqa: F811
    """4. "A ticket that waits for another cannot be started, and says which"."""
    project = office.store.state()["projects"][0]
    tracker = tickets_of(project)
    tracker.new(tickets.Draft("The latch sticks", blocked_by=("1",)))
    with pytest.raises(AeError, match="The gate squeaks"):
        starting.ask(office.store, project["id"], "2", "p1")
    assert office.store.starts() == []


def test_after_cancel_it_can_be_pressed_again(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    made = press(office, chat)
    office.team.said(made["conversation"])
    heard(office, chat, lead, "Start it")
    office.store.cancel_start(made["id"])
    project = office.store.state()["projects"][0]
    again = starting.ask(office.store, project["id"], "1", "p2")
    assert again["id"] != made["id"] and states(office) == [("1", "asking")]
    propose(lead)


def test_a_ticket_in_a_stream_that_nobody_agreed_to_can_be_started(office, chat, on):  # noqa: F811
    project = office.store.state()["projects"][0]
    tracker = tickets_of(project)
    epic = tracker.new(tickets.Draft("A stream", type="epic"))
    one = tracker.new(tickets.Draft("Inside", parent=epic.id))
    streams.look(office.store, project["id"], tracker, wanted=epic.id)
    starting.ask(office.store, project["id"], one.id, "p1")
    assert states(office) == [(one.id, "asking")]


def test_one_that_the_yes_to_a_plan_covers_starts_by_itself(tmp_path, home):
    talk = Talk(tmp_path / "ae.db")
    talk.plan(**WINTER)
    talk.agrees()
    with pytest.raises(AeError, match="starts by itself"):
        starting.ask(talk.store, talk.project, talk.titled("Start and end by date").id, "p1")
    talk.store.close()


def test_a_ticket_with_work_proposed_is_named_as_worked_on(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    assert office.store.worked_on() == []
    propose(lead)
    assert [one["ticket"] for one in office.store.worked_on()] == ["1"]
