"""The bar on the left: each lead with its work below it, and whoever is opened beside the talk (222).

The rules run in Node, and so does the real page, with the stand-ins of `test_page_copy`. The five examples that the
owner signed off have their number and words at their test. For how it looks: `scripts/try_page.py several`.
"""

import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES, entry, js
from test_page_work import AGREED, attempt, finding, question, saw, work

from ae.service import work as engine

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

NOW = "2026-03-01T10:07:30Z"  # an attempt begins at 10:00


def bar(this, now=NOW, **more):
    """How it stands in the bar: its state, the second line, the tiny bar and what pointing at it says."""
    this = {"asked": None, **this}
    return js(f"""await (async () => {{ const b = await import({RULES.with_name('bar-rules.js').as_uri()!r});
        const at = Date.parse(now); if (one.asked === null) one.asked = at;
        const more = {{ at, clock: () => '14:30', ...given }}, how = b.howIs(one, more), far = b.far(one, more);
        return {{ how, stage: b.stageOf(one, more), far, says: b.detail(one, more), long: b.lineOf(one, more) }}; }})()""",
              one=this, now=now, given=more)


def ms(time):
    return js("Date.parse(t)", t=time)


def going(stage="build", *before, **more):
    return work(stage, [*(attempt(one) for one in before), attempt(stage, state="going", ended=None)], **more)


def counted(n=143, all=214, about=False, seconds=60):
    return {"seconds": seconds, "said": "", "count": {"n": n, "all": all, "about": about}}


def reviewing(**more):
    return {**going("first review", "build"), **more}


def fixing(done=2, **more):
    found = [finding("first review", number, "must fix" if number < 3 else "should fix") for number in range(1, 6)]
    for one in found[:done]:
        one["ticked"] = {"attempt": "fix-1", "state": "fixed", "came": ""}
    return going("fix", "build", "first review", findings=[*found, finding("first review", 6, "note")], **more)


STOPPED = work("build", [attempt("build", state="stopped", why=engine.YOU_STOPPED_IT, ended="2026-03-01T10:04:10Z")],
               decisions=[question("held", why=engine.YOU_STOPPED_IT)], held=engine.YOU_STOPPED_IT, do="owner")


# What each stage says


def test_when_ae_has_run_143_of_214_tests():
    """2. When ae has run 143 of 214 tests, the bar is about two thirds full, and pointing at it says "143 of 214"."""
    this = bar(reviewing(checking=counted()))
    assert (this["far"]["kind"], this["stage"]) == ("run", "First review + tests")
    assert this["far"]["n"] / this["far"]["all"] == pytest.approx(2 / 3, abs=.01)
    assert this["says"] == "First review, tests running: 143 of 214"
    about = bar(reviewing(checking=counted(about=True)))
    assert about["says"] == "First review, tests running: 143 of about 214"


def test_with_2_of_5_fixes_done():
    """3. With 2 of 5 fixes done, two of the five pieces are filled."""
    this = bar(fixing())
    assert this["far"]["parts"] == [1, 1, 0, 0, 0] and this["stage"] == "Fix"
    assert this["says"] == "2 of 5 fixed" and this["long"] == "Fix. 2 of 5 fixed, says the builder."


def test_a_finding_that_the_builder_leaves_is_done_and_not_fixed():
    this = fixing()
    this["findings"][1]["ticked"]["state"] = "left"
    assert bar(this)["says"] == "2 of 5 done" and bar(this)["far"]["parts"] == [1, 1, 0, 0, 0]


def test_when_a_developer_is_stopped_or_needs_the_owner():
    """5. When a developer is stopped or needs the owner, its row says so in words, without a moving bar."""
    held = STOPPED["decisions"][0]
    stopped, later = (bar(STOPPED, now, question=held) for now in (NOW, "2026-03-01T11:00:00Z"))
    assert stopped["stage"] == "Build, stopped by you" and stopped["says"] == "Stopped by you, 4 minutes in"
    assert stopped["far"]["n"] == later["far"]["n"] == 4  # nothing moves on
    asks = question("permission", what="run")
    this = {**going(), "decisions": [asks], "worker_conversations": [{"id": "lead", "attempt": "build-1"}]}
    needs = bar(this, question=asks)
    assert (needs["stage"], needs["far"], needs["says"]) == ("Needs you", None, "May the builder run this?")


