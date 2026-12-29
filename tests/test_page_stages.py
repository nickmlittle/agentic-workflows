"""The screen for a piece of work: the five examples that the owner signed off, on the real page.

The page runs in Node with the stand-ins of `test_page_copy`. So this shows what's drawn, what a press does and what goes
along with the work, and not how it looks: for that, open it with `scripts/try_page.py`.
"""

import re

import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES
from test_page_steps import FAILED, PASSED, T, reading, running
from test_page_work import OLDER, SHA, attempt, finding, question, saw, work

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

STAGES = r"""
location.hash = '#work/t';
const now_ = Date.now(); Date.now = () => now_; // or a second that goes by is in what's shown
let shown_ = ones[0];
const task = () => ({ ...shown_.task, project: 'p', rev });
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'lead', rev: 1, project: 'p', seen: 99 }], tasks: [task()], decisions: shown_.decisions });
answers.work = () => { const { task: it, stages, attempts, evidence, findings, decisions, next, waits, ...rest } = shown_; return { work: { task: { ...it, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.files = () => ({ files: [], problem: '' });
/** The work goes on, and the page hears of it. */
const goesOn = async (n) => { shown_ = ones[n]; rev += 1; hears.then({ ...none(), rev, tasks: [task()], decisions: shown_.decisions }); await settle(); };
const $$ = (id) => document.getElementById(id), view = $$('view');
const steps = () => $$('steps').querySelectorAll('.step');
const step = (name) => steps().find((one) => one.attrs['data-step'] === name);
const go = async (name) => { step(name).onclick(); await settle(); };
const on = () => steps().find((one) => one.attrs['aria-current'] === 'true')?.attrs['data-step'] ?? '';
const mark = (name) => step(name).querySelector('.mark').textContent || (step(name).querySelector('.ring') ? 'turns' : '');
const under = (name) => step(name).querySelector('.under').textContent;
const head = () => view.querySelector('h3').textContent;
const bar = () => ($$('meanwhile').hidden ? '' : $$('meanwhile').querySelector('span').textContent);
const back = async () => { $$('meanwhile').querySelector('button').onclick(); await settle(); };
const labels = () => view.querySelectorAll('.finding').map((one) => { const label = one.children[0]; return [label.textContent, label.className.trim().replace(/ +/g, ' ')]; });
"""


def screen(scenario, *works):
    """What `out` has after `scenario`, with these moments of a piece of work. The page begins at the first."""
    return page(scenario, setup=STAGES, ones=list(works))


def test_1_a_review_and_the_tests_at_once_are_in_one_frame_and_each_can_be_pressed():
    """1. A review and ae's tests going on at once stand in one frame, each with its own mark, and pressing one shows
    that one. "Go there" goes back to what's going on now."""
    got = screen("""
        const frame = step('first review').closest('.both');
        out.push([frame.attrs.role, frame.attrs['aria-label'], frame.contains(step('tests after build'))]);
        out.push([mark('first review'), mark('tests after build'), on(), head(), bar()]);
        await go('tests after build'); out.push([on(), head(), bar()]);
        await go('build'); out.push([on(), head(), bar()]);
        await back(); out.push([on(), head(), bar()]);
    """, reading(checking=running(), last_checks={"seconds": 170, "said": "612 passed"}))
    assert got == [
        ["group", "At the same time", True], ["turns", "turns", "first review", "First review", ""],
        ["tests after build", "Tests, after the build", "Now: First review and the tests"],
        ["build", "Build", "Now: First review and the tests"], ["first review", "First review", ""]]


