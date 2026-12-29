"""What the page says of a designer's work, in the words that were signed off. Its designs are in `test_page_designs.py`."""

import pytest
from test_page_alerts import SETUP
from test_page_copy import page
from test_page_rules import NODE
from test_page_work import SHA, TOOLS, attempt, question, r, saw

from ae.rules import going, workflow

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def drawing(count=3, state="going", attempts=(), evidence=(), decisions=(), ticket="", **task):
    (plan,) = workflow.design_plan({"tool": "claude", "model": "big", "effort": "high"})
    done = state == "done"
    stages = [{"id": "design", "name": "design", "plan": plan, "why": "", "skipped_by": None, "sha": SHA if done else None,
               "state": "done" if done else "going" if attempts else "waiting", "began": "2026-03-01T10:00:00Z" if attempts else None,
               "ended": "2026-03-01T10:14:00Z" if done else None}]
    return {"task": {"id": "t", "conversation": "lead", "project": "p", "rev": 1, "ticket": ticket, "title": "The list", "state": state, "workflow": [plan],
                     "agreed": {"what": "How it looks.", "count": count, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main",
                                "lands": "laptop", "folder": "docs/drawings/the-list"},
                     "base": SHA, "branch": "design-the-list", "worktree": "/w/x", "held": "", "tidied": "yes" if done else "", "turn": None,
                     "made": "2026-03-01T09:00:00Z", "ended": "2026-03-01T10:20:00Z" if done else None, "ticket_is": "", "version": 1, **task},
            "stages": stages, "attempts": list(attempts), "evidence": list(evidence), "findings": [], "decisions": list(decisions),
            "next": {"do": "running", "stage": "design", "why": ""}, "waits": "", "switch": None, "network": False, "rips": False, "checking": None,
            "last_checks": None, "landing": None, "doing": "", "worker_conversations": []}


def draws(state="going", **more):
    return attempt("design", state=state, **{"role": "designer", "tool": "claude", **more})


AT_IT = drawing(attempts=[draws()])
DONE = drawing(state="done", attempts=[draws("finished", said={"summary": "Three ways."})], evidence=[saw("look", "design")])
HELD = question("held", why="It failed 3 times: There's more in its folder.", version=1)


def line(this, **more):
    return r("w.line(this_, {...more, clock: () => '10:41'})", this_=this, more=more)


@pytest.mark.parametrize("count, words", [(1, "A designer makes one to try"), (3, "A designer makes three to try")])
def test_a_designer_at_work_says_how_many_it_makes(count, words):
    """Also where work is off, as nothing is built."""
    assert line(drawing(count, attempts=[draws()]))["words"] == f"{words}, since 10:41"
    assert line(drawing(count))["words"] == words  # nobody began yet


def test_once_they_are_there_only_the_talk_has_them():
    assert line(DONE) is None and line(drawing(state="dropped")) is None
    assert r("w.stands(this_, this_.stages[0]).words", this_=DONE) == "Three to try, in the talk"


def test_how_it_stands_when_it_does_not_go_on():
    assert line(AT_IT, down=True)["words"] == "Stopped, as ae isn't running"
    assert line(drawing(attempts=[draws("stopped")], held=going.STOPPED_BY_OWNER))["words"] == "The designer, stopped by you"
    waits = drawing(turn={"for": "place", "words": "It waits its turn, after The gate."})
    assert line(waits)["words"] == "Waits its turn, after The gate"
    limit = drawing(attempts=[draws("failed", how="limit")])
    assert line(limit, question=HELD, until="18:00")["words"] == "The designer waits until 18:00"


def test_it_has_one_step_and_no_tests_review_or_merge():
    assert r("w.stepsOf(this_).map((all) => all.map((one) => [one.kind, one.name, one.how]))", this_=AT_IT) == [[["agent", "Design", "going"]]]


def test_what_ae_saw_is_only_that_it_drew_and_did_nothing_else():
    said = r("w.checked(this_, this_.stages[0]).map((one) => [one.mark, one.text])", this_=DONE)
    assert said == [["✓", "It wrote its drawings and nothing else"], ["✓", "They're in commit a41c0de, on a branch of their own"]]
    more = drawing(attempts=[draws("finished")], evidence=[saw("look", "design", passed=False, why="It changed more: till.py.")])
    assert r("w.checked(this_, this_.stages[0]).map((one) => [one.mark, one.text])", this_=more) == [["!", "It changed more: till.py."]]


def test_a_designer_that_could_not_finish():
    options = [{"id": "again", "label": "Try once more"}, {"id": "use codex", "label": "Have Codex do it", "detail": "On this laptop."},
               {"id": "drop", "label": "Drop the idea", "detail": "Nothing was built."}]
    asks = r("w.heldAsks(held, this_, tools)", held={**HELD, "options": options}, this_=drawing(attempts=[draws("failed")]), tools=TOOLS)
    assert asks["head"] == "The designer couldn't finish" and asks["note"] == "Nothing is lost, and nothing was built."
    assert [one["label"] for one in asks["options"]] == ["Try once more", "Let Codex do it", "Drop the idea"]
    assert "till" not in asks["head"] and asks["text"] == HELD["about"]["why"] and asks["options"][1]["detail"] == "On this laptop."
    assert r("w.result(held, this_)", held={**HELD, "state": "answered", "choices": ["drop"]}, this_=AT_IT) == "You dropped the idea. Nothing was built."


def seen(this, does="", **given):
    return page("""
        await has(this_); await hit($$('tree').querySelector('.job')); await hit($$('awhole'));
        """ + does + """
        out.push({ view: $$('view').textContent, head: $$('deskof').textContent + '|' + $$('deskstate').textContent, agreed: $$('agreed').textContent });
    """, setup=SETUP, on=True, kinds={}, permission="granted", says_="granted", this_=this, **given)[0]


def test_the_owner_looks_in_and_sees_what_was_asked_and_can_stop_it():
    told = seen(AT_IT, "$$('agreed').onclick(); await settle();")
    assert told["head"] == "shop|designer: working" and told["agreed"] == "What was asked"
    for words in ("The lead asked for this. It needs no yes from you, as nothing is built.", "How it looks.", "can't use the network", "design-the-list"):
        assert words in told["view"], words
    assert "Ticket" not in told["view"] and "approved" not in told["view"] and "undefined" not in told["view"]


def test_designs_that_are_done_are_never_told_as_merged():
    out = page("""
        await has(at_it); away(); await has(done); await passes(3000); out.push(...told());
    """, setup=SETUP, on=True, kinds={}, permission="granted", says_="granted", at_it=AT_IT, done={**DONE, "task": {**DONE["task"], "ended": "2999-01-01T10:00:00.000Z"}})
    assert out == []


def test_a_stuck_designer_is_told_as_one():
    out = page("await has(at_it); away(); await has(stuck); await passes(3000); out.push(...told());", setup=SETUP, on=True, kinds={}, permission="granted", says_="granted",
               at_it=AT_IT, stuck=drawing(attempts=[draws("failed")], decisions=[{**HELD, "project": "p", "asked": "2999-01-01T10:00:00.000Z"}]))
    assert out == [["shop", "The designer of “The list” couldn't finish, and needs you."]]
