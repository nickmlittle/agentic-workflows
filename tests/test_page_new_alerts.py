"""The browser's alerts with only the new screens open (ticket 362): turned on and off in Settings, told of what
changes, and a press goes to what it is about. What's told and in which words is `test_page_alerts`'s. The settings
words are those of `docs/drawings/355-todays-rest/v2.html`."""

import json

import pytest
from test_page_new_settings import shows
from test_page_rules import NODE
from test_page_work import work
from test_page_work import attempt
from test_page_work import question

LATER = "2999-01-01T10:00:00.000Z"
def one(now, id="t1", title="A till", **more):
    this = work(now, **more)
    this["task"].update(id=id, title=title, conversation="lead", made=LATER, ended=LATER)
    for stage in this["stages"]:
        stage.update(id=f"{id}-{stage['id']}", began=LATER if stage["state"] == "done" else None, ended=LATER)
    for each in (*this["attempts"], *this["evidence"], *this["findings"]):
        each["stage"] = f"{id}-{each['stage']}"
    for each in this["decisions"]:
        each.update(id=f"{id}-{each['id']}", task=id, project="p", asked=LATER)
    return this
BUILDS = one("build", attempts=[attempt("build", state="going")])
READY = one("done", decisions=[question("merge", fits=True, sha="a" * 40, version=1)])
MERGED = one("over", state="done", tidied="yes")


pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

NOTES = r"""
const notes = []; let hidden = false, focused = true, asked_ = 0;
globalThis.Notification = class { constructor(title, more) { Object.assign(this, { title, ...more }); notes.push(this); } close() { this.closed = true; } static permission = given.state.how || 'default'; static async requestPermission() { asked_++; Notification.permission = given.state.then || 'granted'; return Notification.permission; } };
if (given.state.none) delete globalThis.Notification;
if (given.state.on) kept['ae-alerts'] = JSON.stringify({ on: true, kinds: {} });
Object.defineProperty(document, 'hidden', { get: () => hidden }); document.hasFocus = () => focused;
globalThis.window = { focus() { focused = true; hidden = false; } };
const later = () => new Date(Date.now() + 5000).toISOString();
let works_ = [], sessions_ = [], decisions_ = [], entries_ = [];
const conversations = [{ id: 'lead', rev: 1, project: 'p', seen: 99 }];
const bare = (one) => ({ ...one.task, project: 'p', rev });
if (given.state.asked) entries_ = [{ id: 'e1', rev: 1, conversation: 'lead', place: 1, kind: 'message', by: 'owner', text: 'SECRET', state: 'done', data: {}, made: '2026-03-01T10:00:00.000Z' }];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: 'shop' }], conversations, sessions: sessions_,
  tasks: works_.map(bare), decisions: [...decisions_, ...works_.flatMap((one) => one.decisions)], attempts: works_.flatMap((one) => one.attempts) });
answers.now = () => ({ at: 'then', waits: [], planned: [], pressed: [], settled: [], projects: [], done: [], decided: [], opens: {}, running: 0, stopped: false });
answers.conversation = () => ({ entries: entries_, decisions: [], earlier: 0, more: false, of: {} });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits } = works_.find((one) => path.includes(`id=${one.task.id}`));
  return { work: { task: { ...task, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [] }; };
const change = async (more) => { rev++; hears.then({ ...none(), rev, ...more }); await settle(); };
const has = async (one) => { works_ = [...works_.filter((had) => had.task.id !== one.task.id), one]; await change({ tasks: [bare(one)], decisions: one.decisions.map((each) => ({ ...each, rev: rev + 1 })), attempts: one.attempts }); };
const away = () => { hidden = true; focused = false; };
const told = () => notes.splice(0).map((one) => [one.title, one.body]);
const text = () => view().textContent + el('side').textContent;
const hits = async (words) => { const one = view().querySelectorAll('button').find((each) => each.textContent === words); if (!one) throw new Error(`no ${words} in ${view().textContent}`); await one.onclick({}); await settle(); };
const tick = async (id) => { view().querySelector(`[data-f="alert${id}"]`).onchange(); await settle(); };
"""


