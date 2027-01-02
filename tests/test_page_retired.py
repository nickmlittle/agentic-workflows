"""What went with the Backlog page and the stream view: Plan and backlog stands where they did."""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_now import NEW, js as run
from test_page_rules import NODE, NODE_MAY_TAKE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def js(expression, rules, **given):
    return run(expression, rules=rules, **given)


# The page itself

from stand_in import BROWSER  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402

from test_page_rules import NODE_MAY_TAKE  # noqa: E402

SETUP = r"""
location.hash = at;
const heard = {};
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
globalThis.matchMedia = (what) => ({ matches: phone && what.includes('899'), addEventListener() {} });
globalThis.scrollTo = () => {};
globalThis.scrollY = 0;
document.createElementNS = (space, tag) => document.createElement(tag);
document.querySelectorAll = () => [];
El.prototype.focus = function () { document.activeElement = this; };
const posted = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: ['p', 'q'].map((id) => ({ id, rev: 1, name: id, folders: [], settings: '' })),
  conversations: [{ id: 'talk', rev: 1, project: 'p', made: '1', seen: 0 }, ...chats], streams, plans: [] });
answers.now = () => ({ at: 'then', waits, planned: [], pressed, settled: [], projects: rows, done: [], decided: [], opens, builds, running: 0, stopped: false, starts, worked });
answers.tools = () => ({ tools: [{ name: 'claude', label: 'Claude Code', there: true, not_held: false }] });
answers.live = () => ({ project: 'p', problem: '', builds: [], backlog: [], dropped: [], undo: null, running: [] });
globalThis.fetch = async (path, given = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (!name) return { text: async () => '' };
  if (given.body) posted.push([name, JSON.parse(given.body)]);
  const said = await (answers[name] || (() => ({ id: 'made', rev: 1, project: 'p' })))(path);
  return { ok: true, status: 200, json: async () => said };
};
const main = () => document.getElementById('screens'), beside = () => (document.getElementById('screens').querySelector('.pane') || document.createElement('div'));
const more = () => document.getElementById('more'), side = () => document.getElementById('side'), tabs = () => document.getElementById('tabs');
const byF = (box, f) => box.querySelector(`[data-f="${f}"]`);
const tap = async (box, f) => { byF(box, f).onclick({ preventDefault() {} }); await settle(); };
const go = async (hash) => { const old = `http://x/${location.hash}`; location.hash = hash; for (const run of heard.hashchange) await run({ oldURL: old }); await settle(); };
"""


def page(scenario, at="#now", phone=False, streams=(), chats=(), rows=(), opens=None, builds=()):
    given = "".join(f"let {name} = {json.dumps(value)};\n" for name, value in
                    {"at": at, "phone": phone, "waits": [], "pressed": [], "starts": [], "worked": [], "streams": list(streams),
                     "chats": list(chats), "rows": list(rows), "opens": opens or {}, "builds": list(builds)}.items())
    code = f"{BROWSER}{given}{SETUP}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def stream(id, title):
    return {"id": id, "rev": 1, "project": "p", "title": title, "state": "under way", "place": 1, "made": "1"}


def row(id, title):
    return {"id": id, "title": title, "state": "under way", "done": 0, "total": 1, "flight": [], "next": [], "finished": []}


def chat(id, stream, title):
    return {"id": id, "rev": 1, "project": "p", "stream": stream, "title": title, "made": "2", "seen": 0}


# A stream that was agreed before, and one that a build on Plan and backlog made.
BOTH = {"streams": [stream("old", "Returns"), stream("new", "Gift cards")], "chats": [chat("c-old", "old", "Returns"), chat("c-new", "new", "Gift cards")],
        "opens": {"old": {"chat": "c-old", "plan": None}, "new": {"chat": "c-new", "plan": None}}, "builds": ["new"],
        "rows": [{"project": "p", "name": "p", "streams": [row("old", "Returns"), row("new", "Gift cards")], "fixes": None, "designs": []}]}


@pytest.mark.parametrize("phone", [False, True])
def test_a_project_has_plan_and_backlog_in_place_of_the_backlog_and_new_stream(phone):
    name, menu = page("""
        out.push(byF(side(), 'name:p').attrs.href);
        await tap(side(), 'menu:p');
        out.push((phone ? more() : side()).querySelectorAll('button').concat((phone ? more() : side()).querySelectorAll('a'))
            .map((one) => one.attrs['data-f']).filter((f) => /^(newstream|backlog|plan|settings|health):p$/.test(f || '')));
    """, phone=phone)
    assert name == "#plan/p"
    assert sorted(menu) == ["health:p", "plan:p", "settings:p"]


