"""The owner's yes to a stream's plan starts the tickets that they saw in it, and nothing else."""

import pytest
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from simulated_work import AGENTS, AGREED, a_moment_later

from ae import tickets
from ae.errors import AeError
from ae.rules import decisions, going, now
from ae.service import planning, schema, streams


pytestmark = pytest.mark.usefixtures("plain_plans_build")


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


BANNER = {"title": "A banner", "text": "On top.", "why": "The sale isn't seen without one."}


def decided(talk):
    return [(one["what"], one["why"], one["back"]) for one in talk.store.records_of_now()["decided"]]


def test_a_small_ticket_that_is_added_later_is_made_and_starts_without_asking(agreed):
    told = agreed.plan(hours=4.5, tickets=[BANNER])
    banner = agreed.titled("A banner")
    assert agreed.open_questions() == [] and banner.parent == agreed.stream["epic"] and banner.status == "ready"
    assert f"ae added {banner.id}" in told and "Free to start" in told and banner.id in told
    task, started, _ = agreed.work(banner.id)
    assert started and agreed.approved(task)
    assert decided(agreed) == [(f"Added ticket {banner.id} to the stream: A banner", "The sale isn't seen without one.",
                                f"ae takes ticket {banner.id} out of the plan and drops it, while no work has begun on it.")]
    agreed.plan()
    assert len(agreed.all_tickets()) == 4 and len(decided(agreed)) == 1  # once
    (project,) = now.answer(agreed.store.records_of_now())["projects"]
    assert [one["added"] for one in project["streams"]] == [1]  # not the two that they agreed to


def test_a_ticket_put_under_the_epic_after_the_yes_counts_as_added_without_the_plan_naming_it(agreed):
    def added():
        (project,) = now.answer(agreed.store.records_of_now())["projects"]
        (one,) = project["streams"]
        return one["added"], one["total"]

    assert added() == (0, 2)
    for title in ("A banner", "A footer"):
        agreed.tracker.new(tickets.Draft(title, parent=agreed.stream["epic"]))
    assert streams.look(agreed.store, agreed.stream["project"], agreed.tracker) == ""
    assert added() == (2, 4)


@pytest.mark.parametrize("how", ("by the plan", "under the epic"))
def test_a_stream_that_was_under_way_before_an_upgrade_counts_what_is_added_from_then_on(agreed, how):
    def added():
        (project,) = now.answer(agreed.store.records_of_now())["projects"]
        return project["streams"][0]["added"]

    if how == "by the plan":
        agreed.plan(hours=4.5, tickets=[BANNER])
    else:
        agreed.tracker.new(tickets.Draft("A banner", parent=agreed.stream["epic"]))
        assert streams.look(agreed.store, agreed.stream["project"], agreed.tracker) == ""
    with agreed.store._change():  # as an older ae left it, and then the upgrade's step
        agreed.store._db.execute("UPDATE stream SET had = NULL")
        schema._note_what_streams_had(agreed.store._db)
    # What the plan's history shows as added still counts. What else was there can't be told from what was agreed.
    was = 1 if how == "by the plan" else 0
    assert added() == was
    agreed.tracker.new(tickets.Draft("A footer", parent=agreed.stream["epic"]))
    agreed.tracker.new(tickets.Draft("A header", parent=agreed.stream["epic"]))
    assert streams.look(agreed.store, agreed.stream["project"], agreed.tracker) == ""
    assert added() == was + 2


def test_undo_drops_the_added_ticket_and_it_counts_as_undone_only_once_that_has_worked(agreed, monkeypatch):
    agreed.plan(hours=4.5, tickets=[BANNER])
    banner = agreed.titled("A banner").id
    (made,) = agreed.store.records_of_now()["decided"]

    def fails(*given):
        raise AeError("GitHub didn't answer.")

    before = agreed.content["tickets"]
    with monkeypatch.context() as patch:
        patch.setattr(type(agreed.tracker), "drop", fails)
        with pytest.raises(AeError, match="didn't answer"):
            planning.undo(agreed.store, agreed.tracker, made["id"])
    assert agreed.content["tickets"] == before  # nothing of the plan is lost
    task, started, _ = agreed.work(banner)
    assert not started and not agreed.approved(task)  # and nothing can begin on it meanwhile
    assert agreed.store.why_paused(task) == going.UNDOING
    (waiting,) = now.answer(agreed.store.records_of_now())["decided"]
    assert waiting["undoing"] and waiting["undo"]
    assert planning.undo(agreed.store, agreed.tracker, made["id"])["how"] == "undone"
    assert agreed.tracker.show(banner).status == "dropped" and agreed.tracker.show(banner).text.startswith("On top.")
    assert "A banner" not in [one["title"] for one in agreed.content["tickets"]]
    agreed.plan()
    assert len(agreed.all_tickets()) == 3  # and it isn't added again


