"""The Backlog on the new screens: what its rules say, and the real page run with stand-ins (in Node)."""

import pytest
from test_page_now import NEW, js as run
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")
RULES = NEW / "backlog-rules.js"


def js(expression, **given):
    return run(expression, rules=RULES, **given)


def ticket(id, status="ready", title=None, **more):
    return {"id": str(id), "title": title or f"Ticket {id}", "status": status, "type": "feature", "priority": "medium",
            "level": "everyday", "text": "", "comments": [], "parent": "", "blocked_by": [], "made": "", "closed": "", **more}


def facts(waits=(), flights=(), lined=(), since=()):
    return {"waits": dict(waits), "flights": dict(flights), "lined": dict(lined), "since": list(since)}


def facts_js(found):
    return "{waits: new Map(Object.entries(f.waits)), flights: new Map(Object.entries(f.flights)), lined: new Map(Object.entries(f.lined)), since: new Set(f.since)}"


def grouped(tickets, found=None, **more):
    got = js(f"r.groups(t, {facts_js(None)}, o).map((g) => [g.name, g.count, g.folded, g.shown.map((one) => one.id), g.since, g.more])",
             t=tickets, f=found or facts(), o={"find": "", "folded": {}, "all": {}, **more})
    return got


def test_tickets_are_grouped_by_status_with_what_needs_the_owner_first_and_the_closed_folded():
    """1. "Pressing a project's name shows its tickets grouped by status"."""
    got = grouped([ticket(1, "done"), ticket(2, "idea"), ticket(3, "ready"), ticket(4, "in review"), ticket(5, "needs decision"),
                   ticket(6, "later"), ticket(7, "dropped"), ticket(8, "in progress"), ticket(9, "ready", type="epic"), ticket(10, "")])
    assert [one[:4] for one in got] == [
        ["Needs you", 1, False, ["5"]], ["In progress", 2, False, ["4", "8"]], ["Ready", 1, False, ["3"]],
        ["Ideas", 2, False, ["2", "10"]], ["Later", 1, True, []], ["Done", 1, True, []], ["Dropped", 1, True, []]]


def test_one_with_a_question_of_its_own_needs_the_owner_and_one_being_built_is_in_progress():
    found = facts(waits={"1": {"kind": "question"}}, flights={"2": {"state": "working"}})
    got = grouped([ticket(1), ticket(2), ticket(3, "done")], found)
    assert [(one[0], one[3]) for one in got[:2]] == [("Needs you", ["1"]), ("In progress", ["2"])]


def test_within_a_group_high_priority_comes_first_then_the_oldest_and_the_closed_newest_first():
    got = grouped([ticket(9, priority="low"), ticket(3), ticket(12, priority="high"), ticket(2),
                   ticket(20, "done", closed="2030-01-02T00:00:00Z"), ticket(4, "done", closed="2030-01-05T00:00:00Z")],
                  folded={"done": False})
    assert [one[3] for one in got] == [["12", "2", "3", "9"], ["4", "20"]]


def test_ideas_show_six_until_all_are_asked_for_and_done_counts_since_you_left():
    ideas = [ticket(n, "idea") for n in range(1, 9)]
    got = grouped(ideas + [ticket(20, "done"), ticket(21, "done")], facts(since=["21"]))
    assert got[0][3] == [str(n) for n in range(1, 7)] and got[0][5] is True and got[1][4] == 1
    assert len(grouped(ideas, all={"idea": True})[0][3]) == 8


def test_finding_reads_titles_descriptions_comments_and_numbers_and_opens_every_group():
    tickets = [ticket(1, "done", text="About the slip"), ticket(2, "later", comments=["Print the Slip"]), ticket(3, title="Slips"), ticket(14)]
    assert [(one[0], one[2], one[3]) for one in grouped(tickets, find="slip")] == \
        [("Ready", False, ["3"]), ("Later", False, ["2"]), ("Done", False, ["1"])]
    assert [one[3] for one in grouped(tickets, find="#14")] == [["14"]]


def said(one, found=None, others=()):
    return js(f"r.words(t, {facts_js(None)}, new Map(o.map((x) => [x.id, x])))", t=one, f=found or facts(), o=[one, *others])


def test_the_words_beside_a_row():
    assert said(ticket(1, priority="high", type="bug")) == {"says": "High priority · Bug"}
    blocker = ticket(2, "in progress", title="Returns")
    assert said(ticket(1, blocked_by=["2", "3"]), others=[blocker, ticket(3, "done")]) == {"says": "Waits for “Returns”"}
    assert said(ticket(1), facts(lined={"1": "Checkout"})) == {"says": "Starts by itself in “Checkout”"}
    assert said(ticket(1, "needs decision")) == {"says": "Needs a decision", "strong": True}
    assert said(ticket(1), facts(waits={"1": {"kind": "question", "question": "Round the times?", "about": {}, "options": []}})) == \
        {"says": "Round the times?", "strong": True}
    stuck = {"state": "stuck", "why": "No usage", "name": "Build", "step": 1, "of": 6}
    assert said(ticket(1, "in progress"), facts(flights={"1": stuck})) == {"says": "Build · No usage", "bad": True}
    assert said(ticket(1, "done", closed="2030-12-12T10:00:00Z")) == {"says": "Done 12 Dec"}
    assert said(ticket(1, "dropped", comments=["Hm", "Dropped: Too much upkeep.\n\nReplaced by: #4"])) == {"says": "Too much upkeep."}


