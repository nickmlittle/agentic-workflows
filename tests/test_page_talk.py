"""The talk with a lead as Claude Code shows one: what the lead says and does, and a question with its numbered answers.

The page runs in Node with the stand-ins of `test_page_copy`. How it looks can't be seen here: for that, open it with
`scripts/try_page.py`.
"""

import pytest
from test_page_commands import OPEN, play
from test_page_rules import NODE, RULES, entry, js

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
let time = 1e12; Date.now = () => time;
El.prototype.focus = function () { document.activeElement = this; this.onfocus?.(); };
$$('scroll').append($$('log')); $$('app').append($$('scroll'));
const given = [], before_ = globalThis.fetch; let holds = null;
globalThis.fetch = async (path, how) => { if (path === '/api/answer') { given.push(JSON.parse(how.body).choices); if (holds) await holds; return { ok: false, status: 409, json: async () => ({ error: 'No.' }) }; } return before_(path, how); };
const talks = async (what) => { hears.then({ ...none(), rev: ++rev, ...what }); await settle(); };
const comes = async (d, more = {}) => talks({ entries: [{ ...asks_, id: `e${d.id}`, decision: d.id, conversation: 'talk' }], decisions: [d], ...more });
const rows = () => log.querySelectorAll('.opts button'), on = () => rows().findIndex((one) => one.attrs['aria-current'] === 'true') + 1, late = () => log.querySelectorAll('.late').map((one) => one.textContent);
const hit = async (name, more) => { const e = event(name, more), at = document.activeElement; const box_ = log.querySelector('.opts'); if (at?.closest?.('.opts')) box_.onkeydown(e); if (at === box) box.onkeydown(e); if (!e.defaultPrevented) heard.keydown(e); if (!e.defaultPrevented && name === 'Enter' && at?.onclick) await at.onclick({ detail: 0 }); await settle(); return e.defaultPrevented; };
const lines = () => log.querySelectorAll('.row').map((one) => one.textContent);
"""
THREE = {**OPEN, "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "later", "label": "Later", "detail": ""}, {"id": "no", "label": "No", "detail": ""}]}


def talk(scenario, before="", **given):
    return play(scenario, setup=before + SETUP, **{"asks_": entry(9, "question", "lead", decision="d"), "d": THREE, **given})


# 2. A question can be answered with the arrows, a number, the mouse or on a phone.


def test_a_question_is_answered_with_arrows_and_enter_a_number_or_a_press():
    """2. "A question can be answered with the arrows, a number, the mouse or on a phone"."""
    got = talk("""
        await comes(d); time += 1000; out.push(rows().map((one) => one.textContent), on(), document.activeElement === rows()[0]);
        await hit('ArrowDown'); out.push(on()); await hit('Enter'); out.push(given.splice(0));
        time += 1000; rows()[0].focus(); await hit('3'); out.push(given.splice(0));
        time += 1000; await rows()[1].onclick({ detail: 1 }); await settle(); out.push(given.splice(0));
        document.activeElement = document.body; time += 1000; await hit('1'); out.push(given);
    """)
    assert got == [["1.Yes", "2.Later", "3.No", "4.Something else"], 1, True, 2, [["later"]], [["no"]], [["later"]], [["yes"]]]


def test_the_arrows_go_between_the_question_and_the_box():
    got = talk("""
        await comes(d); time += 1000; await hit('End'); out.push(on()); await hit('ArrowDown'); out.push(document.activeElement === box);
        await hit('ArrowUp'); out.push(on()); await hit('Home'); out.push(on(), given);
    """)
    assert got == [4, True, 4, 1, []]


@pytest.mark.parametrize("more, reaches", [("", True), ("box.value = 'Half a sen';", False), ("$$('tree').querySelector('.lead').focus();", False)])
def test_a_question_takes_the_keyboard_only_if_nothing_else_has_it(more, reaches):
    assert talk(f"box.focus(); {more} await comes(d); out.push(rows().includes(document.activeElement), given);") == [reaches, []]


def test_a_number_in_the_box_is_text():
    got = talk("""
        await comes(d); time += 1000; box.focus(); out.push(await hit('1')); await type('2 of them'); document.activeElement = document.body; await hit('1'); out.push(given, document.activeElement === box);
    """)
    assert got == [False, [], True]


# A yes by accident


def test_nothing_counts_in_the_first_half_second_and_it_says_so():
    """Each press that didn't count begins that anew, so nobody gets through by pressing on."""
    got = talk("""
        await comes(d); time += 400; await rows()[0].onclick({ detail: 1 }); out.push([given.length, late()]);
        time += 400; await hit('1'); out.push(given.length); time += 400; await hit('Enter'); out.push(given.length);
        time += 600; await hit('1'); out.push(given, late());
    """)
    assert got == [[0, ["That came too soon, so nothing is chosen yet. Press once more."]], 0, 0, [["yes"]], []]


