"""What a builder's chat shows of a piece of work while it builds, and after: the row of counts under the steps, and
what each opens (ticket 363). The words are those of `docs/drawings/355-todays-rest/v2.html`. Run with Node where
that's installed."""

import pytest
from test_page_now import NEW, js, needs_node
from test_page_steps import FAILED, PASSED, running
from gate.test_page_work import attempt, finding, saw, work

pytestmark = needs_node
RULES = NEW / "built-rules.js"

FILES = {"files": [{"path": "shop/orders.py", "added": 31, "removed": 6}, {"path": "shop/note.png", "added": None, "removed": None}], "more": 0}


def said(expression, **given):
    return js(expression, rules=RULES, **given)


def counts(this, files=FILES, narrow=False, down=False):
    """The row, as {which: its words}."""
    found = said("r.counts(one, files, { narrow, down, now: one.asked })", one=this, files=files, narrow=narrow, down=down)
    return {one["id"]: one["words"] for one in found}


def mark(this, which="tests"):
    return next(one for one in said("r.counts(one, null, { now: one.asked })", one=this) if one["id"] == which)


def building(**more):
    more.setdefault("evidence", [])
    return {**work("build", [attempt("build", state="going")], more.pop("evidence")), "asked": 1000, **more}


def fixing(evidence=(), findings=None, state="going"):
    found = findings or [finding("first review"), finding("first review", 2, weight="should fix"),
                         finding("first review", 3, weight="note")]
    return {**work("fix", [attempt("build"), attempt("first review"), attempt("fix", state=state)],
                   [saw("checks", "build", **PASSED), *evidence], found), "asked": 1000}


def built(findings=None, evidence=()):
    stages = ("build", "first review", "fix", "final fixes")
    found = findings or [finding("first review", state="fixed", came="Stops at 200.", settled_by="fix-1"),
                         finding("first review", 3, weight="note")]
    return {**work("done", [attempt(name) for name in stages],
                   [saw("look", "fix"), saw("checks", "fix", **PASSED), saw("main", "done"), *evidence], found), "asked": 1000}


def test_while_a_developer_builds_its_changed_files_are_counted_on_laptop_and_phone():
    """1. While a developer builds, its changed files can be opened on laptop and phone."""
    assert counts(building())["files"] == "2 files +31 −6"
    assert counts(building(), narrow=True)["files"] == "2 files"


@pytest.mark.parametrize("files, words", [
    (None, "Changes"), ({"files": [], "more": 0}, "No file changed"), ({"files": [], "problem": "gone"}, "Changes can't be shown")])
def test_files_that_are_still_looked_for_none_or_cant_be_shown_say_so(files, words):
    assert counts(building(), files=files)["files"] == words


def test_findings_are_counted_with_how_many_are_fixed():
    """2. Findings show with their ticks."""
    assert counts(built())["found"] == "1 finding, 1 fixed"  # an observation isn't counted, as drawn
    assert counts(built(), narrow=True)["found"] == "1 finding"
    assert counts(built([finding("first review", weight="note")]))["found"] == "1 observation"


def test_on_a_phone_a_running_test_is_counted_in_little_room():
    this = building(checking={"seconds": 72, "said": "", "count": {"n": 212, "all": 480, "about": True}})
    assert counts(this, narrow=True)["tests"] == "212/480"
    assert counts(this)["tests"] == "ae's tests: 212 of ~480"


def test_while_they_are_fixed_it_is_how_many_the_builder_says_are_done():
    this = fixing()
    this["findings"][0]["ticked"] = {"attempt": "fix-1", "state": "fixed", "came": "Stops at 200."}
    assert counts(this)["found"] == "To fix: 1 of 2 done"
    assert counts(this, narrow=True)["found"] == "Fix 1/2"


def test_after_failed_tests_findings_are_not_shown_as_final():
    """2. ... and are not shown as final after failed tests."""
    this = built(evidence=[saw("checks", "final fixes", passed=False, **FAILED)])
    assert counts(this)["found"] == "To fix: 1 of 1 done"
    row = said("r.found(one)", one=this)
    assert said("r.came(one, one.findings[0], true)", one=this)["words"].startswith("The builder says it's fixed")
    assert row["todo"] is True


def test_no_finding_has_no_count_and_neither_does_a_review_that_is_still_reading():
    assert "found" not in counts(building())


