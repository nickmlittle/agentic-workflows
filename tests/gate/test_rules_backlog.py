"""What each change to a ticket does, and which of them a yes covers."""

import pytest

from ae.errors import AeError
from ae.rules import backlog

ALLOWED = {"type": ("feature", "bug", "epic"), "priority": ("high", "medium", "low"),
           "status": ("idea", "ready", "later", "done")}


def ticket(id, **more):
    usual = {"title": f"Ticket {id}", "text": f"Text {id}", "type": "feature", "priority": "medium",
             "status": "idea", "touches": "", "parent": "", "blocked_by": (), "comments": ()}
    return {"id": id, **usual, **more}


TICKETS = {one["id"]: one for one in (
    ticket("7"), ticket("8", blocked_by=("7",)), ticket("9", parent="8"), ticket("10", status="done"))}


def plan(**change):
    return backlog.plan({"why": "It's smaller", **change}, TICKETS, ALLOWED)


def test_a_new_ticket():
    row = plan(kind="add", title="Water the beans", text="Daily", blocked_by=["#7"], parent="8")
    assert (row["what"], row["title"], row["now"], row["saw"]) == (
        "Add a ticket", "Water the beans", "Not there.", {})
    assert row["steps"] == [{"do": "new", "draft": {
        "title": "Water the beans", "text": "Daily", "type": "feature", "priority": "medium", "status": "idea",
        "touches": "", "parent": "8", "blocked_by": ["7"]}}]
    assert row["then"] == "Water the beans (feature, medium, idea, part of 8, waits for 7)\nDaily"


@pytest.mark.parametrize("change, what", [
    ({"priority": "high"}, "Raise 7 to high"), ({"priority": "low"}, "Lower 7 to low"),
    ({"status": "ready"}, "Set 7 to ready"), ({"text": "New"}, "Rewrite 7"), ({"title": "New"}, "Rewrite 7"),
    ({"comment": "Beans"}, "Add to 7"), ({"priority": "low", "status": "later"}, "Lower 7 to low, and set it to later"),
    ({"text": "New", "status": "done"}, "Rewrite 7, and set it to done"),
    ({"parent": "8"}, "Add to 7"), ({"touches": "beds"}, "Change 7"),
    ({"text": "New", "priority": "high", "comment": "x"}, "Rewrite 7, and raise it to high, and add to it"),
])
def test_an_edit_is_called_what_it_does(change, what):
    assert plan(kind="edit", ticket="7", **change)["what"] == what


def test_taking_something_away_is_not_called_adding():
    assert plan(kind="edit", ticket="8", blocked_by=[])["what"] == "Change what 8 belongs to or waits for"
    assert plan(kind="edit", ticket="9", parent="")["what"] == "Change what 9 belongs to or waits for"


def test_an_edit_shows_all_that_it_does_and_does_no_more():
    row = plan(kind="edit", ticket="#8", priority="high", type="feature", blocked_by=["9"], parent="7",
               status="ready", comment="Agreed")
    assert row["now"].splitlines() == ["Priority: medium", "Status: idea", "Part of: nothing", "Waits for: 7"]
    assert row["then"].splitlines() == [
        "Priority: high", "Status: ready", "Part of: 7", "Waits for: 9", "A comment: Agreed"]
    assert row["steps"] == [
        {"do": "edit", "ticket": "8", "set": {"priority": "high"}, "no_parent": False, "not_blocked_by": ["7"]},
        {"do": "link", "ticket": "8", "parent": "7", "blocked_by": ["9"]},
        {"do": "comment", "ticket": "8", "text": "Agreed"},
        {"do": "status", "ticket": "8", "status": "ready"},
    ]
    assert row["saw"] == {"8": {"priority": "medium", "status": "idea", "parent": "", "blocked_by": "7"}}


def test_leaving_an_epic():
    row = plan(kind="edit", ticket="9", parent="")
    assert row["steps"] == [{"do": "edit", "ticket": "9", "set": {}, "no_parent": True, "not_blocked_by": []}]


def test_dropping_says_it_was_not_delivered_and_who_waits():
    row = plan(kind="drop", ticket="7")
    assert row["what"] == "Close 7 as dropped"
    assert "8 waits for it" in row["then"]
    assert row["steps"] == [{"do": "drop", "ticket": "7", "reason": "It's smaller", "replaced_by": []}]


def test_joining_keeps_the_other_and_closes_this_one():
    row = plan(kind="join", ticket="7", into="8", text="Both")
    assert row["what"] == "Join 7 into 8"
    assert [step["do"] for step in row["steps"]] == ["edit", "drop"]
    assert row["steps"][1]["replaced_by"] == ["8"]
    assert "8: Text 8" in row["now"] and "8: Both" in row["then"]
    assert set(row["saw"]) == {"7", "8"}


