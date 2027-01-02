"""A project's Health on the new screens (ticket 360), as the real page runs it (in Node, with the stand-ins of
`test_page_copy`).

The four "right when" lines of the ticket are the first tests. What ae works out and clears is in `test_health.py` and
`test_worktrees.py`.
"""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_new import SETUP
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

SHARE = {"building": 1200, "reviews": 600, "tests": 600, "owner": 32700, "waiting": 0, "rest": 900}
def told(seconds=(40, 50, 90), **more):
    runs = [{"seconds": one, "ended": f"2026-03-01T10:{at:02}:00.000Z", "busy": False} for at, one in enumerate(seconds)]
    return {"runs": runs, "limit": None, "says": [], "pieces": 1, "middle": 50, "average": 60, "share": SHARE, **more}
def tree(id, why="", **more):
    kind = "merged" if not why else "unmerged"
    return {"id": id, "name": f"shop-{id}", "branch": id, "changed": 1767225600, "size": 340_000_000, "whole": True, "kind": kind, "pull": 7 if not why else None,
            "why": why, "ticked": not why, "branch_goes": not why, "origin_goes": not why, "origin_stays": False, "agents": 0, **more}
TREES = {"worktrees": [tree("fix"), tree("later", kind="empty", pull=None, ticked=False), tree("search", "It isn't merged: 2 commits of it are not on main.", size=2_400_000_000, whole=False)],
         "problems": [{"name": "shop-odd", "why": "It has submodules."}]}


pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

PAGE = r"""
let health = given.health, trees = given.trees, cleared = { gone: [], stuck: [], notes: [] }; const looks = [], treelooks = [];
const asked = (path) => new URL(path, 'http://ae').searchParams.get('project');
answers.state = () => ({ ...none(), rev, problem: '', projects: [
    { id: 'p', rev: 1, name: 'harbor-shop', folders: [{ path: '/ours/shop', repository: true, there: true }], settings: '' },
    { id: 'q', rev: 1, name: 'tide-tables', folders: [], settings: '' }],
  conversations: [{ id: 'talk', rev: 1, project: 'p', seen: 99, made: '2026-01-01' }] });
answers.health = (path) => { looks.push(asked(path)); return health; };
answers.worktrees = (path) => { treelooks.push(asked(path)); return trees; };
answers.test_limit = () => ({});
answers.clear = () => cleared;
answers.say = () => ({ id: 'said' });
answers.settings = () => ({ values: {}, tools: [], mark: 'm' });
answers.project_settings = () => ({ why_not: 'It has no folder.' });
// What ae refuses comes back with why.
const plain = globalThis.fetch; let lost_ = '';
globalThis.fetch = async (path, more) => {
  if (lost_ && path.startsWith(`/api/${lost_}?`)) { (lost_ === 'health' ? looks : treelooks).push('lost'); if (looks.length + treelooks.length > 20) return new Promise(() => {}); throw new Error('gone'); }
  const got = await plain(path, more), said = await got.json();
  return said?.refused ? { ok: false, status: 400, json: async () => ({ error: said.refused }) } : got;
};
const part = async (name, project = 'p') => { await tap(main(), name === 'time' ? 'Where the time goes' : name === 'trees' ? 'Worktrees' : 'Tests'); };
const el = (id) => document.getElementById(id), main = () => el('screens'), side = () => el('side'), sheet = () => el('more');
const goes = async (hash) => { const was = `http://ae/new/index.html${location.hash}`; location.hash = hash; for (const run of heard.hashchange) run({ oldURL: was }); await settle(); receipt?.(); await settle(); };
const buttons = (box) => box.querySelectorAll('button');
const named = (box, words) => buttons(box).find((one) => one.textContent.startsWith(words));
const tap = async (box, words) => { const one = named(box, words); if (!one) throw new Error(`no ${words} in ${box.textContent}`); await one.onclick({}); await settle(); };
const sent = (name) => posted.filter(([one]) => one === name).map(([, body]) => body);
const boxes = () => main().querySelectorAll('input').filter((one) => one.attrs.type === 'checkbox');
const limitbox = () => main().querySelector('input[data-f="testlimit"]');
const gives = async (words) => { const box = limitbox(); box.value = words; box.oninput(); main().querySelector('form').onsubmit({ preventDefault() {} }); await settle(); };
const dots = async (name) => { const one = buttons(phone ? document.getElementById('screens') : side()).find((b) => b.getAttribute('data-f') === `menu:${name}`); await one.onclick({}); await settle(); };
"""


