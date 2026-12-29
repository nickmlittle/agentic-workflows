"""The Copy button on blocks in the lead's messages.

The real page runs in Node, with stand-ins for the document, the service, the clipboard and the clock. So this shows
what's drawn and what happens on a press, and not how it looks: for that, open it with `scripts/try_page.py`.
"""

import json
import subprocess

import pytest
from test_page_rules import NODE, NODE_MAY_TAKE, RULES, entry, js

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

PROMPT = """\
Plan the garden.

  1. **Measure** the beds
     - in metres, `not` feet

# Then
```sh
\tmake beds   # two spaces after this:\x20\x20
```


- End with a list, and <b>no HTML</b>"""


# How a message is taken apart


def blocks(text, live=False):
    return [(one["block"], one["closed"]) for one in js("r.prose(t, live)", t=text, live=live) if "block" in one]


def test_a_command_and_a_prompt_are_each_one_block_exactly_as_written():
    text = f"**Run this:**\n```sh\nnpm test -- --watch\n```\nThen paste this.\n\n````text\n{PROMPT}\n````\n\n- one\n- two"
    assert js("r.prose(t)", t=text) == [
        {"words": [{"bold": "Run this:"}]},
        {"block": "npm test -- --watch", "closed": True},
        {"words": [{"text": "Then paste this."}]},
        {"block": PROMPT, "closed": True},
        {"list": [[{"text": "one"}], [{"text": "two"}]]},
    ]


@pytest.mark.parametrize("text, found", [
    ("```\n\n  a\n\n\n```", "\n  a\n\n"),  # blank lines at both ends are the text's own
    ("~~~\n```\na\n```\n~~~", "```\na\n```"),
    ("```\n~~~\na\n```", "~~~\na"),
    ("````\n```\na\n````", "```\na"),
    ("```\na\n`````", "a"),  # a longer fence closes it too
    ("```\na\n``` b\n```", "a\n``` b"),  # words after a fence: it isn't the end
    ("```\n        ```\n```", "        ```"),  # nor is one that's far in
    ("1. Do this:\n   ```sh\n   if a\n     b\n\n  c\n   ```\n2. More", "   if a\n     b\n\n  c"),  # in a list
    ("- ```\n  a\n    b\n  ```", "  a\n    b"),
    ("  ```\n  a\n    b\n  ```", "  a\n    b"),  # an indented fence takes nothing from the text
    ("```\r\na\r\n\r\n  b\r\n```\r\n", "a\r\n\r\n  b"),  # the line break before the end isn't the text's own
    ("```\r\na\r\n\r\n```", "a\r\n"),
    ("```\n```", ""),
])
def test_where_a_block_begins_and_ends(text, found):
    assert blocks(text) == [(found, True)]


@pytest.mark.parametrize("text", ["Use ```a``` here", "``\na\n``", "```a``` is short", "See `npm test`"])
def test_code_within_a_sentence_is_no_block(text):
    assert blocks(text) == []


def test_a_block_that_is_not_closed_yet():
    assert blocks("```sh\nnpm te") == [("npm te", False)]
    assert blocks("```sh\nnpm te", live=True) == [("npm te", False)]
    assert blocks("````\n```\na\n```\n", live=True) == [("```\na\n```\n", False)]


def test_a_fence_that_can_still_grow_closes_nothing():
    """It may become the beginning of a block within."""
    assert blocks("```\na\n```", live=True) == blocks("```\na\n``", live=True) == [("a", False)]
    assert blocks("```\na\n```\n", live=True) == blocks("```\na\n```") == [("a", True)]
    assert blocks("```\na\n```sh", live=True) == [("a\n```sh", False)]


@pytest.mark.parametrize("line, shows", [
    ("```", False), ("````", False), ("```` ", False), ("   ```", False),
    ("``` ", True), ("```\r", True), ("```sh", True), ("    ````", True), ("~~~", True),
])
def test_a_last_line_is_left_out_only_while_it_can_become_the_end(line, shows):
    assert blocks(f"````\na\n{line}", live=True) == [(f"a\n{line}" if shows else "a", False)]