def test_keep_after_an_undo_that_did_not_finish_leaves_all_as_it_was(agreed, monkeypatch):
    agreed.plan(hours=4.5, tickets=[BANNER])
    banner = agreed.titled("A banner").id
    (made,) = agreed.store.records_of_now()["decided"]
    before = agreed.content["tickets"]
    with monkeypatch.context() as patch:
        patch.setattr(type(agreed.tracker), "drop", lambda *given: (_ for _ in ()).throw(AeError("GitHub didn't answer.")))
        with pytest.raises(AeError):
            planning.undo(agreed.store, agreed.tracker, made["id"])
    agreed.store.keep(made["id"])
    task, started, _ = agreed.work(banner)
    assert started and agreed.approved(task) and agreed.content["tickets"] == before


def test_undo_is_refused_once_the_ticket_is_being_worked_on(agreed):
    agreed.plan(hours=4.5, tickets=[BANNER])
    banner = agreed.titled("A banner").id
    (made,) = agreed.store.records_of_now()["decided"]
    agreed.tracker.set_status(banner, "in progress")
    with pytest.raises(AeError, match="has begun"):
        planning.undo(agreed.store, agreed.tracker, made["id"])
    assert "A banner" in [one["title"] for one in agreed.content["tickets"]]


def test_one_from_the_backlog_is_taken_into_the_stream_without_asking(agreed):
    later = agreed.in_the_backlog("A banner")
    agreed.plan(hours=4, tickets=[{"ticket": later}])
    assert agreed.open_questions() == [] and agreed.tracker.show(later).parent == agreed.stream["epic"]
    assert agreed.work(later)[1]


@pytest.mark.parametrize("by_number", [True, False], ids=["by number", "by the same title"])
def test_undo_is_not_offered_for_a_ticket_that_was_in_the_backlog_before(agreed, by_number):
    later = agreed.in_the_backlog(BANNER["title"], text=BANNER["text"])
    agreed.plan(hours=4.5, tickets=[{"ticket": later} if by_number else BANNER])
    (made,) = now.answer(agreed.store.records_of_now())["decided"]
    assert not made["undo"] and "won't drop it" in made["back"]
    with pytest.raises(AeError, match="losing work"):
        planning.undo(agreed.store, agreed.tracker, made["id"])
    assert agreed.tracker.show(later).status != "dropped"


def test_an_added_ticket_comes_with_the_new_total_of_hours(agreed):
    with pytest.raises(AeError, match="rough time"):
        agreed.plan(tickets=[BANNER])
    assert [one["title"] for one in agreed.content["tickets"]] == ["Start and end by date", "Sale price in the basket"]


@pytest.mark.parametrize("much", [{"costs_money": True}, {"cant_be_undone": True}])
def test_what_costs_money_or_cannot_be_undone_takes_their_yes(agreed, much):
    agreed.plan(hours=4, tickets=[{**BANNER, **much}])
    assert agreed.asked()["options"][0]["label"] == "Agree" and "A banner" in agreed.asked()["options"][0]["detail"]
    assert "A banner" not in [one.title for one in agreed.tracker.open_tickets()] and decided(agreed) == []
    agreed.agrees()
    a_moment_later()
    assert agreed.work(agreed.titled("A banner").id)[1]


def test_much_more_time_takes_their_yes_before_anything_is_added(agreed):
    agreed.plan(hours=9, tickets=[BANNER])
    assert agreed.asked() and "A banner" not in [one.title for one in agreed.tracker.open_tickets()]
    agreed.press("no")
    agreed.plan(hours=4)
    assert "A banner" not in [one.title for one in agreed.tracker.open_tickets()] and decided(agreed) == []


def test_the_lead_is_told_to_take_out_what_they_said_not_now_to(agreed):
    agreed.plan(hours=4, tickets=[{**BANNER, "costs_money": True}])
    agreed.press("no")
    told = agreed.plan()
    assert "They said “Not now” to “A banner”" in told and "`drop`" in told
    told = agreed.plan(hours=4, tickets=[{"title": "A footer", "text": "Below."}])
    assert agreed.open_questions() == [] and agreed.titled("A footer")
    assert "A banner" not in [one.title for one in agreed.tracker.open_tickets()]