def shows(scenario, at="#health/p/tests", health=None, trees=None, phone=False):
    given = {"health": health if health is not None else told(), "trees": trees if trees is not None else TREES}
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": {}, "at": at, "phone": phone, "given": given}.items())
    code = f"{BROWSER}{names}{SETUP}{PAGE}\nconst out = [];\nawait import({(NEW.parent / 'mode.js').as_uri()!r}); await import({(NEW / 'page.js').as_uri()!r}); await settle(); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


@pytest.mark.parametrize("phone", [False, True])
def test_a_projects_menu_opens_its_health_on_laptop_and_phone_with_its_name(phone):
    got = shows("""
        await dots('p');
        const menu = phone ? sheet().querySelector('.sheet') : side().querySelector('.menu');
        out.push(Boolean(side().querySelector('.menu')), Boolean(sheet().querySelector('.sheet')), menu.textContent);
        const item = menu.querySelectorAll('button').concat(menu.querySelectorAll('a')).find((one) => one.textContent.startsWith('Health'));
        if (item.onclick) item.onclick({}); else await goes(item.getAttribute('href'));
        const was = 'http://ae/new/index.html#now'; if (item.onclick) for (const run of heard.hashchange) run({ oldURL: was }); await settle();
        out.push(location.hash, main().querySelector('h1').textContent, sheet().querySelector('.sheet') === null, side().querySelector('.menu') === null);
    """, at="#chats" if phone else "#now", phone=phone)
    assert got[:2] == ([False, True] if phone else [True, False])
    assert all(one in got[2] for one in ("Settings", "Health", "Plan and backlog"))
    assert got[3] == "#health/p" and got[4] == "Health"
    assert got[5:] == [True, True]


def test_a_run_limit_can_be_set_before_the_first_run():
    nothing = {**told(()), "pieces": 0}
    got = shows("""
        out.push(main().textContent, limitbox() !== null);
        for (const wrong of ['', '0', '1.5', 'soon', '99999']) await gives(wrong);
        out.push(sent('test_limit'), main().textContent.includes('whole seconds'));
        health = { ...health, limit: 60 }; await gives('60'); out.push(sent('test_limit'), String(limitbox().value), el('tell').textContent);
        health = { ...health, limit: null }; await tap(main(), 'No limit'); out.push(sent('test_limit').at(-1).seconds, limitbox().value);
    """, health=nothing)
    assert "hasn't run them to the end here yet" in got[0] and "Nothing merged here yet" in got[0] and got[1] is True
    assert got[2:4] == [[], True]
    assert got[4:] == [[{"project": "p", "seconds": 60}], "60", "The limit is 60 s.", 0, ""]


def test_clearing_worktrees_asks_twice_and_never_removes_one_with_unmerged_work():
    got = shows("""
        out.push(boxes().map((one) => Boolean(one.checked)));
        await tap(main(), 'Clear the 1 ticked');
        out.push(sent('clear'), main().querySelector('.confirm').textContent, boxes().every((one) => 'disabled' in one.attrs), document.activeElement.textContent);
        await tap(main(), 'Never mind'); out.push(sent('clear'), main().querySelector('.confirm'));
        await tap(main(), 'Clear the 1 ticked'); cleared = { gone: [{ name: 'shop-fix' }], stuck: [], notes: [] };
        await tap(main(), 'Delete it'); out.push(sent('clear'), main().textContent);
    """, at="#health/p/trees")
    assert got[0] == [True, False]  # the unmerged one has no box at all
    assert got[1] == []
    assert "Delete this folder for good?" in got[2] and "shop-fix" in got[2] and "also what git ignores" in got[2]
    assert "Its branch goes too, for merged ones also on GitHub." in got[2] and "shop-search" not in got[2]
    assert got[3:5] == [True, "Never mind"]
    assert got[5] == [] and got[6] is None
    assert got[7] == [{"project": "p", "ids": ["fix"]}] and "Cleared shop-fix." in got[8]


def test_if_health_cannot_be_read_it_says_so_and_can_be_tried_again():
    got = shows("""
        out.push(main().textContent, looks.length);
        health = given.good; await tap(main(), 'Try again'); out.push(main().textContent.includes('is the middle of'), looks.length);
    """.replace("given.good", json.dumps(told())), health={"refused": "ae's records are busy."})
    assert "It couldn't be worked out. ae's records are busy." in got[0]
    assert got[2] is True and got[3] == got[1] + 1


def test_a_request_that_never_arrives_is_not_tried_over_and_over():
    got = shows("""
        lost_ = 'health'; await goes('#health/q/tests'); out.push(looks.filter((one) => one === 'lost').length, main().textContent);
        lost_ = 'worktrees'; await tap(main(), 'Try again'); out.push(treelooks.filter((one) => one === 'lost').length <= 1, main().textContent.includes('is the middle of'));
    """, at="#now")
    assert got[0] == 1 and "It couldn't be worked out." in got[1] and "Try again" in got[1]
    assert got[2:] == [True, True]