def test_every_way_of_coming_in_gives_the_same_blocks_once_closed():
    text = f"Hi\n\n````text\n{PROMPT}\n````\nand\n```\nls\n```\n"
    whole = [PROMPT, "ls"]
    for end, found in enumerate(js("[...t].map((_, i) => r.prose(t.slice(0, i + 1), true))", t=text)):
        closed = [one["block"] for one in found if one.get("closed")]
        assert closed == whole[:len(closed)], text[:end + 1]
    assert closed == whole


def test_the_list_of_projects_leaves_out_the_fences():
    about = js("r.standing({ entries: [], list: [{ k: 'lead', text: t }], session: null, seen: 0 })",
               t="**Run** this:\n```sh\nnpm test\n```\nThen `ls`.")["about"]
    assert about == "Run this: npm test Then ls."


# The page itself

BROWSER = r"""
const wait = setImmediate, settle = async () => { for (let i = 0; i < 30; i++) await new Promise((then) => wait(then)); };
let now = 0, timers = [];
globalThis.setTimeout = (run, ms = 0) => { const one = { run, at: now + ms }; timers.push(one); return one; };
globalThis.clearTimeout = (one) => { timers = timers.filter((each) => each !== one); };
globalThis.setInterval = () => 0;
const passes = async (ms) => {
  const end = now + ms;
  for (let next; (next = timers.filter((one) => one.at <= end).sort((a, b) => a.at - b.at)[0]);) { clearTimeout(next); now = next.at; next.run(); await settle(); }
  now = end;
};

class El {
  constructor(tag) { this.tagName = tag.toUpperCase(); this.attrs = {}; this.childNodes = []; this.parent = null; this.style = {}; this.own = ''; this.value = ''; this.scrollHeight = this.scrollTop = this.clientHeight = this.offsetTop = this.offsetHeight = 0; }
  setAttribute(name, value) { this.attrs[name] = String(value); }
  removeAttribute(name) { delete this.attrs[name]; }
  get className() { return this.attrs.class || ''; } set className(value) { this.attrs.class = value; }
  get id() { return this.attrs.id; }
  get hidden() { return 'hidden' in this.attrs; } set hidden(on) { if (on) this.attrs.hidden = ''; else delete this.attrs.hidden; }
  get dataset() { const { attrs } = this; return new Proxy({}, { get: (_, name) => attrs[`data-${name}`], set: (_, name, value) => { attrs[`data-${name}`] = value; return true; } }); }
  get classList() { return { toggle() {}, add() {}, remove() {} }; }
  get children() { return this.childNodes.filter((one) => one instanceof El); }
  get firstChild() { return this.childNodes[0] || null; }
  get firstElementChild() { return this.children[0] || null; }
  beside(by) { const all = this.parent?.childNodes || []; return all[all.indexOf(this) + by] || null; }
  get nextSibling() { return this.beside(1); }
  get nextElementSibling() { return this.beside(1); }
  get textContent() { return this.childNodes.map((one) => one.textContent).join(''); }
  set textContent(text) { this.replaceChildren(text); }
  put(at, all) { for (const one of all) { const el = one instanceof El ? one : { textContent: String(one) }; if (el instanceof El) el.remove(); el.parent = this; this.childNodes.splice(at++, 0, el); } }
  append(...all) { this.put(this.childNodes.length, all); }
  prepend(...all) { this.put(0, all); }
  after(...all) { this.parent.put(this.parent.childNodes.indexOf(this) + 1, all); }
  replaceWith(el) { this.after(el); this.remove(); }
  replaceChildren(...all) { for (const one of [...this.childNodes]) if (one instanceof El) one.remove(); this.childNodes = []; this.append(...all); }
  remove() { if (this.contains(document.activeElement)) document.activeElement = document.body; if (this.parent) this.parent.childNodes = this.parent.childNodes.filter((one) => one !== this); this.parent = null; }
  contains(el) { for (; el; el = el.parent) if (el === this) return true; return false; }
  like() { return JSON.stringify([this.tagName, this.attrs, this.childNodes.map((one) => (one instanceof El ? one.like() : one.textContent))]); }
  isEqualNode(el) { return this.like() === el.like(); }
  all() { return this.children.flatMap((one) => [one, ...one.all()]); }
  is(one) { const [, tag, id, cls, name, value] = one.match(/^(\w+)?(?:#(\w+))?(?:\.(\w+))?(?:\[([\w-]+)="(.*)"\])?$/); return (!tag || this.tagName === tag.toUpperCase()) && (!id || this.id === id) && (!cls || this.className.split(' ').includes(cls)) && (!name || this.attrs[name] === value); }
  matches(what) { const words = what.split(' '); if (!this.is(words.pop())) return false; let up = this.parent; for (const word of words.reverse()) { while (up && !up.is(word)) up = up.parent; if (!up) return false; up = up.parent; } return true; }
  closest(what) { for (let el = this; el; el = el.parent) if (el.matches(what)) return el; return null; }
  querySelectorAll(what) { return this.all().filter((el) => what.split(', ').some((one) => { try { return el.matches(one); } catch { return false; } })); }
  querySelector(what) { return this.querySelectorAll(what)[0] || null; }
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }
  addEventListener(name, run) { this[`hears_${name}`] = run; } setSelectionRange() {} scrollIntoView() {}
  focus() { document.activeElement = this; }
}
const root = new El('html');
globalThis.document = { body: new El('body'), hidden: false, createElement: (tag) => new El(tag), addEventListener() {}, querySelector: (what) => root.querySelector(what), getElementById(id) { let el = root.querySelector(`#${id}`); if (!el) { el = new El('div'); el.setAttribute('id', id); root.append(el); } return el; } };
document.activeElement = document.body;
document.getElementById('places').append(new El('div'));
const kept = {};
globalThis.localStorage = globalThis.sessionStorage = { getItem: (one) => kept[one] ?? null, setItem: (one, text) => { kept[one] = text; } };
globalThis.matchMedia = () => ({ matches: false, addEventListener() {} });
globalThis.CSS = { escape: (text) => text };
globalThis.ResizeObserver = class { observe() {} };
globalThis.BroadcastChannel = class { postMessage() {} };
globalThis.location = { hash: '#talk', pathname: '/' };
globalThis.history = { replaceState() {}, pushState() {} };
globalThis.addEventListener = () => {};
const clips = [], clipboard = { writeText: async (text) => { clips.push(text); } };
Object.defineProperty(globalThis, 'navigator', { configurable: true, value: { clipboard } });

// The service, with one project and what its lead says
const none = () => Object.fromEntries(['projects', 'conversations', 'sessions', 'decisions', 'tasks', 'attempts', 'worker_conversations', 'entries', 'worker_entries', 'stages', 'evidence', 'findings'].map((name) => [name, []]));
let rev = 1, entries = [], hears = null;
const answers = {
  state: () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'talk', rev: 1, project: 'p', seen: 99 }] }),
  conversation: () => ({ entries, decisions: [], earlier: 0, more: false }),
  tools: () => ({ tools: [] }), folders: () => ({ folders: [] }),
  changes: () => new Promise((then, fail) => { hears = { then, fail }; }),
};
globalThis.fetch = async (path) => { const said = await (answers[path.match(/^\/api\/(\w+)/)[1]] || (() => ({})))(path); return { ok: true, status: 200, json: async () => said }; };
const says = async (...all) => { entries = all.map((one) => ({ conversation: 'talk', ...one })); hears.then({ ...none(), rev: ++rev, entries }); await settle(); };
const stops = async () => { hears.fail(new Error('gone')); await settle(); };

const log = document.getElementById('log'), tell = document.getElementById('tell');
const copies = () => log.querySelectorAll('.block button');
const press = async (n = 0) => { copies()[n].focus(); copies()[n].onclick(); await settle(); };
const shown = () => log.querySelectorAll('.block').map((el) => ({ text: el.querySelector('pre').textContent, button: el.querySelector('button')?.textContent ?? null, wrong: el.querySelector('p') && !el.querySelector('p').hidden ? el.querySelector('p').textContent : '' }));
"""


