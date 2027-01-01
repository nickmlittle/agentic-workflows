"""What the page says of a designer's work, in the words that were signed off. Its designs are in `test_page_designs.py`."""

import pytest
from test_page_copy import page
from test_page_rules import NODE
from test_page_work import SHA, TOOLS, attempt, question, r, saw

from ae.rules import going, workflow

SETUP = r"""
const later = () => new Date(Date.now() + 1000).toISOString(), before = '2026-03-01T10:00:00.000Z';
const notes = []; let hidden = false, focused = true, asked = 0;
globalThis.Notification = class { constructor(title, more) { Object.assign(this, { title, ...more }); notes.push(this); } close() { this.closed = true; } static permission = permission; static async requestPermission() { asked++; Notification.permission = says_; return says_; } };
Object.defineProperty(document, 'hidden', { get: () => hidden }); document.hasFocus = () => focused;
globalThis.window = { focus() { focused = true; hidden = false; } };
if (on) kept['ae-alerts'] = JSON.stringify({ on: true, kinds });
location.hash = '#lead';
const bare = (one) => ({ ...one.task, project: 'p', rev });
let ones = [], sessions = [], decisions = [];
const projects = [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }, { id: 'o', rev: 1, name: 'garden', folders: [], settings: '' }];
const conversations = [{ id: 'lead', rev: 1, project: 'p', seen: 99 }, { id: 'other', rev: 1, project: 'o', seen: 99 }];
answers.state = () => ({ ...none(), rev, problem: '', projects, conversations, sessions, tasks: ones.map(bare), decisions: [...decisions, ...ones.flatMap((one) => one.decisions)] });
answers.conversation = (path) => ({ entries: entries.filter((one) => path.includes(`id=${one.conversation}&`)), decisions: [], earlier: 0, more: false });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits, ...rest } = ones.find((one) => path.includes(`id=${one.task.id}`)); return { work: { task: { ...task, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.files = () => ({ files: [], problem: '' });
const $$ = (id) => document.getElementById(id);
const change = async (more) => { rev++; hears.then({ ...none(), rev, ...more }); await settle(); };
const has = async (one) => { ones = [...ones.filter((had) => had.task.id !== one.task.id), one]; await change({ tasks: [bare(one)], decisions: one.decisions.map((each) => ({ ...each, rev: rev + 1 })) }); };
const ask = (id, more = {}) => ({ id, rev: rev + 1, project: 'p', conversation: 'lead', kind: 'question', state: 'open', question: 'SECRET?', about: {}, options: [], pick: [], choices: null, words: '', asked: later(), answered: null, why: '', outcome: {}, ...more });
const asks = async (...all) => { decisions = [...decisions.filter((had) => !all.some((one) => one.id === had.id)), ...all]; await change({ decisions: all }); };
const talks = async (state, ...all) => { entries = [...entries.filter((had) => !all.some((one) => one.id === had.id)), ...all]; sessions = [{ id: 's', rev: rev + 1, conversation: 'lead', state, tool: 'claude' }]; await change({ sessions, entries: all }); };
const line = (place, by, more = {}) => ({ id: `e${place}`, conversation: 'lead', place, kind: 'message', by, text: 'SECRET', state: 'done', decision: null, session: 's', rev: rev + 1, data: {}, made: new Date(Date.now() + place).toISOString(), ...more });
const away = () => { hidden = true; focused = false; };
const told = () => notes.splice(0).map((one) => [one.title, one.body]);
const hit = async (el) => { el.onclick(); await settle(); };
"""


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
