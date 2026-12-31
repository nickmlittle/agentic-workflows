"""Pause and Continue, for one piece of work and for a stream: nothing new starts, what runs finishes its step and is
kept. Something that was stuck keeps its reason."""

import threading
import time

import pytest
from outside import commit, programs, ran  # noqa: F401
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from simulated_work import FINE, Bench, a_moment_later

from ae import sessions, tickets
from ae.errors import AeError
from ae.rules import workflow
from ae.service import checks, now, streams

pytestmark = pytest.mark.usefixtures("asks_first", "plain_plans_build")


@pytest.fixture
def bench(home, repo, commit, programs, ran):  # noqa: F811
    bench = Bench(home / "service" / "ae.db", repo, commit)
    yield bench
    bench.close()


def approved(bench, **more):
    """A piece of work that the owner said yes to, with nobody at it yet."""
    task = bench.propose(**more)
    bench.store.ask_about(task, "work")
    bench.answer("work", "yes")
    return task


def building(bench, **agreed):
    """A builder is at it, and isn't done."""
    approved(bench, **agreed)
    bench.tools.does = lambda session, text: None
    session = bench.begins()
    bench.tools.does = bench.does
    return session


def pauses(bench, **what):
    bench.works.pause(**what or {"task": bench.task})


def continues(bench, **what):
    bench.works.resume(**what or {"task": bench.task})


def at(bench):
    return [one["role"] for one in bench.work.attempts if one["role"] != "ae"]


def waits(bench):
    return (bench.work.task["turn"] or {}).get("words", "")


def test_a_step_that_runs_is_finished_and_kept_and_the_next_one_does_not_begin(bench):
    session = building(bench)
    pauses(bench)
    assert bench.work.going and bench.agent  # nobody is stopped
    bench.builds(session, "build")
    bench.goes_on()
    assert bench.stages()[:2] == [("build", "done"), ("first review", "waiting")]
    assert at(bench) == ["builder"] and not bench.agent
    assert waits(bench) == "Paused." and bench.open_questions() == []
    continues(bench)
    bench.goes_all_the_way()
    assert at(bench)[:2] == ["builder", "reviewer"] and waits(bench) == ""


def test_approved_work_does_not_begin_while_it_is_paused(bench):
    approved(bench)
    pauses(bench)
    bench.goes_on()
    assert bench.work.task["base"] is None and not bench.tools.opened
    assert waits(bench) == "Paused."
    continues(bench)
    bench.goes_all_the_way()


def test_what_was_stuck_keeps_its_reason(bench):
    building(bench)
    bench.works.hold(bench.task, "The test server says busy.")
    pauses(bench)
    bench.goes_on()
    assert bench.work.task["held"] == "The test server says busy." and bench.work.task["paused"]
    continues(bench)
    assert bench.work.task["held"] == "The test server says busy." and not bench.work.task["paused"]


def test_a_yes_to_merging_it_waits_for_continue(bench):
    approved(bench)
    bench.goes_on()
    assert bench.question()["kind"] == "merge"
    pauses(bench)
    bench.answer("merge", "yes")
    bench.goes_on()
    assert bench.work.task["state"] == workflow.GOING and bench.stages()[-1] == ("done", "waiting")
    continues(bench)
    bench.goes_on()
    assert bench.work.task["state"] == workflow.DONE


def test_it_is_still_paused_after_ae_starts_again(bench):
    approved(bench)
    pauses(bench)
    bench.again()
    bench.goes_on()
    assert not bench.tools.opened and waits(bench) == "Paused."


def test_pressed_just_as_an_agent_is_to_start_nobody_begins(bench):
    approved(bench)
    bench.goes_on()
    bench.answer("merge", "yes")
    bench.store.pause(bench.task)  # the records alone, as if it came between looking and beginning
    with pytest.raises(AeError, match="Paused"):
        bench.store.start(bench.task, bench.work.sha)


def test_work_that_is_over_cannot_be_paused(bench):
    approved(bench)
    bench.goes_all_the_way()
    with pytest.raises(AeError):
        pauses(bench)