def test_what_now_knows_of_a_projects_tickets():
    now = {"waits": [{"project": "p", "ticket": "1", "kind": "question"}, {"project": "q", "ticket": "2", "kind": "question"}],
           "projects": [{"project": "p", "streams": [{"title": "Checkout", "state": "under way", "flight": [{"ticket": "3"}], "next": [{"ticket": "4"}]}],
                         "fixes": {"flight": [{"ticket": "5"}], "next": []}}],
           "done": [{"project": "p", "ticket": "6"}, {"project": "q", "ticket": "7"}]}
    got = js("((f) => [[...f.waits.keys()], [...f.flights.keys()], [...f.lined], [...f.since]])(r.factsOf('p', n))", n=now)
    assert got == [["1"], ["3", "5"], [["4", "Checkout"]], ["6"]]


def test_the_six_steps_of_one_being_built_show_which_are_for_risky_work_only():
    at = {"state": "working", "step": 3, "of": 6, "name": "Fix"}
    assert [one["how"] for one in js("r.steps(f, 'everyday')", f=at)] == ["done", "done", "current", "off", "off", "open"]
    assert [one["how"] for one in js("r.steps(f, 'risky')", f={**at, "state": "stuck"})] == ["done", "done", "stuck", "open", "open", "open"]
    assert js("r.steps(f, 'everyday')", f={**at, "of": 1}) == []


def test_the_address_says_the_project_and_the_open_ticket():
    rules = NEW / "chat-rules.js"
    assert run("r.route('#backlog/p%201')", rules=rules) == {"view": "backlog", "project": "p 1", "id": ""}
    assert run("r.route('#backlog/p/14')", rules=rules) == {"view": "backlog", "project": "p", "id": "14"}


def test_the_leads_chat_is_the_oldest_of_the_project_that_is_no_streams_and_no_workers():
    chats = [{"id": "c3", "project": "p", "made": "3"}, {"id": "w", "project": "p", "made": "0", "attempt": "a"},
             {"id": "s", "project": "p", "made": "1", "stream": "x"}, {"id": "gone", "project": "p", "made": "1", "away": True},
             {"id": "c2", "project": "p", "made": "2"}]
    assert js("r.leadChat('p', c)", c=chats)["id"] == "c2" and js("r.leadChat('q', c)", c=chats) is None


# The page itself

from test_page_copy import BROWSER  # noqa: E402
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
  conversations: [{ id: 'talk', rev: 1, project: 'p', made: '1', seen: 0 }] });