def test_a_builder_that_runs_tests_itself_keeps_the_dots_for_the_minutes():
    """The owner: while a builder runs its own few tests, the half line stays dots for the minutes."""
    plain, few, long = (bar(going(), tests=began and ms(began)) for began in (0, "2026-03-01T10:07:20Z", "2026-03-01T10:05:00Z"))
    assert plain["far"] == few["far"] == long["far"] and (plain["far"]["kind"], plain["far"]["n"]) == ("dots", 7)
    assert plain["says"] == "Building, 7 minutes in" and few["stage"] == "Build"  # a few seconds of tests change no words
    assert long["stage"] == "Build + tests" and long["says"] == "Building, 7 minutes in. Tests running for 2 minutes"


def test_tests_that_print_no_count_are_dots_and_never_a_share():
    this = bar(reviewing(checking={"seconds": 130, "said": "", "count": None}, last_checks={"seconds": 200, "said": ""}))
    assert (this["far"]["kind"], this["far"]["n"]) == ("dots", 2)
    assert this["says"] == "First review, tests running for 2 minutes. They don't say how many"


def test_once_the_reviewer_is_done_only_the_tests_are_left():
    this = {**work("first review", [attempt("build"), attempt("first review")]), "checking": counted()}
    assert bar(this)["stage"] == "Tests" and bar(this)["says"] == "The reviewer is done, tests running: 143 of 214"


def test_a_fix_for_tests_that_failed_says_how_many():
    this = going("fix", "build", "first review", evidence=[saw("checks", "first review", passed=False, said="3 failed, 211 passed")])
    assert bar(this)["stage"] == "Fix, as 3 tests failed" and bar(this)["far"]["kind"] == "dots"
    assert bar(this)["says"] == "Fixing 3 failed tests, 7 minutes in"


def test_the_merge_has_a_piece_for_each_step_and_githubs_checks_fill_theirs():
    tries = [attempt("build"), {**attempt("done", state="going", ended=None), "began": "2026-03-01T10:20:00Z"}]
    yes = {**question("merge", "answered", ["yes"], sha="a" * 40), "answered": "2026-03-01T10:19:00Z"}
    part = {"how": "finished", "seconds": 3, "began": "2026-03-01T10:20:01Z"}
    this = work("done", tries, decisions=[yes])
    this["landing"] = {"github": {"passed": 3, "all": 6}, "parts": [
        {**part, "kind": "push"}, {**part, "kind": "pull request"}, {**part, "kind": "github", "how": "going"}]}
    this = bar(this)
    assert this["far"]["parts"] == [1, 1, .5, 0, 0] and this["stage"] == "Merge"
    assert this["says"] == "Merging, GitHub's checks: 3 of 6"


@pytest.mark.parametrize("turn, stage, says", [
    ({"for": "touches", "words": 'It waits until "A till" is over, as both change src.'}, 'Waits for "A till"',
     "Both change src, so they go one after the other"),
    ({"for": "place", "words": "It waits its turn. Three others are at it now."}, "Waits its turn",
     "Waits its turn. Three others are at it now"),
])
def test_what_waits_says_for_whom_and_why(turn, stage, says):
    this = bar(work("build", state="proposed", base="", do="place", turn=turn))
    assert (this["how"], this["stage"], this["far"], this["says"]) == ("turn", stage, None, says)