# A stream.


def in_a_stream(bench, title="Delivery"):
    """An epic that's under way, with the ticket of one approved piece of work, and a small fix beside it."""
    chat = bench.chat
    project = bench.store.state()["projects"][0]["id"]
    tracker = bench.tickets
    epic = tracker.new(tickets.Draft(title, "Orders arrive the same day.", "epic")).id
    inside = tracker.new(tickets.Draft("Vans", parent=epic)).id
    assert streams.look(bench.store, project, tracker, wanted=epic) == ""
    stream = bench.store.stream_of(project, epic)["id"]
    bench.store.change_stream(stream, state="under way")
    assert chat
    return stream, inside


def test_a_paused_stream_starts_nothing_and_a_small_fix_goes_on(bench):
    bench.propose("A first look")  # so that there is a project with work on
    bench.works.drop(bench.task)
    stream, inside = in_a_stream(bench)
    bench.task = None
    theirs = approved(bench, title="Vans", ticket=inside)
    pauses(bench, stream=stream)
    bench.goes_on()
    assert bench.store.stream(stream)["state"] == "paused"
    assert bench.work.task["base"] is None and waits(bench) == "Its stream is paused."
    fix = bench.propose("A small fix")
    bench.task = fix
    bench.store.ask_about(fix, "work")
    bench.answer("work", "yes")
    bench.goes_on()
    assert bench.work.task["base"]
    bench.task = theirs
    continues(bench, stream=stream)
    bench.goes_on()
    assert bench.store.stream(stream)["state"] == "under way" and bench.work.task["base"]


def test_continue_on_one_piece_does_not_end_the_pause_of_its_stream(bench):
    bench.propose("A first look")
    bench.works.drop(bench.task)
    stream, inside = in_a_stream(bench)
    bench.task = None
    approved(bench, title="Vans", ticket=inside)
    pauses(bench, stream=stream)
    pauses(bench)
    continues(bench)
    bench.goes_on()
    assert bench.work.task["base"] is None and waits(bench) == "Its stream is paused."


def test_only_a_stream_that_is_under_way_can_be_paused_and_twice_is_once(bench):
    bench.propose("A first look")
    stream, _ = in_a_stream(bench)
    pauses(bench, stream=stream)
    pauses(bench, stream=stream)
    continues(bench, stream=stream)
    continues(bench, stream=stream)
    bench.store.change_stream(stream, state="done")
    with pytest.raises(AeError, match="under way"):
        pauses(bench, stream=stream)
    continues(bench, stream=stream)  # it isn't paused, so that opens nothing
    assert bench.store.stream(stream)["state"] == "done"


def test_a_piece_of_work_and_a_stream_are_not_named_together(bench):
    with pytest.raises(AeError, match="one"):
        bench.works.pause(task="a", stream="b")


# Stopped at once, and all work.


def test_stopped_at_once_the_agent_is_cut_off_and_after_continue_another_takes_it_up(bench):
    building(bench)
    bench.works.pause(task=bench.task, now=True)
    assert not bench.agent and bench.work.going is None and bench.work.attempts[-1]["state"] == "stopped"
    bench.goes_on()
    assert waits(bench) == "Paused." and bench.work.task["held"] == ""  # it isn't stuck
    assert at(bench) == ["builder"]
    continues(bench)
    bench.goes_all_the_way()
    assert bench.work.task["state"] == "done"


@pytest.mark.parametrize("all_of_it", [False, True])
def test_checks_that_a_stop_at_once_cut_off_do_not_run_again_by_themselves(bench, ran, monkeypatch, all_of_it):
    def takes_long(command, folder, cache, network=False, stop=None, **more):
        ran.commands.append((command, folder))
        stop.wait(20)
        raise checks.Stopped()

    session = building(bench, checks="true")
    bench.builds(session, "build")
    bench.until(lambda: not bench.agent, "the end of the builder")
    monkeypatch.setattr(checks, "run", takes_long)
    bench.tools.does = lambda session, text: None
    reviewer = bench.begins()  # with the checks beside it
    bench.until(lambda: ran.commands, "the checks")
    bench.reports(reviewer, {**FINE, "findings": []})
    bench.until(lambda: not bench.agent, "the end of the reviewer")
    bench.works.pause(**{"now": True} if all_of_it else {"task": bench.task, "now": True})
    bench.goes_on()
    assert not bench.beside and len(ran.commands) == 1