def test_a_running_failed_and_passed_test_each_read_differently():
    """3. A running, failed and passed test each read differently."""
    this = building(checking=running(72, "212 passed", None), evidence=[])
    going = mark({**this, "attempts": [attempt("build")]})
    assert going["mark"] == "working" and going["words"].startswith("ae's tests: ")
    failed = mark(building(evidence=[saw("checks", "build", passed=False, **FAILED)]))
    assert (failed["mark"], failed["words"]) == ("bad", "2 tests failed")
    passed = mark({**building(evidence=[saw("checks", "build", **PASSED)]), "attempts": [attempt("build")]})
    assert (passed["mark"], passed["words"]) == ("done", "Tests passed")
    assert counts({**building(evidence=[saw("checks", "build", passed=False, **FAILED)])}, narrow=True)["tests"] == "2 failed"


def test_before_ae_has_run_them_it_is_the_builders_own_tests_or_none():
    assert counts(building())["tests"] == "Builder's own tests"
    assert counts(building(), down=True)["tests"] == "Tests: not run yet"
    assert counts({**building(), "attempts": [attempt("build")]}, narrow=True)["tests"] == "Tests: none"


def test_a_project_with_no_checks_says_so_without_a_red_mark():
    """F29. No checks is no fault."""
    this = building()
    this["task"]["agreed"] = {**this["task"]["agreed"], "checks": ""}  # the fixture's own is shared
    found = mark(this)
    assert (found["mark"], found["words"]) == ("kept", "No checks")


def test_the_report_is_there_once_a_builder_has_handed_it_in():
    this = fixing()
    assert "report" not in counts(building())
    this["attempts"][0]["said"] = {"summary": "A note is kept with the order.", "left": ["No slip for a return."]}
    assert counts(this)["report"] == "Builder's report"
    assert said("r.report(one)", one=this)["summary"] == "A note is kept with the order."


def test_the_checks_that_passed_name_only_what_ae_saw():
    this = built()
    assert said("r.checkedList(one, r.tests(one).last)", one=this)["rows"] == [
        "ae ran the checks: 612 passed", "Everything is committed, on its own branch", "It still fits with main"]
    this = built()
    this["evidence"] = [one for one in this["evidence"] if one["kind"] == "checks"]
    assert said("r.checkedList(one, r.tests(one).last)", one=this)["rows"] == ["ae ran the checks: 612 passed"]


# The builder's chat as the real page draws it.

CHAT = r"""
let task = { id: 't1', rev: 1, project: 'p', title: 'Gift notes', ticket: '7', state: 'going', held: '', paused: false,
  worktree: '/w/shop-41', base: 'abc', turn: null, agreed: { what: 'A note.', level: 'everyday', checks: 'make check' } };
const attempts = [{ id: 'a1', rev: 1, task: 't1', stage: 's1', role: 'builder', tool: 'claude', number: 1, state: 'going', said: {}, began: '2026-12-31T14:00:00Z' }];
const conversations = [{ id: 'c1', rev: 1, project: 'p', attempt: 'a1', made: '1', stream: null, title: '', away: null, seen: 99 }];
let evidence = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], tasks: [task], attempts, conversations });
answers.work = () => ({ work: { task, stages: [{ id: 's1', name: 'build', state: 'going', sha: '', plan: { role: 'builder', tool: 'claude', shows: [] } },
  { id: 's2', name: 'done', state: 'waiting', sha: '', plan: { role: 'ae', tool: 'ae', shows: [] } }],
  attempts, evidence, findings: [], decisions: [] }, next: { do: 'running' }, switch: {}, worker_conversations: [] });
answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false, of: {} });
answers.files = () => ({ files: [{ path: 'shop/orders.py', added: 31, removed: 6, text: '@@ -1 +1 @@\n+note = order.note' }], more: 0 });
const screen = () => document.getElementById('chat');
const count = (which) => screen().querySelectorAll('button.count').find((one) => one.getAttribute('data-f') === `count:${which}`);
const panel = () => screen().querySelector('aside.panel');
const hit = async (one) => { one.onclick({ currentTarget: one }); await settle(); };
"""


