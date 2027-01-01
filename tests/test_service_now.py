"""All that Now shows, in one answer: `ae.rules.now` says what's in it, and `ae.service.now` gathers it."""

import time

import patience
import pytest
from outside import commit, programs, ran  # noqa: F401
from simulated_work import AGREED, BUILT, Bench

from ae import sessions, tickets
from ae.rules import decisions, now as now_rules
from ae.errors import AeError
from ae.service import now, streams, web
from ae.service.store import Store

pytestmark = pytest.mark.usefixtures("asks_first")


@pytest.fixture
def path(home):
    return home / "service" / "ae.db"


@pytest.fixture
def bench(path, repo, commit, programs, ran):  # noqa: F811
    bench = Bench(path, repo, commit)
    yield bench
    bench.close()


def project_of(bench):
    return bench.store.project_of(bench.chat)


def stream(bench, title, *beneath, state="under way"):
    """An epic with its tickets, as ae knows it after a look."""
    bench.chat  # makes the project
    epic = bench.tickets.new(tickets.Draft(title, "", "epic")).id
    made = [bench.tickets.new(tickets.Draft(one, parent=epic)).id for one in beneath]
    look(bench, wanted=epic)
    its = bench.store.stream_of(project_of(bench)["id"], epic)
    if state != "planned":
        its = bench.store.change_stream(its["id"], state="under way")
        if state != "under way":
            its = bench.store.change_stream(its["id"], state=state)
    return its, made


def look(bench, wanted=""):
    assert streams.look(bench.store, project_of(bench)["id"], bench.tickets, wanted=wanted) == ""


def on_now(bench):
    return now.answer(bench.store)


def row(bench):
    (project,) = on_now(bench)["projects"]
    (one,) = project["streams"]
    return one


# A row for each stream.


@pytest.mark.git
def test_a_stream_says_its_phase_what_is_done_what_is_in_flight_and_what_is_lined_up(bench):
    its, (gate, fence, path_) = stream(bench, "The garden", "The gate", "The fence", "The path")
    bench.propose("The gate", ticket=gate)
    bench.goes_all_the_way()
    look(bench)
    second = bench.propose("The fence", ticket=fence)
    bench.works.answered(bench.store.answer(bench.store.ask_about(second, "work")["id"], ["yes"]))
    bench.begins()
    found = row(bench)
    assert (found["id"], found["title"], found["state"], found["phase"]) == (its["id"], "The garden", "under way", "plan")
    assert (found["done"], found["total"], found["done_since"]) == (1, 3, 0)
    (flight,) = found["flight"]
    assert (flight["task"], flight["ticket"], flight["title"]) == (second, fence, "The fence")
    assert (flight["step"], flight["of"], flight["name"], flight["state"], flight["why"]) == (1, 6, "Build", "working", "")
    assert found["next"] == [{"ticket": path_, "title": "The path"}]
    assert found["held_off"] == []


def test_only_streams_under_way_or_paused_have_a_row(bench):
    stream(bench, "Planned", state="planned")
    paused, _ = stream(bench, "Paused", "A", state="paused")
    stream(bench, "Over", state="done")
    assert [one["title"] for one in on_now(bench)["projects"][0]["streams"]] == ["Paused"]
    assert row(bench)["state"] == "paused" and row(bench)["left"] is None


def test_a_done_stream_still_says_how_its_items_went(bench):
    its, (gate,) = stream(bench, "Over", "The gate", state="done")
    bench.tickets.set_status(gate, "done")
    look(bench)
    (over,) = on_now(bench)["over"]
    assert (over["id"], over["state"], over["done"], over["total"]) == (its["id"], "done", 1, 1)
    assert [one["title"] for one in over["finished"]] == ["The gate"]


def test_streams_are_in_their_order(bench):
    one, _ = stream(bench, "One")
    two, _ = stream(bench, "Two")
    bench.store.order_streams(project_of(bench)["id"], [two["id"]])
    assert [each["title"] for each in on_now(bench)["projects"][0]["streams"]] == ["Two", "One"]