def alerts(scenario, at="#settings", **state):
    return shows(scenario, at=at, state=state, before=NOTES)


def test_they_are_turned_on_and_off_in_settings_and_each_kind_by_itself():
    off, on, first, kinds, kept_, after = alerts("""
        out.push(text()); await hits('Turn them on'); out.push(text(), told());
        out.push(view().querySelectorAll('input').map((one) => one.getAttribute('data-f')).filter((f) => f?.startsWith('alert')));
        await tick('stages'); await tick('you'); out.push(JSON.parse(kept['ae-alerts']));
        await hits('Turn them off'); out.push(text());
    """)
    assert "Alerts are off" in off and "Your browser asks you to allow them." in off
    assert "Alerts are on" in on and "Saved at once, for this browser only." in on and "Each step that begins or ends" in on
    assert first == [["Alerts are on", "This is how one looks."]]
    assert "How one looks, from your computer:" in on
    assert kinds == ["alertyou", "alertmerge", "alertstuck", "alertmain", "alertsaid", "alertstages"]
    assert kept_ == {"on": True, "kinds": {"stages": True, "you": False}}
    assert "Alerts are off" in after and "Tell me when" not in after


@pytest.mark.parametrize("state", [{"how": "denied"}, {"how": "default", "then": "denied"}])
def test_when_the_browser_blocks_them_it_says_so_instead_of_doing_nothing(state):
    blocked, again, sent = alerts("""
        await hits('Turn them on'); out.push(text()); await hits('Check again'); out.push(text(), notes.length);
    """, **state)
    assert "Alerts are blocked" in blocked and "This browser keeps them from this page." in blocked and "alerts blocked" in blocked
    assert "Checked just now: this browser still blocks them." in again and sent == 0


def test_once_the_browser_allows_them_check_again_turns_them_on():
    after, = alerts("""
        Notification.permission = 'granted'; await hits('Check again'); out.push(text());
    """, how="denied", on=True)
    assert "Alerts are on" in after and "alerts blocked" not in after


def test_a_browser_without_them_says_so_and_offers_nothing():
    words, buttons = alerts("out.push(text(), view().querySelectorAll('button').map((one) => one.textContent));", none=True)
    assert "This browser can't show alerts for a page." in words and "Turn them on" not in buttons


@pytest.mark.parametrize("next_, says", [
    (READY, "“A till” is ready to merge. It needs your yes."), (MERGED, "“A till” is merged.")])
def test_with_only_the_new_screens_open_an_alert_arrives_and_a_press_goes_to_the_work(next_, says):
    got, at = alerts(f"""
        await has({json.dumps(BUILDS)}); away(); await passes(3000); told();
        await has({json.dumps(next_)}); await passes(3000);
        const note = notes[0]; out.push(told()); note.onclick(); await settle(); out.push(location.hash);
    """, at="#now", on=True, how="granted")
    assert got == [["shop", says]] and at == "#work/t1"


def test_a_question_of_the_lead_goes_to_its_chat():
    got, at = alerts("""
        away();
        const ask = { id: 'q', rev: rev + 1, project: 'p', conversation: 'lead', kind: 'question', state: 'open', question: 'SECRET?', about: {}, options: [], pick: [], choices: null, asked: later(), outcome: {} };
        decisions_ = [ask]; await change({ decisions: [ask] }); await passes(3000);
        const note = notes[0]; out.push(told()); note.onclick(); await settle(); out.push(location.hash);
    """, at="#now", on=True, how="granted")
    assert got == [["shop", "The lead has a question."]] and at == "#chat/lead"