def test_the_phones_tab_goes_to_the_current_projects_plan_and_backlog():
    got = page("out.push(byF(tabs(), 'tab:backlog').attrs.href);", phone=True)
    assert got == ["#plan/p"]


@pytest.mark.parametrize("old", ["#backlog/p", "#backlog/p/70"])
def test_an_old_address_of_the_backlog_leads_to_plan_and_backlog(old):
    assert run("r.newAddress(a, () => false)", rules=NEW / "chat-rules.js", a=old) == "#plan/p"


def test_a_phone_picks_the_project_on_plan_and_backlog():
    got = page("""
        const screen = () => document.getElementById('screens'), of = (id) => byF(screen(), `pick:${id}`);
        const name = byF(screen(), 'pick');
        out.push(name.getAttribute('data-menu'), name.nextSibling.querySelectorAll('a').map((one) => one.getAttribute('href')));
    """, at="#plan/p", phone=True)
    assert got == ["", ["#plan/p", "#plan/q"]]  # the name opens a menu, which holds every project


def test_a_build_is_not_listed_as_a_stream_and_one_agreed_before_still_is():
    got = page("out.push(Boolean(byF(side(), 's:old')), Boolean(byF(side(), 's:new')));", **BOTH)
    assert got == [True, False]


def test_a_builds_row_on_now_opens_plan_and_backlog():
    got = page("out.push(byF(main(), 'open:new').attrs.href, byF(main(), 'open:old').attrs.href);", **BOTH)
    assert got == ["#plan/p", "#chat/c-old"]


def test_talking_about_a_ticket_opens_the_leads_chat_with_it_attached():
    got = page(f"""
        const {{ talk }} = await import({(NEW / 'lead-chat.js').as_uri()!r});
        const known = {{ conversations: new Map([['talk', {{ id: 'talk', project: 'p', made: '1' }}]]) }};
        await talk('p', {{ kept: known }}, {{ id: '70', title: 'Gift notes' }}); out.push(location.hash);
        await go(location.hash);
        const chat = document.getElementById('chat');
        out.push(chat.querySelector('p.about-line')?.textContent, posted.filter(([name]) => name === 'say'));
        const box = chat.querySelector('textarea'); box.value = 'Is it big?'; box.hears_input();
        await tap(chat, 'send');
        out.push([posted.find(([name]) => name === 'say')?.[1].text, chat.querySelector('p.about-line')?.textContent || null]);
    """)
    assert got[0] == "#chat/talk" and "70" in got[1] and "Gift notes" in got[1] and got[2] == []
    assert got[3] == ["About ticket 70, “Gift notes”: Is it big?", None]


def test_the_leads_chat_is_the_oldest_of_the_project_that_is_no_streams_and_no_workers():
    chats = [{"id": "c3", "project": "p", "made": "3"}, {"id": "w", "project": "p", "made": "0", "attempt": "a"},
             {"id": "s", "project": "p", "made": "1", "stream": "x"}, {"id": "gone", "project": "p", "made": "1", "away": True},
             {"id": "c2", "project": "p", "made": "2"}]
    assert js("r.leadChat('p', c)", c=chats, rules=NEW / "chat-rules.js")["id"] == "c2" and js("r.leadChat('q', c)", c=chats, rules=NEW / "chat-rules.js") is None


MARKED = "### The fault\nIt shows **raw** marks.\n\n- first\n- second\n\n<script>alert(1)</script> <img src=x onerror=alert(1)>"


def test_a_plans_card_shows_each_tickets_text_as_markdown():
    """Where work is approved: both a new ticket's text and what one from the backlog says now."""
    about = {"outcome": "Neat", "agreed": [], "open": [], "tickets": [
        {"id": "a", "title": "New one", "text": MARKED}, {"id": "b", "title": "Old one", "ticket": "7", "as_written": "## Why\nBecause."}]}
    heads, made, text = page(f"""
        const {{ covered }} = await import({(NEW / 'covered.js').as_uri()!r});
        const card = covered({{ kind: 'plan', about: {json.dumps(about)}, conversation: 'talk' }}, {{ kept: {{ conversations: new Map() }} }});
        out.push(card.querySelectorAll('h4').map((one) => one.textContent), card.querySelectorAll('script').length + card.querySelectorAll('img').length, card.textContent);
    """)
    assert heads == ["The fault", "Why"] and made == 0 and "<script>alert(1)</script>" in text and "###" not in text