def test_a_question_that_changed_or_came_in_place_of_another_is_a_new_one():
    got = talk("""
        await comes(d); time += 5000; await comes({ ...d, rev: 20, question: 'Drop it?' }); await hit('1'); out.push(given.length);
        time += 5000; await comes({ ...d, id: 'other', rev: 30 }); await hit('1'); await rows().at(-1).onclick({ detail: 1 }); out.push(given.length);
    """)
    assert got == [0, 0]


def test_the_second_of_two_presses_answers_nothing():
    got = talk("""
        await comes(d); time += 1000; let done; holds = new Promise((go) => { done = go; });
        const first = rows()[0].onclick({ detail: 1 }), second = rows()[2].onclick({ detail: 2 }); await settle(); done(); await first; await second; out.push(given);
    """)
    assert got == [[["yes"]]]


def test_a_key_that_is_held_down_chooses_nothing():
    got = talk("""
        await comes(d); time += 1000; rows()[0].focus(); await hit('1', { repeat: true }); document.activeElement = document.body; await hit('1', { repeat: true }); out.push(given);
    """)
    assert got == [[]]
    wired = js("""await (async () => { const heard = [], none = () => ({ setAttribute() {}, append() {} }); globalThis.matchMedia = () => ({}); globalThis.localStorage = { getItem: () => null };
        globalThis.document = { getElementById: none, addEventListener: (name, run, first) => { if (name === 'keydown') heard.push([run, first]); } };
        (await import(ASKS)).wire(); const [[run, first]] = heard, went = [];
        for (const [key, repeat] of [['Enter', true], [' ', true], ['Enter', false], ['ArrowDown', true]]) run({ key, repeat, target: { closest: () => true }, preventDefault() { went.push(key); }, stopPropagation() {} });
        return [first, went]; })()""".replace("ASKS", repr(RULES.with_name("asks.js").as_uri())))
    assert wired == [True, ["Enter", " "]]


def test_space_chooses_nothing_where_the_page_itself_put_the_keyboard():
    """It's also what scrolls a page. Once they've gone on with the arrows, it presses like on any button."""
    got = talk("""
        await comes(d); time += 1000; out.push(await hit(' '), late()); time += 1000; out.push(await hit(' '), given.length);
        time += 1000; await hit('ArrowDown'); out.push(await hit(' '));
        const [there] = log.querySelectorAll('.opts'), up = (key) => { let went = false; there.onkeyup({ key, preventDefault() { went = true; } }); return went; }; out.push(up(' '));
        box.focus(); await comes({ ...d, id: 'd3', rev: 70 }); const [next] = log.querySelectorAll('.opts').slice(-1); let went = false; next.onkeyup({ key: ' ', preventDefault() { went = true; } }); out.push(went);
    """)
    assert got == [True, ["Space chooses nothing here. Press Enter or a number."], True, 0, False, False, True]


def test_a_number_chooses_nothing_while_two_questions_are_in_view():
    got = talk("""
        await talks({ entries: ['d', 'd2'].map((id, i) => ({ ...asks_, id: `e${id}`, place: 9 + i, decision: id, conversation: 'talk' })), decisions: [d, { ...d, id: 'd2' }] });
        time += 1000; document.activeElement = document.body; out.push(log.querySelectorAll('.opts').length, await hit('1'), given.length);
    """)
    assert got == [2, False, 0]


def test_a_press_right_after_an_answer_never_reaches_the_next_question_and_it_says_so():
    got = talk("""
        const plain_ = globalThis.fetch, two = { ...d, id: 'd2', rev: 40 };
        globalThis.fetch = async (path, how) => { if (path !== '/api/answer') return plain_(path, how); given.push(JSON.parse(how.body).decision); return { ok: true, status: 200, json: async () => ({ decision: { ...d, rev: 30, state: 'answered', choices: ['no'] } }) }; };
        const presses = async (button) => { let goes = true; $$('talk').hears_click({ target: button, stopPropagation() { goes = false; }, preventDefault() {} }); if (goes) await button.onclick({ detail: 1 }); await settle(); };
        await comes(d); time += 1000; await presses(rows()[2]); await talks({ entries: [{ ...asks_, id: 'e2', place: 12, decision: 'd2', conversation: 'talk' }], decisions: [two] });
        time += 550; await presses(rows()[0]); out.push([...given], late()); time += 700; await presses(rows()[0]); out.push(given);
    """)
    assert got == [["d"], ["That came too soon, so nothing is chosen yet. Press once more."], ["d", "d2"]]


