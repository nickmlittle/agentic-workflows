"""The phone's page (ticket 401), as the real page runs it in Node, with the stand-ins of `test_page_copy`.

`test_example_N` is the sign-off's own, as far as the page has a part in it. What ae lets a phone do is in
`tests/gate/test_phone_access.py`.
"""

import json
import re
import subprocess

import pytest
from stand_in import BROWSER
from test_page_new_settings import shows as settings
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

PHONE = NEW.parent / "phone"
NASTY = "<img src=x onerror=alert(1)>"
pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
Object.assign(kept, stored);
location.hash = at;
const heard = {}, posted = [], addresses = [];
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
globalThis.history = { replaceState: (state, title, to) => { addresses.push(to); location.hash = to.includes('#') ? to.slice(to.indexOf('#')) : ''; }, pushState() {} };
globalThis.scrollTo = () => {};
document.createElementNS = (space, tag) => document.createElement(tag);
document.querySelectorAll = () => [];
let under = null, later = 0, asleep = given.asleep || false, refused = given.refused || false, unreached = [];
const strays = []; // what was asked outside the only place where the phone's cookie goes (ticket 402)
document.elementFromPoint = () => under;
const really = Date.now; Date.now = () => really() + later;
const decision = (id, more = {}) => ({ decision: id, kind: 'question', project: 'p', conversation: 'talk', question: 'Only at spring tides?', about: {}, options: [{ id: 'spring', label: 'Only spring tides', detail: '' }, { id: 'all', label: 'Every day', detail: '' }], pick: ['spring'], pick_why: '', many: false, stream: null, task: null, ticket: '', title: 'The moon', plan: false, ...more });
let waits = given.waits, pressed = [], decisions = [], said = given.said || [], unseen = given.unseen || [];
const projects = [{ id: 'p', rev: 1, name: 'tide-tables', folders: [], settings: '' }];
const conversations = [{ id: 'talk', rev: 1, project: 'p', seen: 1, title: 'The moon', made: '1' }, ...given.conversations || []];
answers.state = () => ({ ...none(), rev, problem: '', projects, conversations, decisions, attempts: given.attempts || [], streams: [], plans: [], design_sets: [], held_starts: [] });
answers.now = () => ({ at: 'then', waits, planned: [], pressed, settled: [], projects: given.rows || [], done: [], decided: [], opens: {}, flows: [], seeing: [], builds: [], running: false, stopped: false });
answers.unseen = () => ({ conversations: unseen });
// With `earlier`, that's the page before `said`.
answers.conversation = (path) => (given.earlier && path.includes('before=') ? { entries: given.earlier, decisions: [], more: false } : { entries: said, decisions: [], more: Boolean(given.earlier) });
answers.answer = () => { const one = posted.at(-1)[1]; const was = waits.find((w) => w.decision === one.decision); waits = waits.filter((w) => w !== was); pressed = [{ ...was, press: 'p1', choices: one.choices, left: 6 }]; return { decision: { id: one.decision, state: 'open', pressed: 'p1' }, seconds: 6 }; };
globalThis.fetch = async (path, init = {}) => {
  const name = path.match(/^\/api\/ae-phone\/(\w+)/)?.[1];
  if (!name && path.startsWith('/api/')) strays.push(path);
  if (init.body) posted.push([name, JSON.parse(init.body)]);
  if (asleep || unreached.includes(name)) throw new Error('no route');
  if (name === 'pair') {
    const right = JSON.parse(init.body).code.replace(/\W/g, '').toUpperCase() === 'K7QM3FXA';
    if (right) refused = false;
    return { ok: right, status: right ? 200 : 400, json: async () => (right ? {} : { error: "That code doesn't work." }) };
  }
  if (refused) return { ok: false, status: 401, json: async () => ({ error: "This phone isn't paired with ae." }) };
  const answer = await (answers[name] || (() => ({})))(path);
  return { ok: true, status: 200, json: async () => answer };
};
const screen = () => document.getElementById('screen'), tabs = () => document.getElementById('tabs');
const text = () => screen().textContent;
const byF = (f) => screen().querySelector(`[data-f="${f}"]`) || tabs().querySelector(`[data-f="${f}"]`);
const hit = async (f) => { const one = byF(f); if (!one) throw new Error(`no ${f} in ${text()}`); under = one; later += 1000; await one.onclick({ currentTarget: one, preventDefault() {} }); await settle(); };
const goes = async (hash) => { location.hash = hash; for (const run of heard.hashchange || []) run({}); await settle(); };
const types = async (f, words) => { const box = byF(f); box.value = words; box.oninput(); await settle(); };
const changes = async (more = {}) => { hears.then({ ...none(), rev: ++rev, ...more }); await settle(); };
const sleeps = async () => { asleep = true; hears.fail(new Error('gone')); await settle(); };
"""


def wait(id="d1", **more):
    return {"decision": id, "kind": "question", "project": "p", "conversation": "talk", "question": "Only at spring tides?",
            "about": {}, "options": [{"id": "spring", "label": "Only spring tides", "detail": ""},
                                     {"id": "all", "label": "Every day", "detail": ""}], "pick": ["spring"], "pick_why": "",
            "many": False, "stream": None, "task": None, "ticket": "", "title": "The moon", "plan": False, **more}


def shows(scenario, at="", waits=(), paired=True, stored=None, **given):
    stored = {**({"ae-phone": "paired"} if paired else {}), **(stored or {})}
    values = {"stored": stored, "at": at, "given": {"waits": list(waits), **given}}
    code = BROWSER + "".join(f"const {name} = {json.dumps(value)};\n" for name, value in values.items()) + SETUP + (
        f"const out = [];\nawait import({(PHONE / 'phone.js').as_uri()!r}); await settle();\n"
        f"{scenario}\nprocess.stdout.write(JSON.stringify([out, strays])); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    out, strays = json.loads(done.stdout)
    assert strays == []
    return out


def test_example_4_with_the_mac_asleep_the_phone_says_it_cant_reach_it_and_what_you_typed_is_kept():
    before, disabled, box, kept_ = shows("""
      await types('say', 'Only at spring tides, please');
      await sleeps();
      out.push(text(), byF('send').getAttribute('disabled') === '', byF('say').value, JSON.parse(kept['ae-drafts']));
    """, at="#chat/talk")
    assert "Can't reach your Mac" in before and "Your words are kept here" in before and "What you see is from" in before
    assert box == "Only at spring tides, please" and disabled
    assert list(kept_.values()) == ["Only at spring tides, please"]
    # And also after the phone has loaded the page anew.
    [again] = shows("out.push(byF('say').value);", at="#chat/talk", stored={"ae-drafts": json.dumps(kept_)})
    assert again == "Only at spring tides, please"


def test_example_4_nothing_can_be_answered_while_the_mac_cant_be_reached():
    said, off = shows("""
      await sleeps();
      out.push(text(), screen().querySelectorAll('button.btn').filter((one) => one.textContent !== 'Try again').every((one) => one.getAttribute('disabled') === ''));
    """, at="#now/d1", waits=[wait()])
    assert "Nothing can be answered until your Mac is reached." in said and off is True


def test_example_4_opened_while_the_mac_sleeps():
    first, after = shows("""
      out.push(text());
      asleep = false; await hit('retry');
      out.push(text());
    """, asleep=True, waits=[wait()])
    assert "Can't reach your Mac" in first and "Nothing is lost" in first and "Pair this phone" not in first
    assert "1 waits for you" in after


def test_example_4_a_fresh_open_of_the_address_gets_a_page_that_says_so():
    """With the Mac asleep nothing comes from it, so the phone keeps this one page and shows it: see `phone/sw.js`."""
    code = r"""
