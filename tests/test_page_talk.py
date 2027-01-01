"""The talk with a lead as Claude Code shows one: what the lead says and does, and a question with its numbered answers.

The page runs in Node with the stand-ins of `test_page_copy`. How it looks can't be seen here: for that, open it with
`scripts/try_page.py`.
"""

import pytest
from test_page_commands import OPEN, play
from test_page_rules import NODE, entry, js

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


# A yes by accident


# 1. and 4. What the lead does


LONG = "\n".join(f"line {n}" for n in range(1, 10))
STEPS = [entry(1, "message", "owner", "How many?"), entry(2, "activity", "lead", "a.md", what="read"), entry(3, "activity", "lead", "b.md", what="read", output=LONG),
         entry(4, "activity", "lead", "cut orders.csv", what="run", output=LONG), entry(5, "activity", "lead", "npm test", state="failed", what="run", output="Error: it stopped with 1\n<i>2</i> failed"),
         entry(6, "message", "lead", "**Two** fail, and I go on.")]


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