def test_an_answer_of_the_lead_to_what_was_asked_before_the_page_was_opened():
    got, = alerts("""
        away(); const line = (place, by) => ({ id: `e${place}`, rev: rev + 1, conversation: 'lead', place, kind: 'message', by, text: 'SECRET', state: 'done', session: 's', data: {}, made: later() });
        sessions_ = [{ id: 's', rev: rev + 1, conversation: 'lead', state: 'ready', tool: 'claude' }];
        const answer = line(2, 'lead'); await change({ sessions: sessions_, entries: [answer] }); await passes(3000); out.push(told());
    """, at="#now", on=True, how="granted", asked=True)
    assert got == [["shop", "The lead has answered."]]


def test_nothing_is_told_while_they_are_off_or_looking_at_it():
    off, looking = alerts(f"""
        await has({json.dumps(BUILDS)}); away(); await has({json.dumps(READY)}); await passes(3000); out.push(told().length);
        window.focus(); await goes('#work/t1'); await has({json.dumps(MERGED)}); await passes(3000); out.push(told().length);
    """, at="#now", how="granted")
    assert (off, looking) == (0, 0)


# What the review found


def test_work_that_merged_while_ae_was_away_is_told_once_it_is_back():
    got, = alerts(f"""
        await has({json.dumps(BUILDS)}); away(); await passes(3000); told();
        const merged = {json.dumps(MERGED)}, state = answers.state;
        answers.state = () => {{ throw new Error('gone'); }}; await stops();
        works_ = [{{ ...merged, task: {{ ...merged.task, ended: later() }} }}]; answers.state = state; await passes(10000); await passes(3000); out.push(told());
    """, at="#now", on=True, how="granted")
    assert got == [["shop", "“A till” is merged."]]


def test_a_question_that_is_on_the_screen_in_the_chat_gives_no_alert():
    got, = alerts("""
        const ask = { id: 'q', rev: rev + 1, project: 'p', conversation: 'lead', kind: 'question', state: 'open', question: 'SECRET?', about: {}, options: [], pick: [], choices: null, asked: later(), outcome: {} };
        const card = document.createElement('div'); card.setAttribute('data-ask', 'q'); document.getElementById('chat').append(card);
        decisions_ = [ask]; await change({ decisions: [ask] }); await passes(3000); out.push(told());
    """, at="#chat/elsewhere", on=True, how="granted")
    assert got == []


def test_a_browser_that_cannot_make_one_is_not_said_to_have_them_on():
    words, told_ = alerts("""
        globalThis.Notification = class { static permission = 'default'; static async requestPermission() { this.permission = 'granted'; } constructor() { throw new TypeError('not for a page'); } };
        await press_(); out.push(text(), document.getElementById('tell').textContent);
    """.replace("press_()", "hits('Turn them on')"))
    assert "Alerts are blocked" in words and "alerts blocked" in words and told_ != "Alerts are on."


# A question of the lead of a project, as it comes up.
ASKS = """
const ask = (id, more = {}) => ({ id, rev: rev + 1, project: 'p', conversation: 'lead', kind: 'question', state: 'open', question: 'SECRET?', about: {}, options: [], pick: [], choices: null, asked: later(), outcome: {}, ...more });
const asks = async (...each) => { decisions_ = [...decisions_, ...each]; await change({ decisions: each }); };
"""


def test_several_at_once_are_one():
    got, = alerts(ASKS + "away(); await asks(ask('q')); await passes(1000); await asks(ask('r')); await passes(3000); out.push(told());",
                  at="#now", on=True, how="granted")
    assert len(got) == 1 and got[0][1].count("The lead has a question.") == 2


def test_what_another_page_told_or_showed_is_not_told_again():
    got, ids = alerts(ASKS + """
        away(); await asks(ask('q')); kept['ae-alerted'] = JSON.stringify(['asks q']); await passes(3000); const first = told();
        await asks(ask('n')); await passes(3000); out.push([...first, ...told()], JSON.parse(kept['ae-alerted']));
    """, at="#now", on=True, how="granted")
    assert got == [["shop", "The lead has a question."]] and ids == ["asks q", "asks n"]
