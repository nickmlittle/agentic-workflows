"""The browser's alerts: what's told, in which words, where a press goes, and that nothing is told twice.

The rules run in Node, and so does the real page, with the stand-ins of `test_page_copy`. The browser's own alerts are a
stand-in too. For how it looks, open the page with `scripts/try_page.py`.
"""

import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES, js
from test_page_work import attempt, question, saw, work

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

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
STUCK = one("build", attempts=[attempt("build", state="failed")], decisions=[question("held", why="It failed 3 times.")])


def alerts(scenario, on=True, kinds=None, permission="granted", answers="granted", setup="", **given):
    return page(scenario, setup=SETUP + setup, on=on, kinds=kinds or {}, permission=permission, says_=answers, **given)


# What's told, with the page behind other windows


def test_work_that_is_ready_merged_or_stuck():
    ready, merged, stuck = alerts("""
        await has(builds); away(); await passes(3000); told();
        for (const next of all) { await has(next); await passes(3000); out.push(told()); }
    """, builds=BUILDS, all=[READY, MERGED, one("build", "t2", "A lamp", attempts=[attempt("build", state="failed")],
                                                decisions=[question("held", why="It failed 3 times.")])])
    assert ready == [["shop", "“A till” is ready to merge. It needs your yes."]]
    assert merged == [["shop", "“A till” is merged."]]
    assert stuck == [["shop", "“A lamp” failed several times, and needs you."]]


def test_a_question_of_the_lead_without_any_of_its_words():
    got = alerts("""
        away(); await asks(ask('q')); await passes(3000); out.push(told());
        await asks(ask('t', { kind: 'tickets', about: { name: 'SECRET', changes: [{ id: '1' }, { id: '2' }] } })); await passes(3000); out.push(told());
        await asks(ask('w', { kind: 'work', task: 't9', about: { title: 'A till', agreed: {} } })); await passes(3000); out.push(told());
        await asks(ask('r', { kind: 'permission', about: { what: 'run', detail: 'SECRET' } })); await passes(3000); out.push(told());
        await asks(ask('h', { kind: 'permission', about: { what: 'run', detail: 'SECRET', helper: 'SECRET' } })); await passes(3000); out.push(told());
    """)
    assert got == [[["shop", "The lead has a question."]], [["shop", "The lead proposes 2 ticket changes."]],
                   [["shop", "Build “A till”? It needs your yes."]], [["shop", "The lead asks whether it may do something."]],
                   [["shop", "A helper of the lead asks whether it may do something."]]]


def test_the_answer_of_the_lead_once_it_is_done_and_not_what_it_says_by_itself():
    got = alerts("""
        const tells = async () => { await passes(3000); out.push(told()); };
        away();
        await talks('working', line(1, 'owner'), line(2, 'lead')); await tells();
        await talks('ready'); await tells();
        await talks('working', line(3, 'lead')); await talks('ready'); await tells();
        await talks('working', line(4, 'owner'), line(5, 'lead')); await talks('ready'); await tells();
        await talks('ready', line(6, 'owner'), line(7, 'note', { kind: 'note', by: 'ae', data: { how: 'interrupted' } })); await tells();
        await talks('ready', line(8, 'owner'), line(9, 'note', { kind: 'note', by: 'ae', data: { how: 'failed' } })); await tells();
    """)
    answered = [["shop", "The lead has answered."]]
    assert got == [[], answered, [], answered, [], [["shop", "The lead stopped before it had answered."]]]


def test_a_lead_that_asks_has_not_also_answered():
    """And an old question that's still open keeps no answer back."""
    got = alerts("""
        away();
        await talks('working', line(1, 'owner'), line(2, 'lead')); await asks(ask('q')); await passes(3000);
        await talks('ready'); await passes(3000); out.push(told());
        await talks('working', line(5000, 'owner'), line(5001, 'lead')); await talks('ready'); await passes(3000); out.push(told());
    """)
    assert got == [[["shop", "The lead has a question."]], [["shop", "The lead has answered."]]]