def test_silence_is_said_after_three_minutes_but_not_while_tests_run():
    heard = {"heard": ms("2026-03-01T10:03:10Z")}
    this = bar(going(), **heard)
    assert (this["how"], this["stage"]) == ("quiet", "Nothing heard for 4 min")
    assert this["says"] == "Building, 7 minutes in. Nothing heard for 4 minutes: it takes long, or it hangs"
    assert bar(going(), **heard, tests=ms("2026-03-01T10:03:10Z"))["how"] == "going"
    assert bar(going(), heard=ms("2026-03-01T10:05:00Z"))["how"] == bar(going(), heard=0)["how"] == "going"


def test_nobody_is_at_it_while_ae_is_not_running():
    this = bar(reviewing(checking=counted(), asked=0), down=True)
    assert (this["how"], this["stage"]) == ("cut", "First review, stopped")
    assert this["says"] == "Stopped, as ae isn't running, at 143 of 214 tests"


def test_a_limit_says_until_when():
    limit = question("held", why="Reached")
    this = work("build", [attempt("build", state="failed", how="limit")], decisions=[limit], do="start", waits="Reached")
    assert bar(this, question=limit, until="14:30")["stage"] == "Build, waits until 14:30"


def test_designs_that_are_made_say_how_many():
    def designs(**agreed):
        this = going()
        this["stages"] = [{**this["stages"][0], "name": "design", "id": "design", "plan": {"role": "designer", "name": "design", "tool": "claude", "model": "auto", "shows": []}}]
        this["attempts"] = [{**this["attempts"][0], "stage": "design", "role": "designer"}]
        this["task"]["agreed"] = {**AGREED, "checks": "", "change": None, "count": 3, **agreed}
        return bar(this)
    assert designs()["stage"] == "3 designs" and designs()["says"] == "Making 3 designs, 7 minutes in"
    assert designs(count=1)["stage"] == "1 design"
    assert designs(count=1, change={"version": 2, "from": 1})["stage"] == "Version 2"


# The page itself

SETUP = r"""
if (at) location.hash = at;
document.addEventListener = (name, run) => { document[`hears_${name}`] = run; };
for (const one of [...ones, ...then]) for (const each of one.attempts) if (each.state === 'going') each.began = new Date(Date.now() - 120000).toISOString();
const bare = (one) => ({ ...one.task, project: one.project, rev }), names = ['p', 'o'], posts = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: names.map((id, i) => ({ id, rev: 1, name: ['shop', 'garden'][i], folders: [], settings: '' })), conversations: names.map((id) => ({ id: `lead-${id}`, rev: 1, project: id, seen: 99 })), tasks: ones.map(bare), decisions: ones.flatMap((one) => one.decisions).concat(asked) });
answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits, project, ...rest } = ones.find((one) => path.includes(`id=${one.task.id}`)); return { work: { task: { ...task, project, rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.answer = () => ({ decision: { ...ones[0].decisions[0], state: 'answered', choices: ['yes'] } });
answers.files = () => ({ files: [], problem: '', more: 0 });
const got = globalThis.fetch; globalThis.fetch = async (path, given) => { if (given?.method === 'POST') posts.push([path.replace('/api/', ''), JSON.parse(given.body)]); return got(path); };
const $$ = (id) => document.getElementById(id), view = () => $$('app').dataset.view;
const row = (key) => $$('tree').children.find((one) => one.dataset.key === key), hit = async (el) => { el.onclick({ target: el }); await settle(); };
const rows = () => $$('tree').children.map((one) => [one.dataset.key, one.querySelector('.title')?.textContent ?? one.querySelector('b')?.textContent ?? one.textContent, one.querySelector('.step1')?.textContent ?? one.querySelector('.is')?.textContent ?? '']);
const change = async (...some) => { rev++; for (const one of some) ones = [...ones.filter((had) => had.task.id !== one.task.id), one]; hears.then({ ...none(), rev, tasks: some.map(bare), decisions: some.flatMap((one) => one.decisions) }); await settle(); };
const types = (id, words) => { $$(id).focus(); $$(id).value = words; $$(id).oninput(); };
"""