const kept = new Map(), heard = {};
globalThis.self = { addEventListener: (name, run) => { heard[name] = run; }, skipWaiting() {}, clients: { claim: () => {} } };
globalThis.caches = { open: async () => ({ addAll: async (paths) => { for (const path of paths) kept.set(path, `kept ${path}`); } }), match: async (one) => kept.get(typeof one === 'string' ? one : new URL(one.url).pathname) };
let asleep = false;
globalThis.fetch = async (request) => { if (asleep) throw new Error('asleep'); return `from the Mac ${new URL(request.url).pathname}`; };
await import(%s);
let waited; heard.install({ waitUntil: (done) => { waited = done; } }); await waited;
const asks = async (url, mode) => { let answer; heard.fetch({ request: { url, mode }, respondWith: (given) => { answer = given; } }); return answer === undefined ? 'left alone' : answer; };
const at = 'https://mac.example.ts.net:8437';
const out = [await asks(`${at}/`, 'navigate'), await asks(`${at}/api/state`, 'cors'), await asks(`${at}/design/x`, 'navigate')];
asleep = true;
out.push(await asks(`${at}/`, 'navigate'), await asks(`${at}/phone/phone.css`, 'no-cors'), [...kept.keys()]);
process.stdout.write(JSON.stringify(out));
""" % json.dumps((PHONE / "sw.js").as_uri())
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True, timeout=NODE_MAY_TAKE)
    assert done.returncode == 0, done.stderr
    awake, api, design, asleep, styles, kept = json.loads(done.stdout)
    assert awake == "from the Mac /" and api == design == "left alone"
    assert asleep == "kept /phone/asleep.html" and styles == "kept /phone/phone.css"
    assert not any(path.startswith("/api") for path in kept)
    page = (PHONE / "asleep.html").read_text(encoding="utf-8")
    assert "Can't reach your Mac" in page and "Try again" in page and "<script>" not in page


def test_a_phone_that_isnt_paired_asks_for_the_code():
    first, wrong, after = shows("""
      out.push(text());
      await types('code', 'AAAA-AAAA'); await hit('pair');
      out.push(text());
      await types('code', 'k7qm3fxa'); await hit('pair');
      out.push(text());
    """, paired=False, refused=True, waits=[wait()])
    assert "On your Mac, open Settings, then Phone, and press Pair a phone." in first
    assert "Pair this phone" in first and "Settings" in first and "Pair a phone" in first and "Code" in first
    assert "Only at spring tides" not in first
    assert "That code doesn't work." in wrong and "1 waits for you" in after


def test_the_code_in_the_address_is_filled_in_and_taken_out_of_the_address():
    code, sent, address = shows("""
      out.push(byF('code').value);
      out.push(posted.length, addresses[0]);
    """, at="#code=K7QM-3FXA", paired=False, refused=True)
    assert code == "K7QM-3FXA" and sent == 0 and address == "/"


def test_no_code_typed_is_said_without_asking_the_mac():
    said, sent = shows("await hit('pair'); out.push(text(), posted.length);", paired=False, refused=True)
    assert "Type the code that your Mac shows." in said and sent == 0


def test_example_3_a_phone_that_was_removed_says_so_and_keeps_nothing():
    said, drafts = shows("out.push(text(), JSON.parse(kept['ae-drafts'] || '{}'));", refused=True, waits=[wait()],
                         stored={"ae-drafts": json.dumps({"phone-say:talk": "private words"})})
    assert "This phone was removed" in said and "spring tides" not in said and drafts == {}


def test_removed_while_the_page_is_open_takes_what_was_shown_away():
    before, after = shows("""
      out.push(text());
      refused = true; await changes();
      out.push(text());
    """, waits=[wait()])
    assert "The moon" in before and "This phone was removed" in after and "The moon" not in after


def test_now_shows_what_needs_you_and_nothing_that_starts_work():
    said, bar = shows("out.push(text(), tabs().textContent);", waits=[wait()], rows=[{
        "project": "p", "name": "tide-tables", "fixes": None, "designs": [],
        "streams": [{"id": "s1", "title": "Harbours at the top", "state": "under way", "phase": "Build", "total": 6,
                     "done": 5, "done_since": 0, "flight": [], "next": [], "left": 60, "chats": []}]}])
    assert "1 waits for you" in said and "Waits for you" in said and "The moon" in said
    assert "tide-tables · Only at spring tides?" in said and "Harbours at the top" in said and "5/6" in said
    assert bar == "NowChats"
    for words in ("New", "Backlog", "Settings", "Stop all work", "Pause"):
        assert words not in said + bar, words


def test_nothing_waits():
    [said] = shows("out.push(text());")
    assert "Nothing waits for you" in said


def test_a_question_is_answered_with_the_apps_own_card_and_can_be_undone():
    card, now, sent = shows("""
      await goes('#now/d1');
      out.push(text());
      await hit('d1:spring');
      for (const run of heard.hashchange) run({}); await settle();
      out.push(text(), posted.find(([name]) => name === 'answer')[1]);
    """, waits=[wait()])
    assert "tide-tables, The moon" in card and "Only at spring tides?" in card and "Talk about it" in card
    assert sent == {"decision": "d1", "choices": ["spring"], "undoable": True}
    assert "Nothing waits for you" in now and "Undo" in now and "Only spring tides" in now


def test_who_builds_it_is_read_on_the_phone_and_changed_on_the_mac():
    """The choice of AI tool isn't an answer, and a phone can't make it."""
    asks = wait(kind="work", ticket="23", about={"agreed": {"what": "- A paper envelope.", "right": [], "level": "everyday", "lands": "laptop",
                "into": "main", "repo": "shop", "checks": "make", "leaves_out": ""},
                "workflow": [{"name": "build", "tool": "claude", "model": "auto"}]}, options=[{"id": "yes", "label": "Yes, start it", "detail": ""}], pick=["yes"])
    said, choices = shows("out.push(text(), screen().querySelectorAll('select').length);", at="#now/d1", waits=[asks])
    assert "Claude Code, its usual model" in said and choices == 0


def test_an_answer_that_didnt_arrive_says_so_and_still_waits():
    [said] = shows("""
      unreached = ['answer'];
      await hit('d1:spring');
      out.push(text());
    """, at="#now/d1", waits=[wait()])
    assert "That didn't reach your Mac. It still waits. Try again." in said and "Every day" in said


def test_answered_on_the_mac_while_its_open_on_the_phone():
    before, after = shows("""
      out.push(text());
      waits = [];
      await changes({ decisions: [{ id: 'd1', state: 'answered', choices: ['all'], words: '', answered: '2027-01-01T13:06:00Z' }] });
      out.push(text());
    """, at="#now/d1", waits=[wait()])
    assert "Only at spring tides?" in before
    assert "Already answered on your Mac" in after and "Every day" in after and "Back to Now" in after
    assert not re.search("Only spring tides(?!\\?)", after.split("Already answered")[1])


def test_chats_by_project_with_a_dot_on_what_waits():
    said, dots = shows("""
      await goes('#chats');
      out.push(text(), screen().querySelectorAll('span.dot').length);
    """, waits=[wait()])
    assert "Chats" in said and "tide-tables" in said and "The moon" in said and dots == 1
    [fresh] = shows("await goes('#chats'); out.push(screen().querySelectorAll('span.new').length);", unseen=["talk"])
    assert fresh == 1


def test_a_chat_with_a_step_waiting_to_be_signed_has_the_dot_it_has_on_the_mac():
    # A design of a walkthrough that's drawn and not signed off yet.
    flow = {"conversation": "talk", "kind": "walk", "at": "tickets", "spots": {"picks": [{"picked": True, "ticket": "7", "drawn": "v1"}]}}
    [dots] = shows(f"""
      const before = answers.now;
      answers.now = () => ({{ ...before(), flows: [{json.dumps(flow)}] }});
      await changes(); await goes('#chats');
      out.push(screen().querySelectorAll('span.dot').length);
    """)
    assert dots == 1


def test_a_chat_shows_what_was_said_and_sends_what_you_write():
    said, sent, box, seen = shows("""
      out.push(text());
      await types('say', 'Every day then'); await hit('send');
      out.push(posted.find(([name]) => name === 'say')[1], byF('say').value, posted.find(([name]) => name === 'seen')?.[1]);
    """, at="#chat/talk", said=[
        {"id": "e1", "conversation": "talk", "place": 1, "kind": "message", "by": "owner", "text": "can we show the moon?", "data": {}, "state": "done"},
        {"id": "e2", "conversation": "talk", "place": 2, "kind": "activity", "by": "lead", "text": "src/secret.py", "data": {}, "state": "done"},
        {"id": "e3", "conversation": "talk", "place": 3, "kind": "message", "by": "lead", "text": f"Yes. {NASTY}", "data": {}, "state": "done"}])
    assert "can we show the moon?" in said and f"Yes. {NASTY}" in said and "src/secret.py" not in said
    assert "To the tide-tables lead" in said
    assert (sent["conversation"], sent["text"]) == ("talk", "Every day then") and sent["once"] and box == ""
    assert seen == {"conversation": "talk", "place": 3}


def entry(place, text, kind="message", by="lead"):
    return {"id": f"e{place}", "conversation": "talk", "place": place, "kind": kind, "by": by, "text": text, "data": {}, "state": "done"}


def test_a_builders_chat_says_that_it_goes_to_the_developer_as_on_the_mac():
    said, box = shows("out.push(text(), byF('say').getAttribute('placeholder'));", at="#chat/build",
                      conversations=[{"id": "build", "rev": 1, "project": "p", "attempt": "a1", "title": "Paper envelope", "made": "2"}],
                      attempts=[{"id": "a1", "role": "builder", "task": "t1", "state": "running"}])
    assert "To the developer" in said and box == "To the developer" and "lead" not in said


def test_a_busy_chat_still_shows_what_was_said():
    """The newest of it can be all tool steps, which a phone doesn't show."""
    [said] = shows("out.push(text());", at="#chat/talk", said=[entry(101, "src/moon.py", "activity")],
                   earlier=[entry(1, "On every day, or only at spring tides?")])
    assert "On every day, or only at spring tides?" in said and "src/moon.py" not in said