def test_a_lead_that_can_not_answer():
    got = alerts("""
        away();
        await talks('ended', line(1, 'ae', { kind: 'note', session: null, data: { how: 'signed out' } })); await passes(3000);
        out.push(...told());
        await talks('ended', line(2, 'ae', { kind: 'note', session: null, data: { how: 'limit' } })); await passes(3000);
        out.push(...told());
    """)
    assert got == [["shop", "The lead can't answer: its AI tool is signed out."]]


def test_stages_only_if_they_are_switched_on():
    scenario = """
        await has(first); away(); await passes(3000); told();
        await has(then_); await passes(3000); out.push(...told());
    """
    first, then = BUILDS, one("first review", attempts=[attempt("build"), attempt("first review", state="going")])
    then["stages"][1]["began"] = LATER
    assert alerts(scenario, first=first, then_=then) == []
    assert alerts(scenario, kinds={"stages": True}, first=first, then_=then) == [
        ["shop: 3 things", "“A till”: build has begun.\n“A till”: build is done.\n“A till”: first review has begun."]]


def test_main_that_broke_has_a_switch_of_its_own():
    broken = one("done", decisions=[question("merge", fits=True, sha="a" * 40, version=1)])
    broken["decisions"][0]["question"] = "Merge it? main is broken: tests failed there on GitHub. So it doesn't merge by itself. ae looks again every 10 minutes."
    scenario = "away(); await has(broken); await passes(3000); out.push(...told());"
    assert alerts(scenario, broken=broken) == [["shop", "The tests on main broke. “A till” waits for you."]]
    assert alerts(scenario, kinds={"main": False}, broken=broken) == []
    broken["decisions"][0]["question"] = "Merge “Why main is broken: tests failed there on GitHub.”? It passed."
    assert alerts(scenario, broken=broken) == [["shop", "“A till” is ready to merge. It needs your yes."]]


def test_work_that_can_not_be_merged_is_stuck():
    clash = one("done", decisions=[question("merge", fits=False, sha="a" * 40, version=1)])
    scenario = "away(); await has(clash); await passes(3000); out.push(...told());"
    assert alerts(scenario, kinds={"merge": False}, clash=clash) == [["shop", "“A till” can't be merged as it is."]]
    assert alerts(scenario, kinds={"stuck": False}, clash=clash) == []


def test_an_answer_that_the_next_turn_follows_at_once():
    got = alerts("""
        away(); await talks('working', line(1, 'owner'), line(2, 'lead')); await talks('ready');
        await talks('working', line(3, 'lead', { state: 'going' })); await passes(3000); out.push(told());
        await talks('ready', line(4, 'owner'), line(5, 'lead'), line(6, 'owner', { state: 'waiting' })); await passes(3000); out.push(told());
    """)
    assert got == [[["shop", "The lead has answered."]]] * 2


def test_an_old_answer_that_is_only_loaded_now():
    assert alerts("""
        away(); await talks('ready', line(1, 'owner', { rev: 1 }), line(2, 'lead', { rev: 1 })); await passes(3000); out.push(...told());
    """) == []


def test_choices_that_were_kept_wrong():
    assert alerts("await hit($$('alerts')); out.push($$('alerting').querySelectorAll('input').length);",
                  setup="kept['ae-alerts'] = JSON.stringify({ on: true, kinds: null });") == [6]


# Never twice, and never what's old


def test_nothing_that_was_there_when_the_page_was_opened():
    got = alerts("""
        away(); await passes(3000); await change({}); await passes(3000); out.push(...told());
        await asks({ ...ask('old'), asked: before }); await passes(3000); out.push(...told());
    """, setup="ones = [ready]; decisions = [ask('q')];", ready=READY)
    assert got == []


def test_once_also_after_ae_was_away_with_what_happened_meanwhile():
    got = alerts("""
        away(); await asks(ask('q')); await passes(3000); out.push(told());
        await stops(); decisions.push(ask('new')); await passes(1600); await passes(3000); out.push(told());
        await change({}); await passes(3000); out.push(told());
    """)
    assert got == [[["shop", "The lead has a question."]]] * 2 + [[]]


