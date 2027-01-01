""""Change the design" on a build of Plan and backlog: the designer takes it, and builds wait for a new sign-off. As v4 of
docs/drawings/393-live-plan shows it."""

import pytest

from ae.errors import AeError
from ae.rules import going, workflow
from ae.service import planning

from test_service_feature_onto_build import BUILDER, feature, looked, made, reviewed, switched, tool  # noqa: F401
from test_service_live_review import said


def design(store, chat, version, task=None, name="The page"):
    return store.keep_designs(chat, name, version, repo="/gone", sha=str(version) * 40, designs=[
        {"key": "A", "name": "Way A", "line": "A button.", "good": "", "bad": "", "look": [], "file": "a.html"}],
        pick="", says="", **({"task": task} if task else {}))["id"]


def built(store, project, live, start=True):
    """A front end feature, signed off, and its build, started or ready to be."""
    chat, flow = feature(store, project, face="front")
    task = store.ask_for_designs(chat, ticket="", title="The page", agent=BUILDER, agreed={
        "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main",
        "lands": "laptop"})
    drawn = design(store, chat, 1, task["id"])
    store.flow_sign(flow, drawn, "A", "sign")
    looked(store, flow)
    build = live.view(project)["builds"][0]["id"]
    reviewed(store, project, live, build)
    switched(store)
    decision = None
    if start:
        view = live.start(project, build, "go")
        decision = view["decision"]
        how = planning.start(store, live._tracker(project), decision["id"])["outcome"]["made"]
        assert how["state"] == "made", how.get("why")
    return chat, flow, build, task


def sign_the_next(store, chat, flow):
    """The designer's next version, signed off, and "Can it be built" once more."""
    with store._change():
        for one in store._all("task", "conversation = ? AND title = ?", chat, "The page"):
            store._put("task", one["id"], state=workflow.DONE)
    drawn = store.ask_for_change(chat, name="The page", start=1, said="Bigger.", what="Bigger.", count=1,
                                 changes="Bigger.", stays="The rest.", words={"id": "w", "text": "Bigger.", "made": "9999"})
    new = design(store, chat, 2, drawn["id"])
    store.flow_sign(flow, new, "A", "sign anew")
    looked(store, flow, "looked anew")
    return new


def work(store, project, ticket, state, base=""):
    chat = store.new_chat(project, once=f"work-{ticket}-{state}")["id"]
    with store._change():
        return store._add("task", project=project, conversation=chat, ticket=ticket, title="t", agreed={}, workflow=[],
                          version=1, state=state, made="2030-01-01T00:00:00", held="", why="", base=base,
                          stream=None, paused=None)


def test_a_build_from_a_signed_design_offers_to_change_it(made):
    store, project, _, live = made
    chat, _, _, _ = built(store, project, live, start=False)
    (its,) = live.view(project)["builds"]
    assert (its["redraw"], its["redesign"], its["design_chat"]) == (True, False, chat)


def test_change_the_design_gives_it_to_the_designer_and_the_build_waits(made):
    store, project, _, live = made
    chat, flow, build, _ = built(store, project, live, start=False)
    view = live.redesign(project, build)
    assert view["tell"] == chat and store.flow_of(chat)["at"] == "design"
    assert "change the design" in said(store, chat)[-1]["text"]
    assert view["builds"][0]["redesign"] is True
    with pytest.raises(AeError, match="being changed"):
        live.start(project, build, "too soon")


def test_undo_keeps_the_design(made):
    store, project, _, live = made
    chat, _, build, _ = built(store, project, live, start=False)
    view = live.redesign(project, build)
    view = live.undo(project, view["undo"]["press"])
    assert store.flow_of(chat)["at"] == "" and view["builds"][0]["redesign"] is False


def test_in_a_running_build_what_hasnt_begun_waits_and_what_has_finishes(made):
    store, project, _, live = made
    _, _, build, _ = built(store, project, live)
    (its,) = live.view(project)["running"]
    ticket = its["tickets"][0]["id"]
    waiting, going_on = work(store, project, ticket, workflow.PROPOSED), work(store, project, ticket, workflow.GOING)
    live.redesign(project, build)
    assert store.why_paused(waiting["id"]) == going.REDESIGN and store.why_paused(going_on["id"]) == ""
    assert live.view(project)["running"][0]["redesign"] is True


def test_a_new_sign_off_reaches_the_running_build_and_lets_it_go_on(made):
    store, project, _, live = made
    chat, flow, build, _ = built(store, project, live)
    ticket = live.view(project)["running"][0]["tickets"][0]["id"]
    waiting = work(store, project, ticket, workflow.PROPOSED)
    live.redesign(project, build)
    live.to_tell(project)
    new = sign_the_next(store, chat, flow)
    # Signed, but the build hasn't got it yet: it still waits.
    assert store.why_paused(waiting["id"]) == going.REDESIGN
    (its,) = live.view(project)["running"]
    assert its["design"]["set"] == new and its["redesign"] is False and store.why_paused(waiting["id"]) == ""
    told = live.to_tell(project)
    assert told and "version 2" in said(store, told[0])[-1]["text"]


def test_the_new_sign_off_reaches_it_with_the_screen_shut(made):
    store, project, _, live = made
    chat, flow, build, _ = built(store, project, live)
    live.redesign(project, build)
    new = sign_the_next(store, chat, flow)
    live.close_finished(project)
    assert store.live(project)["running"][0]["design"]["set"] == new


def test_a_build_with_no_signed_design_has_nothing_to_change(made):
    store, project, _, live = made
    chat, flow = feature(store, project, face="back")
    store.flow_step_by_lead(chat, "Example", "", False, example={"goes_in": "a", "comes_out": "b", "failure": "c"})
    store.flow_sign_example(flow, {"goes_in": "a", "comes_out": "b", "failure": "c"}, "sign")
    looked(store, flow)
    (its,) = live.view(project)["builds"]
    assert its["redraw"] is False
    with pytest.raises(AeError):
        live.redesign(project, its["id"])


def test_the_design_can_be_changed_when_part_has_merged_and_the_rest_is_a_follow_up(made):
    store, project, _, live = made
    chat, _, build, _ = built(store, project, live)
    (its,) = live.view(project)["running"]
    ticket = its["tickets"][0]["id"]
    # Part of the feature merged and its build closed, and what's left is a follow-up on the same design.
    plan = store.live(project)
    run = plan["running"].pop()
    plan["finished"].append({"id": run["id"], "name": run["name"], "outcome": run["outcome"], "note": "",
                             "tickets": [{"id": ticket, "title": "t", "text": ""}]})
    plan["builds"].append({"id": "b9", "from": build, "name": "Follow-up", "outcome": "The rest.", "tickets": [live.add(project, "Rest")["backlog"][-1]["id"]]})
    plan["backlog"] = [one for one in plan["backlog"] if one != plan["builds"][-1]["tickets"][0]]
    plan["design"]["b9"] = run["design"]
    store.set_live(project, plan)
    live.redesign(project, "b9")
    assert store.flow_of(chat)["at"] == "design"
