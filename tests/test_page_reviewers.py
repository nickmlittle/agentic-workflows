"""A review that waits, or that the other tool took on, on the real page (ticket 327)."""

import json
import subprocess

import pytest
from test_page_copy import BROWSER
from test_page_new import SETUP
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE
from test_page_stages import screen
from test_page_steps import reading
from test_page_work import attempt, work

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

RISKY = "This work is risky, so it waits for Codex. Its usage limit is reached until 16:00. It goes on by itself at 16:00."
WAITS = {"waits": True, "step": "waits until 16:00", "line": RISKY, "row": "First review · waits for Codex until 16:00",
         "other": "claude", "ticket": "", "stage": "s2", "tries": 1}
MOVED = {"waits": False, "step": "Claude is reading it, not Codex", "other": "", "ticket": "",
         "line": "Codex is out of usage until 16:00, so a new Claude Code is reading it. It didn't build this.",
         "row": "First review · Claude, as Codex is out"}


def waiting(**review):
    """The first review hasn't begun, as whoever reviews is out of usage."""
    return {**work("first review", [attempt("build")]), "review": {**WAITS, **review}}


PARTS = """
const said = () => view.textContent, buttons = () => view.querySelectorAll('button').map((one) => one.textContent);
const sent = [], plain = globalThis.fetch;
let met = 0; // how often the review has ended at a limit since, once that's more than it had
const served = async (path) => { const got = await plain(path); if (!met) return got; const data = await got.json(); if (data?.review) data.review.tries = met; return { ...got, json: async () => data }; };
globalThis.fetch = async (path, { body } = {}) => { if (!body) return served(path); sent.push([path.split('/').at(-1), JSON.parse(body)]); return { ok: true, status: 200, json: async () => ({}) }; };
const posted = (name) => sent.filter(([each]) => each === name).map(([, given]) => given);
"""


def test_a_review_that_waits_says_why_and_offers_to_try_now_or_hand_it_over():
    """Risky work waits: the step says until when, the chat says why, with "Try now" and "Have Claude review this
    one"."""
    got = screen(PARTS + """
        out.push([under('first review'), said().includes(WHY), buttons().filter((one) => /Try|Have/.test(one))]);
    """.replace("WHY", repr(RISKY)), waiting())
    assert got == [["waits until 16:00", True, ["Try now", "Have Claude review this one"]]]


def test_both_out_offers_only_to_try_now():
    """Both out: there is nobody to hand it to."""
    got = screen(PARTS + "out.push(buttons().filter((one) => /Try|Have/.test(one)));", waiting(other=""))
    assert got == [["Try now"]]


def test_try_now_says_that_there_is_still_no_usage_and_the_other_button_names_the_tool():
    """"Tried just now: still no usage, until 16:00." """
    got = screen(PARTS + """
        const hit = async (name) => { view.querySelectorAll('button').find((one) => one.textContent === name).onclick(); await settle(); };
        await hit('Try now'); out.push([posted('try_now'), said().includes('Tried just now')]);
        met = 2; await goesOn(0); out.push(said().includes('Tried just now: still no usage, until 16:00.'));
        await passes(1600); await hit('Have Claude review this one'); out.push(posted('review_with'));
    """, waiting(until="16:00"))
    assert got == [[[{"task": "t"}], False], True, [{"task": "t", "tool": "claude", "stage": "s2"}]]


def test_the_other_tool_reading_it_is_said_in_the_step_and_the_chat_with_nothing_to_press():
    """Everyday work moved: "Claude is reading it, not Codex"."""
    got = screen(PARTS + """
        out.push([under('first review'), said().includes('a new Claude Code is reading it'), buttons().filter((one) => /Try|Have/.test(one))]);
    """, {**reading(), "review": MOVED})
    assert got == [["Claude is reading it, not Codex", True, []]]


def test_a_review_that_is_done_says_who_did_it_and_who_did_not():
    """Once done, the step says "by Claude, not Codex"."""
    done = work("tests after build", [attempt("build"), attempt("first review", tool="claude")])
    done["stages"][1]["plan"] = {**done["stages"][1]["plan"], "tool": "claude", "by": {"of": "codex", "why": "limit"}}
    got = screen("out.push(under('first review'));", done)
    assert got == [("by Claude, not Codex")]


# The front page, where the chat of the builder's work says the same and has the same two buttons.

def front(scenario, given):
    """The builder's chat on the front page, over `given` as the work that ae tells of."""
    conversation = {"id": "c1", "rev": 1, "project": "p", "seen": 99, "attempt": "build-1", "made": "1", "stream": None,
                    "away": None, "title": ""}
    before = f"""
const WORK = {json.dumps(given)};
answers.state = () => ({{ ...none(), rev, problem: '', projects: [{{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }}],
  conversations: [{json.dumps(conversation)}], tasks: [{{ ...WORK.task, rev: 1, project: 'p' }}],
  attempts: [{{ ...WORK.attempts[0], rev: 1, task: 't', conversation: 'c1' }}] }});
const Element = Object.getPrototypeOf(document.getElementById('chat')); // the stand-in's classList can't be asked
Object.defineProperty(Element, 'classList', {{ get: () => ({{ toggle() {{}}, add() {{}}, remove() {{}}, contains: () => false }}) }});
answers.work = () => WORK;
answers.conversation = () => ({{ entries: [], decisions: [], earlier: 0, more: false }});
"""
    helpers = """
const chat = () => document.getElementById('chat');
const said = () => chat().textContent, below = () => chat().querySelectorAll('button').map((one) => one.textContent).filter((one) => /Try|Have/.test(one));
const hit = async (name) => { chat().querySelectorAll('button').find((one) => one.textContent === name).onclick(); await settle(); };
const sent = (name) => posted.filter(([each]) => each === name).map(([, body]) => body);
"""
    code = (f"{BROWSER}const stored = {{}}, at = '#chat/c1', phone = false;\n{SETUP}{before}{helpers}const out = [];\n"
            f"await import({(NEW / 'page.js').as_uri()!r}); await settle();\n{scenario}\n"
            "process.stdout.write(JSON.stringify(out)); process.exit(0);")
    ran = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                         encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert ran.returncode == 0 and ran.stdout, ran.stderr
    return json.loads(ran.stdout)


def test_the_front_pages_chat_says_why_a_review_waits_with_both_buttons():
    got, = front(f"out.push([said().includes({RISKY!r}), below()]);", waiting())
    assert got == [True, ["Try now", "Have Claude review this one"]]


def test_the_front_page_offers_only_to_try_now_while_both_are_out():
    assert front("out.push(below());", waiting(other="")) == [["Try now"]]


def test_the_front_pages_buttons_try_again_or_hand_the_review_over():
    got = front("""
        await hit('Try now');
        out.push(sent('try_now'), said().includes('Tried just now'));
        WORK.review.tries = 2; await hit('Try now');
        out.push(said().includes('Tried just now: still no usage, until 16:00.'));
        await hit('Have Claude review this one');
        out.push(sent('review_with'));
    """, waiting())
    assert got == [[{"task": "t"}], False, True, [{"task": "t", "tool": "claude", "stage": "s2"}]]


def test_the_front_page_says_why_another_tool_reviews_and_has_no_button():
    got, = front(f"out.push([said().includes({MOVED['line']!r}), below()]);", {**reading(), "review": MOVED})
    assert got == [True, []]


def test_the_front_pages_chat_of_finished_work_says_nothing_of_a_review_that_waited():
    done = waiting()
    done["task"]["state"] = "dropped"
    assert front(f"out.push(said().includes({RISKY!r}));", done) == [False]