def page(scenario, setup="", **given):
    """What `out` has after the page was opened and `scenario` was played. `setup` runs before it's opened."""
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in given.items())
    code = f"{BROWSER}{names}{setup}const out = [];\nawait import({RULES.with_name('page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def said(text, live=False, place=1):
    return entry(place, by="lead", text=text, state="going" if live else "done")


TWO = f"Run `this`:\n```sh\nnpm test\n```\nAnd paste:\n````\n{PROMPT}\n````"
COULDNT = "Couldn't copy. Select the text to copy it yourself."


def test_each_button_copies_its_own_text_and_nothing_else():
    first, clips, buttons = page("await says(one); out.push(shown()); await press(1); await press(0); "
                                 "out.push(clips, log.querySelectorAll('button').length);", one=said(TWO))
    assert first == [{"text": "npm test", "button": "Copy", "wrong": ""}, {"text": PROMPT, "button": "Copy", "wrong": ""}]
    assert clips == [PROMPT, "npm test"]
    assert buttons == 2  # none for code within a sentence


def test_it_says_copied_for_a_moment_while_the_lead_goes_on():
    got = page("""
        const look = () => out.push([copies()[0].textContent, document.activeElement === copies()[0], tell.textContent]);
        await says({ ...one, text: one.text + '\\nNow' }); await press(); await passes(100); look();
        await says({ ...one, text: one.text + '\\nNow the rest\\n\\n- of it' }); look();
        await passes(1800); look(); await passes(200); look();
        await press(); out.push(tell.textContent); await passes(60); look();
    """, one=said("```\nls\n```", live=True))
    assert got == [["Copied", True, "Copied."], ["Copied", True, "Copied."], ["Copied", True, "Copied."],
                   ["Copy", True, "Copied."], "", ["Copied", True, "Copied."]]