def test_what_was_said_before_is_there_to_ask_for():
    first, then = shows("out.push(text()); await hit('earlier'); out.push(text());", at="#chat/talk",
                        said=[entry(5, "Newest words")], earlier=[entry(1, "Oldest words")])
    assert "Earlier" in first and "Oldest words" not in first
    assert "Oldest words" in then and "Newest words" in then and "Earlier" not in then


def test_a_message_that_didnt_arrive_stays_in_the_box():
    box, said = shows("""
      unreached = ['say'];
      await types('say', 'Every day then'); await hit('send');
      out.push(byF('say').value, text());
    """, at="#chat/talk")
    assert box == "Every day then" and "That didn't reach your Mac." in said


# The Mac's side: Settings, then Phone.

def state(**more):
    return {"ready": True, "address": "mac.example.ts.net:8437", "command": "tailscale serve --bg --https=8437 http://127.0.0.1:8437",
            "problem": "", "phones": [], "ran_out": False, "code": None, **more}


CODE = {"code": "K7QM-3FXA", "url": "https://mac.example.ts.net:8437/#code=K7QM-3FXA", "qr": ["101", "010", "111"]}
IPHONE = {"id": "ph1", "name": "iPhone", "paired": "2027-01-01T10:00:00Z", "seen": "2027-01-01T10:00:00Z", "here": True}


