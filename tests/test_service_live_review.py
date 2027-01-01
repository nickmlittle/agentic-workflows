"""The lead reviews a build on Plan and backlog when asked, and "Start building" starts it."""

import pytest

from ae import tickets
from ae.errors import AeError
from ae.rules import backlog, decisions
from ae.service import live as service
from ae.service import now, planning
from ae.service.desk import Desk
from ae.service.known import tickets_of
from ae.service.store import Store

AGENT = "lead"


@pytest.fixture
def made(tmp_path):
    store = Store(tmp_path / "ae.db")
    project = store.make_project("shop")["project"]
    yield store, project["id"], tickets_of(project), service.of(store)
    store.close()


def number(view, title):
    every = [*view["backlog"], *(one for build in view["builds"] for one in build["tickets"])]
    return next(one["id"] for one in every if one["title"] == title)


def a_build(live, project, *names):
    for name in names:
        view = live.add(project, name)
    view = live.move(project, [number(view, names[0])], "new")
    build = view["builds"][0]["id"]
    if len(names) > 1:
        view = live.move(project, [number(view, name) for name in names[1:]], build)
    return view, build


def said(store, chat):
    return [one for one in [*store.messages(chat, 100), *store.waiting(chat)] if one["by"] == "owner"]


def review_tool(store, project, chat):
    desk = Desk(store, store.project(project), chat)
    return next(one for one in desk.tools() if one.name == "review_build").does


def ask(live, store, project, build):
    view = live.review(project, build)
    chat = view.pop("tell")
    return view, chat


def ready(live, store, project, build, view, chat, minutes=30, **more):
    tool = review_tool(store, project, chat)
    rows = next(one for one in view["builds"] if one["id"] == build)["tickets"]
    tool({"build": build, "verdict": "ready", "tickets": [{"ticket": one["id"], "minutes": minutes} for one in rows], **more})
    return live.view(project)


