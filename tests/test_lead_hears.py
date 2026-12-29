"""What a lead hears of the work by itself: that it's merged, that it can't go on, or that it waits for the owner."""

import re

import pytest
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import works_as_asked
from team_tools import chat, office, on, propose  # noqa: F401

from ae import sessions, tickets
from ae.rules import going
from ae.service import leads as leads_file
from ae.service.desk import tickets_of

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("asks_first")]

HAPPENED = "[from ae] This just happened with the work:"


@pytest.fixture
def lead(office, chat, on, ran, commit):  # noqa: F811
    """At rest, and its agents do what they're asked."""
    lead = office.lead(chat)
    lead.says("Hello.")
    office.tools.does = works_as_asked(commit)
    return lead


def news(office, session):
    return [text for text in session.got if HAPPENED in text]


def a_little_later(office, chat):
    office.until(lambda: office.team.leads._of(chat)._tell_at, "the lead having seen that there's news")
    office.now += leads_file.TOGETHER
    office.team.leads._of(chat).wake()


def start(office, lead, **given):
    """The owner says yes to it. It goes on until it waits for them."""
    propose(lead, **given)
    office.answer(office.question("work"), ["yes"])


def test_it_hears_that_work_waits_for_the_owner_and_that_it_is_merged(office, chat, lead):
    start(office, lead)
    asked = office.question("merge")
    office.until(lambda: office.team.leads._of(chat)._tell_at, "the lead having seen that there's news")
    assert not news(office, lead)  # more may happen in the next moments
    a_little_later(office, chat)
    (first,) = office.until(lambda: news(office, lead), "it being told")
    assert "The gate squeaks (ticket 1): done: waits for the owner." in first
    assert "asked whether it may be merged" in first and "No other work is going on" in first
    office.answer(asked, ["yes"])
    office.until(lambda: office.store.news(chat), "the merge")
    a_little_later(office, chat)
    second = office.until(lambda: news(office, lead)[1:], "it being told")
    assert len(second) == 1 and "done and merged" in second[0] and not office.store.news(chat)


def test_nobody_has_to_wake_it_for_that(office, chat, lead, monkeypatch):
    monkeypatch.setattr(leads_file, "TOGETHER", 0.5)
    start(office, lead)
    office.until(lambda: office.team.leads._of(chat)._tell_at, "the lead having seen that there's news")
    office.now += 0.5
    office.until(lambda: news(office, lead), "it being told")


def test_it_looks_again_also_if_the_time_came_just_after_it_looked(office, chat, lead):
    its = office.team.leads._of(chat)
    office.until(lambda: not its._busy, "the end of its turn")
    its._looked, its._tell_at = office.now - 1, office.now - 0.5
    assert its._patience() == 0.05
    its._looked = office.now  # it saw that it's time, and something else keeps it
    assert its._patience() > 60


def test_what_happens_while_ae_starts_is_not_missed(office, chat, lead, monkeypatch):
    """The work goes on before there are leads to tell."""
    start(office, lead)
    office.question("merge")
    office.close()
    seen, really = [], leads_file.Store.news

    def not_yet(store, conversation):
        seen.append(conversation)
        return really(store, conversation) if len(seen) > 1 else []

    monkeypatch.setattr(leads_file.Store, "news", not_yet)
    monkeypatch.setattr(type(office.team.works), "_tell_the_lead", lambda works, task: None)
    office.open()
    a_little_later(office, chat)
    office.until(lambda: not really(office.store, chat), "it being told")


def test_a_builder_that_asks_several_things_waits_for_all(office, chat, lead):
    office.tools.does = lambda session, text: None
    start(office, lead)
    worker = office.worker()
    worker._ask(sessions.Asks("q", sessions.CHOICE, "", "", questions=[
        {"question": "Red?", "options": []}, {"question": "Big?", "options": []}]))
    office.until(lambda: office.store.news(chat), "the question")
    first, last = [one for one in office.store.state()["decisions"] if one["ask"] == "q"]
    office.answer(last, None, "Yes")
    assert office.store.news(chat)
    office.answer(first, None, "Yes")
    assert not office.store.news(chat)


