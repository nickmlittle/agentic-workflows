"""A new feature goes as far as "Can it be built", and is then a build on Plan and backlog. One that was under way before
keeps all its steps."""

import pytest

from ae import tickets
from ae.errors import AeError
from ae.rules import flows
from ae.service import live as service
from ae.service.leads import Leads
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


@pytest.mark.parametrize("cut_off", [None, 99.0])
def test_ae_starts_when_a_chats_latest_note_has_no_data(made, cut_off):
    """And a limit that was noted before that line still stands."""
    store, project, _, _ = made
    chat, flow = feature(store, project)
    store.flow_step_by_lead(chat, "Example", "", False, example=EXAMPLE)
    store.flow_sign_example(flow, EXAMPLE, "sign")
    if cut_off:
        store.trouble(chat, "limit", "Enough for now.", cut_off, cut=True)
    store.move_flow(flow, lambda run: flows.advance(run, {"looked": True}))  # the last move, with no line after it
    with store._reading():
        assert store._all("entry", "conversation = ? AND kind = 'note'", chat, order="place")[-1]["data"] == {}
    Leads(store, lambda name: None).close()
    assert store.cut_off_until(chat) == cut_off
    assert (store.trouble_now(chat) or {}).get("text") == ("Enough for now." if cut_off else None)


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
    ticket = build["tickets"][0]["id"]
    live.move(project, [ticket], "backlog")
    live.move(project, [ticket], "new")
    assert live.view(project)["builds"][0]["design"]["set"] == drawn


def reviewed(store, project, live, build, **more):
    view = live.review(project, build)
    chat = view.pop("tell")
    its = next(one for one in view["builds"] if one["id"] == build)
    tool(store, project, chat)({"build": build, "verdict": "ready",
                               "tickets": [{"ticket": one["id"], "minutes": 30} for one in its["tickets"]], **more})


def sign_anew(store, chat, flow):
    anew = {**EXAMPLE, "comes_out": "A file at 03:00."}
    store.flow_back(flow, "design", "back")
    store.flow_step_by_lead(chat, "Example", "", False, example=anew)
    store.flow_sign_example(flow, anew, "sign anew")
    looked(store, flow, "looked anew")


def test_start_building_does_not_go_by_a_review_from_before_a_new_sign_off(made):
    store, project, _, live = made
    chat, flow = finished(store, project)
    build = live.view(project)["builds"][0]["id"]
    reviewed(store, project, live, build)
    switched(store)
    sign_anew(store, chat, flow)  # and they press on a page that was read before
    with pytest.raises(AeError, match="reviewed"):
        live.start(project, build, "go")


def test_a_new_sign_off_after_planning_reaches_the_tickets_that_the_lead_wrote(made):
    store, project, tracker, live = made
    chat, flow = finished(store, project)
    build = live.view(project)["builds"][0]["id"]
    view = live.review(project, build)
    tool(store, project, view.pop("tell"))({"build": build, "verdict": "plan", "why": "Two pieces."})
    view = live.review(project, build)
    tool(store, project, view.pop("tell"))({"build": build, "verdict": "ready", "tickets": [], "add": [
        {"title": "Write the file", "text": "At 02:00.", "minutes": 30}]})
    sign_anew(store, chat, flow)
    (its,) = live.view(project)["builds"]
    words = tracker.show(its["tickets"][0]["id"]).text
    assert its["look"] == "draft" and "At 02:00." in words and "03:00" in words and "counts over" in words


def test_moving_the_features_ticket_to_another_build_keeps_its_design_locked(made):
    store, project, _, live = made
    chat, flow = finished(store, project)
    ticket = live.view(project)["builds"][0]["tickets"][0]["id"]
    live.move(project, [ticket], "backlog")
    build = live.move(project, [ticket], "new")["builds"][0]["id"]
    reviewed(store, project, live, build)
    switched(store)
    live.start(project, build, "go")
    with pytest.raises(AeError, match="has started"):
        store.flow_back(flow, "design", "too late")


def test_both_halves_of_a_split_feature_stay_the_features(made):
    store, project, _, live = made
    chat, flow = finished(store, project)
    first = live.view(project)["builds"][0]["tickets"][0]["id"]
    view = live.split(project, first, "The file", "The retry")
    second = view["builds"][0]["tickets"][1]["id"]
    live.move(project, [first], "backlog")
    build = view["builds"][0]["id"]
    reviewed(store, project, live, build)
    switched(store)
    live.start(project, build, "go")
    assert second != first
    with pytest.raises(AeError, match="has started"):
        store.flow_back(flow, "design", "too late")