def test_2_how_far_the_tests_are():
    """2. The tests show the time so far beside what the last run took, or the count if they print one. A first run
    shows only the time so far, and never a guess."""
    look = "out.push([under('tests after build'), step('tests after build').querySelectorAll('.bar').length, view.querySelector('.far').textContent]);"
    last = {"seconds": 170, "said": "612 passed"}
    timed, counted, first = (screen(look, reading(checking=running(42, said, before), last_checks=before))[0] for said, before in (
        ("", last), ("[300/616] <b>shop</b>", last), ("[300/616]", None)))
    assert timed == ["0:42 of ~2:50", 1, "42 s so far. The last run took 2 min 50 s. It goes by time, as they don't say how many have run."]
    assert counted == ["300 of 616", 1, "At least 300 of 616 tests have run, in 42 s. Counted from what the tests print."]
    assert first == ["0:42 so far", 0, "42 s so far. They don't say how many have run, and ae hasn't seen them pass here before. So nobody knows how long they take."]


def test_3_every_finding_has_its_label_in_the_same_place_and_only_an_outline_once_it_is_fixed():
    """3. A long and a short finding both have their label in the same place, in red, amber or grey, with the word.
    Once it's fixed the label is only an outline."""
    found = [{**finding("first review", 1), "text": "Short."}, {**finding("first review", 2, "should fix"), "text": "Long. " + "It goes on. " * 80},
             finding("first review", 3, "note")]
    tries = [attempt("build"), attempt("first review"), attempt("fix")]
    fixed = [{**one, "state": "fixed", "settled_by": "fix-1"} for one in found[:2]] + found[2:]
    now = work("second review", [*tries, attempt("second review", state="going")], [saw("checks", "second review", **PASSED)])
    before, after = screen("await go('first review'); out.push(labels()); await goesOn(1); out.push(labels());",
                           {**now, "findings": found}, {**now, "findings": fixed})
    assert before == [["Must fix", "how must"], ["Should fix", "how should"], ["Observation", "how"]]
    assert after == [["Must fix", "how must over"], ["Should fix", "how should over"], ["Observation", "how"]]
    css = RULES.with_name("look.css").read_text(encoding="utf-8")
    assert re.search(r"^\.finding \{ display: grid; grid-template-columns: 108px ", css, re.M)  # its own column, whatever comes after
    assert re.search(r"^\.how\.over \{[^}]*background: none", css, re.M)


BUILDING = work("build", [attempt("build", state="going")])
READING = reading()
AWAY = "Object.defineProperties(view, { scrollHeight: { value: 900 }, clientHeight: { value: 300 } }); view.scrollTop = 200; view.hears_scroll();"


@pytest.mark.parametrize("busy", [AWAY, "$$('wsay').value = 'Mind the email'; $$('wsay').oninput(); await settle();"])
def test_4_the_pane_stays_when_they_are_busy_and_says_what_has_begun(busy):
    """4. If the owner has scrolled up or begun to write, the pane stays where it is and a bar says what has begun. No
    draft is lost."""
    held, put, there, again = screen(f"""
        {busy}
        const written = $$('wsay').value, look = () => [on(), head(), bar(), $$('wsay').value === written, view.scrollTop];
        await goesOn(1); out.push(look(), $$('wkeys').querySelector('button')?.textContent ?? '');
        await back(); out.push([on(), head(), bar(), $$('wsay').value]);
        await go('build'); out.push([on(), $$('wsay').value === written]);
    """, BUILDING, READING)
    assert put == "Put it in the box for the lead" or busy == AWAY
    assert held[:4] == ["build", "Build", "First review has begun. You're still here, as you were busy with this", True]
    assert held[4] == (200 if busy == AWAY else 0)
    assert there == ["first review", "First review", "", ""]
    assert again == ["build", True]


def test_the_pane_goes_along_with_the_work_when_nobody_is_busy():
    got = screen("out.push([on(), head()]); await goesOn(1); out.push([on(), head(), bar(), tell.textContent]);", BUILDING, READING)
    assert got == [["build", "Build"], ["first review", "First review", "", "Build: is done. First review: has begun."]]