def test_a_new_build_is_not_reviewed_and_asking_is_a_message_to_the_lead(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Emails arrive twice")
    assert view["builds"][0]["look"] == "draft"
    view, chat = ask(live, store, project, build)
    assert view["builds"][0]["look"] == "looking"
    assert "Emails arrive twice" in said(store, chat)[-1]["text"] and build in said(store, chat)[-1]["text"]


def test_ready_has_a_time_a_name_and_an_outcome(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Emails arrive twice")
    view, chat = ask(live, store, project, build)
    view = ready(live, store, project, build, view, chat, name="One email", outcome="A buyer gets one email.")
    its = view["builds"][0]
    assert (its["look"], its["minutes"], its["name"], its["outcome"]) == ("ready", 30, "One email", "A buyer gets one email.")


def test_ready_needs_a_time_for_every_ticket(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One", "Two")
    view, chat = ask(live, store, project, build)
    with pytest.raises(AeError):
        review_tool(store, project, chat)({"build": build, "verdict": "ready",
                                           "tickets": [{"ticket": number(view, "One"), "minutes": 30}]})
    assert live.view(project)["builds"][0]["look"] == "looking"


def test_a_question_is_shown_on_the_build_and_answered_there(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Search")
    view, chat = ask(live, store, project, build)
    review_tool(store, project, chat)({"build": build, "verdict": "question", "question": "What should change about Search?"})
    its = live.view(project)["builds"][0]
    assert (its["look"], its["why"]) == ("question", "What should change about Search?")
    view = live.answer(project, build, "It should find by price.")
    assert view.pop("tell") == chat and view["builds"][0]["look"] == "looking"
    assert "It should find by price." in said(store, chat)[-1]["text"]


def test_needs_planning_then_plan_it_adds_the_tickets_the_lead_wrote(made):
    store, project, tracker, live = made
    view, build = a_build(live, project, "Gift cards")
    view, chat = ask(live, store, project, build)
    tool = review_tool(store, project, chat)
    tool({"build": build, "verdict": "plan", "why": "It's more than one piece of work."})
    assert live.view(project)["builds"][0]["look"] == "plan"
    view = live.review(project, build)
    view.pop("tell")
    assert view["builds"][0]["look"] == "planning"
    tool({"build": build, "verdict": "ready", "tickets": [{"ticket": number(view, "Gift cards"), "minutes": 60}],
          "add": [{"title": "Gift cards: the email", "text": "Send it.", "minutes": 30}]})
    its = live.view(project)["builds"][0]
    assert [one["title"] for one in its["tickets"]] == ["Gift cards", "Gift cards: the email"]
    assert (its["look"], its["minutes"]) == ("ready", 90)


def test_the_lead_adds_no_tickets_unless_it_was_asked_to_plan(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    with pytest.raises(AeError):
        review_tool(store, project, chat)({"build": build, "verdict": "ready",
                                           "tickets": [{"ticket": number(view, "One"), "minutes": 30}],
                                           "add": [{"title": "More", "text": "x", "minutes": 5}]})


def test_a_one_word_edit_leaves_start_building_there(made):
    """3. "A one-word edit leaves “Start building” there"."""
    store, project, _, live = made
    view, build = a_build(live, project, "Emails arrive twice")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    view = live.edit(project, number(view, "Emails arrive twice"), title="Order emails arrive twice")
    assert view.pop("tell") == chat and view["builds"][0]["look"] == "ready"
    heard(store, chat)
    review_tool(store, project, chat)({"build": build, "verdict": "small"})
    assert live.view(project)["builds"][0]["look"] == "ready"


def test_an_edit_that_the_lead_judges_bigger_needs_a_new_review(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Emails arrive twice")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    live.edit(project, number(view, "Emails arrive twice"), text="Also rewrite every email.")
    heard(store, chat)
    review_tool(store, project, chat)({"build": build, "verdict": "changed", "why": "That changes the work."})
    its = live.view(project)["builds"][0]
    assert (its["look"], its["why"]) == ("draft", "That changes the work.")


def test_moving_and_splitting_keep_a_reviewed_ticket_reviewed(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One", "Two")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    view = live.move(project, [number(view, "Two")], "new", after=build)
    assert view.pop("tell") == chat  # the lead names both by what's in them
    assert [(one["look"], one["minutes"]) for one in view["builds"]] == [("ready", 30), ("ready", 30)]
    view = live.split(project, number(view, "One"), "One: a", "One: b")
    assert (view["builds"][0]["look"], view["builds"][0]["minutes"]) == ("ready", 30)


def test_the_lead_names_both_builds_after_a_split(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One", "Two")
    view = live.move(project, [number(view, "Two")], "new", after=build)
    chat = view.pop("tell")
    tool = review_tool(store, project, chat)
    for each, name in zip(view["builds"], ("The header", "The basket")):
        tool({"build": each["id"], "verdict": "named", "name": name, "outcome": f"{name} is new."})
    assert [(one["name"], one["outcome"]) for one in live.view(project)["builds"]] == [
        ("The header", "The header is new."), ("The basket", "The basket is new.")]


def test_undo_keeps_what_the_lead_said(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One", "Two")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    view = live.move(project, [number(view, "Two")], "backlog")
    view = live.undo(project, view["undo"]["press"])
    assert view["builds"][0]["look"] == "ready"


def test_the_lead_cant_be_reached_so_the_ticket_is_kept_the_build_says_so_and_nothing_starts(made):
    """5. "The lead can't be reached: your ticket is kept, the build says so, and nothing starts"."""
    store, project, tracker, live = made
    view, build = a_build(live, project, "Sort search by price")
    view, chat = ask(live, store, project, build)
    store.trouble(chat, "missing", "Claude Code is out of reach.")
    its = live.view(project)["builds"][0]
    assert (its["look"], its["why"]) == ("failed", "Claude Code is out of reach.")
    assert [one.title for one in tracker.open_tickets()] == ["Sort search by price"] and live.view(project)["running"] == []
    with pytest.raises(AeError):
        live.start(project, build, "a")
    view = live.review(project, build)  # "Try now"
    view.pop("tell")
    assert view["builds"][0]["look"] == "looking"


def test_a_limit_says_when_it_tries_again(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    store.trouble(chat, "limit", "The limit is reached.", until=4_000_000_000.0)
    its = live.view(project)["builds"][0]
    assert (its["look"], its["tries"]) == ("failed", 4_000_000_000.0)


def test_a_lead_that_answers_without_a_verdict_couldnt_look(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    entry = said(store, chat)[-1]["id"]
    session = store.begin_session(chat, "claude")["id"]
    store.given(entry, session)
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "said", "id": "1", "text": "Hm."})
    assert live.view(project)["builds"][0]["look"] == "looking"  # it's still at it
    store.record(session, {"kind": "turn_ended", "how": "finished"})
    assert live.view(project)["builds"][0]["look"] == "failed"


def switched(store, project, on=True):
    store.switched = lambda _: {"/repo": {}} if on else {}


def test_nothing_starts_before_the_lead_has_looked(made):
    store, project, _, live = made
    switched(store, project)
    view, build = a_build(live, project, "One")
    with pytest.raises(AeError):
        live.start(project, build, "a")


def test_start_building_makes_the_build_a_stream_under_way_on_the_owners_yes(made):
    store, project, tracker, live = made
    switched(store, project)
    view, build = a_build(live, project, "One", "Two")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat, outcome="You get both.")
    one, two = number(view, "One"), number(view, "Two")
    view = live.start(project, build, "press")
    decision = view.pop("decision")
    assert (decision["kind"], decision["choices"]) == (decisions.PLAN, [decisions.YES])
    assert view["builds"] == [] and view["backlog"] == []
    assert [(each["title"], each["state"]) for each in view["running"][0]["tickets"]] == [("One", "waiting"), ("Two", "waiting")]
    made_ = planning.start(store, tracker, decision["id"])["outcome"]["made"]
    assert made_["state"] == backlog.MADE, made_.get("why")
    assert {tracker.show(one).parent, tracker.show(two).parent} == {made_["epic"]}
    assert store.stream_of(project, made_["epic"])["state"] == "under way"
    # Now says which streams are builds, as the page lists those on Plan and backlog and not as streams.
    assert now.answer(store)["builds"] == [store.stream_of(project, made_["epic"])["id"]]
    assert set(store.free_tickets(decision["about"]["plan"])) == {one, two}
    assert live.start(project, build, "press")["running"][0]["id"] == build  # pressed twice


def test_start_building_needs_work_switched_on(made):
    store, project, _, live = made
    switched(store, project, False)
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    with pytest.raises(AeError):
        live.start(project, build, "a")
    assert live.view(project)["builds"][0]["look"] == "ready"


def test_a_start_that_cant_make_its_tickets_says_why_and_can_be_tried_again(made, monkeypatch):
    store, project, tracker, live = made
    switched(store, project)
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    decision = live.start(project, build, "a")["decision"]
    with monkeypatch.context() as patch:
        patch.setattr(type(tracker), "new", lambda *_: (_ for _ in ()).throw(AeError("GitHub can't be reached.")))
        planning.start(store, tracker, decision["id"])
    its = live.view(project)["running"][0]
    assert "GitHub can't be reached." in its["why"]
    view = live.start(project, build, "again")
    assert view["running"][0]["why"] == ""
    planning.start(store, tracker, view["decision"]["id"])
    assert live.view(project)["running"][0]["why"] == ""


def heard(store, chat):
    """The lead has the messages that waited for it."""
    session = (store.last_session(chat) or store.begin_session(chat, "claude"))["id"]
    for one in store.waiting(chat):
        store.given(one["id"], session)
    return session


def test_a_verdict_on_words_that_changed_since_is_refused(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Search")
    view, chat = ask(live, store, project, build)
    id = number(view, "Search")
    live.edit(project, id, text="Replace the whole search engine.")
    with pytest.raises(AeError):
        review_tool(store, project, chat)({"build": build, "verdict": "ready", "tickets": [{"ticket": id, "minutes": 5}]})
    assert live.view(project)["builds"][0]["look"] == "draft"


def test_nothing_is_ready_that_nobody_asked_about(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Search")
    chat = store.new_chat(project, once=f"first-{project}")["id"]
    with pytest.raises(AeError):
        review_tool(store, project, chat)(
            {"build": build, "verdict": "ready", "tickets": [{"ticket": number(view, "Search"), "minutes": 5}]})


def test_a_small_verdict_doesnt_cover_an_edit_that_the_lead_hasnt_heard_of(made):
    store, project, _, live = made
    view, build = a_build(live, project, "Search")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    id = number(view, "Search")
    live.edit(project, id, title="Search box")
    heard(store, chat)
    live.edit(project, id, text="Replace the whole search engine.")
    with pytest.raises(AeError):
        review_tool(store, project, chat)({"build": build, "verdict": "small"})
    heard(store, chat)
    review_tool(store, project, chat)({"build": build, "verdict": "changed", "why": "Much more work."})
    assert live.view(project)["builds"][0]["look"] == "draft"


def test_a_lead_whose_turn_ends_without_a_word_couldnt_look(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One")
    view, chat = ask(live, store, project, build)
    session = heard(store, chat)
    assert live.view(project)["builds"][0]["look"] == "looking"  # its turn isn't over
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "turn_ended", "how": "finished"})
    assert live.view(project)["builds"][0]["look"] == "failed"


def test_asking_again_after_an_edit_wants_a_time_for_that_ticket_only(made):
    store, project, _, live = made
    view, build = a_build(live, project, "One", "Two")
    view, chat = ask(live, store, project, build)
    ready(live, store, project, build, view, chat)
    live.edit(project, number(view, "Two"), text="Much more.")
    heard(store, chat)
    review_tool(store, project, chat)({"build": build, "verdict": "changed", "why": "More work."})
    view, chat = ask(live, store, project, build)
    assert f"A time is needed only for #{number(view, 'Two')}." in store.waiting(chat)[-1]["text"]


def test_the_chat_that_a_build_starts_in_can_build_its_design(made, tmp_path):
    store, project, _, live = made
    chat = store.new_chat(project, once=f"first-{project}")["id"]
    other = store.new_chat(project, title="Start")["id"]
    design = {"name": "Cards", "version": 1, "key": "a", "set": "s1", "conversation": chat}
    store.start_build(other, "b1", "You get cards.", 1, [{"ticket": "1", "title": "Cards"}], design)
    assert store.designed_in(other, "Cards") == chat and store.designed_in(other, "Another") == other
