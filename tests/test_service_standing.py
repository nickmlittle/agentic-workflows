"""How a piece of work stands, as Now tells it to the new screens (ticket 359): a stopped, refused or waiting one is a
row that says so, not a question that waits for the owner.

git and the worktree are real, and so is the database. See `simulated_work` for the rest.
"""

import pytest
from engine_tools import bench  # noqa: F401
from outside import commit, programs, ran  # noqa: F401

from ae import sessions
from ae.rules import workflow
from ae.service import now

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("asks_first")]


def on_now(bench):
    return now.answer(bench.store)


def flight(bench):
    (project,) = on_now(bench)["projects"]
    (one,) = [*project["fixes"]["flight"]]
    return one


def held(bench):
    (one,) = [one for one in on_now(bench)["waits"] if one["kind"] == "held"]
    return one


def approve(bench):
    bench.propose("The gate")
    bench.works.answered(bench.store.answer(bench.store.ask_about(bench.task, "work")["id"], ["yes"]))


def test_work_at_work_is_running_and_can_be_paused_or_paused_for_later(bench):
    approve(bench)
    bench.begins()
    assert flight(bench)["stands"] == "running"
    bench.works.pause(bench.task)
    assert flight(bench)["stands"] == "pausing"


def test_work_that_the_owner_stopped_says_so_and_asks_nothing(bench):
    approve(bench)
    bench.begins()
    bench.works.hold(bench.task)
    bench.goes_on()
    assert flight(bench)["stands"] == "stopped"
    assert held(bench)["quiet"] == "stopped"


def test_a_merge_that_was_said_no_to_is_refused_and_asks_nothing(bench):
    bench.says["merge"] = ["no"]
    approve(bench)
    bench.goes_on()
    bench.answer("merge", "no")
    bench.goes_on()
    assert flight(bench)["stands"] == "refused"
    assert held(bench)["quiet"] == "refused"


def test_work_at_its_tools_usage_limit_waits_until_the_time_it_was_given(bench):
    def does(session, text):
        session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)

    bench.tools.does = does
    approve(bench)
    bench.goes_on()
    one = flight(bench)
    assert (one["stands"], one["until"]) == ("limit", 5000)


def test_approved_work_before_its_copy_is_there_is_getting_ready(bench):
    approve(bench)
    assert flight(bench)["stands"] == "ready"


def test_work_where_work_is_switched_off_says_so(bench):
    approve(bench)
    bench.begins()
    bench.works.switch_off(bench.work.task["project"])
    assert flight(bench)["stands"] == "off"


def test_a_question_that_waits_for_an_answer_is_not_quiet(bench):
    approve(bench)
    bench.goes_on()
    (merge,) = [one for one in on_now(bench)["waits"] if one["kind"] == workflow.decisions.MERGE]
    assert not merge.get("quiet")
    assert flight(bench)["stands"] == "asked"
