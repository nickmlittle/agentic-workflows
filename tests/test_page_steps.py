"""The steps of a piece of work as a line across the top: which there are, how each stands, and how far
ae's own tests are. Run with Node where that's installed."""

import re
from pathlib import Path

import pytest
from test_page_rules import NODE
from test_page_work import AGREED, MAIN, OLDER, SHA, attempt, finding, question, r, saw, work

from ae import sessions
from ae.rules import worker
from ae.rules.counting import Counting
from ae.service import work as engine
from ae.sessions import claude

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

NEWER = "77e0b1a" + "0" * 33
T = "2026-03-01T10:00:00Z"
PASSED = {"command": "make check", "seconds": 170.0, "said": "612 passed in 170s"}
FAILED = {"command": "make check", "seconds": 96.0, "said": "2 failed, 610 passed in 96s"}


def running(seconds=42.0, said="", last=None):
    """The tests, as `GET work` tells of them once they've printed that. `last` is the last run that passed."""
    counting = Counting()
    for one in said.split("\n"):
        counting.hear(one)
    far = counting.far((), last["said"]) if last else counting.far()
    return {"seconds": seconds, "said": said, "count": far and vars(far)}


def line(this, now="2026-03-01T10:05:00Z", **more):
    """Each column of the line, with its steps as [name, how, few words]."""
    return r("w.stepsOf(one, more).map((column) => column.map((s) => "
             "[s.id, s.how, w.under(one, s, { ...more, at: Date.parse(at) })[0]]))", one=this, more=more, at=now)


def at(this, **more):
    return r("w.stepNow(one, w.stepsOf(one, more)).id", one=this, more=more)


def flat(columns):
    return {id: (how, words) for column in columns for id, how, words in column}


def reading(**more):
    """The first review is going on."""
    more.setdefault("evidence", [saw("look", "build")])
    return {**work("first review", [attempt("build"), attempt("first review", state="going", sha=SHA)], more.pop("evidence")), **more}


def test_a_review_and_the_tests_at_once_stand_together_and_the_rest_one_after_the_other():
    """1. A review and ae's tests going on at once stand in one frame, each with its own mark."""
    this = reading(checking=running(), last_checks={"seconds": 170, "said": "612 passed"})
    columns = line(this)
    assert [[id for id, *_ in column] for column in columns] == [
        ["build"], ["first review", "tests after build"], ["fix"], ["second review", "tests after fix"],
        ["final fixes"], ["tests after final fixes"], ["done"]]
    how = flat(columns)
    assert how["build"] == ("done", "14 min")
    assert how["first review"] == ("going", "5 min") and how["tests after build"] == ("going", "0:42 of ~2:50")
    assert how["fix"] == ("waiting", "if needed") and how["tests after fix"] == ("waiting", "")
    assert how["done"] == ("waiting", "asks you first")
    assert at(this) == "first review"  # somebody can be talked to there


def test_tests_that_fail_while_the_reviewer_reads_get_a_cross_and_the_review_goes_on():
    """5. If the tests fail while the reviewer reads, Tests gets a ✗, the review goes on to its end."""
    this = reading(evidence=[saw("look", "build"), saw("checks", "first review", passed=False, **FAILED)])
    how = flat(line(this))
    assert how["tests after build"] == ("failed", "2 failed") and how["first review"][0] == "going"
    assert r("w.MARKS.failed") == ["✗", "bad"]
    assert at(this) == "first review"


def test_the_fix_has_both_what_was_found_and_what_failed():
    """5, its end: the fix says that it has both."""
    this = work("fix", [attempt("build"), attempt("first review"), attempt("fix", state="going")],
                [saw("look", "build"), saw("checks", "first review", passed=False, **FAILED)], [finding("first review")])
    failed = r("w.gotBroken(one, one.stages[2])", one=this)
    assert failed["id"] == "checks-first review-1"
    assert flat(line(this))["tests after build"] == ("failed", "2 failed")
    # And also if the reviewer found nothing. Once the next run has passed they're put right.
    this = work("second review", [attempt("build"), attempt("first review"), attempt("fix"), attempt("second review", state="going")],
                [saw("checks", "first review", passed=False, sha=OLDER, **FAILED), saw("checks", "second review", **PASSED)])
    this["stages"][0]["sha"] = OLDER
    assert r("w.gotBroken(one, one.stages[2]).id", one=this) == "checks-first review-1"
    assert r("w.mended(one, one.stages[2])", one=this)
    assert flat(line(this))["tests after fix"] == ("done", "612 passed")