def test_stop_works_right_after_an_answer():
    """That's when someone takes back a yes."""
    got = talk("""
        const plain_ = globalThis.fetch; globalThis.fetch = async (path, how) => path !== '/api/answer' ? plain_(path, how) : ({ ok: true, status: 200, json: async () => ({ decision: { ...d, rev: 30, state: 'answered', choices: ['yes'] } }) });
        const through = (id) => { let goes = true; $$('talk').hears_click({ target: $$(id), stopPropagation() { goes = false; }, preventDefault() {} }); return goes; };
        const its = document.createElement('button'); its.setAttribute('id', 'stop'); $$('stop').remove(); $$('talk').append(its); await comes(d); time += 1000; await rows()[0].onclick({ detail: 1 }); time += 150; out.push(through('stop'), through('keys'));
    """)
    assert got == [True, False]


def test_on_a_phone_no_says_how_many_answers_are_still_below():
    got = talk("""
        await comes(d); const at = (i, bottom) => { rows()[i].getBoundingClientRect = () => ({ top: bottom - 40, bottom }); }, tells = () => { heard.scroll(); const one = log.querySelector('.further'); return one.hidden ? '' : one.textContent; };
        at(3, 600); at(0, 650); at(1, 700); at(2, 750); out.push(tells()); at(0, 400); at(1, 450); out.push(tells()); at(2, 550); out.push(tells());
        $$('scroll').getBoundingClientRect = () => ({ top: 0, bottom: 620 }); at(1, 545); at(2, 700); heard.scroll(); log.querySelector('.last').childNodes[0].getBoundingClientRect = () => ({ top: 530, bottom: 560, height: 30 }); Object.defineProperty(rows()[3], 'previousSibling', { value: log.querySelector('.further') }); time += 2000; await rows()[1].onclick({ detail: 1 }); out.push(given.length, late().length);
    """, before="globalThis.matchMedia = () => ({ matches: true, addEventListener() {} });")
    assert got == ["3 more answers below", "1 more answer below", "", 0, 1]  # what that line lies over isn't in view either


def test_nothing_chooses_what_can_not_all_be_seen():
    """Such as the lasting yes on a phone, while what it means is still behind the "No"."""
    got = talk("""
        await comes(d); time += 1000; rows()[0].focus(); rows()[2].getBoundingClientRect = () => ({ top: 900, bottom: 940 }); $$('scroll').getBoundingClientRect = () => ({ top: 0, bottom: 600 });
        await hit('3'); time += 1000; await rows()[2].onclick({ detail: 1 }); out.push(given.length, late()); rows()[2].getBoundingClientRect = () => ({ top: 500, bottom: 540 }); rows()[3].getBoundingClientRect = () => ({ top: 545, bottom: 580 }); time += 1000; await hit('3'); out.push(given);
    """)
    assert got == [0, ["Not all of this was in view, so nothing is chosen yet. Press once more."], [["no"]]]


def test_an_answer_behind_the_last_one_is_not_in_view():
    got = talk("""
        await comes(d); time += 1000; $$('scroll').getBoundingClientRect = () => ({ top: 0, bottom: 600 });
        rows()[1].getBoundingClientRect = () => ({ top: 500, bottom: 590 }); rows()[3].getBoundingClientRect = () => ({ top: 550, bottom: 600 });
        await rows()[1].onclick({ detail: 1 }); time += 1000; out.push(given.length);
        rows()[1].getBoundingClientRect = () => ({ top: 450, bottom: 545 }); await rows()[1].onclick({ detail: 1 }); out.push(given);
    """)
    assert got == [0, [["later"]]]


def test_what_is_ticked_is_what_is_sent():
    many = {**OPEN, "many": True, "pick": ["yes"], "options": THREE["options"]}
    got = talk("""
        await comes(d); time += 1000; rows()[0].focus(); await hit('2'); await hit('3'); await hit('1'); out.push(rows().map((one) => one.textContent), given.length); await hit('4'); out.push(given);
    """, d=many)
    assert got == [["1.[ ] Yes", "2.[x] Later", "3.[x] No", "4.Choose these 2", "5.None of them"], 0, [["later", "no"]]]


def test_an_open_question_stays_at_the_end_when_more_is_said():
    got = talk("""
        await comes(d); await talks({ entries: [{ ...more, conversation: 'talk' }] }); out.push(log.textContent.indexOf('I go on') < log.textContent.indexOf('Build it?'));
    """, more=entry(12, "message", "lead", "I go on meanwhile."))
    assert got == [True]


# 1. and 4. What the lead does


LONG = "\n".join(f"line {n}" for n in range(1, 10))
STEPS = [entry(1, "message", "owner", "How many?"), entry(2, "activity", "lead", "a.md", what="read"), entry(3, "activity", "lead", "b.md", what="read", output=LONG),
         entry(4, "activity", "lead", "cut orders.csv", what="run", output=LONG), entry(5, "activity", "lead", "npm test", state="failed", what="run", output="Error: it stopped with 1\n<i>2</i> failed"),
         entry(6, "message", "lead", "**Two** fail, and I go on.")]