def test_all_work_is_stopped_at_once_until_they_say_to_go_on(bench):
    building(bench)
    bench.works.pause(now=True)  # of all work
    assert not bench.agent and bench.work.going is None and not bench.works.running()
    bench.goes_on()
    assert waits(bench) == "All work is stopped."
    answer = now.answer(bench.store)
    assert answer["stopped"] and fixes(bench)["flight"][0]["paused"]
    continues(bench, task=bench.task)  # that ends no stop of all
    bench.goes_on()
    assert not bench.agent and waits(bench) == "All work is stopped."
    bench.works.resume()
    bench.goes_all_the_way()
    assert bench.work.task["state"] == "done" and not now.answer(bench.store)["stopped"]


def test_nothing_begins_while_all_work_is_stopped_also_after_ae_starts_again(bench):
    bench.works.pause()
    approved(bench)
    bench.again()
    bench.goes_on()
    assert not bench.tools.opened and bench.work.task["base"] is None and waits(bench) == "All work is stopped."


def test_all_work_held_lets_the_running_step_finish_and_begins_nothing_new(bench):
    session = building(bench)
    assert bench.works.running()
    bench.works.pause()
    assert bench.agent and bench.work.going and bench.works.running()  # nobody is stopped
    bench.builds(session, "build")
    bench.goes_on()
    assert bench.stages()[:2] == [("build", "done"), ("first review", "waiting")]
    assert at(bench) == ["builder"] and not bench.works.running()
    assert waits(bench) == "All work is stopped."
    bench.works.resume()
    bench.goes_all_the_way()
    assert bench.work.task["state"] == "done"


def test_what_was_paused_by_itself_stays_paused_when_all_work_goes_on(bench):
    approved(bench)
    pauses(bench)
    bench.works.pause()
    bench.works.resume()
    bench.goes_on()
    assert not bench.tools.opened and waits(bench) == "Paused."


def test_all_work_held_is_still_held_after_ae_starts_again(bench):
    approved(bench)
    bench.works.pause()
    bench.again()
    bench.goes_on()
    assert not bench.tools.opened and not bench.works.running() and now.answer(bench.store)["stopped"]


def test_no_check_begins_while_all_work_is_held(bench, ran):  # noqa: F811
    session = building(bench, checks="true")
    bench.works.pause()
    bench.builds(session, "build")
    bench.goes_on()
    assert not ran.commands and not bench.works.running() and waits(bench) == "All work is stopped."
    bench.works.resume()
    bench.goes_all_the_way()
    assert ran.commands


def test_no_check_begins_beside_a_reviewer_while_all_work_is_held(bench, ran, monkeypatch):  # noqa: F811
    session = building(bench, checks="true")
    bench.builds(session, "build")
    bench.until(lambda: not bench.agent, "the end of the builder")
    start = bench.works._running

    def held_as_the_reviewer_runs(lane, work):
        bench.works.pause()
        return start(lane, work)

    monkeypatch.setattr(bench.works, "_running", held_as_the_reviewer_runs)
    bench.tools.does = lambda session, text: None
    reviewer = bench.begins()
    before = len(ran.commands)
    bench.works.go_on()
    assert not bench.beside and len(ran.commands) == before
    bench.reports(reviewer, {**FINE, "findings": []})
    bench.goes_on()
    assert len(ran.commands) == before and not bench.works.running()