@pytest.mark.parametrize("seconds, said, last, short, part", [
    (42, "", {"seconds": 170, "said": "612 passed"}, "0:42 of ~2:50", 42 / 170),
    (42, "", None, "0:42 so far", None),  # never a guess
    (42, "[300/616]", None, "0:42 so far", None),
    (200, "", {"seconds": 170, "said": "612 passed"}, "3:20, slow", 1),
    (42, "✓ one\n[300/616] shop", {"seconds": 170, "said": "612 passed"}, "300 of 616", 300 / 616),
    (42, "( 300/616) shop\nsomething else 3/4", {"seconds": 170, "said": "612 passed"}, "300 of 616", 300 / 616),
    (42, "ok 306 - a day\n  more", {"seconds": 170, "said": "612 passed"}, "306 of ~612", 0.5),
    (42, "ok 700 - a day", {"seconds": 170, "said": "612 passed"}, "0:42 of ~2:50", 42 / 170),  # so that isn't how many there are
    (42, "ok 306 - a day", {"seconds": 170, "said": "fine"}, "0:42 of ~2:50", 42 / 170),
    (42, "[300/616]", {"seconds": 170, "said": "fine"}, "0:42 of ~2:50", 42 / 170),
    (42, "ok 306 - a day", {"seconds": 170, "said": "# tests 612\n# pass 612"}, "306 of ~612", 0.5),
    # Counts of something else
    (42, "[1/4] Resolving packages\n[2/4] Fetching packages", {"seconds": 170, "said": "612 passed"}, "0:42 of ~2:50", 42 / 170),
    (42, "[300/616]\nCompiling (3/10)", {"seconds": 170, "said": "612 passed"}, "300 of 616", 300 / 616),
    (42, "ok 3 packages installed", {"seconds": 170, "said": "612 passed"}, "0:42 of ~2:50", 42 / 170),
    (42, "On 3/4/2026, and [9/3]", {"seconds": 170, "said": "612 passed"}, "0:42 of ~2:50", 42 / 170),
])
def test_how_far_the_tests_are_goes_by_their_own_count_or_the_last_run_and_is_never_a_guess(seconds, said, last, short, part):
    """2. The tests show the time so far beside what the last run took, or the count if they print one. A first run
    shows only the time so far, and never a guess."""
    this = reading(checking=running(seconds, said, last), last_checks=last)
    far = r("w.far(one)", one=this)
    assert far["short"] == short and far["part"] == (None if part is None else pytest.approx(part))
    assert flat(line(this))["tests after build"] == ("going", short)
    if last is None:
        assert far["long"] == "42 s so far." and "nobody knows how long they take" in far["by"]
    elif " of " in short and ":" not in short:
        assert far["by"].startswith("Counted from what the tests print.")
    elif " of ~2:50" in short:
        assert (far["long"], far["by"]) == ("42 s so far.", "The last run took 2 min 50 s. It goes by time, as they don't say how many have run.")


def test_the_time_goes_on_between_two_times_that_the_page_asked():
    this = reading(checking=running(42), last_checks=None, asked=1000)
    assert r("w.far(one, 19_000).short", one=this) == "1:00 so far"


def test_tests_that_were_cut_off_have_not_failed():
    this = reading(evidence=[saw("look", "build"), saw("checks", "first review", passed=False, command="make check", said="",
                                                       cut=True, left="Not committed: a.tmp.", code=None)])
    assert flat(line(this))["tests after build"] == ("halfway", "stopped halfway")
    assert r("w.MARKS.halfway") == ["■", ""]
    assert r("w.stepsOf(one).flat().find((s) => s.kind === 'tests').fails", one=this) == 0


def test_only_the_tests_are_going_after_the_final_fixes():
    this = work("final fixes", [attempt("final fixes")], [saw("look", "final fixes")])
    this["checking"] = running()
    columns = line(this)
    assert [id for id, *_ in columns[5]] == ["tests after final fixes"]
    how = flat(columns)
    assert how["final fixes"][0] == "done" and how["tests after final fixes"][0] == "going"
    assert at(this) == "tests after final fixes"