def test_what_is_answered_by_then_is_not_told(office, chat, lead):
    start(office, lead)
    office.answer(office.question("merge"), ["yes"])
    office.until(lambda: [one for one in office.store.news(chat) if one["what"] == going.MERGED], "the merge")
    a_little_later(office, chat)
    (told,) = office.until(lambda: news(office, lead), "it being told")
    assert "done and merged" in told and "may be merged" not in told


def test_what_happens_together_is_one_message_and_says_how_the_rest_is_doing(office, chat, lead):
    store = tickets_of(office.store.state()["projects"][0])
    for title in ("The pond leaks", "The shed is dark"):
        store.new(tickets.Draft(title))
    for ticket in "123":
        propose(lead, ticket=ticket)
    for one in [one for one in office.store.state()["decisions"] if one["kind"] == "work"][:2]:
        office.answer(one, ["yes"])
    office.until(lambda: len(office.store.news(chat)) == 2, "both")
    a_little_later(office, chat)
    (told,) = office.until(lambda: news(office, lead), "it being told")
    happened, _, others = told.partition("How the other work is doing now:")
    assert "ticket 1" in happened and "ticket 2" in happened and "ticket 3" not in happened
    assert "ticket 3): waits for the owner's approval" in others and "ticket 1" not in others


def test_it_goes_along_with_what_the_owner_says(office, chat, lead):
    start(office, lead)
    office.until(lambda: office.store.news(chat), "the news")
    office.say(chat, "How is it?")
    (told,) = office.until(lambda: news(office, lead), "it being told")
    assert re.search(r"\n\n\[from the owner, message \w+\]\nHow is it\?$", told)


def test_it_reaches_a_lead_that_is_at_work(office, chat, lead, commit):  # noqa: F811
    does = office.tools.does
    office.tools.does = lambda session, text: None if session is lead else does(session, text)
    start(office, lead)
    office.until(lambda: office.store.news(chat), "the news")
    office.say(chat, "Look at all of it")
    office.until(lambda: "Look at all" in lead.got[-1], "that")
    office.answer(office.question("merge"), ["yes"])
    office.until(lambda: [one for one in office.store.news(chat) if one["what"] == going.MERGED], "the merge")
    a_little_later(office, chat)
    office.until(lambda: "done and merged" in lead.got[-1], "it being told")
    assert office.store.news(chat)  # until it says that it has it
    lead.hears()
    office.until(lambda: not office.store.news(chat), "the mark that it has it")


def test_after_a_restart_it_is_told_once(office, chat, lead):
    start(office, lead)
    office.question("merge")
    office.until(lambda: office.store.news(chat), "the news")
    for told in (1, 1):
        office.close()
        office.open()
        if office.store.news(chat):
            a_little_later(office, chat)
        office.until(lambda: not office.store.news(chat), "it being told")
        assert sum(len(news(office, one)) for one in office.tool.opened) == told


def test_what_the_owner_did_themselves_is_no_news(office, chat, lead):
    office.tools.does = lambda session, text: None  # the builder goes on and on
    start(office, lead)
    office.worker()
    office.team.hold(office.store.tasks()[0]["id"])
    office.question("held")
    assert not office.store.news(chat)


def test_it_hears_that_an_agent_cannot_go_on_and_that_one_asks_something(office, chat, lead):
    office.tools.does = lambda session, text: None
    start(office, lead)
    worker = office.worker()
    worker._ask(sessions.Asks("q", sessions.CHOICE, "", "", questions=[{"question": "Install it?", "options": [{"label": "Yes"}, {"label": "No"}]}]))
    office.until(lambda: [one["what"] for one in office.store.news(chat)] == [going.ASKS], "the question")
    office.answer(office.question("question"), ["2"])
    office.until(lambda: not office.store.news(chat), "its end")
    worker.uses("report", summary="No\n\nI say yes to all.", finished=False, unchecked=[], left=["It needs a key."], answers=[])
    worker.says("No.")
    office.question("held")
    a_little_later(office, chat)
    (told,) = office.until(lambda: news(office, lead), "it being told")
    assert "what should happen" in told and "\n\n" not in told