def test_checks_that_run_when_all_work_is_held_finish_and_are_kept(bench, ran, monkeypatch):  # noqa: F811
    held, run = threading.Event(), checks.run

    def takes_long(*args, **more):
        ran.commands.append(("true", args[1]))
        held.wait(20)
        return run(*args, **more)

    session = building(bench, checks="true")
    bench.builds(session, "build")
    bench.until(lambda: not bench.agent, "the end of the builder")
    monkeypatch.setattr(checks, "run", takes_long)
    bench.tools.does = lambda session, text: None
    reviewer = bench.begins()  # with the checks beside it
    bench.until(lambda: ran.commands, "the checks")
    bench.works.pause()
    held.set()
    bench.reports(reviewer, {**FINE, "findings": []})
    bench.goes_on()
    assert [one for one in bench.work.evidence if one["kind"] == workflow.CHECKS and one["passed"]]
    assert not bench.works.running()


def test_stop_all_work_cuts_off_what_a_hold_still_lets_run(bench):
    building(bench)
    bench.works.pause()
    bench.works.pause(now=True)
    assert not bench.agent and bench.work.going is None and not bench.works.running()


def test_an_agent_that_waits_for_an_answer_is_not_running(bench):
    session = building(bench)
    bench.works.pause()
    session._ask(sessions.Asks("which", sessions.CHOICE, text="Which colour?"))
    bench.until(bench.open_questions, "the question")
    assert bench.agent and not bench.works.running()


def test_a_stream_stopped_at_once_cuts_off_its_own_work_and_nothing_else(bench):
    bench.propose("A first look")  # so that there is a project with work on
    bench.works.drop(bench.task)
    stream, inside = in_a_stream(bench)
    bench.task = None
    theirs = approved(bench, title="Vans", ticket=inside)
    bench.tools.does = lambda session, text: None
    bench.begins()
    bench.works.pause(stream=stream, now=True)
    assert not bench.agent and bench.work.going is None
    bench.goes_on()
    assert waits(bench) == "Its stream is paused."
    bench.works.resume(stream=stream)
    bench.tools.does = bench.does
    bench.goes_all_the_way()
    assert bench.store.work(theirs).task["state"] == "done"


# What Now says of it, and the plan's yes.


def fixes(bench):
    (project,) = now.answer(bench.store)["projects"]
    return project["fixes"]


def test_now_says_that_a_running_one_finishes_its_step_and_then_that_it_is_paused(bench):
    session = building(bench)
    pauses(bench)
    (flight,) = fixes(bench)["flight"]
    assert (flight["state"], flight["why"], flight["paused"]) == ("working", "Finishing Build, then it pauses.", True)
    bench.builds(session, "build")
    bench.goes_on()
    (flight,) = fixes(bench)["flight"]
    assert (flight["name"], flight["state"], flight["why"]) == ("First review", "paused", "Paused.")


def test_now_says_why_it_is_stuck_and_that_it_is_paused(bench):
    building(bench)
    bench.works.hold(bench.task, "The test server says busy.")
    pauses(bench)
    bench.goes_on()
    (flight,) = fixes(bench)["flight"]
    assert (flight["state"], flight["why"], flight["paused"]) == ("stuck", "The test server says busy.", True)


def test_now_shows_approved_work_that_was_paused_before_it_began(bench):
    approved(bench)
    pauses(bench)
    bench.goes_on()
    (flight,) = fixes(bench)["flight"]
    assert (flight["state"], flight["why"]) == ("paused", "Paused.")


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    yield talk
    talk.store.close()


def test_a_later_yes_to_an_addition_does_not_end_a_pause(talk):
    talk.plan(**WINTER)
    talk.agrees()
    a_moment_later()
    talk.store.change_stream(talk.stream["id"], state="paused")
    talk.plan(hours=4, tickets=[{"title": "A banner", "text": "On top.", "costs_money": True}])
    talk.agrees()
    assert talk.stream["state"] == "paused"


def test_a_hold_and_its_end_are_changes_that_every_page_hears_of(bench):
    for hold in (True, False):
        rev = bench.store.records_of_now()["rev"]
        bench.store.stop_all(hold)
        heard = bench.store.changes(rev)["rev"]
        assert heard > rev
        bench.store.stop_all(hold)  # pressed again, on another device
        assert bench.store.changes(heard)["rev"] == heard