def test_splitting_adds_the_new_ones_before_it_makes_this_one_smaller():
    row = plan(kind="split", ticket="7", text="First half", parts=[{"title": "Second half"}])
    assert row["what"] == "Split 7 in two"
    assert [step["do"] for step in row["steps"]] == ["new", "edit"]
    assert "New: Second half" in row["then"]
    row = plan(kind="split", ticket="7", text="First half", status="done", parts=[{"title": "Second half"}])
    assert row["what"] == "Split 7 in two, and set it to done"


@pytest.mark.parametrize("change", [
    {"kind": "burn"}, {"kind": "add"}, {"kind": "add", "title": " "}, {"kind": "add", "title": "a\nb"},
    {"kind": "add", "title": "x", "priority": "huge"}, {"kind": "add", "title": "x", "parent": "77"},
    {"kind": "edit", "ticket": "7"}, {"kind": "edit", "ticket": "7", "priority": "medium"},
    {"kind": "edit", "ticket": "77", "text": "x"}, {"kind": "edit", "text": "x"},
    {"kind": "edit", "ticket": "10", "text": "x"}, {"kind": "edit", "ticket": "7", "parent": "7"},
    {"kind": "edit", "ticket": "7", "text": "x", "why": " "}, {"kind": "join", "ticket": "7", "into": "7"},
    {"kind": "split", "ticket": "7", "text": "x"},
])
def test_what_makes_no_sense_is_refused(change):
    with pytest.raises(AeError):
        plan(**change)


def everything():
    return backlog.plan_all([
        {"kind": "edit", "ticket": "7", "priority": "high", "why": "a"},
        {"kind": "drop", "ticket": "8", "why": "b"},
        {"kind": "add", "title": "New", "why": "c"},
    ], TICKETS, ALLOWED)


@pytest.mark.parametrize("choices, ids", [
    (["1", "2", "3"], ["1", "2", "3"]), (["3"], ["3"]), ([], []), (None, []), (["9"], []),
])
def test_a_yes_covers_only_what_was_ticked(choices, ids):
    assert [row["id"] for row in backlog.covered(everything(), choices)] == ids


def test_what_was_made_is_not_made_again():
    outcome = {"1": {"state": backlog.MADE}, "2": {"state": backlog.FAILED}}
    assert [row["id"] for row in backlog.to_make(everything(), ["1", "2", "3"], outcome)] == ["2", "3"]
    assert [row["id"] for row in backlog.to_make(everything(), ["1"], outcome)] == []


@pytest.mark.parametrize("pair", [
    [{"kind": "edit", "ticket": "7", "text": "a"}, {"kind": "edit", "ticket": "7", "text": "b"}],
    [{"kind": "edit", "ticket": "7", "priority": "high"}, {"kind": "edit", "ticket": "7", "priority": "low"}],
    [{"kind": "drop", "ticket": "7"}, {"kind": "drop", "ticket": "7"}],
    [{"kind": "drop", "ticket": "7"}, {"kind": "edit", "ticket": "7", "text": "b"}],
    [],
])
def test_two_that_get_in_each_others_way_are_refused(pair):
    with pytest.raises(AeError):
        backlog.plan_all([{"why": "x", **one} for one in pair], TICKETS, ALLOWED)


def test_a_ticket_that_changed_since_is_left_alone():
    row = plan(kind="edit", ticket="7", priority="high")
    assert backlog.changed_since(row, TICKETS) == ""
    assert backlog.changed_since(row, {"7": ticket("7", text="Other")}) == ""  # not what this is about
    assert "its priority" in backlog.changed_since(row, {"7": ticket("7", priority="low")})
    assert "isn't there" in backlog.changed_since(row, {})


def test_whether_a_step_was_made_before_ae_was_killed():
    new = plan(kind="add", title="Ticket 7", text="Text 7")["steps"][0]
    assert backlog.is_there(new, None, TICKETS.values()) == "7"
    assert backlog.is_there(plan(kind="add", title="Ticket 7")["steps"][0], None, TICKETS.values()) == ""
    drop = {"do": "drop", "ticket": "7", "reason": "Small", "replaced_by": []}
    assert backlog.is_there(drop, ticket("7", status="dropped"), ()) == "7"
    assert backlog.is_there(drop, ticket("7", comments=("Dropped: Small",)), ()) == ""  # GitHub's comes first
    comment = {"do": "comment", "ticket": "7", "text": "Agreed"}
    assert backlog.is_there(comment, ticket("7", comments=("Agreed\n",)), ()) == "7"
    assert backlog.is_there(comment, ticket("7"), ()) == ""
    assert backlog.is_there({"do": "status", "ticket": "7", "status": "done"}, ticket("7"), ()) == ""