def test_the_whole_page_drawing_again_keeps_the_place_and_the_word():
    """As when ae was away for a moment."""
    before, after = page("""
        await says(one);
        await stops(); await press(1); const was = copies()[1];
        out.push(shown().map((one) => one.button));
        await passes(1500);
        out.push([shown().map((one) => one.button), was !== copies()[1], document.activeElement === copies()[1]]);
    """, one=said(TWO))
    assert before == ["Copy", "Copied"]
    assert after == [["Copy", "Copied"], True, True]


@pytest.mark.parametrize("state, says, button", [
    ("working", "the lead reads it at its next step", False), ("starting", "goes when it's ready", True)])
def test_what_was_written_while_the_lead_works_says_when_it_is_read(state, says, button):
    line, buttons = page("""
        hears.then({ ...none(), rev: ++rev, sessions: [session], entries: [{ conversation: 'talk', ...one }] }); await settle();
        const above = document.getElementById('above');
        out.push(above.textContent, above.querySelectorAll('button').length);
    """, one=entry(1, by="owner", text="And peas?", state="waiting"),
        session={"id": "s", "rev": 5, "conversation": "talk", "tool": "claude", "state": state, "why": ""})
    assert "> And peas?" in line and says in line and buttons == button


# Every line in the log is 20 pixels high, and the window shows ten of them
LAYOUT = r"""
const scroll = document.getElementById('scroll'), high = (el) => (el.hidden ? 0 : el.childNodes ? el.childNodes.reduce((sum, one) => sum + high(one), 0) : el.textContent.split('\n').length * 20);
const above = (el) => { let sum = 0; for (; el !== log; el = el.parent) for (const one of el.parent.childNodes) { if (one === el) break; sum += high(one); } return sum; };
const whole = () => high(log);
let top = 0;
Object.defineProperties(scroll, {
  clientHeight: { value: 200 }, scrollHeight: { get: whole },
  scrollTop: { get: () => top, set: (to) => { top = Math.max(0, Math.min(to, whole() - 200)); } },
});
El.prototype.getBoundingClientRect = function () { if (this === scroll) return { top: 50, bottom: 250 }; if (!log.contains(this)) return { top: 0, bottom: 0 }; const at = 50 + above(this) - top; return { top: at, bottom: at + 20 }; };
const inView = (el) => { const at = el.getBoundingClientRect(); return at.top >= 50 && at.bottom <= 250; };
const atEnd = () => top === whole() - 200;
const look = () => out.push([copies()[0].textContent, document.activeElement === copies()[0], inView(copies()[0]), atEnd()]);
const lines = (n) => '\n```\n' + 'more\n'.repeat(n);
scroll.scrollTop = 9999;
"""
LONG = "```\n" + "before\n" * 30 + "```\n"