def one(id, title, this=None, project="p"):
    this = {**(this or going())}
    this["task"] = {**this["task"], "id": id, "title": title, "conversation": f"lead-{project}", "made": f"2026-03-01T10:0{id[-1]}:00Z"}
    this["decisions"] = [{**each, "id": f"{id}-{each['id']}", "task": id, "project": project, "pick": [], "outcome": {},
                          "conversation": f"lead-{project}"} for each in this["decisions"]]
    this["stages"] = [{**each, "id": f"{id}-{each['id']}"} for each in this["stages"]]
    for kind in ("attempts", "evidence", "findings"):
        this[kind] = [{**each, "stage": f"{id}-{each['stage']}"} for each in this[kind]]
    talks = [{"id": f"{id}-{each['id']}-talk", "attempt": each["id"]} for each in this["attempts"]]
    return {"worker_conversations": talks, **this, "project": project}


def seen(scenario, *works, at="", asked=(), then=(), before=""):
    """`then` is what a piece of work becomes, for `change(then[0])`."""
    return page(scenario, setup="let ones = all;\n" + before + SETUP, all=list(works), at=at, asked=list(asked), then=list(then))


THREE = [one("t1", "A till"), one("t2", "A bell", reviewing(checking=counted())), one("t3", "A lamp", fixing(), "o")]


def test_with_three_developers_going():
    """1. With three developers going, all three stages are seen without pressing anything, and every row stays the
    same height as stages change. (What each row is made of: its name, its stage and the half line, in every state. The
    height itself was measured in a browser.)"""
    ends = one("t1", "A till", STOPPED)
    first, kinds, after, last = seen("""
        const parts = () => ['t1', 't2', 't3'].map((id) => row(id).children[1].children.map((el) => el.className.trim().split(' ')[0]));
        out.push(rows(), parts()); await change(then[0]); out.push(parts(), rows()[1]);
    """, *THREE, then=[ends])
    assert [each[1:] for each in first] == [["shop", "ready"], ["A till", "Build"], ["A bell", "First review + tests"],
                                            ["garden", "ready"], ["A lamp", "Fix"]]
    assert kinds == after == [["title", "step1", "tiny"]] * 3
    assert last == ["t1", "A till", "Build, stopped by you"]


def test_the_tiny_bars_are_as_full_as_what_is_counted():
    run, parts = seen("""
        const bar = (id) => row(id).querySelector('.tiny').children;
        out.push(parseFloat(bar('t2')[0].children[0].style.width), bar('t3').map((one) => one.children[0]?.style.width ?? ''));
    """, *THREE)
    assert run == pytest.approx(66.8, abs=.1) and parts == ["100%", "100%", "", "", ""]


def test_while_writing_to_the_lead():
    """4. While writing to the lead, pressing from one developer to the next keeps what was typed."""
    out = seen("""
        await hit(row('p')); types('say', 'And make it');
        await hit(row('t1')); out.push([view(), $$('aname').textContent, $$('say').value]);
        await hit(row('t2')); out.push([view(), $$('aname').textContent, $$('say').value]);
        await change(ones[0]); out.push($$('say').value);
        await hit(row('t3')); out.push([$$('name').textContent, $$('aname').textContent, $$('say').value]);
        await hit(row('t1')); out.push([$$('name').textContent, $$('say').value]);
    """, *THREE)
    assert out == [["beside", "A till", "And make it"], ["beside", "A bell", "And make it"], "And make it",
                   ["garden", "A lamp", ""], ["shop", "And make it"]]


