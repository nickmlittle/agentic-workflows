"""On the page: several pieces of work in one question, and work that began on the owner's words and not on a press.

The real page runs in Node with the stand-ins of `test_page_copy`.
"""


import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES, entry, js
from test_page_work import AGENTS, AGREED, attempt, question, r

from ae.rules import workflow
from test_page_work import work

SETUP = r"""
if (at) location.hash = at;
const bare = (one) => ({ ...one.task, project: 'p', rev });
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'lead', rev: 1, project: 'p', seen: 99 }], tasks: ones.map(bare), decisions: ones.flatMap((one) => one.decisions) });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits, ...rest } = ones.find((one) => path.includes(`id=${one.task.id}`)); return { work: { task: { ...task, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.files = () => ({ files: [], problem: '' });
const $$ = (id) => document.getElementById(id);
const jobs = () => $$('tree').querySelectorAll('.job'), said = () => jobs().map((one) => ['.title', '.step1'].map((part) => one.querySelector(part).textContent));
"""
def one(id, title, now="build", tries=(), decisions=(), **task):
    this = work(now, tries, decisions=[{**each, "id": f"{id}-{each['id']}", "task": id, "project": "p"} for each in decisions], **task)
    this["task"].update(id=id, title=title, made=f"2026-03-01T10:0{id[-1]}:00Z")
    return this


pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

YES = {"yes": {"entry": "e1", "words": "Here are three\nsmall things, do them all", "said": "2026-03-01T10:00:00Z"}}


def asked(id, title, state="open", choices=None, outcome=None, ticket="31"):
    """A piece of work with the question whether to start it."""
    about = {"title": title, "ticket": ticket, "agreed": AGREED, "agents": AGENTS, "workflow": workflow.plan(AGENTS)}
    its = {**question("work", state, choices, **about), "outcome": outcome or {}, "pick": [], "many": False, "why": "",
           "answered": "2026-03-01T10:21:00Z" if choices else None}
    began = state == "answered" and choices == ["yes"]
    return one(id, title, decisions=[its], ticket=ticket, tries=[attempt("build", state="going")] if began else (),
               **({} if began else {"state": "proposed", "base": ""}))


def three(**more):
    return [asked(f"t{number}", title, outcome={"together": "g"}, ticket=str(number), **more)
            for number, title in enumerate(("A bell", "A lamp", "A mat"), 1)]


TOLD = """
const sent = [], plain = globalThis.fetch;
globalThis.fetch = async (path, { body } = {}) => { if (!body) return plain(path); const given = JSON.parse(body), name = path.split('/').at(-1); sent.push([name, given]); const said = posts[name]?.(given) ?? {}; return { ok: true, status: 200, json: async () => said }; };
const posts = {};
posts.answer = (given) => { const work = ones.find((one) => one.decisions[0].id === given.decision), had = work.decisions[0];
  rev++; work.decisions[0] = { ...had, rev, state: 'answered', choices: given.choices, answered: '2026-03-01T10:30:00Z' }; return { decision: work.decisions[0] }; };
posts.hold = ({ task }) => { ones.find((one) => one.task.id === task).task.held = 'You stopped it.'; return {}; };
const posted = (name) => sent.filter(([each]) => each === name).map(([, given]) => given);
const buttons = (name) => $$('view').querySelectorAll('button').filter((one) => one.textContent === name);
"""


def seen(scenario, *works, at="", setup=TOLD):
    return page(scenario, setup=SETUP + setup, ones=list(works), at=at)


# The rules


def entries(*decisions):
    return [entry(place, "question", decision=one["id"]) for place, one in enumerate(decisions, 1)]


def items(*works):
    all = [one["decisions"][0] for one in works]
    return js("r.items(es, new Map(ds.map((d) => [d.id, d]))).map((it) => [it.decision.about.title, it.all?.length || 0])",
              es=entries(*all), ds=all)


def test_what_was_proposed_together_is_one_question_while_two_of_it_are_open():
    works = three()
    assert items(*works) == [["A bell", 3]]
    works[0] = asked("t1", "A bell", "answered", ["yes"], {"together": "g"}, "1")
    assert items(*works) == [["A bell", 0], ["A lamp", 2]]
    works[1] = asked("t2", "A lamp", "answered", ["no"], {"together": "g"}, "2")
    assert items(*works) == [["A bell", 0], ["A lamp", 0], ["A mat", 0]]


def test_what_was_not_proposed_together_stays_apart():
    assert items(asked("t1", "A bell"), asked("t2", "A lamp"), asked("t3", "A mat", outcome={"together": "h"})) == [
        ["A bell", 0], ["A lamp", 0], ["A mat", 0]]


def test_the_owners_words_are_in_one_line_and_not_said_to_be_a_press():
    began = asked("t1", "A bell", "answered", ["yes"], YES)
    said = "on your: “Here are three small things, do them all”"
    assert js("r.onYour(d)", d=began["decisions"][0]) == said
    assert r("w.result(d, null)", d=began["decisions"][0]) == f"Started {said}"
    long = {"yes": {**YES["yes"], "words": "a" * 500}}
    assert len(js("r.onYour({ outcome: o })", o=long)) < 200
    assert js("[r.onYour({ outcome: {} }), r.onYour(undefined)]") == ["", ""]


# The page


def test_one_alert_for_the_one_question():
    works = three()
    found = js(f"""await (async () => {{ const a = await import({RULES.with_name('alert-rules.js').as_uri()!r});
        return a.happened({{ projects: new Map([['p', {{ name: 'shop' }}]]), conversations: new Map([['lead', {{ id: 'lead', project: 'p' }}]]), sessions: new Map(),
          decisions: new Map(ds.map((d) => [d.id, d])), works: new Map(), entriesOf: () => [], taskOf: (d) => d.task, roleOf: () => '' }}).map((one) => [one.what, one.key]); }})()""",
               ds=[each["decisions"][0] for each in works])
    assert found == [["Build 3 things? They need your yes.", "work-t1"]]


def test_tickets_made_on_their_message_are_no_answer_of_theirs_that_the_lead_replies_to():
    """Or the same reply would be an alert twice: once for the message, and once for the tickets."""
    its = {"id": "d", "kind": "tickets", "state": "answered", "choices": ["1"], "outcome": YES, "conversation": "lead",
           "answered": "2026-03-01T10:00:05Z", "asked": "2026-03-01T10:00:05Z", "about": {"changes": []}}
    said = [{**entry(1, "message", by="owner", text="Do it", state="done"), "made": "2026-03-01T10:00:00Z", "rev": 1},
            {**entry(2, "message", by="lead", text="Started", state="done"), "made": "2026-03-01T10:00:09Z", "rev": 2}]
    found = js(f"""await (async () => {{ const a = await import({RULES.with_name('alert-rules.js').as_uri()!r});
        return a.happened({{ projects: new Map([['p', {{ name: 'shop' }}]]), conversations: new Map([['lead', {{ id: 'lead', project: 'p' }}]]),
          sessions: new Map([['s', {{ conversation: 'lead', state: 'ready' }}]]), decisions: new Map([['d', d]]), works: new Map(), entriesOf: () => es,
          taskOf: () => '', roleOf: () => '' }}).map((one) => one.id); }})()""", d=its, es=said)
    assert found == [f"said {said[0]['id']}"]


SAYS = [{"id": "yes", "label": "Yes, start it", "detail": "It starts once it's its turn."}, {"id": "change", "label": "Change something first"},
        {"id": "no", "label": "No", "detail": "Nothing is started, and the ticket stays as it is."}]