def test_a_long_continuation_does_not_scroll_the_focused_button_away():
    got = page(LAYOUT + """
        await says(one); await press(); look();
        for (const n of [2, 40, 80]) { await says({ ...one, text: one.text + lines(n) }); look(); }
    """, one=said(LONG, live=True))
    assert got == [["Copied", True, True, True], ["Copied", True, True, True],
                   ["Copied", True, True, False], ["Copied", True, True, False]]


def test_the_page_drawing_again_keeps_the_focused_button_in_view():
    """Also if there's more below it by then, and less above it."""
    got = page(LAYOUT + """
        await says(before, one); await press(); look();
        await stops(); entries = [{ conversation: 'talk', ...one, text: one.text + lines(40) }];
        await passes(1500); look();
    """, before=said("```\n" + "earlier\n" * 50), one=said(LONG, live=True, place=2))
    assert got == [["Copied", True, True, True], ["Copied", True, True, False]]


@pytest.mark.parametrize("leaves", ["document.activeElement = document.body;",
                                    "await says({ ...one, text: one.text + lines(12) }); "
                                    "scroll.scrollTop = 9999; scroll.hears_scroll();"])
def test_it_follows_the_lead_once_they_have_left_the_button(leaves):
    got = page(LAYOUT + f"""
        await says(one); await press(); {leaves}
        await says({{ ...one, text: one.text + lines(60) }}); out.push(inView(copies()[0]), atEnd());
    """, one=said(LONG, live=True))
    assert got == [False, True]


@pytest.mark.parametrize("how", ["clipboard.writeText = async () => { throw new Error('refused'); };",
                                 "delete navigator.clipboard;"])
def test_it_says_at_the_block_that_it_could_not_copy(how):
    refused, told, again = page(f"""
        await says(one); const usual = clipboard.writeText; {how}
        await press(1); await passes(3000); out.push(shown().map((one) => [one.button, one.wrong]), tell.textContent);
        clipboard.writeText = usual; navigator.clipboard = clipboard;
        await press(1); out.push(shown().map((one) => [one.button, one.wrong]));
    """, one=said(TWO))
    assert refused == [["Copy", ""], ["Copy", COULDNT]] and told == COULDNT
    assert again == [["Copy", ""], ["Copied", ""]]


def test_only_the_last_press_counts():
    """Also if an earlier one is done later, or was done just before."""
    got = page("""
        const waits = []; clipboard.writeText = () => new Promise((then, fail) => waits.push({ then, fail }));
        const look = () => out.push([shown().map((one) => [one.button, one.wrong]), tell.textContent]);
        await says(one); await press(1); await press(1);
        waits[1].fail(new Error('refused')); await settle(); await passes(100); look();
        waits[0].then(); await settle(); await passes(100); look();
        await press(1); waits[2].then(); await settle(); await press(1); await passes(100); look();
        waits[3].fail(new Error('refused')); await settle(); await passes(3000); look();
    """, one=said(TWO))
    failed = [[["Copy", ""], ["Copy", COULDNT]], COULDNT]
    assert got == [failed, failed, [[["Copy", ""], ["Copied", ""]], ""], failed]


def test_no_button_until_the_block_is_closed_and_html_stays_text():
    got = page("for (const one of all) { await says(one); out.push(shown()[0]); }",
               all=[said("```\n<b>ls</b>", live=True), said("```\n<b>ls</b>\n```", live=True), said("```\n<b>ls</b>\n```")])
    assert got == [{"text": "<b>ls</b>", "button": button, "wrong": ""} for button in (None, None, "Copy")]


def test_only_the_lead_gets_the_button():
    kit = RULES.with_name("kit.js").as_uri()
    assert page(f"const kit = await import({kit!r}); const el = kit.prose(t); "
                "out.push(el.querySelectorAll('.block').length, el.querySelectorAll('button').length);", t=TWO) == [2, 0]