def test_the_cross_stays_while_the_builder_tries_again():
    this = work("final fixes", [attempt("final fixes"), attempt("final fixes", 2, "going", began=T)],
                [saw("look", "final fixes"), saw("checks", "final fixes", passed=False, **FAILED)])
    how = flat(line(this))
    assert how["final fixes"] == ("going", "5 min, try 2") and how["tests after final fixes"] == ("failed", "2 failed")
    assert at(this) == "final fixes"
    asked = question("held", why="It failed 3 times.")
    tries = [attempt("final fixes", number) for number in (1, 2, 3)]
    ran = [saw("checks", "final fixes", number, False, sha, **FAILED) for number, sha in enumerate((OLDER, MAIN, SHA), 1)]
    this = work("final fixes", tries, ran, decisions=[asked], do="owner")
    how = flat(line(this, question=asked))
    assert how["final fixes"] == ("asks", "Needs you") and how["tests after final fixes"] == ("failed", "2 failed, 3 times")
    assert at(this, question=asked) == "final fixes"


def test_what_was_not_needed_says_why():
    this = work("done", [attempt("build"), attempt("first review"), attempt("second review")], [saw("checks", "first review", **PASSED)],
                skipped=["fix", "final fixes"])
    how = flat(line(this))
    assert how["fix"] == how["tests after fix"] == how["tests after final fixes"] == ("skipped", "not needed")
    assert how["tests after build"] == ("done", "612 passed") and how["first review"] == ("done", "nothing to fix")
    why = r("w.stepsOf(one).flat().find((s) => s.id === 'tests after fix').why", one=this)
    assert why == "Nothing is different since the tests passed on a41c0de, so ae doesn't run them again."


def test_records_from_before_the_tests_ran_beside_a_review_show_them_as_they_ran():
    this = work("fix", [attempt("build"), attempt("first review"), attempt("fix", state="going")], [saw("checks", "build", **PASSED)])
    assert [[id for id, *_ in column] for column in line(this)][:3] == [["build"], ["tests after build"], ["first review"]]


def test_a_repair_and_what_main_brought_have_tests_of_their_own():
    tries = [attempt("build"), attempt("second review"), attempt("repair 1", state="going")]
    this = work("repair 1", tries, [
        saw("checks", "first review", **PASSED), {**saw("checks", "done", sha=NEWER, passed=False, **FAILED), "attempt": "second review-1"}],
        skipped=["fix", "final fixes"], more=["repair 1"])
    columns = line(this)
    assert [[id for id, *_ in column] for column in columns][-4:] == [
        ["tests with main 1"], ["repair 1"], ["tests after repair 1"], ["done"]]
    assert flat(columns)["tests with main 1"] == ("failed", "2 failed")
    assert r("w.gotBroken(one, one.stages.find((s) => s.name === 'repair 1')).sha", one=this) == NEWER


def test_tests_of_what_main_brought_while_they_run():
    this = work("done", [attempt("second review")], [
        saw("checks", "second review", **PASSED), {**saw("main", "done", sha=NEWER, main=MAIN), "attempt": "second review-1"}],
        skipped=["final fixes"])
    this["checking"] = running()
    columns = line(this)
    assert [id for id, *_ in columns[-2]] == ["tests with main 1"]
    assert flat(columns)["tests with main 1"][0] == "going" and flat(columns)["done"][0] == "waiting"
    assert at(this) == "tests with main 1"


def test_without_checks_there_are_no_tests_in_the_line():
    this = work("first review", [attempt("build"), attempt("first review", state="going")], agreed={**AGREED, "checks": ""})
    assert not [id for id in flat(line(this)) if id.startswith("tests")]
    assert flat(line(this))["build"][0] == "unsure"  # nobody has checked that it works


def test_nothing_looks_as_if_it_goes_on_while_ae_is_away_or_after_it_was_killed():
    this = reading(checking=running())
    how = flat(line(this, down=True))
    assert how["first review"] == ("cut", "Stopped") and how["tests after build"] == ("cut", "Stopped")
    assert flat(line(reading()))["tests after build"] == ("waiting", "")  # nothing runs, so nothing says so


def test_a_review_that_is_over_stays_on_screen_until_the_tests_are_too():
    this = reading(checking=running())  # its findings are only on record after the tests
    this["attempts"][1].update(state="finished", said={"summary": "One thing.", "findings": [
        {"weight": "must fix", "place": "a.js:1", "text": "Thing 1"}]})
    assert [(one["text"], one["state"]) for one in r("w.findingsOf(one, one.stages[1])", one=this)] == [("Thing 1", "open")]
    how = flat(line(this))
    assert how["first review"] == ("done", "1 to fix") and how["tests after build"][0] == "going"
    assert at(this) == "first review"