answers.now = () => ({ at: 'then', waits, planned: [], pressed: [], settled: [], projects: [], done: [], decided: [], opens: {}, running: 0, stopped: false });
answers.backlog = () => ({ project: 'p', at: '2030-01-31T14:05:00Z', problem: trouble, tickets });
globalThis.fetch = async (path, given = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (!name) return { text: async () => '' };
  if (given.body) posted.push([name, JSON.parse(given.body)]);
  const said = await (answers[name] || (() => ({ id: 'made', rev: 1, project: 'p' })))(path);
  return { ok: true, status: 200, json: async () => said };
};
const main = () => document.getElementById('main'), beside = () => document.getElementById('beside');
const byF = (box, f) => box.querySelector(`[data-f="${f}"]`);
const tap = async (box, f) => { byF(box, f).onclick({ preventDefault() {} }); await settle(); };
const go = async (hash) => { const old = `http://x/${location.hash}`; location.hash = hash; for (const run of heard.hashchange) await run({ oldURL: old }); await settle(); };
// The stand-ins tell of no change of address by themselves.
const rows = () => main().querySelectorAll('a.line').map((one) => one.textContent);
const heads = () => main().querySelectorAll('h2').map((one) => one.textContent);
"""

GIFT = ticket(70, "ready", "Gift notes", priority="high", text="A note on the slip.", comments=["Asked twice."])


def page(scenario, tickets=(GIFT,), at="#backlog/p", phone=False, waits=(), trouble=""):
    given = "".join(f"let {name} = {json.dumps(value)};\n" for name, value in
                    {"tickets": None if tickets is None else list(tickets), "at": at, "phone": phone, "waits": list(waits), "trouble": trouble}.items())
    code = f"{BROWSER}{given}{SETUP}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


@pytest.mark.parametrize("phone", [False, True])
def test_pressing_a_projects_name_shows_its_tickets_grouped_by_status(phone):
    """1. "Pressing a project's name shows its tickets grouped by status, on a laptop and a phone"."""
    name, groups, rows = page("""
        out.push(byF(document.getElementById('side'), 'name:p').attrs.href);
        await go('#backlog/p'); out.push(heads(), rows());
    """, tickets=[GIFT, ticket(1, "done", "Old"), ticket(2, "idea", "Wish lists")], at="#now", phone=phone)
    assert name == "#backlog/p"
    assert groups == ["Ready 1", "Ideas 1", "Done 1"] and ["Gift notes" in rows[0], "Wish lists" in rows[1]] == [True, True]


def test_the_phones_tab_goes_to_the_current_projects_backlog():
    got, = page("out.push(document.getElementById('tabs').querySelector('[data-f=\"tab:backlog\"]').attrs.href);", at="#now", phone=True)
    assert got == "#backlog/p"


def test_a_ticket_opens_beside_the_list_with_its_text_and_comments():
    got, = page("out.push(beside().textContent);", at="#backlog/p/70")
    assert "Gift notes" in got and "A note on the slip." in got and "Asked twice." in got and "1 comment" in got
    assert "Start it" not in got


def test_talk_about_it_opens_the_leads_chat_with_the_ticket_attached_and_sends_nothing():
    """2. "Talk about it" opens the lead's chat with that ticket attached, and nothing is sent by itself."""
    hash_, about, sent, after = page("""
        await tap(beside(), 'talk'); out.push(location.hash);
        await go(location.hash);
        const chat = document.getElementById('chat');
        out.push(chat.querySelector('p.aboutline')?.textContent, posted.filter(([name]) => name === 'say'));
        const box = chat.querySelector('textarea'); box.value = 'Is it big?'; box.hears_input();
        await tap(chat, 'send');
        out.push([posted.find(([name]) => name === 'say')?.[1].text, chat.querySelector('p.aboutline')?.textContent || null]);
    """, at="#backlog/p/70")
    assert hash_ == "#chat/talk" and "70" in about and "Gift notes" in about and sent == []
    assert after == ["About ticket 70, “Gift notes”: Is it big?", None]


def test_talking_about_another_ticket_takes_the_first_ones_place_and_it_can_be_taken_off():
    first, second, after = page("""
        await tap(beside(), 'talk'); await go(location.hash);
        const line = () => document.getElementById('chat').querySelector('p.aboutline')?.textContent || null;
        out.push(line()); await go('#backlog/p/1'); await tap(beside(), 'talk'); await go(location.hash); out.push(line());
        await tap(document.getElementById('chat'), 'noabout'); out.push(line());
    """, tickets=[GIFT, ticket(1, "ready", "Returns")], at="#backlog/p/70")
    assert "Gift notes" in first and "Returns" in second and "Gift" not in second and after is None


def test_when_the_tickets_cant_be_read_again_the_last_list_stays_and_says_when():
    """5. "If the tickets cannot be read again, the last list stays and says when it was read"."""
    banner, rows = page("out.push(main().querySelector('div.banner2').textContent, rows());", trouble="GitHub didn't answer.")
    assert "GitHub didn't answer." in banner and "This is how it was at" in banner and ":05" in banner
    assert "Gift notes" in rows[0]


def test_one_that_could_never_be_read_says_so_with_a_way_to_try_again():
    said, then = page("""
        out.push(main().textContent);
        tickets = [{ ...first }]; trouble = ''; await tap(main(), 'again'); out.push(rows().length);
    """.replace("first", json.dumps(GIFT)), tickets=None, trouble="GitHub didn't answer.")
    assert "ae couldn't read the tickets" in said and "GitHub didn't answer." in said and then == 1


def test_finding_shows_what_matches_and_says_when_nothing_does():
    found, none = page("""
        const box = byF(main(), 'find'); box.value = 'slip'; box.oninput({ target: box }); out.push(rows().length);
        box.value = 'invoices'; box.oninput({ target: box }); out.push(main().textContent);
    """, tickets=[GIFT, ticket(1, "ready", "Returns")])
    assert found == 1 and "No ticket matches “invoices”" in none


def test_a_ticket_with_a_question_of_its_own_can_be_answered_there():
    question = {"decision": "d", "project": "p", "ticket": "70", "kind": "question", "question": "Which service?", "conversation": "talk",
                "about": {}, "options": [{"id": "a", "label": "Use ours", "detail": ""}], "pick": [], "pick_why": "", "many": False,
                "title": "Gift notes", "stream": None, "task": "t", "asked": "1"}
    read, foot = page("out.push(beside().querySelector('div.read').textContent, beside().querySelector('div.foot').textContent);",
                      at="#backlog/p/70", waits=[question])
    # What's read scrolls above, and the answers stay pinned at the foot, as beside Now.
    assert "Which service?" in read and "A note on the slip." in read
    assert "Use ours" in foot and "Talk about it" in foot and "Which service?" not in foot