def test_what_comes_just_before_ae_is_away_is_told_once_it_is_back():
    got = alerts("""
        away(); await asks(ask('q')); await stops();
        let back; const state = answers.state; answers.state = () => new Promise((then) => { back = () => then(state()); });
        await passes(5000); out.push(told()); back(); await settle(); await passes(3000); out.push(told());
    """)
    assert got == [[], [["shop", "The lead has a question."]]]


def test_what_another_page_told_or_showed_is_not_told_again():
    got = alerts("""
        away(); await asks(ask('q')); kept['ae-alerted'] = JSON.stringify(['asks q']); await passes(3000); out.push(...told());
        await asks(ask('n')); await passes(3000); out.push(...told(), JSON.parse(kept['ae-alerted']));
    """)
    assert got == [["shop", "The lead has a question."], ["asks q", "asks n"]]


def test_what_is_answered_by_then_is_not_told():
    assert alerts("""
        away(); const one = ask('q'); await asks(one); await passes(1000);
        await asks({ ...one, rev: rev + 1, state: 'answered', choices: [], answered: later() }); await passes(3000); out.push(...told());
    """) == []


def test_checks_that_failed_the_same_way_when_tried_again():
    got = alerts("""
        away(); const tried = (how) => ask('s', { kind: 'switch', state: 'answered', choices: ['yes'], answered: later(), about: { repo: 'shop', checks: 'x', ends: [] }, outcome: { try: how } });
        const first = { state: 'failed', why: 'No', at: later() }, next = { ...first, at: new Date(Date.now() + 5000).toISOString() };
        for (const how of [first, first, { state: 'going' }, next]) { await asks(tried(how)); await passes(3000); out.push(told()); }
        await asks(tried({ ...first, at: new Date(Date.now() + 9000).toISOString() })); await passes(3000); out.push(told()); // it was tried again, unseen here
    """)
    failed = [["shop", "The project's checks failed when ae tried them. No new work can begin."]]
    assert got == [failed, [], [], failed, failed]


# Several at once, and what's in front of the owner


def test_several_at_once_are_one():
    [[title, body]], here = alerts("""
        away(); await has(ready); await asks(ask('q')); await passes(1000);
        await asks(ask('g', { project: 'o', conversation: 'other' })); await passes(3000);
        const one = notes[0]; out.push(told()); one.onclick(); await settle(); out.push($$('app').dataset.view);
    """, ready=READY)
    assert title == "3 things in 2 projects"
    assert body.split("\n") == ["shop: “A till” is ready to merge. It needs your yes.", "shop: The lead has a question.",
                                "garden: The lead has a question."]
    assert here == "inbox"


def test_not_what_they_are_looking_at_but_all_else():
    got = alerts("""
        await asks(ask('q')); await passes(3000); out.push(told(), JSON.parse(kept['ae-alerted']));
        await asks(ask('g', { project: 'o', conversation: 'other' })); await passes(3000); out.push(told());
        focused = false; await asks(ask('n')); await passes(3000); out.push(told());
    """)
    assert got == [[], ["asks q"], [["garden", "The lead has a question."]], [["shop", "The lead has a question."]]]


def test_nothing_is_told_of_the_work_that_is_open_beside_the_talk():
    got = alerts("""
        await has(builds); await passes(3000); told();
        await hit($$('tree').querySelector('.job')); out.push($$('app').dataset.view); await has(ready); await passes(3000); out.push(told());
        await hit($$('aclose')); await has(stuck); await passes(3000); out.push(told());
    """, builds=BUILDS, ready=READY, stuck=one("build", "t2", "A lamp", attempts=[attempt("build", state="failed")],
                                              decisions=[question("held", why="It failed 3 times.")]))
    assert got == ["beside", [], [["shop", "“A lamp” failed several times, and needs you."]]]


def test_what_they_open_before_it_is_told():
    """Then it counts as told in the other pages too."""
    got = alerts("""
        await asks(ask('g', { project: 'o', conversation: 'other' })); out.push(kept['ae-alerted'] ?? null);
        $$('tree').querySelectorAll('.lead').at(-1).onclick(); await settle(); out.push(JSON.parse(kept['ae-alerted'] ?? '[]'));
        await passes(3000); out.push(told());
    """)
    assert got == [None, ["asks g"], []]