def test_the_step_that_needs_the_owner_or_waits_is_the_one_it_is_at():
    asked = question("held", why=engine.YOU_STOPPED_IT)
    stopped = work("build", [attempt("build", state="stopped")], decisions=[asked], held=engine.YOU_STOPPED_IT, do="owner")
    assert flat(line(stopped, question=asked))["build"] == ("stopped", "Stopped") and at(stopped, question=asked) == "build"
    merge = question("merge", sha=SHA)
    waits = work("done", [attempt("second review")], decisions=[merge], do="owner", skipped=["final fixes"])
    assert flat(line(waits, question=merge))["done"] == ("asks", "Needs you") and at(waits, question=merge) == "done"
    over = work("", [attempt("done")], state="done", tidied="yes")
    assert at(over) == "done" and flat(line(over))["done"][0] == "done"
    ended = work("fix", [attempt("fix", state="stopped")], state="dropped")
    assert flat(line(ended))["fix"] == ("ended", "Ended here") and at(ended) == "fix"


def test_what_a_review_came_to_goes_from_to_fix_to_found():
    found = [finding("first review", 1), finding("first review", 2, "should fix"), finding("first review", 3, "note")]
    this = work("fix", [attempt("first review"), attempt("fix", state="going")], findings=found)
    assert flat(line(this))["first review"] == ("done", "2 to fix")
    fixed = [{**one, "state": "fixed"} for one in found[:2]] + found[2:]
    assert flat(line({**this, "findings": fixed}))["first review"] == ("done", "found 2")


def test_a_finding_is_not_called_fixed_while_a_test_still_fails():
    fixed = finding("first review", state="fixed", settled_by="fix-1")
    this = work("fix", [attempt("first review"), attempt("fix"), attempt("fix", 2, "going")],
                [saw("checks", "fix", passed=False, **FAILED)], [fixed])
    assert r("w.cameOf(one, one.findings[0])", one=this) == {"over": False, "head": "", "text": "The builder said that it's fixed, but a test still fails."}
    this["evidence"].append(saw("checks", "fix", 2, **PASSED))
    assert r("w.cameOf(one, one.findings[0])", one=this)["head"] == "Fixed"


def test_a_later_run_that_passed_puts_it_right_also_if_it_came_after_another_fix():
    fixed = finding("first review", state="fixed", settled_by="fix-1", came="It reads both.")
    this = work("final fixes", [attempt("build"), attempt("first review"), attempt("fix"), attempt("second review"), attempt("final fixes")],
                [saw("checks", "second review", passed=False, sha=OLDER, **FAILED)], [fixed])
    this["stages"][2]["sha"] = OLDER
    assert not r("w.cameOf(one, one.findings[0]).over", one=this) and not r("w.mended(one, one.stages[4])", one=this)
    this["evidence"].append(saw("checks", "final fixes", **PASSED))
    assert r("w.cameOf(one, one.findings[0]).head", one=this) == "Fixed" and r("w.mended(one, one.stages[4])", one=this)


def test_how_serious_it_is_is_always_a_word_and_a_colour():
    assert r("['must fix', 'should fix', 'note', 'odd'].map(w.weightOf)") == [
        ["Must fix", "must"], ["Should fix", "should"], ["Observation", ""], ["odd", ""]]


@pytest.mark.parametrize("said, names", [
    ("✓ one\n✗ the yearly summary\n    TypeError: x\n1 passed, 1 failed", ["the yearly summary"]),
    ("FAILED tests/test_a.py::test_b - assert 1 == 2\nFAILED tests/test_a.py::test_c\n== 2 failed", ["tests/test_a.py::test_b - assert 1 == 2", "tests/test_a.py::test_c"]),
    ("ok 1 - a\nnot ok 2 - b gone\n", ["b gone"]), ("✖ late (3ms)\n✖ late (3ms)", ["late (3ms)"]), ("boom", []), ("", []),
])
def test_which_tests_failed_as_far_as_they_say(said, names):
    assert r("w.brokenIn(e)", e=saw("checks", "build", passed=False, said=said)) == names


