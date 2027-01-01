"""Work that a flow starts from a stream's chat is that stream's: its chat, its designs and what Now shows of it."""

import sqlite3

import pytest
from planning_tools import WINTER, Talk
from simulated_work import AGREED

from ae.rules import decisions, streams, workflow
from ae.service import now, schema
from ae.service.streams import look


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    yield talk
    talk.store.close()


def a_stream(talk, state=streams.PLANNED):
    epic = talk.in_the_backlog("Winter sale", type="epic")
    assert look(talk.store, talk.project, talk.tracker, wanted=epic) == ""
    its = talk.store.stream_of(talk.project, epic)
    if state != streams.PLANNED:
        its = talk.store.change_stream(its["id"], state=streams.UNDER_WAY)
        its = talk.store.change_stream(its["id"], state=state)
    return its


def as_a_feature(talk):
    """The owner presses "Start it as a new feature": the new chat."""
    return talk.press(decisions.FEATURE)["outcome"]["feature"]


def planned_for(talk, stream):
    talk.plan(stream=stream["epic"], **WINTER)
    return as_a_feature(talk)


def designs_in(talk, chat):
    return talk.store.ask_for_designs(chat, ticket="", title="The sale page", agreed={**AGREED, "what": "The page.", "count": 1},
                                      agent={"tool": "claude", "model": "opus", "effort": "medium"})


def test_the_feature_of_a_streams_plan_is_a_chat_of_that_stream(talk):
    its = a_stream(talk)
    chat = planned_for(talk, its)
    assert talk.store.stream_talked_about(chat)["id"] == its["id"]


def test_a_plan_of_no_stream_made_in_a_streams_chat_starts_a_feature_of_that_stream(talk):
    its = a_stream(talk)
    talk.store.tie(talk.chat, its["id"])
    talk.plan(**WINTER)
    assert talk.store.stream_talked_about(as_a_feature(talk))["id"] == its["id"]


def test_a_feature_from_a_plain_chat_is_of_no_stream(talk):
    talk.plan(**WINTER)
    assert talk.store.stream_talked_about(as_a_feature(talk)) is None


def test_a_done_stream_is_under_way_again_once_a_feature_is_started_in_it(talk):
    its = a_stream(talk, streams.DONE)
    planned_for(talk, its)
    assert talk.store.stream(its["id"])["state"] == streams.UNDER_WAY
    assert look(talk.store, talk.project, talk.tracker) == ""
    assert talk.store.stream(its["id"])["state"] == streams.UNDER_WAY


def test_a_stream_in_planning_shows_as_under_way_while_a_flow_of_it_is_open(talk):
    its = a_stream(talk)
    chat = planned_for(talk, its)
    found = now.answer(talk.store)
    assert found["planned"] == []
    assert [one["id"] for project in found["projects"] for one in project["streams"]] == [its["id"]]
    asked = talk.store.ask(chat, "By email or on paper?", options=[{"id": "a", "label": "Email"}, {"id": "b", "label": "Paper"}])
    (wait,) = [one for one in now.answer(talk.store)["waits"] if one["decision"] == asked["id"]]
    assert (wait["stream"], wait["plan"]) == (its["id"], False)


def test_the_designs_of_such_a_flow_are_the_streams(talk):
    its = a_stream(talk)
    task = designs_in(talk, planned_for(talk, its))
    assert task["stream"] == its["id"]


def test_what_was_recorded_without_a_stream_is_put_right(talk, monkeypatch):
    its = a_stream(talk)
    chat = planned_for(talk, its)
    task = designs_in(talk, chat)
    talk.store.close()
    step = schema.STEPS.index((schema._tie_features_to_their_streams,))
    # Only that step is run again: the tables of later ones are here already.
    monkeypatch.setattr(schema, "STEPS", schema.STEPS[:step + 1])
    with sqlite3.connect(talk.path) as db:  # as ae recorded it before
        db.execute("UPDATE conversation SET stream = NULL WHERE id = ?", (chat,))
        db.execute("UPDATE task SET stream = NULL WHERE id = ?", (task["id"],))
        db.execute(f"PRAGMA user_version = {step}")
    db.close()
    talk.store = type(talk.store)(talk.path)
    assert talk.store.stream_talked_about(chat)["id"] == its["id"]
    assert [one["stream"] for one in talk.store.tasks() if one["id"] == task["id"]] == [its["id"]]
    assert workflow.is_design(talk.store.work(task["id"]).task)