def test_looking_again_takes_back_the_first_yes():
    got = shows("""
        await tap(main(), 'Clear the 1 ticked');
        const plain_ = answers.worktrees; answers.worktrees = () => new Promise(() => {});
        named(main(), 'Look again').onclick({}); await settle();
        out.push(main().querySelector('.confirm'), sent('clear'));
    """, at="#health/p/trees")
    assert got == [None, []]


def test_the_numbers_the_chart_in_words_and_where_the_time_goes():
    got = shows("""
        const lines = main().querySelectorAll('polyline').length; let all = main().textContent;
        await part('time'); all += main().textContent; await part('trees'); all += main().textContent;
        out.push(all, lines);
    """, health=told(limit=60))
    for words in ("50 s is the middle of the last 3 runs, and the average is 60 s.",
                  "First 40 s, last 1 min 30 s, fastest 40 s, slowest 1 min 30 s. The dashed line is your limit, 60 s.",
                  "Building3%20 min", "Waiting for you91%9 h 5 min", "Each run",
                  "These can't be cleared here", "It isn't merged: 2 commits of it are not on main.", "ae couldn't look at these"):
        assert words in got[0], words
    assert "undefined" not in got[0] and "NaN" not in got[0] and got[1] == 1


def test_slow_tests_show_on_the_project_and_the_lead_can_be_asked_without_touching_a_draft():
    got = shows("""
        await goes('#now'); out.push(side().textContent.includes('slow tests')); await goes('#health/p/tests'); out.push(main().textContent);
        await tap(main(), 'Have the lead look into it'); out.push(sent('say'), location.hash);
    """, health=told(says=[{"what": "slower", "was": 40, "now": 90, "busy": False}]))
    assert got[0] is True
    assert "The tests take longer: 1 min 30 s now, and 40 s before." in got[1]
    (said,) = got[2]
    assert said["conversation"] == "talk" and "propose a ticket" in said["text"] and got[3] == "#chat/talk"


def test_health_is_asked_for_each_project_with_a_repo_and_again_when_opened():
    got = shows("""
        out.push([...looks]); await goes('#health/q/tests'); out.push(looks.slice(-1), main().textContent);
    """, at="#now")
    assert got[0] == ["p"] and got[1] == ["q"] and "tide-tables" in got[2]


@pytest.mark.parametrize("start", ["#now", "#chats", "#settings/projects/p"])
def test_back_returns_where_you_came_from(start):
    got = shows("""
        await goes('#health/p'); const back = main().querySelector('.back'); out.push(back !== null);
        back.onclick({}); out.push(location.hash);
    """, at=start, phone=True)
    assert got == [True, start]


def test_health_links_back_to_chats_when_it_was_opened_by_its_address():
    assert shows("main().querySelector('.back').onclick({}); out.push(location.hash);", phone=True) == ["#chats"]


def test_health_opens_from_settings_and_back_again():
    got = shows("""
        const link = named(el('screens'), 'Health: tests, time and old folders'); link.onclick({}); out.push(location.hash);
    """, at="#settings/projects/p")
    assert got == ["#health/p"]


def test_a_chat_goes_back_to_where_it_was_opened_from():
    got = shows("""
        await goes('#chat/talk'); el('chat').querySelector('.back').onclick({}); out.push(location.hash);
    """, at="#now", phone=True)
    assert got == ["#now"]


def test_an_outside_press_shuts_the_phones_sheet():
    got = shows("""
        await dots('p'); const scrim = sheet().querySelector('.scrim'); scrim.onclick({}); await settle();
        out.push(sheet().querySelector('.sheet'));
    """, at="#chats", phone=True)
    assert got == [None]


def test_a_new_visit_is_not_taken_for_going_back():
    got = shows("""
        await goes('#health/p'); await goes('#chats'); await goes('#health/p');
        main().querySelector('.back').onclick({}); out.push(location.hash);
    """, at="#now", phone=True)
    assert got == ["#chats"]


def test_the_arrow_does_not_bounce_between_two_screens():
    got = shows("""
        await goes('#settings/projects/p'); await goes('#health/p');
        const was = () => `http://ae/new/index.html${location.hash}`;
        let from = was(); main().querySelector('.back').onclick({}); out.push(location.hash);
        for (const run of heard.hashchange) run({ oldURL: from }); await settle();
        from = was(); el('screens').querySelector('[data-f="setback"]').onclick({}); out.push(location.hash);
    """, at="#now", phone=True)
    assert got == ["#settings/projects/p", "#now"]