def test_a_press_on_a_stage_goes_to_that_stage():
    first = one("build", attempts=[attempt("build", state="going")])
    first["stages"][0]["began"] = LATER
    got = alerts("""
        const seen = []; history.pushState = (_, __, to) => { seen.push(to); };
        await has(first); away(); await passes(3000); notes.length = 0;
        await has(then_); await passes(3000); notes[0].onclick(); await settle(); out.push(notes[0].body, seen.at(-1));
    """, kinds={"stages": True}, first=first,
                 then_=one("first review", attempts=[attempt("build")]))
    assert got == ["“A till”: build is done.", "#work/t1/build"]


def test_a_press_goes_there():
    got = alerts("""
        const pressed = async () => { notes.at(-1).onclick(); await settle(); return [$$('app').dataset.view, location.hash, notes.at(-1).closed, focused]; };
        const seen = []; history.pushState = (_, __, to) => { seen.push(to); };
        away(); await asks(ask('g', { project: 'o', conversation: 'other' })); await passes(3000);
        notes.at(-1).onclick(); await settle(); out.push([$$('name').textContent, seen.at(-1), notes.at(-1).closed, focused]);
        away(); await has(ready); await passes(3000);
        notes.at(-1).onclick(); await settle(); out.push([$$('deskname').textContent, seen.at(-1), notes.at(-1).closed, focused]);
    """, ready=READY)
    assert got == [["garden", "#other", True, True], ["A till", "#work/t1", True, True]]


# Turning them on


def test_one_press_turns_them_on_and_shows_one():
    got = alerts("""
        const button = () => $$('alerts').textContent;
        away(); await asks(ask('q')); await passes(3000); out.push(button(), told());
        await hit($$('alerts')); out.push(button(), asked, told(), JSON.parse(kept['ae-alerts']).on);
        await passes(3000); out.push(told());
        await asks(ask('n')); await passes(3000); out.push(told());
        await hit($$('alerting').querySelector('[data-f="alertsoff"]')); out.push(button());
        await asks(ask('m')); await passes(3000); out.push(told());
    """, on=False, permission="default")
    assert got == ["alerts: off", [], "alerts: on", 1, [["Alerts are on", "This is how one looks."]], True, [],
                   [["shop", "The lead has a question."]], "alerts: off", []]


@pytest.mark.parametrize("answers, says", [("denied", "Allow notifications for it"), ("default", "once you allow notifications")])
def test_it_says_so_if_the_browser_does_not_allow_them(answers, says):
    button, panel = alerts("await hit($$('alerts')); out.push($$('alerts').textContent, $$('alerting').textContent);",
                           on=False, permission="default", answers=answers)
    assert button == "alerts: off" and says in panel


def test_it_says_so_if_the_browser_took_it_back_or_has_none():
    assert alerts("out.push($$('alerts').textContent);", permission="denied") == ["alerts: blocked"]
    assert alerts("await hit($$('alerts')); out.push($$('alerting').textContent);", on=False,
                  setup="delete globalThis.Notification;")[0].count("can't show alerts") == 1


def test_a_kind_can_be_switched_off():
    got = alerts("""
        await hit($$('alerts')); const box = () => $$('alerting').querySelector('[data-f="alertyou"]');
        out.push('checked' in box().attrs); box().onchange(); await settle(); out.push('checked' in box().attrs);
        away(); await asks(ask('q')); await passes(3000); out.push(told());
    """)
    assert got == [True, False, []]


# The words


def test_a_long_title_is_cut_and_has_one_line():
    got = js("await (async () => { const a = await import(url); return a.alertOf([{ name: 'shop', what: 'x', talk: 'l', task: '' }]); })()",
             url=RULES.with_name("alert-rules.js").as_uri())
    assert got == {"title": "shop", "body": "x", "to": {"talk": "l"}}
    long = one("over", title="A\n" + "very " * 40 + "long title", state="done")
    [[_, body]] = alerts("away(); await has(long); await passes(3000); out.push(...told());", long=long)
    assert "\n" not in body and len(body) < 110 and "…” is merged." in body