def mac(scenario, first, then=None, **more):
    before = f"""
let held = {json.dumps(first)};
const next = {json.dumps(then or {})};
answers.phone = () => held;
for (const name of ['phone_setup', 'phone_pair', 'phone_cancel', 'phone_remove']) answers[name] = () => (held = next[name] || held);
globalThis.setTimeout = ((run) => (waiting, ms) => (ms >= 2000 ? 0 : run(waiting, ms)))(globalThis.setTimeout);
"""
    return settings(scenario, at="#settings/phone", before=before, **more)


def test_the_mac_shows_the_command_before_it_runs_it():
    before, after, sent = mac("""
      out.push(view().textContent);
      await hit('phonesetup');
      out.push(view().textContent, posted.filter(([name]) => name.startsWith('phone')).map(([name]) => name));
    """, state(ready=False, address=""), {"phone_setup": state()})
    assert "It isn't set up yet." in before and "tailscale serve --bg --https=8437 http://127.0.0.1:8437" in before
    assert "It's never opened to the internet: ae doesn't use Funnel." in before and "Set it up" in before
    assert "No phone is paired." in after and "Pair a phone" in after and sent == ["phone_setup"]


def test_the_mac_says_why_tailscale_didnt_accept_it():
    [said] = mac("out.push(view().textContent);", state(
        ready=False, problem="Tailscale didn't accept it. It says that HTTPS certificates are switched off for your network."))
    assert "Tailscale didn't accept it." in said and "HTTPS certificates" in said and "Try again" in said


