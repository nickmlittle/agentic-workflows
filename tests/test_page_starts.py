"""On the page: several pieces of work in one question, and work that began on the owner's words and not on a press.

The real page runs in Node with the stand-ins of `test_page_copy`.
"""

import json

import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES, entry, js
from test_page_several import SETUP, one
from test_page_work import AGENTS, AGREED, attempt, question, r

from ae.rules import workflow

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


def test_a_number_answers_in_the_inbox_but_not_while_something_is_written():
    got = seen("""
        const heard = {}; document.addEventListener = (name, run) => { heard[name] = run; }; const clock = Date.now;
        const { deskKey } = await import(WORK), hit = (key, more = {}) => { let went = false; deskKey({ key, ...more, preventDefault() { went = true; } }); return went; }, ticked = () => $$('view').querySelectorAll('.opts button').filter((one) => one.textContent.includes('[x]')).length;
        Date.now = () => clock() + 5000; document.activeElement = document.body; out.push(ticked(), hit('1', { repeat: true })); await settle(); out.push(ticked(), hit('1')); await settle(); out.push(ticked());
        document.activeElement = $$('deskname'); Date.now = () => clock() + 7000; out.push(hit('1')); await settle(); out.push(ticked());
        const box = document.createElement('textarea'); $$('view').append(box); document.activeElement = box; Date.now = () => clock() + 9000; out.push(hit('2')); await settle(); out.push(ticked());
    """.replace("WORK", repr(RULES.with_name("work.js").as_uri())), *three(), at="#inbox")
    assert got == [3, True, 3, True, 2, True, 3, False, 3]  # from its title too


def test_all_of_them_start_with_one_press_and_what_is_not_ticked_is_left():
    [names, first, body, left] = seen("""
        const all = () => $$('list').querySelectorAll('.pickrow .name').map((one) => one.textContent);
        out.push(all());
        const row = (words) => $$('view').querySelectorAll('.opts button').find((one) => one.textContent.replace(/^\d\./, '').startsWith(words)), start = () => row('Start');
        out.push(start().textContent);
        const clock = Date.now; Date.now = () => clock() + 5000; // a question that only just came can't be answered yet
        row('[x] A lamp').onclick(); await settle();
        out.push(start().textContent);
        start().onclick(); await settle();
        out.push(posted('answer').map(({ decision, choices }) => [decision, choices]));
    """, *three(), at="#inbox")
    assert names == ["Start all 3 of these?"] and first == "4.Start all 3" and body == "4.Start 2, leave 1"
    assert left == [["t1-q-work-open", ["yes"]], ["t2-q-work-open", ["no"]], ["t3-q-work-open", ["yes"]]]


def test_what_they_should_know_before_a_yes_is_there_without_opening_anything():
    works = three()
    works[1]["decisions"][0]["about"]["agreed"] = {**AGREED, "know": "It costs money.", "checks": ""}
    [rows, whole] = seen("""
        out.push($$('view').querySelectorAll('.rest div').map((one) => one.textContent).filter((one) => one.startsWith('Worth knowing')));
        out.push($$('view').querySelector('.ask').querySelector('.body').childNodes.map((one) => one.textContent));
    """, *works, at="#inbox")
    assert rows == ["Worth knowing: It costs money."]
    assert any(one.startswith("This project has no checks") for one in whole)


def test_work_that_began_on_their_words_says_so_and_one_press_stops_it():
    [words, held] = seen("""
        out.push($$('view').textContent);
        buttons('Stop it')[0].onclick(); await settle();
        out.push(posted('hold'));
    """, asked("t1", "A bell", "answered", ["yes"], YES), at="#work/t1")
    assert "Started on your: “Here are three small things, do them all”" in words
    assert held == [{"task": "t1"}]


def test_work_that_they_pressed_for_says_nothing_of_that():
    [words] = seen("out.push($$('view').textContent);", asked("t1", "A bell", "answered", ["yes"]), at="#work/t1")
    assert "Build" in words and "Started on your" not in words and "Stop it" not in words


def test_one_alert_for_the_one_question():
    works = three()
    found = js(f"""await (async () => {{ const a = await import({RULES.with_name('alert-rules.js').as_uri()!r});
        return a.happened({{ projects: new Map([['p', {{ name: 'shop' }}]]), conversations: new Map([['lead', {{ id: 'lead', project: 'p' }}]]), sessions: new Map(),
          decisions: new Map(ds.map((d) => [d.id, d])), works: new Map(), entriesOf: () => [], taskOf: (d) => d.task, roleOf: () => '' }}).map((one) => [one.what, one.key]); }})()""",
               ds=[each["decisions"][0] for each in works])
    assert found == [["Build 3 things? They need your yes.", "work-t1"]]


def test_work_that_was_stopped_before_it_began_still_has_a_row_and_can_carry_on():
    stopped = asked("t1", "A bell", "answered", ["yes"], YES)
    stopped["task"].update(state="proposed", base="", held="You stopped it.")
    stopped.update(attempts=[], next={"do": "owner", "stage": None, "why": "You stopped it."})
    [line, carries] = seen("""
        out.push(said()); jobs()[0].onclick(); await settle();
        $$('astop').onclick(); await settle(); out.push(posted('carry_on'));
    """, stopped)
    assert line[0] == ["A bell", "Build, stopped by you"] and carries == [{"task": "t1"}]


def test_stop_is_in_the_talk_too_where_the_lead_started_it():
    begun = asked("t1", "A bell", "answered", ["yes"], YES)
    [words, held] = seen("""
        await says({ ...line, conversation: 'lead' });
        $$('tree').querySelector('.lead').onclick(); await settle();
        const stop = () => log.querySelectorAll('button').filter((one) => one.textContent === 'Stop it');
        out.push(log.textContent); stop()[0].onclick(); await settle(); out.push(posted('hold'));
    """, begun, setup=TOLD + f"const line = {json.dumps(entry(1, 'question', decision=begun['decisions'][0]['id']))};")
    assert "Started: A bell" in words and "On your: “Here are three small things" in words and "You approved" not in words
    assert held == [{"task": "t1"}]


def test_none_starts_while_one_that_is_ticked_has_nobody_to_build_it():
    gone = """answers.tools = () => ({ tools: [{ name: 'claude', label: 'Claude Code', there: true, install: '', not_held: '' },
        { name: 'codex', label: 'Codex', there: false, install: '', not_held: '' }] });"""
    [first] = seen("""
        const start = $$('view').querySelectorAll('.opts button')[3], clock = Date.now; Date.now = () => clock() + 5000;
        start.onclick(); await settle(); out.push([start.textContent, start.attrs['aria-disabled'], posted('answer').length]);
    """, *three(), at="#inbox", setup=TOLD + gone)
    assert first == ["4.Choose who reviews first", "true", 0]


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


def test_before_a_yes_to_work_it_says_what_a_yes_starts_and_what_not_now_means():
    its = asked("t1", "A bell")
    its["decisions"][0]["options"] = SAYS
    [rows] = seen("out.push($$('view').querySelectorAll('.opts button').map((one) => one.textContent));", its, at="#inbox")
    assert "Approve it" in rows[0] and SAYS[0]["detail"] in rows[0]
    assert "Not now" in rows[1] and SAYS[2]["detail"] in rows[1]


def test_none_of_several_says_what_that_means():
    [rows] = seen("out.push($$('view').querySelectorAll('.opts button').map((one) => one.textContent));", *three(), at="#inbox")
    (none,) = [one for one in rows if "None of them" in one]
    assert "Nothing is started, and the tickets stay as they are." in none