def refusals():
    """Every way in which ae says no to an agent, as its sources have them."""
    words = set()
    for name in ("claude.py", "never.py"):
        text = (Path(sessions.__file__).parent / name).read_text(encoding="utf-8")
        words |= set(re.findall(r'"((?:You can\'t|You only read|You run nothing|A helper can|The owner\'s add-ons aren\'t)[^"]*)"', text))
    return words | {worker.NOT_JUDGED}


def test_the_page_knows_each_way_in_which_ae_refuses_something():
    known = r("Object.keys(w.REFUSED)")
    assert len(refusals()) >= 7
    assert {words for words in refusals() if not any(one in words for one in known)} == set()
    assert {one for one in known if not any(one in words for words in refusals())} == set()


def test_says_who_goes_online_where_its_tool_judges_what_it_runs():
    tools = [{"name": "claude", "label": "Claude Code", "goes_online": True}, {"name": "codex", "label": "Codex", "goes_online": False}]
    for builder, reviewer, said in (("claude", "codex", "Claude Code"), ("codex", "claude", "")):
        plan = [{"name": "build", "tool": builder, "model": "auto"}, {"name": "first review", "tool": reviewer, "model": "auto"}]
        assert r("w.goesOnline(plan, tools)", plan=plan, tools=tools) == said


def acts(*steps):
    """What the page shows for a builder that did these, each as (what, about, out, state)."""
    began = "2026-03-01T10:0{}:00Z"
    entries = [{"id": f"e{n}", "place": n, "kind": "activity", "by": "claude", "text": about, "state": state, "turn": "", "sent": "",
                "data": {"what": what, "output": out}, "made": began.format(n)}
               for n, (what, about, out, state) in enumerate(steps, 1)]
    this = work("build", [attempt("build", state="going")])
    return [one for one in r("w.log(one, one.stages[0], () => entries, new Map(), false)", one=this, entries=entries) if one["k"] in ("act", "no")]


NO = "You can't do that here, and nobody can allow it."


def test_a_command_that_was_refused_is_a_quiet_line_of_its_own_with_what_came_instead():
    first, no, after = acts(("read", "a.js", "", "done"), ("run", "npm i -g <x>", NO, "failed"), ("run", "npx x", "ok", "done"))
    assert [one["about"] for one in first["steps"]] == ["a.js"] and [one["about"] for one in after["steps"]] == ["npx x"]
    assert (no["k"], no["about"], no["on"], no["lost"]) == ("no", "npm i -g <x>", True, 60)
    assert no["instead"] == {"what": "run", "about": "npx x"} and no["why"]
    assert len({first["id"], no["id"], after["id"]}) == 3


@pytest.mark.parametrize("why, told", [("It can't be checked", True), ("a long one " * 500, True), ("", False)])
def test_what_was_refused_says_what_the_ai_tool_gave_as_its_reason(why, told):
    out = claude._asked_first("Bash", "run", True, why)
    (no,) = [one for one in acts(("run", "for one in *; do ls $one; done", out, "failed")) if one["k"] == "no"]
    assert "ae never says yes" in no["why"]
    assert ("It said: “" + why[:9] in no["why"]) == told and ("It said" in no["why"]) == told


def test_what_was_refused_last_does_not_say_that_it_went_on():
    *_, no = [one for one in acts(("run", "npm i -g x", NO, "failed")) if one["k"] == "no"]
    assert no["on"] is False and no["instead"] is None


@pytest.mark.parametrize("step", [
    ("run", "npm test", "1 failed", "failed"),  # it failed by itself
    ("run", "cat notes", NO, "done"),  # a file that only has those words in it
    ("run", "cat notes", NO + "x" * 2000, "failed"),
])
def test_nothing_else_is_taken_for_a_refusal(step):
    assert [one["k"] for one in acts(step)] == ["act"]


def test_the_list_and_the_line_above_the_talk_say_that_the_tests_are_going():
    says = "[w.nowDoing(one, one.stages.find((s) => s.name === one.next.stage)), w.line(one, { clock: (at) => at }).words]"
    both = reading(checking=running(), asked=100_000)
    assert r(says, one=both)[0] == "First review" and r(says, one=both)[1].startswith("First review and the tests, since ")
    only = work("final fixes", [attempt("final fixes")], [saw("look", "final fixes")])
    assert r(says, one={**only, "checking": running(), "asked": 100_000}) == ["Testing", "Running all the tests, since 58000"]