def test_a_dropped_ticket_is_not_counted_and_one_that_is_done_by_hand_is(bench):
    _, (a, b, c) = stream(bench, "The garden", "A", "B", "C")
    bench.tickets.set_status(a, "done")
    bench.tickets.drop(b, "Not needed.")
    look(bench)
    found = row(bench)
    assert (found["done"], found["total"], [one["ticket"] for one in found["next"]]) == (1, 2, [c])


@pytest.mark.git
def test_a_ticket_whose_work_is_done_counts_as_done_before_ae_has_looked_again(bench):
    _, (gate, _fence) = stream(bench, "The garden", "The gate", "The fence")
    bench.propose("The gate", ticket=gate)
    bench.goes_all_the_way()  # and no look since, so the record of the ticket is out of date
    assert bench.store.tickets_of(row(bench)["id"])
    assert (row(bench)["done"], row(bench)["total"]) == (1, 2)


@pytest.mark.git
def test_work_that_is_stuck_says_why(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    bench.tools.does = lambda session, text: bench.reports(session, {**BUILT, "finished": False, "left": ["The hinge is missing."]})
    bench.propose("The gate", ticket=gate)
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    (flight,) = row(bench)["flight"]
    assert bench.question("held")
    assert flight["state"] == "stuck" and "The hinge is missing" in flight["why"]


@pytest.mark.git
def test_work_that_the_owner_stopped_is_not_stuck(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    bench.propose("The gate", ticket=gate)
    bench.works.answered(bench.store.answer(bench.store.ask_about(bench.task, "work")["id"], ["yes"]))
    bench.begins()
    bench.works.hold(bench.task)
    (flight,) = row(bench)["flight"]
    assert (flight["state"], flight["why"]) == ("stopped", "You stopped it.")


def test_work_that_is_only_proposed_is_lined_up_and_not_in_flight(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    bench.propose("The gate", ticket=gate)
    found = row(bench)
    assert found["flight"] == [] and [one["ticket"] for one in found["next"]] == [gate]


# Small fixes.


@pytest.mark.git
def test_work_without_a_stream_is_in_the_row_of_small_fixes(bench):
    bench.propose("A typo")
    typo = bench.task
    bench.works.answered(bench.store.answer(bench.store.ask_about(typo, "work")["id"], ["yes"]))
    bench.begins()
    bench.propose("Another")
    (project,) = on_now(bench)["projects"]
    assert project["streams"] == []
    fixes = project["fixes"]
    assert [one["task"] for one in fixes["flight"]] == [typo]
    assert [one["title"] for one in fixes["next"]] == ["Another"]
    assert project["name"] == "Shop"


def test_a_project_with_nothing_going_on_is_left_out(bench):
    bench.chat
    assert on_now(bench)["projects"] == []
    assert on_now(bench)["planned"] == []


@pytest.mark.git
def test_every_planned_stream_is_listed_and_says_which_chat_it_opens(bench):
    garden, _ = stream(bench, "The garden", "The gate", state="planned")
    bench.store.change_plan(bench.chat, {"outcome": "A garden to sit in."}, epic=garden["epic"])
    found = on_now(bench)
    assert found["projects"] == []
    assert found["planned"] == [{"project": project_of(bench)["id"], "name": "Shop",
                                 "streams": [{"id": garden["id"], "title": "The garden"}]}]
    plan = bench.store.plan_in(bench.chat)["id"]
    assert found["opens"] == {garden["id"]: {"chat": bench.chat, "plan": plan}}  # where the plan is made

    bench.store.new_chat(project_of(bench)["id"], garden["id"])
    assert on_now(bench)["opens"] == {garden["id"]: {"chat": bench.chat, "plan": plan}}  # still where it was planned

    shed, _ = stream(bench, "The shed", state="planned")
    bench.store.change_plan(bench.store.new_chat(project_of(bench)["id"])["id"], {"outcome": "Dry tools."}, epic=shed["epic"])
    # A second stream's plan from one quick chat: both open that chat, each on its own plan.
    quick = bench.store.new_chat(project_of(bench)["id"])["id"]
    path, _ = stream(bench, "The path", state="planned")
    wall, _ = stream(bench, "The wall", state="planned")
    first = bench.store.change_plan(quick, {"outcome": "A dry walk."}, epic=path["epic"])["id"]
    second = bench.store.change_plan(quick, {"outcome": "Out of the wind."}, epic=wall["epic"], another=True)["id"]
    opens = on_now(bench)["opens"]
    assert (opens[path["id"]], opens[wall["id"]]) == ({"chat": quick, "plan": first}, {"chat": quick, "plan": second})
    pond, _ = stream(bench, "The pond")
    found = on_now(bench)
    assert [one["title"] for one in found["planned"][0]["streams"]] == ["The garden", "The shed", "The path", "The wall"]
    assert [one["id"] for one in found["projects"][0]["streams"]] == [pond["id"]]
    assert set(found["opens"]) == {one["id"] for one in (garden, shed, path, wall, pond)}
    assert found["opens"][pond["id"]] == {"chat": None, "plan": None}  # no chat yet: pressing it starts one


@pytest.mark.git
def test_work_under_way_in_a_stream_still_in_planning_has_a_row_like_any_other(bench):
    its, (gate, _) = stream(bench, "The garden", "The gate", "The path", state="planned")
    task = bench.propose("The gate", ticket=gate)
    found = on_now(bench)
    assert found["projects"] == [] and [one["id"] for one in found["planned"][0]["streams"]] == [its["id"]]  # nothing under way yet

    bench.works.answered(bench.store.answer(bench.store.ask_about(task, "work")["id"], ["yes"]))
    bench.begins()
    found = on_now(bench)
    assert found["planned"] == []
    one = row(bench)
    assert (one["id"], one["state"], one["total"], one["done"]) == (its["id"], "planned", 2, 0)
    assert [flight["task"] for flight in one["flight"]] == [task]
    assert bench.store.stream(its["id"])["state"] == "planned"  # its plan still isn't agreed


def test_a_stream_that_was_made_of_an_epic_alone_is_kept_and_not_shown(bench):
    its, _ = stream(bench, "Someday", "A shed", state="planned")  # no plan was made after all
    found = on_now(bench)
    assert (found["planned"], found["opens"]) == ([], {})
    assert bench.store.stream(its["id"])["title"] == "Someday"
    assert its["epic"] in [one.id for one in bench.tickets.epics()]


# What waits for the owner.


def test_what_waits_for_the_owner_is_oldest_first_and_says_what_it_is_about(bench):
    its, _ = stream(bench, "The garden", state="planned")
    plan_chat = bench.store.new_chat(project_of(bench)["id"], its["id"])["id"]
    first = bench.store.ask(bench.chat, "Which paint?", options=[{"id": "a", "label": "Green"}], pick=["a"])
    second = bench.store.ask(plan_chat, "Start with the gate?")
    found = on_now(bench)["waits"]
    assert [one["decision"] for one in found] == [first["id"], second["id"]]
    assert (found[0]["kind"], found[0]["plan"], found[0]["stream"]) == ("question", False, None)
    assert found[0]["question"] == "Which paint?" and found[0]["options"] == first["options"] and found[0]["pick"] == ["a"]
    assert (found[1]["plan"], found[1]["stream"], found[1]["title"]) == (True, its["id"], "The garden")


def test_a_question_about_work_goes_with_its_stream(bench):
    its, (gate,) = stream(bench, "The garden", "The gate")
    bench.propose("The gate", ticket=gate)
    bench.store.ask_about(bench.task, "work")
    (one,) = on_now(bench)["waits"]
    assert (one["kind"], one["task"], one["ticket"], one["stream"], one["title"]) == ("work", bench.task, gate, its["id"], "The gate")


@pytest.mark.git
def test_a_yes_to_building_whose_checks_didnt_pass_waits_again(bench):
    asked = bench.store.offer(bench.chat, {"repo": "shop", "setup": "", "checks": "make check", "leaves_out": "",
                                           "network": False, "lands": "laptop", "into": "main"})
    bench.store.answer(asked["id"], ["yes"])
    assert on_now(bench)["waits"] == []  # it's being tried: nothing to press
    bench.store.outcome(asked["id"], "try", {"state": "failed", "why": "2 tests failed.", "said": "2 failed"})
    (one,) = on_now(bench)["waits"]
    assert (one["kind"], one["decision"]) == ("switch", asked["id"])
    assert one["failed"] == {"state": "failed", "why": "2 tests failed.", "said": "2 failed"}
    bench.store.anyway(asked["id"])
    assert on_now(bench)["waits"] == []


# What was done since they were here.


@pytest.mark.git
def test_what_was_done_since_they_were_last_here(bench):
    _, (gate, fence) = stream(bench, "The garden", "The gate", "The fence")
    bench.propose("The gate", ticket=gate)
    bench.goes_all_the_way()
    assert on_now(bench)["done"] == []  # they were never here, so nothing is new to them
    bench.store.was_here(on_now(bench)["at"])
    time.sleep(0.01)
    second = bench.propose("The fence", ticket=fence)
    bench.goes_all_the_way()
    assert bench.store.work(second).task["state"] == "done"
    (done,) = on_now(bench)["done"]
    assert (done["task"], done["ticket"], done["title"], done["conversation"]) == (second, fence, "The fence", bench.chat)
    assert row(bench)["done_since"] == 1 and on_now(bench)["decided"] == []


@pytest.mark.git
def test_finished_work_still_opens_its_builders_chat(bench):
    _, (gate, fence) = stream(bench, "The garden", "The gate", "The fence")
    task = bench.propose("The gate", ticket=gate)
    bench.goes_all_the_way()
    bench.tickets.set_status(fence, "done")  # by hand: ae did no work on it
    look(bench)
    first, second = sorted(row(bench)["finished"], key=lambda one: one["ticket"] != gate)
    assert (first["title"], first["task"]) == ("The gate", task) and first["chat"]
    assert (second["ticket"], second["task"], second["chat"]) == (fence, None, None)
    # Its chat says whose it is, as the page isn't told about work that's over.
    said = bench.store.conversation(first["chat"])
    assert [one["id"] for one in said["of"]["tasks"]] == [task]
    assert said["of"]["attempts"][0]["role"] == "builder" and said["of"]["conversations"][0]["id"] == first["chat"]
    assert "of" not in bench.store.conversation(bench.chat)


def test_what_was_decided_without_them_stays_until_they_keep_it_or_undo_it(bench):
    its, _ = stream(bench, "The garden", "The gate")

    def say(what, **more):
        return bench.store.record_decided(bench.chat, what, "It was needed.", "Take it out again.", its["id"], **more)

    first = say("First")
    bench.store.was_here(on_now(bench)["at"])  # having been here isn't having looked it over
    time.sleep(0.01)
    second = say("Second", changed="The stream has one ticket more.")
    one, other = on_now(bench)["decided"]
    assert one == {
        "id": second["id"], "project": project_of(bench)["id"], "stream": its["id"], "what": "Second",
        "why": "It was needed.", "changed": "The stream has one ticket more.", "back": "Take it out again.",
        "made": second["made"], "ticket": None, "undoing": None, "chat": bench.chat,
        "undo": False,  # ae added no ticket by it, so can't undo it itself
    }
    assert other["id"] == first["id"]
    # One from before the chat was noted is talked over in a chat of its project, if there's one.
    records = bench.store.records_of_now()
    for found in records["decided"]:
        found["conversation"] = None
    assert [found["chat"] for found in now_rules.answer(records)["decided"]] == [bench.chat, bench.chat]
    records["conversations"] = []
    assert [found["chat"] for found in now_rules.answer(records)["decided"]] == [None, None]
    bench.store.keep(second["id"])
    assert [one["id"] for one in on_now(bench)["decided"]] == [first["id"]]
    with pytest.raises(AeError, match="losing work"):
        bench.store.take_out(first["id"])


def test_undo_is_not_offered_once_work_has_begun_on_the_ticket_that_was_added(bench):
    its, (gate, fence) = stream(bench, "The garden", "The gate", "The fence")

    def say(ticket):
        return bench.store.record_decided(bench.chat, f"Added {ticket}", "Needed.", "Close it.", its["id"], ticket=ticket)

    one, other = say(gate), say(fence)
    bench.propose("The gate", ticket=gate)  # only proposed, so there's nothing to lose yet
    assert [found["undo"] for found in on_now(bench)["decided"]] == [True, True]
    bench.goes_all_the_way()
    assert {found["id"]: found["undo"] for found in on_now(bench)["decided"]} == {one["id"]: False, other["id"]: True}
    with pytest.raises(AeError, match="losing work"):
        bench.store.take_out(one["id"])
    bench.tickets.set_status(fence, "in progress")  # by hand, outside ae
    look(bench)
    assert [found["undo"] for found in on_now(bench)["decided"]] == [False, False]


def test_an_answer_that_can_be_taken_back_does_nothing_until_it_is_settled(bench):
    options = [{"id": "a", "label": "Now"}, {"id": "b", "label": "Later"}]
    asked = bench.store.ask(bench.chat, "When?", options=options)
    pressed = bench.store.hold_answer(asked["id"], ["b"])
    assert pressed["state"] == "open" and pressed["pressed"]
    found = on_now(bench)
    assert found["waits"] == []
    assert [(one["decision"], one["choices"]) for one in found["pressed"]] == [(asked["id"], ["b"])]
    assert bench.store.hold_answer(asked["id"], ["b"]) == pressed  # sent again
    with pytest.raises(AeError, match="already"):
        bench.store.hold_answer(asked["id"], ["a"])

    back = bench.store.take_answer_back(asked["id"], pressed["pressed"])
    assert (back["state"], back["choices"], back["pressed"]) == ("open", None, None)
    assert [one["decision"] for one in on_now(bench)["waits"]] == [asked["id"]]

    again = bench.store.hold_answer(asked["id"], ["a"])
    assert bench.store.settle_answer(asked["id"], "an earlier press") is None
    settled = bench.store.settle_answer(asked["id"], again["pressed"])
    assert (settled["state"], settled["choices"], settled["pressed"]) == ("answered", ["a"], again["pressed"])
    found = on_now(bench)
    assert found["pressed"] == [] and [(one["press"], one["state"]) for one in found["settled"]] == [(again["pressed"], "answered")]
    with pytest.raises(AeError, match="can't be taken back"):
        bench.store.take_answer_back(asked["id"], again["pressed"])


def test_nothing_that_reads_decisions_sees_an_answer_that_can_still_be_taken_back(bench):
    options = [{"id": decisions.ALWAYS, "label": "Always here"}, {"id": "no", "label": "No"}]
    asked = bench.store.ask(bench.chat, "May it?", kind=decisions.PERMISSION, about={"always": "make tea"}, options=options)
    yes = [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}]
    plans = [bench.store.ask(bench.chat, f"The plan, {n}?", kind=decisions.PLAN, about={"plan": "one"}, options=yes)
             for n in (1, 2)]
    bench.store.answer(plans[0]["id"], ["yes"])
    bench.store.hold_answer(plans[1]["id"], ["yes"])
    pressed = bench.store.hold_answer(asked["id"], [decisions.ALWAYS])

    made = bench.store.decisions(project_of(bench)["id"])
    assert decisions.standing_yeses(made) == []
    assert decisions.standing(made)[plans[0]["id"]] == decisions.COUNTS
    bench.store.settle_answer(asked["id"], pressed["pressed"])
    assert decisions.standing_yeses(bench.store.decisions(project_of(bench)["id"])) == ["make tea"]


def test_an_answer_that_was_only_pressed_is_not_taken_when_the_question_is_withdrawn(bench):
    asked = bench.store.ask(bench.chat, "Beans?")
    pressed = bench.store.hold_answer(asked["id"], words="Yes, beans.")
    after = bench.store.withdraw(asked["id"], "The plan changed since.")
    assert (after["state"], after["words"], after["choices"]) == ("withdrawn", "", None)
    assert bench.store.settle_answer(asked["id"], pressed["pressed"]) is None
    found = on_now(bench)
    assert found["pressed"] == []
    assert [(one["press"], one["state"], one["why"]) for one in found["settled"]] == [(pressed["pressed"], "withdrawn","The plan changed since.")]
    with pytest.raises(AeError, match="closed"):
        bench.store.take_answer_back(asked["id"], pressed["pressed"])


def test_when_they_were_here_never_goes_back_and_is_never_in_the_future(path):
    store = Store(path)
    assert store.here() == ""
    store.was_here("2020-01-02T00:00:00.000Z")
    store.was_here("2020-01-01T00:00:00.000Z")
    assert store.here() == "2020-01-02T00:00:00.000Z"
    store.was_here("2999-01-01T00:00:00.000Z")
    assert store.here() < "2999"
    with pytest.raises(AeError):
        store.was_here("yesterday")
    store.close()
    again = Store(path)
    assert again.here().startswith("20")
    again.close()


# The time left.


def a_finished_piece(store, project, chat, stream, ticket, minutes):
    """On record only, with each stage but the merge taking this long together."""
    with store._change():
        task = store._add(
            "task", project=project, conversation=chat, ticket=ticket, title=f"Ticket {ticket}", agreed=AGREED, workflow=[],
            version=1, state="done", held="", why="", made="2020-01-01T00:00:00.000Z", ended="2020-01-01T09:00:00.000Z",
            once=None, stream=stream,
        )
        for place, (name, began, ended) in enumerate((
            ("build", "2020-01-01T00:00:00.000Z", f"2020-01-01T00:{minutes:02}:00.000Z"),
            ("done", "2020-01-01T01:00:00.000Z", "2020-01-01T09:00:00.000Z"),  # that's the owner's time
        )):
            store._add("stage", task=task["id"], version=1, place=place, name=name, plan={}, state="done", why="",
                       tried_from=0, began=began, ended=ended)


def test_a_plan_to_agree_to_says_that_it_is_one_also_before_there_is_a_stream(bench):
    content = {"outcome": "Beds all year.", "hours": 2, "tickets": [{"title": "Kale"}]}
    bench.store.ask(bench.chat, "Agree and start: Beds all year.", kind=decisions.PLAN, about={**content, "plan": "p"},
                    options=[{"id": "yes", "label": "Agree and start"}])
    (found,) = [one for one in on_now(bench)["waits"] if one["kind"] == decisions.PLAN]
    assert (found["plan"], found["stream"], found["about"]["outcome"]) == (True, None, "Beds all year.")


def test_the_time_left_is_told_from_how_long_finished_work_took_without_the_wait_at_the_merge(bench):
    its, (a, b, c, d) = stream(bench, "The garden", "A", "B", "C", "D")
    assert row(bench)["left"] is None
    for ticket in a, b:
        a_finished_piece(bench.store, project_of(bench)["id"], bench.chat, its["id"], ticket, 30)
    assert row(bench)["left"] == 2 * 30 * 60


def test_it_stays_quick_with_eight_streams_and_a_few_hundred_finished_pieces_of_work(bench):
    all_ = [stream(bench, f"Stream {number}", *(f"T{number}.{each}" for each in range(5))) for number in range(8)]
    for number in range(400):
        its, made = all_[number % 8]
        a_finished_piece(bench.store, project_of(bench)["id"], bench.chat, its["id"], f"old-{number}", 10)
    began = time.monotonic()
    found = on_now(bench)
    assert time.monotonic() - began < 1
    assert len(found["projects"][0]["streams"]) == 8


# Through the page's requests.


def test_the_page_asks_for_now_and_says_when_it_was_there(bench):
    stream(bench, "The garden", "A")
    requests = web.Requests(bench.store, bench.works)
    found = requests.now()
    assert found["rev"] == bench.store.state()["rev"] and found["projects"][0]["streams"]
    assert requests.here(found["at"]) == {"at": found["at"]}
    assert bench.store.here() == found["at"]


def test_opening_now_looks_at_the_epics_in_the_background(bench):
    its, _ = stream(bench, "The garden", state="planned")
    bench.tickets.edit(its["epic"], tickets.Changes(title="The yard"))
    requests = web.Requests(bench.store, bench.works)
    requests.now()
    patience.until(lambda: bench.store.stream(its["id"])["title"] == "The yard", lambda: bench.store.state()["rev"],
                   lambda: bench.store.state()["streams"], "the look")
    requests.wait_for_looks()


# What the review found.


@pytest.mark.git
def test_approved_work_that_is_stuck_before_its_first_agent_is_in_flight(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    task = bench.propose("The gate", ticket=gate)
    bench.store.answer(bench.store.ask_about(task, "work")["id"], ["yes"])
    bench.store.hold(task, "The worktree couldn't be made.")
    found = row(bench)
    (flight,) = found["flight"]
    assert (flight["step"], flight["state"], flight["why"]) == (1, "stuck", "The worktree couldn't be made.")
    assert found["next"] == []


@pytest.mark.git
def test_work_in_flight_is_not_done_though_its_ticket_says_so(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    task = bench.propose("The gate", ticket=gate)
    bench.works.answered(bench.store.answer(bench.store.ask_about(task, "work")["id"], ["yes"]))
    bench.begins()
    bench.tickets.set_status(gate, "done")
    look(bench)
    found = row(bench)
    assert (found["done"], found["total"], len(found["flight"])) == (0, 1, 1)


def test_a_question_brings_all_that_it_asks_about(bench):
    about = {"changes": [{"do": "new", "title": "A bench"}]}
    bench.store.ask(bench.chat, "Make these?", kind="tickets", about=about, many=True, options=[{"id": "1", "label": "A bench"}])
    (one,) = on_now(bench)["waits"]
    assert one["about"] == about


@pytest.mark.git
def test_work_that_waits_for_an_answer_says_what_is_asked(bench):
    _, (gate,) = stream(bench, "The garden", "The gate")
    bench.propose("The gate", ticket=gate)
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    (flight,) = row(bench)["flight"]
    assert (flight["state"], flight["why"]) == ("waits", bench.question("merge")["question"])


@pytest.mark.git
def test_stopped_work_does_not_make_the_time_left_shorter(bench):
    its, (a, b, c, d) = stream(bench, "The garden", "A", "B", "C", "D")
    project = project_of(bench)["id"]
    for ticket in "old-1", "old-2":
        a_finished_piece(bench.store, project, bench.chat, its["id"], ticket, 30)
    alone = row(bench)["left"]
    for ticket in c, d:
        task = bench.propose(ticket, ticket=ticket)
        bench.store.answer(bench.store.ask_about(task, "work")["id"], ["yes"])
        bench.store.hold(task, "You stopped it.")
    assert row(bench)["left"] == alone == 4 * 30 * 60


@pytest.mark.git
def test_the_chats_that_a_row_opens_come_with_it(bench):
    its, (gate,) = stream(bench, "The garden", "The gate")
    plan = bench.store.new_chat(project_of(bench)["id"], its["id"])["id"]
    task = bench.propose("The gate", ticket=gate)
    bench.works.answered(bench.store.answer(bench.store.ask_about(task, "work")["id"], ["yes"]))
    bench.begins()
    found = row(bench)
    assert found["chats"] == [plan]
    (talk,) = bench.store.state()["worker_conversations"]
    assert found["flight"][0]["chat"] == talk["id"]


@pytest.mark.git
def test_a_streams_row_opens_the_chat_that_planned_it_first(bench):
    its, _ = stream(bench, "The garden", "The gate", state="planned")
    project = project_of(bench)["id"]
    earlier = bench.store.new_chat(project, its["id"])["id"]
    planner = bench.store.new_chat(project)["id"]
    bench.store.change_plan(planner, {}, epic=its["epic"])
    bench.store.change_stream(its["id"], state="under way")
    assert row(bench)["chats"] == [planner, earlier]


def test_ending_ae_does_not_wait_for_a_look_that_now_began(bench, monkeypatch):
    bench.chat
    requests = web.Requests(bench.store, bench.works)
    asked = []
    monkeypatch.setattr(streams, "look", lambda store, project, tracker, stopping=None: asked.append(stopping))
    requests.now()
    requests.wait_for_looks()
    assert not asked[0]()
    requests.stop_looking()
    assert asked[0]()


def test_a_question_that_would_change_an_answer_says_what_it_would_change_and_why(bench):
    first = bench.store.ask(bench.chat, "Which paint?", options=[{"id": "a", "label": "Green"}, {"id": "b", "label": "Blue"}])
    bench.store.answer(first["id"], ["a"])
    bench.store.ask(bench.chat, "Blue after all?", options=[{"id": decisions.KEEP, "label": "Keep it"}, {"id": "b", "label": "Blue"}],
                    replaces=first["id"], replaces_why="The green is sold out.")
    (waits,) = on_now(bench)["waits"]
    assert waits["replaces"] == {"question": "Which paint?", "options": first["options"], "choices": ["a"], "words": ""}
    assert waits["replaces_why"] == "The green is sold out."


# A row for each agent at work.


def at_work(bench):
    """A fix that a builder is at, and stays at."""
    bench.tools.does = lambda session, text: None
    bench.propose("A typo")
    bench.works.answered(bench.store.answer(bench.store.ask_about(bench.task, "work")["id"], ["yes"]))
    return bench.begins()


def only_flight(bench, heard=None):
    (project,) = now.answer(bench.store, bench.works.silent() if heard is None else heard)["projects"]
    (flight,) = project["fixes"]["flight"]
    return flight


@pytest.mark.git
def test_now_says_who_is_at_a_piece_of_work_what_it_does_and_how_long_it_has_been(bench):
    session = at_work(bench)
    flight = only_flight(bench)
    assert (flight["who"], flight["silent"]) == ("Developer", None)
    assert flight["worked"] >= 0
    session._doing("a", sessions.READ, "shop/mail.py")
    bench.until(lambda: only_flight(bench)["does"] == "Reads shop/mail.py")
    session._doing("b", sessions.RUN, AGREED["checks"])
    bench.until(lambda: only_flight(bench)["does"] == "Runs the tests")
    session._doing("c", sessions.EDIT, "shop/mail.py")
    bench.until(lambda: only_flight(bench)["does"] == "Changes shop/mail.py")


@pytest.mark.git
def test_an_agent_that_nothing_is_heard_from_is_silent(bench):
    at_work(bench)
    bench.now += 299
    assert only_flight(bench)["silent"] is None
    bench.now += 241
    assert only_flight(bench)["silent"] == 540


@pytest.mark.git
def test_an_agent_that_runs_a_command_has_longer_before_it_counts_as_silent(bench):
    session = at_work(bench)
    session._doing("a", sessions.RUN, "make all")
    bench.until(lambda: only_flight(bench)["does"] == "Runs make all")
    bench.now += 600
    assert only_flight(bench)["silent"] is None
    bench.now += 400
    assert only_flight(bench)["silent"] == 1000


@pytest.mark.git
def test_how_long_counts_the_time_that_agents_were_at_it(bench):
    at_work(bench)
    with bench.store._change():
        bench.store._db.execute("UPDATE attempt SET began = strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-190 seconds')")
    assert 190 <= only_flight(bench)["worked"] < 250


@pytest.mark.git
def test_a_merge_says_its_step_and_not_that_it_is_starting(bench):
    at_work(bench)
    with bench.store._change():
        bench.store._db.execute("UPDATE attempt SET role = 'ae'")  # ae's own merge has no talk to go by
    flight = only_flight(bench)
    assert (flight["who"], flight["does"]) == ("Merge", "")


@pytest.mark.git
def test_a_long_path_keeps_the_name_of_the_file(bench):
    session = at_work(bench)
    deep = "/work/projects/a-shop-with-a-long-name-41-gift-notes/src/ae/service/page/new/now-rules.js"
    session._doing("a", sessions.READ, deep)
    bench.until(lambda: only_flight(bench)["does"] == "Reads new/now-rules.js")
    session._doing("b", sessions.EDIT, "C:\\work\\shop\\mail.py")
    bench.until(lambda: only_flight(bench)["does"] == "Changes shop/mail.py")


# What a piece of work's screen says of its bar and of its merge.


@pytest.mark.git
def test_a_merge_keeps_its_steps_and_the_next_work_is_told_how_long_each_stage_took(bench):
    bench.works.doing = bench.works.does  # the team that the page asks is this and the leads
    requests = web.Requests(bench.store, bench.works)
    first = bench.propose("The gate")
    bench.works.answered(bench.store.answer(bench.store.ask_about(first, "work")["id"], ["yes"]))
    bench.goes_all_the_way()
    done = requests.work(first)
    assert done["work"]["task"]["state"] == "done" and done["work"]["task"]["tidied"]
    assert any(part["kind"] == "merge" for part in done["landing"]["parts"])
    assert done["last_times"] == {}  # nothing before it

    second = bench.propose("The fence")
    took = requests.work(second)["last_times"]
    assert {"build", "done"} <= set(took) and all(seconds >= 0 for seconds in took.values())