def test_a_number_answers_what_was_opened_from_the_bar_or_as_a_whole_page():
    """The keyboard is still on its line there, or on the page's title."""
    may = {**question("permission", what="run"), "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}]}
    asks = one("t1", "A till", {**going(), "decisions": [may]})
    out = seen("""
        const clock = Date.now, hits = async (key) => { let went = false; await document.hears_keydown({ key, defaultPrevented: false, preventDefault() { went = true; } }); await settle(); return went; };
        await hit(row('t1')); document.activeElement = row('t1'); Date.now = () => clock() + 5000; out.push(view(), $$('about1').querySelectorAll('.opts button').length, await hits('9'));
        document.activeElement = row('p'); out.push(await hits('9'));
    """, asks)
    assert out == ["beside", 2, True, False]


def test_what_is_begun_for_a_developer_stays_with_it():
    out = seen("""
        await hit(row('t1')); types('asay', 'Use the new'); await hit(row('t2')); out.push($$('asay').value);
        await hit(row('t1')); out.push($$('asay').value); await hit(row('p')); out.push(view());
    """, *THREE)
    assert out == ["", "Use the new", "beside"]  # its lead's row leaves it open, as the talk is there already


def test_words_for_one_that_is_done_are_kept_and_go_nowhere_by_themselves():
    text, names, lead = seen("""
        await hit(row('t1')); types('asay', 'Use the new'); await change(then[0]);
        out.push($$('akeys').textContent, [$$('asay').value, $$('asend').disabled]);
        await hit($$('akeys').querySelectorAll('button').find((el) => el.textContent === 'Tell the lead')); out.push([$$('say').value, $$('asay').value]);
    """, THREE[0], then=[one('t1', 'A till', reviewing())])
    assert text.startswith("The builder has gone. What you wrote is kept, and not sent.") and "Tell the reviewer" in text
    assert names == ["Use the new", True] and lead == ["Use the new", ""]


def test_it_draws_only_the_rows_that_changed():
    same, other = seen("""
        await hit(row('p')); const was = ['t1', 't2'].map((id) => row(id).children[1]); await change(then[0]);
        out.push(...['t1', 't2'].map((id, i) => row(id).children[1] === was[i]));
    """, *THREE, then=[one('t1', 'A till', reviewing())])
    assert (same, other) == (False, True)


def test_a_folded_project_says_what_goes_on_in_it():
    asks = one("t4", "A door", {**going(), "decisions": [question("permission", what="run")]})
    folded, again, needs = seen("""
        const fold = async () => { const el = row('p').querySelector('.fold'); row('p').onclick({ target: el }); await settle(); };
        await fold(); out.push(rows()); out.push(JSON.parse(kept['ae-folded'])); await change(then[0]); out.push(rows()[0]);
    """, *THREE[:2], then=[asks])
    assert folded == [["p", "shop", "2 at work"], ["o", "garden", "ready"]] and again == ["p"]
    assert needs == ["p", "shop", "● 1 needs you"]


def test_finished_work_is_one_line_and_goes_once_it_was_looked_at():
    done = [one(id, name, work("over", state="done", tidied="yes", ended="2026-03-01T10:30:00Z")) for id, name in (("t5", "A mat"), ("t6", "A hook"))]
    two, shown, left = seen("""
        const gone = () => $$('tree').children.filter((el) => el.className.includes('gone')).map((el) => el.children.map((each) => each.textContent).join(' ').replace(/ ?\\d\\d:\\d\\d$/, ''));
        out.push(gone()); await hit(row('merged p')); out.push(gone());
        await hit(row('t5')); await hit(row('t1')); out.push(gone());
    """, THREE[0], *done)
    assert two == ["✓ 2 merged Show"] and shown == ["✓ 2 merged Close", "A mat", "A hook"] and left == ["✓ Merged: A hook"]


def test_the_tray_goes_to_the_next_that_needs_them_also_a_leads_own_question():
    asks = one("t3", "A lamp", {**going(), "decisions": [question("permission", what="run")]})
    lead = {**question("question"), "id": "own", "task": None, "project": "o", "conversation": "lead-o", "pick": [], "outcome": {}}
    out = seen("""
        const next = async () => { $$('tray').onclick(); await settle(); out.push([view(), $$('name').textContent, view() === 'beside' ? $$('aname').textContent : '']); };
        out.push([$$('tray').textContent, $$('every').hidden]); await next(); await next(); await next();
        $$('every').onclick(); await settle(); out.push(view());
    """, asks, asked=[lead])
    assert out == [["2 need you", False], ["beside", "shop", "A lamp"], ["talk", "garden", ""], ["beside", "shop", "A lamp"], "inbox"]


def test_a_question_is_answered_beside_the_talk():
    ask = {**question("permission", what="run"), "question": "make beds", "options": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}]}
    words, posted = seen("""
        await hit(row('t1')); out.push($$('about1').textContent);
        const clock = Date.now; Date.now = () => clock() + 5000;
        $$('about1').querySelectorAll('button').find((el) => el.textContent.startsWith('1.Yes')).onclick(); await settle(); out.push(posts.filter(([name]) => name === 'answer'));
    """, one("t1", "A till", {**going(), "decisions": [ask]}))
    assert "May the lead run this?" in words or "May the builder run this?" in words
    assert "make beds" in words and posted[0][1]["choices"] == ["yes"]


