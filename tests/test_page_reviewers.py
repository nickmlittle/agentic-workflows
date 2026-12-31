"""A review that waits, or that the other tool took on, on the real page (ticket 327)."""

import pytest
from test_page_rules import NODE
from test_page_stages import screen
from test_page_steps import reading
from test_page_work import attempt, work

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

RISKY = "This work is risky, so it waits for Codex. Its usage limit is reached until 16:00. It goes on by itself at 16:00."
WAITS = {"waits": True, "step": "waits until 16:00", "line": RISKY, "row": "First review · waits for Codex until 16:00",
         "other": "claude", "ticket": ""}
MOVED = {"waits": False, "step": "Claude is reading it, not Codex", "other": "", "ticket": "",
         "line": "Codex is out of usage until 16:00, so a new Claude Code is reading it. It didn't build this.",
         "row": "First review · Claude, as Codex is out"}


def waiting(**review):
    """The first review hasn't begun, as whoever reviews is out of usage."""
    return {**work("first review", [attempt("build")]), "review": {**WAITS, **review}}


PARTS = """
const said = () => view.textContent, buttons = () => view.querySelectorAll('button').map((one) => one.textContent);
const sent = [], plain = globalThis.fetch;
globalThis.fetch = async (path, { body } = {}) => { if (!body) return plain(path); sent.push([path.split('/').at(-1), JSON.parse(body)]); return { ok: true, status: 200, json: async () => ({}) }; };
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
        await hit('Try now'); out.push([posted('try_now'), said().includes('Tried just now: still no usage, until 16:00.')]);
        await hit('Have Claude review this one'); out.push(posted('review_with'));
    """, waiting(until="16:00"))
    assert got == [[[{"task": "t"}], True], [{"task": "t", "tool": "claude"}]]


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