def test_5_tests_that_fail_while_the_reviewer_reads():
    """5. If the tests fail while the reviewer reads, Tests gets a ✗, the review goes on to its end, and the fix says that
    it has both."""
    failed = saw("checks", "first review", passed=False, **{**FAILED, "said": "✗ the <b>yearly</b> summary\n1 passed, 1 failed"})
    fix = work("fix", [attempt("build"), attempt("first review"), attempt("fix", state="going", began=T)],
               [saw("look", "build"), failed], [finding("first review")])
    review, fixing = screen("""
        out.push([mark('tests after build'), under('tests after build'), mark('first review'), on(), view.querySelector('.beside').textContent]);
        await goesOn(1);
        out.push([on(), mark('tests after build'), view.querySelectorAll('h4').map((one) => one.textContent), view.querySelectorAll('.facts')[0].textContent, labels()]);
    """, reading(evidence=[saw("look", "build"), failed]), fix)
    assert review[:4] == ["✗", "1 failed", "turns", "first review"]
    assert "The reviewer reads on. The fix then gets both: what the reviewer finds, and what failed." in review[4]
    assert fixing[:2] == ["fix", "✗"]
    assert fixing[2][:2] == ["First, what failed in ae's tests", "What it has to fix"]
    assert "the <b>yearly</b> summary" in fixing[3] and fixing[4] == [["Must fix", "how must"]]  # as text, not as HTML


def test_what_they_wrote_to_a_builder_is_still_there_when_its_tests_end():
    going = reading(checking=running(), last_checks=None)
    got = screen("""
        await go('tests after build'); out.push([on(), $$('wdock').hidden]);
        await goesOn(1); out.push([on(), under('tests after build'), $$('wdock').hidden]);
    """, going, reading(evidence=[saw("checks", "first review", **PASSED)]))
    assert got == [["tests after build", True], ["tests after build", "612 passed", True]]  # nobody to write to


def test_what_needs_the_owner_is_said_in_the_bar_and_a_press_goes_there():
    asked = question("held", why="It failed 3 times.")
    waits = work("final fixes", [attempt("final fixes", state="stopped")], [saw("checks", "final fixes", passed=False, **FAILED)],
                 decisions=[asked], do="owner")
    bar_, there = screen("""
        await go('build'); out.push([bar(), $$('meanwhile').querySelector('button').textContent, $$('meanwhile').className]);
        await back(); out.push(on());
    """, waits)
    assert bar_ == ["Final fixes needs you", "Answer it", "you"] and there == "final fixes"


def test_the_address_keeps_a_step_they_chose_and_forgets_one_that_is_not_there():
    this = work("fix", [attempt("fix", state="going")])
    assert screen("await go('first review'); out.push(on()); await go('fix'); out.push(on(), bar());", this) == ["first review", "fix", ""]


def test_old_records_can_still_be_shown():
    """Work from before the tests had steps of their own, and tests that were run without a time."""
    old = work("", [attempt("build"), attempt("done")], [saw("checks", "build", sha=OLDER, command="make check", said="9 passed"),
                                                         saw("checks", "build", 1, sha=SHA, command="make check", said="9 passed")], state="done", tidied="yes")
    got = screen("for (const one of [...steps()].map((each) => each.attrs['data-step'])) { await go(one); out.push([one, on(), head() !== '']); }", old)
    assert len(got) == 9 and all(name == there and drawn for name, there, drawn in got)


def test_the_merge_question_has_each_point_with_the_words_of_whoever_said_so():
    said = [("build", "No <i>phone</i>."), ("second review", "A phone.")]
    asked = {**question("merge", sha=SHA, reviewed=SHA, checked=True, fits=True, main=[], skipped=[], seen=[],
                        unchecked=[{"stage": stage, "text": text} for stage, text in said]), "options": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}]}
    last = attempt("second review", said={"summary": "Fine.", "unchecked": ["A phone."], "together": [
        {"head": "On a real <b>phone</b>", "text": "Only a narrow window.", "of": ["1", "2"]}]})
    this = work("done", [attempt("build"), attempt("first review"), last], [saw("checks", "second review", **PASSED)],
                decisions=[asked], do="owner", skipped=["fix", "final fixes"])
    on, point = screen("out.push(on(), view.querySelectorAll('.facts > li, .facts li').map((one) => one.textContent).find((one) => one.includes('On a real')));", this)
    assert on == "done"
    assert point == ("?On a real <b>phone</b>. Only a narrow window.2 said soClose"
                     "The builder: \"No <i>phone</i>.\"The second reviewer: \"A phone.\"")


