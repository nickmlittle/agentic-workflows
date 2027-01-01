"""How far the work is, while it goes on: what a builder says it's done with, the steps of a merge, and tests that are
running. From what the engine really keeps to what the page makes of it."""

import json

import pytest
from engine_tools import approved, bench, talk, works_on  # noqa: F401
from outside import commit, github, on_main, programs, ran  # noqa: F401
from simulated_work import BUILT, FINE, MUST
from test_page_rules import NODE
from test_page_work import r

from ae.errors import AeError
from ae.service import checks, merging, web

SHOULD = {"weight": "should fix", "place": "gate.txt:2", "text": "It's slow.", "fix": ""}
NOTE = {"weight": "note", "place": "gate.txt:3", "text": "It's green.", "fix": ""}
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


class Runner:
    def __init__(self, works):
        self.doing, self.on_github = works.does, works.on_github


def told(bench):  # noqa: F811
    """What the page gets of it, as it gets it."""
    return json.loads(json.dumps(web.Requests(bench.store, Runner(bench.works)).work(bench.task)))


def steps(bench, **more):  # noqa: F811
    this = told(bench)
    return {id: (how, words) for id, how, words in r(
        "(() => { const it = { ...w.flat(one), asked: 0 }; return w.landingOf(it, more).map((s) => [s.id, s.how, s.words]); })()", one=this, more=more)}


def fixing(bench):  # noqa: F811
    """A builder that's in the middle of fixing what the first review found."""
    bench.finds = [[MUST, NOTE, SHOULD], []]
    quick, at = bench.does, []

    def does(session, text):
        if bench.at_work.stage["name"] != "fix":
            return quick(session, text)
        bench.asked.append((session, text))
        at.append(session)

    bench.tools.does = does
    for _ in range(20):
        bench.works.go_on()
        bench.until(lambda: at or not bench.agent and not bench.beside)
        if at:
            return at[0]
    raise AssertionError(bench.stood())


# Fixes


def test_a_builder_ticks_each_as_it_goes_and_nothing_is_settled_by_that(approved):  # noqa: F811
    session = fixing(approved)
    assert "`tick`" in session.got[0] and "1. (must fix" in session.got[0] and "2. (should fix" in session.got[0]
    assert session.uses("tick", finding="#2.", state="fixed", came="It's quick now.") == (True, "ae has it. Go on.")
    must, _, should = approved.work.findings
    by = approved.work.going["id"]
    assert (should["state"], should["settled_by"], should["ticked"]) == ("open", None, {"state": "fixed", "came": "It's quick now.", "attempt": by})
    assert must["ticked"] is None
    assert [one["text"] for one in approved.work.to_answer] == ["It squeaks.", "It's slow."]  # so all are still asked for

    # After ae was closed in the middle, what was said is still there
    approved.again()
    assert approved.work.findings[2]["ticked"]["came"] == "It's quick now."


def test_what_it_ticked_can_be_taken_back_and_its_report_is_what_counts(approved):  # noqa: F811
    session = fixing(approved)
    for state, came in (("fixed", "Oiled it."), ("open", ""), ("left", "It's old.")):
        assert session.uses("tick", finding="1", state=state, came=came)[0]
        assert (approved.work.findings[0]["ticked"] or {}).get("state", "open") == state
    rev = approved.work.findings[0]["rev"]
    assert session.uses("tick", finding="1", state="left", came="It's old.")[0] and approved.work.findings[0]["rev"] == rev
    approved.commit(session.start.folder, "gate.txt", "oiled\n")
    answers = [{"finding": number, "state": "fixed", "came": "Oiled it."} for number in ("1", "2")]
    approved.reports(session, {**BUILT, "answers": answers})
    approved.goes_on()
    assert [(one["state"], one["came"]) for one in approved.work.findings if one["weight"] != "note"] == [("fixed", "Oiled it.")] * 2


@pytest.mark.parametrize("given, why", [
    ({"finding": "3", "state": "fixed"}, "There's no finding 3."), ({"finding": "0", "state": "fixed"}, "no finding 0"),
    ({"finding": "the first", "state": "fixed"}, "should be its number"), ({"finding": "1", "state": "done"}, "should be one of"),
    ({"finding": "1", "state": "left"}, "Say why"), ({"state": "fixed"}, "finding is missing"),
])
def test_what_cannot_be_ticked(approved, given, why):  # noqa: F811
    worked, words = fixing(approved).uses("tick", **given)
    assert not worked and why in words
    assert not [one for one in approved.work.findings if one["ticked"]]


def test_only_a_builder_with_findings_gets_it_and_nobody_can_once_it_is_over(approved):  # noqa: F811
    session = fixing(approved)
    others = [one for one in approved.tools.opened if one is not session]
    assert len(others) == 2 and not [tool for one in others for tool in one.start.tools if tool.name == "tick"]
    was = approved.work.going["id"]
    approved.works.hold(approved.task)
    with pytest.raises(AeError, match="nothing to tick now"):
        approved.store.tick(was, 1, "fixed")


@needs_node
def test_the_page_says_that_it_is_the_builders_word(approved):  # noqa: F811
    session = fixing(approved)
    session.uses("tick", finding="1", state="fixed", came="Oiled it.")
    ask = "(() => { const it = w.flat(one), fix = it.stages[2]; return [it.findings.map((f) => w.tickOf(it, f)?.state || ''), w.under(it, { how: 'going', stage: fix, kind: 'agent' })[0], w.cameOf(it, it.findings[0])]; })()"
    ticked, under, came = r(ask, one=told(approved))
    assert ticked == ["fixed", "", ""] and under == "says 1 of 2 done"
    assert came == {"over": False, "head": "", "text": "The builder says that it's fixed. Oiled it."}