def test_stop_and_carry_on_are_for_the_one_that_is_open():
    out = seen("""
        await hit(row('t1')); $$('astop').onclick(); await settle(); await change(then[0]); await settle(); out.push($$('astop').textContent); $$('astop').onclick(); await settle();
        out.push(posts.filter(([name]) => ['hold', 'carry_on'].includes(name)));
    """, *THREE[:2], then=[one('t1', 'A till', STOPPED)])
    assert out == ["Carry on", [["hold", {"task": "t1"}], ["carry_on", {"task": "t1"}]]]


def test_an_agents_own_words_are_text():
    bad = "<img src=x onerror=alert(1)>"
    title, tags = seen("""
        await hit(row('t1')); out.push(row('t1').querySelector('.title').textContent, $$('agent').all().concat($$('tree').all()).filter((el) => el.tagName === 'IMG').length);
    """, one("t1", bad))
    assert title == bad and tags == 0


def test_the_whole_page_is_one_press_away_and_leads_back():
    out = seen("""
        await hit(row('t1')); $$('awhole').onclick(); await settle(); out.push([view(), $$('deskname').textContent]);
        await hit(row('t2')); out.push([view(), $$('deskname').textContent]); $$('deskback').onclick(); await settle(); out.push([view(), $$('aname').textContent]);
    """, *THREE)
    assert out == [["work", "A till"], ["work", "A bell"], ["beside", "A bell"]]


def test_an_address_opens_it_again():
    assert seen("out.push(view(), $$('aname').textContent, $$('name').textContent);", *THREE, at="#lead-p/t2") == ["beside", "A bell", "shop"]


# What the review found: words, focus and places that have to stay


def test_what_was_sent_from_the_whole_page_does_not_come_back_beside_the_talk():
    back, begun = seen("""
        await hit(row('t1')); types('asay', 'Old words'); $$('awhole').onclick(); await settle();
        types('wsay', 'New words'); $$('wline').onsubmit({ preventDefault() {} }); await settle(); $$('deskback').onclick(); await settle(); out.push($$('asay').value);
        $$('awhole').onclick(); await settle(); types('wsay', 'Half a'); $$('deskback').onclick(); await settle(); out.push($$('asay').value);
    """, *THREE)
    assert (back, begun) == ("", "Half a")


def test_the_next_agent_keeps_the_keyboard_in_the_same_kind_of_box():
    """So that words for a developer never go on in the box for the lead."""
    out = seen("""
        const down = async () => { document.hears_keydown({ key: 'ArrowDown', altKey: true, preventDefault() {}, target: document.activeElement }); await settle(); out.push([$$('aname').textContent, document.activeElement.id]); };
        await hit(row('t1')); $$('say').focus(); await down(); $$('asay').focus(); await down(); await down();
    """, *THREE[:2], one("t3", "A lamp", fixing()), one("t4", "A door", work("build", state="proposed", base="", do="place",
                                                                      turn={"for": "place", "words": "It waits its turn."})))
    assert out == [["A bell", "say"], ["A lamp", "asay"], ["A door", "aname"]]


