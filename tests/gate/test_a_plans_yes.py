"""The owner's yes to a stream's plan starts the tickets that they saw in it, and nothing else."""

import pytest
from planning_tools import WINTER, Talk
from simulated_work import a_moment_later

from ae.errors import AeError


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    yield talk
    talk.store.close()


@pytest.fixture
def agreed(talk):
    """The plan is agreed to and made. One of its two tickets waits for something open."""
    talk.plan(**WINTER)
    talk.agrees()
    a_moment_later()
    return talk


def test_nothing_starts_before_the_press(talk):
    ticket = talk.in_the_backlog("Old price crossed out")
    talk.says("Yes, agree and start all of it.")
    talk.plan(outcome="Sale prices show.", hours=1, tickets=[{"ticket": ticket}])
    task, started, _ = talk.work(ticket)
    assert not started and not talk.approved(task)


def test_the_yes_starts_what_it_showed_and_waits_for_nothing(agreed):
    free, waits = agreed.titled("Start and end by date").id, agreed.titled("Sale price in the basket").id
    task, started, _ = agreed.work(free)
    assert started and agreed.approved(task)
    other, started, _ = agreed.work(waits)
    assert not started and not agreed.approved(other)


def test_what_they_decide_about_what_was_open_frees_the_ticket_that_waited(agreed):
    waits = agreed.titled("Sale price in the basket").id
    agreed.says("Yes, the basket shows it too.")
    agreed.plan(settled=[{"open": "o1", "what": "The basket shows it too", "quote": "the basket shows it too"}])
    task, started, _ = agreed.work(waits)
    assert started and agreed.approved(task)


def test_a_ticket_that_came_into_the_plan_later_takes_another_yes(agreed):
    later = agreed.in_the_backlog("A banner")
    agreed.plan(tickets=[{"ticket": later}])
    assert not agreed.work(later)[1]
    assert agreed.asked()["options"][0]["label"] == "Agree"
    agreed.agrees()
    a_moment_later()
    assert agreed.store.work(agreed.store.tasks()[-1]["id"]).task["ticket"] == later


def test_a_yes_to_one_outcome_starts_nothing_for_another(agreed):
    agreed.plan(outcome="Everything is free in winter.")
    assert not agreed.work(agreed.titled("Start and end by date").id)[1]


def test_the_yes_starts_a_ticket_once(agreed):
    free = agreed.titled("Start and end by date").id
    task, started, _ = agreed.work(free)
    assert started
    agreed.store.drop(task, "Not like that.")
    again, started, why = agreed.work(free)
    assert not started and why and not agreed.approved(again)


def test_a_stream_that_is_paused_starts_nothing(agreed):
    agreed.store.change_stream(agreed.stream["id"], state="paused")
    assert not agreed.work(agreed.titled("Start and end by date").id)[1]


def test_work_that_goes_elsewhere_takes_its_own_press(agreed):
    task, started, why = agreed.work(agreed.titled("Start and end by date").id, into="release")
    assert not started and "somewhere else" in why and not agreed.approved(task)


def test_only_the_owners_own_words_are_ever_agreed(talk):
    talk.says("Can it end by itself?")
    for quote in ("end it by itself", "Can it end by itself"):
        with pytest.raises(AeError):
            talk.plan(outcome="X.", agreed=[{"what": "It ends by itself", "quote": quote}])
    assert talk.store.plans(talk.project) == []