@pytest.mark.parametrize("busy", ["$$('wsay').value = 'Mind the email'; $$('wsay').oninput(); await settle();", AWAY])
def test_an_answer_lets_the_pane_go_on_only_until_they_are_busy_again(busy):
    asked = {**question("permission"), "options": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}], "question": "May it?", "about": {"command": "ls"}, "pick": [], "many": False, "context": "", "rev": 1}
    after = [{**one, "decisions": [{**asked, "rev": 9, "state": "answered", "choices": ["yes"]}]} for one in (BUILDING, READING)]
    asks = work("build", [attempt("build", state="going")], decisions=[asked], do="owner")
    answer = """
        let answered = 0; const clock = Date.now; Date.now = () => clock() + 5000; // a question that only just came can't be answered yet
        answers.answer = () => { answered += 1; return { decision: ones[1].decisions[0] }; };
        view.querySelectorAll('.opts button').find((one) => one.textContent.includes('Yes')).onclick(); await settle(); await goesOn(1);
    """
    quiet = screen(f"{answer} out.push(answered); await goesOn(2); out.push(on(), bar());", asks, *after)
    assert quiet == [1, "first review", ""]
    assert screen(f"{answer} {busy} await goesOn(2); out.push(on(), bar());", asks, *after) == [
        "build", "First review has begun. You're still here, as you were busy with this"]


def part(kind, how="finished", seconds=2.0):
    """A part of a merge, as `GET work` tells of it."""
    return {"kind": kind, "how": how, "seconds": seconds, "began": "2026-03-01T10:16:00Z", "ended": None if how == "going" else "2026-03-01T10:16:02Z"}


def merging(*parts, github=None, state="going", **more):
    return {**work("done", [attempt("done", state=state, began="2026-03-01T10:15:30Z")],
                   decisions=[question("merge", "answered", ["yes"], sha=SHA)], **more),
            "landing": {"parts": list(parts), "github": github}, "waits": ""}


STEPS = """out.push([under('done'), ...view.querySelectorAll('.landing li').map((one) => [one.querySelector('.ring') ? 'turns' : one.querySelector('.mark').textContent, one.children[1].textContent])]);"""


def test_the_steps_of_the_merge_tick_as_it_goes_on():
    got = screen(f"{STEPS} await goesOn(1); {STEPS} await goesOn(2); {STEPS}",
                 merging(part("push"), part("pull request", "going", 1.0)),
                 merging(part("push"), part("pull request"), part("github", "going", 130), github={"passed": 3, "all": 6}),
                 merging(part("push"), part("pull request"), part("github", seconds=150), part("merge", "going", 1.0)))
    waits, tidy = ["#", "Merge it into main: not started"], ["#", "Tidy up: not started"]
    main = ["✓", "Bring in what's new on main: done, nothing new on main"]
    assert got[0] == ["opening it on GitHub", main, ["turns", "Open the pull request: going on now, for 1 s"],
                      ["#", "Wait for GitHub's checks: not started"], waits, tidy]
    assert got[1] == ["GitHub: 3 of 6", main, ["✓", "Open the pull request: done"],
                      ["turns", "Wait for GitHub's checks: going on now, 3 of 6 fine, for 2 min 10 s"], waits, tidy]
    assert got[2][3:] == [["✓", "Wait for GitHub's checks: done, 2 min 30 s"], ["turns", "Merge it into main: going on now, for 1 s"], tidy]


def test_without_a_count_from_github_it_says_none_and_what_was_cut_off_is_not_shown_as_going():
    got = screen(STEPS, merging(part("push"), part("pull request"), part("github", "lost", 60), state="lost"))[0]
    assert got[3][1].endswith(", cut off") and "fine" not in got[3][1]
    assert not [one for one in got[1:] if one[0] == "turns"]