def test_a_long_result_is_cut_to_three_lines_and_shows_all_of_it():
    """1. "Long results cut to three lines and a "show""."""
    got = talk("""
        await talks({ entries: es.map((one) => ({ ...one, conversation: 'talk' })) }); out.push(lines());
        const show = log.querySelectorAll('.showit').find((one) => one.textContent.includes('+6 lines')); show.onclick(); await settle(); out.push(lines()[1]);
        log.querySelectorAll('.showit')[0].onclick(); await settle(); out.push(lines()[0]); log.querySelectorAll('.each .showit')[0].onclick(); await settle(); out.push(lines()[0]);
    """, es=STEPS)
    assert got[0][:2] == ["Read 2 files · show", "Run(cut orders.csv)line 1\nline 2\nline 3… +6 lines · show"]
    assert LONG in got[1] and got[1].endswith("show less") and got[2] == "Read 2 files · closeRead a.mdRead b.mdline 1\nline 2\nline 3… +6 lines · show"
    assert got[3] == f"Read 2 files · closeRead a.mdRead b.md{LONG}show less"


def test_a_failed_step_is_in_red_with_its_error_and_the_lead_goes_on_below_it():
    """4. "A failed step is in red with its error, and the lead goes on below it"."""
    got = talk("""
        await talks({ entries: es.map((one) => ({ ...one, conversation: 'talk' })) });
        const failed = log.querySelectorAll('.result').find((one) => one.className.includes('failed')); out.push(failed.textContent, log.querySelectorAll('.dot').filter((one) => one.className.includes('failed')).length, lines().at(-1), log.querySelectorAll('i').length);
    """, es=STEPS)
    assert got == ["Error: it stopped with 1\n<i>2</i> failed", 1, "Two fail, and I go on.", 0]  # what a command printed is text


@pytest.mark.parametrize("text, cut", [
    ("a\nb\nc\nd", {"text": "a\nb\nc\nd", "rest": 0, "more": False}),  # a line more takes no more room than saying so
    ("\n\na\nb\nc\nd\ne\n", {"text": "a\nb\nc", "rest": 2, "more": True}), ("", {"text": "", "rest": 0, "more": False}),
    ("x" * 300, {"text": "x" * 240 + "…", "rest": 0, "more": True}),
])
def test_how_a_result_is_cut(text, cut):
    assert js("r.cutShort(t)", t=text) == cut


def test_numbered_lists_keep_their_numbers_and_a_table_is_one():
    assert js("r.prose(t)", t="3. c\n4. d\n\n| a | b |\n|---|:-:|\n| 1 | <b>x</b> |\nAfter") == [
        {"list": [[{"text": "c"}], [{"text": "d"}]], "numbers": ["3.", "4."]},
        {"table": [[[{"text": "a"}], [{"text": "b"}]], [[{"text": "1"}], [{"text": "<b>x</b>"}]]]}, {"words": [{"text": "After"}]}]


def test_only_a_long_run_without_a_question_says_how_long_it_took():
    def run(secs, **more):
        return [{"id": "a", "k": "me", "at": 0}, {"id": "b", "k": "act", "at": 1000}, *([{"id": "q", "k": "ask", "at": 2000, **more}] if more else []), {"id": "c", "k": "lead", "at": secs * 1000}]
    assert js("runs.map((one) => [...r.took(one)])", runs=[run(26), run(5), run(26, decision={"id": "d"})]) == [[["c", 26]], [], []]
    assert js("[...r.took(one, true)]", one=run(26)) == []


# The line above the box


def test_the_lead_is_shown_at_work_while_a_helpers_question_is_open():
    """A helper's question holds up only the helper: the lead goes on. It can be stopped either way, also on a phone."""
    got = talk("""
        const session = { id: 's', rev: 50, conversation: 'talk', state: 'working', tool: 'claude' }, seen = () => [$$('live').hidden, $$('stop').hidden, $$('doing').textContent, $$('lead').textContent.trim()];
        await comes({ ...d, kind: 'permission', question: 'ls', about: { what: 'run', helper: 'Check the tides' } }, { sessions: [session] }); out.push(seen());
        await comes({ ...d, rev: 60, kind: 'permission', question: 'ls', about: { what: 'run' } }, { sessions: [{ ...session, rev: 60 }] }); out.push(seen());
    """)
    assert got[0][:3] == [False, False, "Thinking…"] and got[0][3].endswith("lead: waits for you, and at work")
    assert got[1] == [False, False, "Waits for you", "lead: waits for you"]