def test_example_1_the_mac_shows_a_code_to_scan_or_type():
    code, paired = mac("""
      await hit('phonepair');
      out.push([view().textContent, view().querySelectorAll('svg').length]);
      held = { ...held, code: null, phones: [next.paired] };
      await goes('#settings'); await goes('#settings/phone');
      out.push(view().textContent);
    """, state(), {"phone_pair": state(code=CODE), "paired": IPHONE})
    assert "Scan this with the phone's camera." in code[0] and "K7QM-3FXA" in code[0]
    assert "mac.example.ts.net:8437" in code[0] and "It works once, for 5 minutes." in code[0] and code[1] == 1
    assert "iPhone" in paired and "Here now." in paired and "Pair another phone" in paired


def test_a_code_that_ran_out():
    [said] = mac("out.push(view().textContent);", state(ran_out=True))
    assert "That code wasn't used in 5 minutes, so it no longer works." in said and "Show a new code" in said


def test_example_3_the_mac_removes_the_phone():
    before, after, sent = mac("""
      out.push(view().textContent);
      await hit('phoneremoveph1');
      out.push(view().textContent, posted.filter(([name]) => name === 'phone_remove').map(([, body]) => body));
    """, state(phones=[{**IPHONE, "here": False}]), {"phone_remove": state()})
    assert "Last here" in before and "It stays signed in until you remove it here." in before
    assert "The phone was removed. It shows nothing of your work any more." in after and sent == [{"id": "ph1"}]


def test_a_phone_can_be_removed_while_tailscale_is_off():
    [said] = mac("out.push(view().textContent);", state(ready=False, phones=[IPHONE]))
    assert "iPhone" in said and "Remove" in said and "Set it up" in said


def test_every_page_has_redraw_before_the_script_that_draws_with_it():
    """`kit.js` takes `redraw` from the page it's on. Without it nothing is drawn at all."""
    pages = [one for one in NEW.parent.rglob("*.html") if 'type="module"' in one.read_text("utf-8")]
    assert len(pages) >= 2
    for one in pages:
        text = one.read_text("utf-8")
        assert "redraw.js" in text and text.index("redraw.js") < text.index('type="module"'), one.name