def test_escape_leads_back_from_the_whole_page_and_stops_nobody():
    out = seen("""
        const escape = async () => { document.hears_keydown({ key: 'Escape', preventDefault() {}, target: document.activeElement }); await settle(); out.push(view()); };
        await hit(row('t1')); $$('awhole').onclick(); await settle(); await escape(); await escape(); out.push(posts.filter(([name]) => name === 'hold').length);
    """, *THREE)
    assert out == ["beside", "talk", 0]


def test_the_tray_goes_to_each_question_of_a_lead_at_its_own_place():
    def asks(id, place):
        return ({**question("question"), "id": id, "question": id, "task": None, "project": "p", "conversation": "lead-p", "pick": [], "outcome": {}},
                {**entry(place, "question", "lead", decision=id), "conversation": "lead-p"})
    (first, one_), (second, two) = asks("first", 1), asks("second", 5)
    said = [one_, *({**entry(place, by="lead", text="And then"), "conversation": "lead-p"} for place in (2, 3, 4)), two, {**entry(6, by="lead", text="Last"), "conversation": "lead-p"}]
    tops = page("""
        const next = async () => { $$('tray').onclick(); await settle(); out.push($$('scroll').scrollTop); };
        $$('log').children.forEach((el, i) => { el.offsetTop = 100 * i; }); await hit(row('p')); $$('log').children.forEach((el, i) => { el.offsetTop = 100 * (i + 1); el.offsetHeight = 50; });
        $$('scroll').scrollHeight = 5000; $$('scroll').clientHeight = 300; await next(); await next(); await next();
    """, setup="let ones = all;\n" + SETUP + "answers.conversation = (path) => ({ entries: path.includes('lead-p') ? said : [], decisions: [], earlier: 0, more: false });\n",
        all=[], at="", asked=[first, second], then=[], said=said)
    assert tops[0] == tops[2] and tops[1] > tops[0] > 0 and tops[1] < 5000


def test_what_the_lead_says_behind_an_open_agent_is_not_seen_yet():
    out = page("""
        await hit(row('t1'));
        const says_ = async (place) => { rev++; hears.then({ ...none(), rev, entries: [{ ...said, id: `s${place}`, place }] }); await settle(); out.push([posts.filter(([name]) => name === 'seen').length, rows()[0][2]]); };
        await says_(100); $$('aback').onclick(); await settle(); out.push(posts.filter(([name]) => name === 'seen').length);
    """, setup="let ones = all;\nconst wide = globalThis.matchMedia; globalThis.matchMedia = (what) => (what.includes('1099') ? { ...wide(what), matches: true, addEventListener() {} } : wide(what));\n" + SETUP,
        all=THREE[:1], at="", asked=[], then=[], said={**entry(1, by="lead", text="Done"), "conversation": "lead-p"})
    assert out == [[0, "1 new"], 1]


def test_the_keyboard_acts_on_the_row_that_has_it():
    out = seen("""
        await hit(row('p')); row('o').focus();
        $$('places').hears_keydown({ key: 'Enter', target: row('o'), preventDefault() {} }); await settle(); out.push($$('name').textContent, row('o').attrs.tabindex, row('p').attrs.tabindex);
    """, *THREE)
    assert out == ["garden", "0", "-1"]