def chat(scenario, phone=False, before=""):
    import json
    import subprocess

    from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
    from test_page_new import NEW as SCREENS

    code = (f"{BROWSER}const stored = {{}}, at = '#chat/c1', phone = {json.dumps(phone)};\n{SETUP}{CHAT}{before}const out = [];\n"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle();\n{scenario}\n"
            "process.stdout.write(JSON.stringify(out)); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


@pytest.mark.parametrize("phone", [False, True])
def test_the_changed_files_of_work_being_built_open_from_the_builders_chat(phone):
    """1. While a developer builds, its changed files can be opened on laptop and phone."""
    words, listed, lines, after = chat(
        "out.push(count('files').textContent); await hit(count('files')); out.push(panel().textContent);"
        "await hit(panel().querySelector('div.fold button')); out.push(panel().querySelector('pre.diff').textContent);"
        "await hit(panel().querySelector('button.shut2')); out.push(panel());", phone=phone)
    assert words == ("1 file" if phone else "1 file +31 −6")
    assert "Its changes so far" in listed and "shop/orders.py" in listed and "+31 −6" in listed
    assert "+note = order.note" in lines and after is None  # the sign, not the colour alone


def test_a_failed_test_reads_as_failed_and_says_what_it_printed():
    """3. A running, failed and passed test each read differently."""
    row, said = chat(
        "out.push(count('tests').textContent); await hit(count('tests')); out.push(panel().textContent);",
        before="evidence = [{ id: 'e1', kind: 'checks', stage: 's1', attempt: 'a1', sha: 'abc1234', passed: false, made: '1', "
               "data: { said: 'FAILED test_note\\n1 failed, 4 passed in 2s' } }];")
    assert row == "1 test failed" and "What failed in ae's tests" in said and "test_note" in said


def test_opening_the_changed_files_again_asks_for_them_again():
    """A builder can have written more since, with nothing in the chat to show it."""
    first, again = chat(
        "answers.files = () => ({ files: [], more: 0 }); await hit(count('files')); await hit(count('files'));"
        "out.push(count('files').textContent);"
        "answers.files = () => ({ files: [{ path: 'new.py', added: 1, removed: 0, text: '' }], more: 0 });"
        "await hit(count('files')); out.push(panel().textContent);",
        before="answers.files = () => ({ files: [], more: 0 });")
    assert first == "No file changed" and "new.py" in again


def test_a_file_the_developer_adds_leaves_the_rows_already_read_as_they_were():
    """The list is looked at while it grows: a row keeps its element, and so its selection and its place."""
    same, names = chat(
        "await hit(count('files')); const row = () => panel().querySelectorAll('ul.filelist li').find((li) => li.textContent.includes('shop/orders.py'));"
        "const before = row();"
        "answers.files = () => ({ files: [{ path: 'shop/gift.py', added: 1, removed: 0, text: '' },"
        " { path: 'shop/orders.py', added: 31, removed: 6, text: '' }], more: 0 });"
        f"(await import({(NEW / 'built.js').as_uri()!r})).stale('t1');"
        "await hit(row().querySelector('div.fold button'));"
        "out.push(row() === before); out.push(panel().textContent);")
    assert "shop/gift.py" in names and same is True


@pytest.mark.parametrize("phone", [False, True])
def test_the_line_under_the_steps_leaves_the_tests_to_their_count(phone):
    """One place says how the tests are."""
    steps, = chat("out.push(screen().querySelector('div.steps').textContent);", phone=phone,
                  before="evidence = [{ id: 'e1', kind: 'checks', stage: 's1', attempt: 'a1', sha: 'abc1234', passed: false, made: '1', "
                         "data: { said: '1 failed in 2s' } }];")
    assert "Build" in steps and "Tests" not in steps


def test_on_a_phone_to_answer_takes_the_counts_place():
    tab, after = chat(
        "await hit(count('files')); const tab = screen().querySelectorAll('button').find((one) => one.textContent === 'To answer');"
        "out.push(Boolean(tab)); await hit(tab); out.push(Boolean(panel()));", phone=True,
        before="const plainNow = answers.now; answers.now = () => ({ ...plainNow(), waits: [{ decision: 'd1', kind: 'merge', "
               "task: 't1', conversation: 'c1', project: 'p', title: 'Gift notes', question: 'Merge it?', options: [], about: {} }] });")
    assert tab is True and after is False
