"""A new feature goes as far as "Can it be built", and is then a build on Plan and backlog. One that was under way before
keeps all its steps."""

import pytest

from ae import tickets
from ae.errors import AeError
from ae.service import live as service
from ae.service.desk import Desk
from ae.service.known import tickets_of
from ae.service.store import Store

EXAMPLE = {"goes_in": "3 paid orders.", "comes_out": "A file at 02:00.", "failure": "It tries again each hour."}
BUILDER = {"tool": "claude", "model": "m", "effort": "e"}


@pytest.fixture
def made(tmp_path):
    store = Store(tmp_path / "ae.db")
    project = store.make_project("shop")["project"]
    yield store, project["id"], tickets_of(project), service.of(store)
    store.close()


def feature(store, project, face="back", press="new", **more):
    chat = store.start_flow(project, "feature", "Orders overnight.", "prove", press, **more)["id"]
    flow = store.flow_of(chat)["id"]
    store.flow_step_by_lead(chat, "Interview", "The orders go out.", False,
                            interview={"agreed": ["Overnight"], "still_open": [], "face": face, "face_why": "So it is."})
    store.flow_agree(flow, f"agree {press}")
    return chat, flow


def looked(store, flow, press="looked"):
    store.flow_skip(flow, "buildable", press)


def finished(store, project, press="new"):
    chat, flow = feature(store, project, press=press)
    store.flow_step_by_lead(chat, "Example", "", False, example=EXAMPLE)
    store.flow_sign_example(flow, EXAMPLE, f"sign {press}")
    looked(store, flow, f"looked {press}")
    return chat, flow


def steps(store, chat):
    return [one["block"] for one in store.flow_of(chat)["steps"]]


def tool(store, project, chat):
    return next(one for one in Desk(store, store.project(project), chat).tools() if one.name == "review_build").does


def switched(store):
    store.switched = lambda _: {"/repo": {}}


def test_a_new_feature_ends_at_can_it_be_built(made):
    store, project, _, _ = made
    chat, _ = finished(store, project)
    assert steps(store, chat) == ["interview", "design", "buildable"]
    assert store.flow_of(chat)["at"] == ""
    with store._reading():
        notes = [one["text"] for one in store._all("entry", "conversation = ? AND kind = 'note'", chat)]
    assert any("Plan and backlog" in one for one in notes)


def test_it_is_then_a_build_with_one_ticket_for_the_whole_feature(made):
    store, project, tracker, live = made
    finished(store, project)
    view = live.view(project)
    (build,) = view["builds"]
    (ticket,) = build["tickets"]
    assert build["look"] == "draft" and build["outcome"] == "The orders go out."
    words = tracker.show(ticket["id"]).text
    assert "Overnight" in words and "3 paid orders." in words and tracker.show(ticket["id"]).status == "ready"
    # Read again, and after it's been moved about, it's handed over once only.
    live.move(project, [ticket["id"]], "backlog")
    view = live.view(project)
    assert view["builds"] == [] and [one["id"] for one in view["backlog"]] == [ticket["id"]]


def test_a_feature_that_was_under_way_keeps_all_its_steps_and_makes_no_build(made):
    store, project, _, live = made
    chat, flow = feature(store, project, onto_build=False)
    store.flow_step_by_lead(chat, "Example", "", False, example=EXAMPLE)
    store.flow_sign_example(flow, EXAMPLE, "sign")
    looked(store, flow)
    assert steps(store, chat) == ["interview", "design", "buildable", "plan", "review", "build", "check"]
    assert store.flow_of(chat)["at"] == "plan" and live.view(project)["builds"] == []


def test_the_lead_planning_it_swaps_the_one_ticket_for_the_real_ones(made):
    store, project, tracker, live = made
    finished(store, project)
    view = live.view(project)
    build, whole = view["builds"][0]["id"], view["builds"][0]["tickets"][0]["id"]
    view = live.review(project, build)
    chat = view.pop("tell")
    tool(store, project, chat)({"build": build, "verdict": "plan", "why": "It's more than one piece."})
    view = live.review(project, build)
    chat = view.pop("tell")
    tool(store, project, chat)({"build": build, "verdict": "ready", "tickets": [], "add": [
        {"title": "Write the file", "text": "At 02:00.", "minutes": 30},
        {"title": "Try again", "text": "Each hour.", "minutes": 30}]})
    (its,) = live.view(project)["builds"]
    assert [one["title"] for one in its["tickets"]] == ["Write the file", "Try again"] and its["look"] == "ready"
    assert tracker.show(whole).status == "dropped"


def test_the_design_can_be_changed_until_the_build_starts_and_not_after(made):
    store, project, _, live = made
    chat, flow = finished(store, project)
    (build,) = live.view(project)["builds"]
    view = live.review(project, build["id"])
    lead = view.pop("tell")
    tool(store, project, lead)({"build": build["id"], "verdict": "ready",
                               "tickets": [{"ticket": build["tickets"][0]["id"], "minutes": 30}]})
    switched(store)
    store.flow_back(flow, "design", "back")
    with pytest.raises(AeError, match="being changed"):
        live.start(project, build["id"], "too soon")
    store.flow_step_by_lead(chat, "Example", "", False, example={**EXAMPLE, "comes_out": "A file at 03:00."})
    store.flow_sign_example(flow, {**EXAMPLE, "comes_out": "A file at 03:00."}, "sign anew")
    looked(store, flow, "looked anew")
    (its,) = live.view(project)["builds"]
    assert its["look"] == "draft" and "03:00" in its["tickets"][0]["text"] and its["id"] == build["id"]
    view = live.review(project, build["id"])
    lead = view.pop("tell")
    tool(store, project, lead)({"build": build["id"], "verdict": "ready",
                               "tickets": [{"ticket": its["tickets"][0]["id"], "minutes": 30}]})
    live.start(project, build["id"], "go")
    with pytest.raises(AeError, match="has started"):
        store.flow_back(flow, "design", "too late")


def test_a_front_end_features_signed_design_goes_with_the_build(made):
    store, project, _, live = made
    chat, flow = feature(store, project, face="front")
    task = store.ask_for_designs(chat, ticket="", title="The page", agent=BUILDER, agreed={
        "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main",
        "lands": "laptop"})
    drawn = store.keep_designs(chat, "The page", 1, repo="/gone", sha="0" * 40, designs=[
        {"key": "A", "name": "Way A", "line": "A button.", "good": "", "bad": "", "look": [], "file": "a.html"}],
        pick="", says="", task=task["id"])["id"]
    store.flow_sign(flow, drawn, "A", "sign")
    looked(store, flow)
    (build,) = live.view(project)["builds"]
    assert (build["design"]["set"], build["design"]["key"], build["design"]["conversation"]) == (drawn, "A", chat)