def test_what_is_being_read_stays_while_the_work_goes_on():
    """Neither the stage before nor the first of many actions goes while they're above the end."""
    before = one("t1", "A till", work("first review", [attempt("build"), attempt("first review", state="going", ended=None)]))
    after = one("t1", "A till", going("fix", "build", "first review"))
    read, there = page("""
        await hit(row('t1')); await settle(); const its = $$('alog'), heads = () => its.querySelectorAll('h3').map((el) => el.textContent.split(',')[0]);
        Object.assign(its, { scrollHeight: 2000, clientHeight: 300, scrollTop: 100 });
        const add = Array.from({ length: 30 }, (_, i) => ({ ...step, id: `n${i}`, place: 50 + i, text: `new ${i}` })); rev++;
        hears.then({ ...none(), rev, worker_entries: add }); await settle(); await change(then[0]); await settle();
        out.push([heads(), its.textContent.includes('old one'), its.textContent.includes('before this'), its.scrollTop]);
        its.scrollTop = 1700; await change(then[0]); await settle(); out.push(heads());
    """, setup="let ones = all;\n" + SETUP + "answers.conversation = (path) => ({ entries: path.includes('review') ? [{ ...step, text: 'old one' }] : [], decisions: [], earlier: 0, more: false });\n",
        all=[before], at="", asked=[], then=[after], step={**entry(1, "activity", "lead", what="read"), "conversation": "t1-first review-1-talk"})
    assert read == [["Build", "First review", "Fix"], True, False, 100] and there == ["First review", "Fix"]


def test_a_designers_files_are_those_it_is_at_now():
    draws = going()
    draws["stages"] = [{**draws["stages"][0], "name": "design", "id": "design", "plan": {"role": "designer", "name": "design", "tool": "claude", "model": "auto", "shows": []}}]
    draws["attempts"] = [{**draws["attempts"][0], "stage": "design", "role": "designer"}]
    draws["task"]["agreed"] = {**AGREED, "checks": "", "change": None, "count": 3}
    asked, more = page("""
        await hit(row('t1')); await settle(); out.push([...new Set(got_)]); const n = got_.length;
        rev++; hears.then({ ...none(), rev, worker_entries: [step] }); await settle(); out.push(got_.length > n);
    """, setup="let ones = all;\n" + SETUP + "const got_ = []; answers.files = (path) => { got_.push(new URLSearchParams(path.split('?')[1]).get('stage')); return { files: [], problem: '', more: 0 }; };\n",
        all=[one("t1", "A list", draws)], at="", asked=[], then=[], step={**entry(9, "activity", "lead", "a.html", what="edit"), "conversation": "t1-build-1-talk"})
    assert asked == ["design"] and more is True


def test_what_the_owner_writes_is_no_sign_of_life():
    out = page("""
        const says_ = async (by, id) => { rev++; hears.then({ ...none(), rev, worker_entries: [{ ...step, id, by, kind: 'message', made: new Date().toISOString() }] }); await settle(); out.push(rows()[1][2]); };
        out.push(rows()[1][2]); await says_('owner', 'a'); await says_('lead', 'b');
    """, setup="let ones = all;\n" + SETUP + "for (const each of ones[0].attempts) each.began = new Date(Date.now() - 370000).toISOString();\n",
        all=THREE[:1], at="", asked=[], then=[], step={**entry(9, text="Hello?"), "conversation": "t1-build-1-talk"})
    assert out == ["Nothing heard for 6 min", "Nothing heard for 6 min", "Build"]


def test_no_row_can_become_higher_than_another():
    """1. Every row stays the same height as stages change: one line each for the title and the stage, and a bar that's
    as high with nothing in it. In a browser each was 61 pixels."""
    look = RULES.with_name("look.css").read_text(encoding="utf-8")
    [lines] = [one for one in look.splitlines() if one.startswith(".job .title, .job .step1 {")]
    [bar_] = [one for one in look.splitlines() if one.startswith(".tiny {")]
    assert "display: block" in lines and "white-space: nowrap" in lines and "overflow: hidden" in lines and "height: 8px" in bar_
    assert ".job .title { font: 700 13px/20px" in look and ".job .step1 { font: 13px/18px" in look


def test_a_review_that_waits_for_its_reviewer_says_so_in_the_bar():
    this = work("first review", [attempt("build")])
    this["review"] = {"waits": True, "step": "waits for usage", "row": "First review · waits for Codex", "line": "", "other": ""}
    assert bar(this)["stage"] == "First review · waits for Codex"