def test_tests_that_the_builder_runs_itself_are_named_with_how_long_and_without_a_count():
    own = {"id": "e", "conversation": "c", "session": "s", "seq": 1, "kind": "activity", "state": "going", "text": "make check",
           "data": {"what": "run", "tests": True}, "made": "NOW", "rev": 1}
    one = work("build", [attempt("build", state="going")])
    one["waits"] = ""
    got = screen("""
        answers.conversation = () => ({ conversation: { id: 'c', rev, seen: 0 }, entries: [{ ...shown_.entry, rev, made: new Date(Date.now() - 95_000).toISOString() }], more: false });
        hears.then({ ...none(), rev: ++rev, tasks: [task()], attempts: [{ id: 'build-1', task: 't', stage: 'build', state: 'going', rev }],
                     worker_conversations: [{ id: 'c', attempt: 'build-1', task: 't', rev, seen: 0 }],
                     worker_entries: [{ ...shown_.entry, rev, made: new Date(Date.now() - 95_000).toISOString() }] }); await settle();
        out.push([under('build'), view.querySelector('.own')?.closest('p').textContent, view.querySelectorAll('.far .bar').length]);
    """, {**one, "entry": {**own, "place": 1}, "worker_conversations": [{"id": "c", "attempt": "build-1", "task": "t", "rev": 1, "seen": 0}]})[0]
    assert got == ["tests, 1:35", " The builder runs tests itself, for 1 min 35 s. ae can't see how far those are.", 0]


# A question of the builder's is in view, with its answers


ASKED = {**question("permission"), "options": [{"id": "yes", "label": "Yes"}, {"id": "always", "label": "Always"}, {"id": "no", "label": "No"}], "question": "May it?", "about": {"command": "ls"}, "pick": [], "many": False, "context": "", "rev": 1}
ASKING = work("build", [attempt("build", state="going")], decisions=[ASKED], do="owner")


def test_the_steps_fold_only_while_the_step_on_screen_asks_something():
    got = screen("const asks = () => $$('desk').attrs['data-asks']; out.push(asks()); await goesOn(1); out.push(asks()); await go('first review'); out.push(asks()); await go('build'); out.push(asks()); await goesOn(2); out.push(asks());", BUILDING, ASKING, {**BUILDING, "decisions": [{**ASKED, "rev": 9, "state": "answered", "choices": ["yes"]}]})
    assert got == ["false", "true", "false", "true", "false"]


@pytest.mark.parametrize("reads, stays", [("", False), ("view.scrollTop = 200; view.hears_scroll();", True)])
def test_a_question_that_comes_is_in_view_unless_they_read_further_up(reads, stays):
    """It's above what the builder did, and whoever follows that is at its end."""
    got = screen(f"view.scrollHeight = 900; view.clientHeight = 300; view.scrollTop = 600; view.hears_scroll(); {reads} await goesOn(1); out.push(view.scrollTop); view.scrollTop = 40; await goesOn(1); out.push(view.scrollTop);", BUILDING, ASKING)
    assert got == [200 if stays else 0, 40]  # only as it comes


def test_no_says_how_many_answers_are_still_below_on_a_laptop_too():
    got = screen("""
        await goesOn(1); const rows = view.querySelectorAll('.opts button'), at = (i, bottom) => { rows[i].getBoundingClientRect = () => ({ top: bottom - 25, bottom }); };
        at(0, 540); at(1, 700); at(2, 545); await goesOn(1); const more = view.querySelector('.further'); out.push(more.textContent, more.hidden);
        at(0, 510); more.getBoundingClientRect = () => ({ height: 26 }); await goesOn(1); out.push(more.textContent); // that line itself lies over the first
        at(0, 400); at(1, 425); at(2, 450); await goesOn(1); out.push(more.textContent, more.hidden);
    """, BUILDING, ASKING)
    assert got == ["2 more answers below", False, "2 more answers below", "", True]
