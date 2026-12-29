"""What a stream is, and what can become of one."""

import pytest

from ae.rules import streams as rules


def stream(id="a", *after, state=rules.PLANNED, status="ready", began=None):
    return {"id": id, "title": f"Stream {id}", "state": state, "status": status, "began": began, "comes_after": list(after)}


@pytest.mark.parametrize(("text", "outcome"), [
    ("Orders arrive the same day.\n\nAgreed: no weekends.", "Orders arrive the same day."),
    ("\n\nOrders arrive\nthe same day.\n", "Orders arrive the same day."),
    ("", ""),
])
def test_the_outcome_is_the_first_paragraph_of_the_epic(text, outcome):
    assert rules.outcome(text) == outcome


@pytest.mark.parametrize(("now", "then"), [
    (stream(), "planned"),
    (stream(status="done", state="done"), "planned"),  # opened again
    (stream(status="done", state="done", began="then"), "paused"),  # nothing goes on by itself
    (stream(state="done"), "done"),  # ae ended it, and its epic was open all along
    (stream(state="paused", began="then"), "paused"),
])
def test_an_epic_that_is_open(now, then):
    assert rules.after_a_look(now, "ready") == then


@pytest.mark.parametrize("status", ["done", "dropped"])
@pytest.mark.parametrize("state", ["planned", "under way", "paused"])
def test_an_epic_that_was_closed_ends_its_stream(state, status):
    assert rules.after_a_look(stream(state=state), status) == status


def test_what_can_come_next():
    def may(state):
        return {one for one in rules.STATES if not rules.why_not_state(stream(state=state), one)}

    assert may("planned") == {"planned", "under way", "done", "dropped"}
    assert may("under way") == {"under way", "paused", "done", "dropped"}
    assert may("paused") == {"paused", "under way", "done", "dropped"}
    assert may("done") == {"done", "under way"}
    assert may("dropped") == {"dropped", "planned", "under way"}
    assert rules.why_not_state(stream(), "asleep")


def test_a_stream_has_the_phases_it_needs_in_their_own_order():
    assert not rules.why_not_phases(["plan", "build", "uat"], "build")
    assert not rules.why_not_phases(list(rules.PHASES), "qa")
    for phases, phase in ([], "plan"), (["build", "plan"], "plan"), (["plan", "plan"], "plan"), (["plan", "rest"], "plan"), (["plan"], "build"):
        assert rules.why_not_phases(phases, phase)


def test_no_stream_comes_after_itself():
    all_ = [stream("a"), stream("b", "a"), stream("c", "b"), stream("d")]
    assert not rules.why_not_after(all_, "c", ["a", "d"])
    assert not rules.why_not_after(all_, "a", [])
    assert "itself" in rules.why_not_after(all_, "a", ["a"])
    assert "itself" in rules.why_not_after(all_, "a", ["d", "c"])
    assert "same project" in rules.why_not_after(all_, "a", ["elsewhere"])


def test_those_that_are_named_go_first_and_the_others_keep_their_order():
    assert rules.in_order([stream("a"), stream("b"), stream("c")], ["c"]) == ["c", "a", "b"]