def test_nothing_is_added_while_they_are_asked_to_change_what_is_agreed(talk):
    talk.says("It ends by itself.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "it ends by itself"}])
    talk.agrees()
    talk.plan(hours=4, tickets=[BANNER], change=[{"agreed": "a1", "to": "Somebody ends it", "why": "Simpler."}])
    assert "A banner" not in [one.title for one in talk.tracker.open_tickets()]
    talk.press("keep", decisions.QUESTION)
    talk.plan()
    assert talk.titled("A banner")


def test_what_could_not_be_added_is_said_and_added_at_the_next_look(agreed, monkeypatch):
    def fails(*given):
        raise AeError("GitHub didn't answer.")

    with monkeypatch.context() as patch:
        patch.setattr(type(agreed.tracker), "new", fails)
        told = agreed.plan(hours=4, tickets=[BANNER])
    assert "GitHub didn't answer." in told and decided(agreed) == []
    agreed.plan()
    assert agreed.titled("A banner") and len(decided(agreed)) == 1


def test_what_the_lead_decides_by_itself_is_on_record(agreed):
    agreed.plan(decided=[{"what": "Dates are in the shop's time", "why": "That's what the list shows.",
                          "changed": "Every date is the shop's.", "back": "Change the one setting."}])
    assert decided(agreed) == [("Dates are in the shop's time", "That's what the list shows.", "Change the one setting.")]
    assert agreed.open_questions() == []
    for without in ({"changed": "It's different."}, {"back": "Change it."}):
        with pytest.raises(AeError):
            agreed.plan(decided=[{"what": "Something", "why": "Because.", **without}])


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


def test_work_that_they_stopped_stays_stopped_after_a_later_yes_about_something_else(agreed):
    free = agreed.titled("Start and end by date").id
    task, started, _ = agreed.work(free)
    agreed.store.drop(task, "Not like that.")
    a_moment_later()
    agreed.plan(hours=4, tickets=[{"title": "A banner", "text": "On top.", "costs_money": True}])
    agreed.agrees()
    a_moment_later()
    again, started, why = agreed.work(free)
    assert not started and why and not agreed.approved(again)
    assert agreed.work(agreed.titled("A banner").id)[1]


def test_a_design_begun_elsewhere_does_not_take_the_yes_away(agreed):
    agreed.store.ask_for_designs(agreed.chat, ticket="", title="Newsletter look", agreed={**AGREED, "count": 3}, agent=AGENTS["builder"])
    assert agreed.work(agreed.titled("Start and end by date").id, designs="none")[1]


@pytest.mark.parametrize("typed", ["What would that cost?", ""])
def test_a_question_typed_back_settles_nothing(agreed, typed):
    asked = agreed.store.ask(agreed.chat, "Does the basket show it?", options=[{"id": "a", "label": "Yes"}], many=not typed)
    agreed.store.answer(asked["id"], None if typed else [], typed)
    with pytest.raises(AeError):
        agreed.plan(settled=[{"open": "o1", "what": "The basket shows it", "decision": asked["id"][:8]}])
    assert not agreed.work(agreed.titled("Sale price in the basket").id)[1]


def test_work_on_the_plans_yes_says_that_they_pressed_it():
    said = going._answered({"outcome": {"yes": {"plan": "p", "words": "Agree and start: Sale prices show."}}})
    assert said == "They pressed yes to the plan of its stream, and it was started on that: “Agree and start: Sale prices show.”"


def test_a_stream_that_is_paused_keeps_their_yes_and_holds_the_work_back(agreed):
    agreed.store.change_stream(agreed.stream["id"], state="paused")
    task, started, _ = agreed.work(agreed.titled("Start and end by date").id)
    assert started and agreed.approved(task)
    assert agreed.store.why_paused(task) == "Its stream is paused."  # by which ae begins nothing


def test_work_that_goes_elsewhere_takes_its_own_press(agreed):
    task, started, why = agreed.work(agreed.titled("Start and end by date").id, into="release")
    assert not started and "somewhere else" in why and not agreed.approved(task)


def test_only_the_owners_own_words_are_ever_agreed(talk):
    talk.says("Can it end by itself?")
    for quote in ("end it by itself", "Can it end by itself"):
        with pytest.raises(AeError):
            talk.plan(outcome="X.", agreed=[{"what": "It ends by itself", "quote": quote}])
    assert talk.store.plans(talk.project) == []