def test_a_fix_that_was_not_needed_says_that_the_tests_passed_too_only_if_they_did():
    this = work("second review", [attempt("build"), attempt("first review"), attempt("second review", state="going")], skipped=["fix"])
    words = "w.stands(one, one.stages[2]).words"
    assert r(words, one=this) == "Skipped. The first review found nothing that has to be fixed"
    this["evidence"] = [saw("checks", "first review", **PASSED)]
    assert r(words, one=this) == "Skipped. The first review found nothing that has to be fixed, and the tests passed"


# Odd records


def test_runs_from_before_what_was_agreed_changed_are_not_in_the_line():
    this = work("build", [attempt("build", state="going")], [{**saw("checks", "build", passed=False, sha=OLDER, **FAILED), "attempt": "old-1", "stage": "old"}])
    assert [id for column in line(this) for id, *_ in column][0] == "build"
    assert r("w.gotBroken(one, one.stages[0])", one=this) is None


def test_a_build_whose_commit_had_passed_before_is_done_with_that_run():
    this = work("done", [attempt("second review")], [{**saw("checks", "build", **PASSED), "attempt": "old-1", "stage": "old"}],
                skipped=["first review", "fix", "final fixes"])
    assert flat(line(this))["tests after build"] == ("done", "612 passed")


def test_a_fix_that_was_skipped_after_tests_that_failed_does_not_say_that_they_passed():
    this = work("second review", [attempt("build"), attempt("first review"), attempt("second review", state="going")],
                [saw("checks", "first review", passed=False, **FAILED)], skipped=["fix"])
    assert r("w.stepsOf(one).flat().find((s) => s.id === 'tests after fix').why", one=this) == (
        "Nothing was built here, so there's nothing new to run them on.")


def test_what_a_fix_made_before_it_was_skipped_has_its_tests_beside_the_next_review():
    this = work("done", [attempt("build"), attempt("first review"), attempt("fix", state="stopped"), attempt("second review")],
                [saw("checks", "first review", sha=OLDER, **PASSED), saw("checks", "second review", passed=False, sha=SHA, **FAILED)],
                skipped=["fix", "final fixes"])
    this["stages"][0]["sha"] = OLDER
    columns = line(this)
    assert ["second review", "tests after fix"] in [[id for id, *_ in column] for column in columns]
    assert flat(columns)["tests after build"] == ("done", "612 passed") and flat(columns)["tests after fix"] == ("failed", "2 failed")


@pytest.mark.parametrize("began", [None, "2026-03-01T11:00:00Z"])
def test_a_repair_comes_after_the_tests_with_main_that_it_is_for_also_once_a_merge_had_begun(began):
    failed = {**saw("checks", "done", sha=NEWER, passed=False, **FAILED), "made": "2026-03-01T10:30:00Z"}
    this = work("repair 1", [attempt("second review"), attempt("done", state="stopped")], [saw("checks", "second review", **PASSED), failed],
                skipped=["fix", "final fixes"], more=["repair 1"])
    this["stages"][-2]["began"] = began
    assert [[id for id, *_ in column] for column in line(this)][-4:] == [["tests with main 1"], ["repair 1"], ["tests after repair 1"], ["done"]]
    assert r("w.gotBroken(one, one.stages.at(-2)).sha", one=this) == NEWER


def test_nobody_is_at_a_fix_that_has_not_begun_while_the_tests_run():
    this = work("fix", [attempt("build")], [saw("look", "build")], skipped=["first review"])
    this["checking"] = running()
    assert flat(line(this))["fix"] == ("waiting", "if needed") and at(this) == "tests after build"


def test_a_review_no_longer_has_something_to_fix_once_the_builder_is_done_with_it():
    this = work("final fixes", [attempt("second review"), attempt("final fixes")], [saw("look", "final fixes")], [finding("second review")])
    assert flat(line({**this, "checking": running()}))["second review"] == ("done", "found 1")
    came = r("w.cameOf(one, one.findings[0])", one={**this, "checking": running()})
    assert came == {"over": False, "head": "", "text": "The builder is done. What came of it is shown after the tests."}


def test_tests_that_were_cut_off_are_none_of_the_times_that_they_failed():
    this = work("fix", [attempt("fix"), attempt("fix", 2)], [
        saw("checks", "fix", passed=False, **FAILED), saw("checks", "fix", 2, passed=False, command="make check", said="", cut=True)])
    assert r("w.failures(one, one.stages[2]).length", one=this) == 1