# Tests that an agent starts


def test_a_step_that_runs_tests_is_marked_as_that(approved):  # noqa: F811
    session = works_on(approved)
    for number, (what, about) in enumerate([("run", "make check"), ("run", "uv run pytest tests/test_gate.py"), ("run", "ls"), ("read", "make check")]):
        session._doing(str(number), what, about)
    approved.until(lambda: len(approved.store.conversation(talk(approved))["entries"]) >= 5)
    entries = [one for one in approved.store.conversation(talk(approved))["entries"] if one["kind"] == "activity"]
    assert [one["data"].get("tests", False) for one in entries] == [True, True, False, False]


# The merge


@pytest.mark.usefixtures("asks_first")
@needs_node
def test_the_steps_of_a_merge_on_the_laptop_and_after_ae_was_started_again(approved):  # noqa: F811
    approved.goes_on()
    assert approved.question("merge")
    assert list(steps(approved)) == ["main", "yes"] and steps(approved)["yes"] == ("waiting", "")
    seen, really = [], approved.works.merging._look_for_merge

    def look(work):
        seen.append(steps(approved))
        return really(work)

    approved.works.merging._look_for_merge = look
    approved.answer("merge", "yes")
    approved.goes_on()
    assert seen[0] == {"main": ("done", "nothing new on main"), "merge": ("done", ""), "tidy": ("waiting", "")}
    approved.again()
    assert approved.work.task["tidied"] == "yes"
    # They can still be read once it's tidied up.
    assert steps(approved) == {"main": ("done", "nothing new on main"), "merge": ("done", ""), "tidy": ("done", "")}


@pytest.fixture
def on_github(bench, origin, github, monkeypatch):  # noqa: F811
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    bench.propose(lands="github")
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    return bench


@pytest.mark.usefixtures("asks_first")
@needs_node
def test_the_steps_of_a_merge_on_github_count_its_checks(on_github, github):  # noqa: F811
    seen = []

    def look(*done):
        def happens():
            github.rollup = [on_main("SUCCESS" if one else None, name=f"job {n}") if one else
                             {"__typename": "CheckRun", "workflowName": "W", "name": f"job {n}", "status": "IN_PROGRESS", "conclusion": ""}
                             for n, one in enumerate(done)]
            seen.append(steps(on_github))
        return happens

    github.each_look = [look(True, False, False), look(True, True, False), look(True, True, True)]
    on_github.answer("merge", "yes")
    on_github.goes_on()
    assert seen[0]["main"] == ("done", "nothing new on main") and seen[0]["pull request"] == ("done", "")
    # What each look before it saw
    assert [one["github"] for one in seen] == [("going", ""), ("going", "1 of 3 fine"), ("going", "2 of 3 fine")]
    assert seen[2]["merge"] == ("waiting", "") and seen[2]["tidy"] == ("waiting", "")
    assert on_github.work.task["state"] == "done" and on_github.works.on_github(on_github.task) is None


# ae's own run of the tests


@pytest.mark.unheld
def test_a_real_run_is_counted_as_it_goes_and_what_it_had_is_kept(tmp_path):
    """With a file for when it may go on, so nothing depends on how fast this laptop is."""
    import sys
    import threading
    import time

    (tmp_path / "say.py").write_text(
        "import pathlib, time\n"
        "print('=' * 9 + ' test session starts ' + '=' * 9)\nprint('4 workers [144 items]')\nprint('.' * 72 + ' [ 50%]', flush=True)\n"
        "while not pathlib.Path('go').exists(): time.sleep(0.02)\n"
        "print('.' * 72 + ' [100%]')\nprint('=== 144 passed in 1.00s ===')\n")
    seen = []

    def look():
        while not (now := checks.running(tmp_path)) or not (far := now.counting.far()) or not far.n:
            time.sleep(0.02)
        seen.append((far.n, far.all, far.about))
        (tmp_path / "go").touch()

    looks = threading.Thread(target=look)
    looks.start()
    ran = checks.run(f'"{sys.executable}" say.py', tmp_path, tmp_path / "cache", within=60)
    looks.join()
    assert seen == [(72, 144, False)] and ran.passed and ran.tests == (144,)


def test_how_many_there_were_is_kept_with_a_run_that_passed_and_not_with_one_that_failed(approved, monkeypatch):  # noqa: F811
    came = [checks.Ran(1, "x", 1.0, "It ended with 1.", (40,)), *[checks.Ran(0, "x", 1.0, "", (616,))] * 9]
    monkeypatch.setattr(checks, "run", lambda *args, **more: came.pop(0))
    approved.goes_on()
    kept = [(one["passed"], one["data"].get("tests")) for one in approved.work.evidence if one["kind"] == "checks"]
    assert kept[0] == (False, None) and kept[1] == (True, [616])


def test_the_reviewer_cannot_say_that_something_is_done(approved):  # noqa: F811
    approved.finds = [[MUST], []]
    assert "tick" not in json.dumps(FINE)
    session = fixing(approved)
    assert approved.work.stage["name"] == "fix" and session.uses("tick", finding="1", state="fixed")[0]
    assert approved.work.findings[0]["state"] == "open"
