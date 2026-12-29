"""The list of commands that opens on typing "/" to the lead, and the words beside the three below the box.

The page runs in Node with the stand-ins of `test_page_copy`. So this shows what's drawn and what a key or a press does,
and not how it looks: for that, open it with `scripts/try_page.py`.
"""

import re

import pytest
from test_page_copy import page
from test_page_rules import NODE, RULES, entry, js

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

BOX = r"""
const posts = [], usual = globalThis.fetch;
let refuses = false;
globalThis.fetch = async (path, given) => {
  if (given?.method !== 'POST') return usual(path, given);
  const name = path.match(/^\/api\/(\w+)/)[1], sent = JSON.parse(given.body);
  if (['say', 'fresh', 'stop'].includes(name)) posts.push(sent.text ? `${name}: ${sent.text}` : name);
  return refuses && name === 'say' ? { ok: false, status: 409, json: async () => ({ problem: 'No.', error: 'No.' }) } : usual(path, given);
};
const $$ = (id) => document.getElementById(id), box = $$('say'), list = $$('commands');
$$('line').requestSubmit = () => $$('line').onsubmit({ preventDefault() {} });
const heard = {};
document.addEventListener = (name, run) => { heard[name] = run; };
const event = (key, more = {}) => ({ key, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, ...more });
/** Whether the page took the key for itself. */
const key = async (name, more) => { const e = event(name, more); box.onkeydown(e); heard.keydown(e); await settle(); return e.defaultPrevented; };
const type = async (words) => { box.focus(); box.value = words; box.oninput(); await settle(); };
const options = () => list.querySelectorAll('li').map((el) => el.querySelector('b').textContent);
const picked = () => list.querySelectorAll('li').filter((el) => el.attrs['aria-selected'] === 'true').map((el) => el.querySelector('b').textContent).join();
/** What's open: the commands and the marked one, the line that says there are none, or nothing. */
const open = () => (list.hidden ? null : options().length ? [options().join(' '), picked()] : list.textContent);
const hinted = () => $$('keys').querySelector('#hint').textContent;
"""
ALL = "/where /more /refine /fresh"


def play(scenario, setup="", **given):
    return page(scenario, setup=BOX + setup, **given)


@pytest.mark.parametrize("typed, found", [
    ("/", ["/where", "/refine", "/fresh"]), ("/f", ["/fresh"]), ("/RE", ["/refine"]), ("/where", ["/where"]),
    ("/x", []), ("/wheres", []), ("/tmp", []),
    ("", None), ("w", None), ("see /where", None), (" /", None), ("/fresh ", None), ("/fresh now", None),
    ("/srv/", None), ("/srv/shop/a.txt", None), ("//", None), ("/fresh\n", None), ("/\nmore", None), ("\n/", None),
])
def test_when_there_is_a_list_and_what_is_in_it(typed, found):
    assert js("r.commandsFor(t, ['/where', '/refine', '/fresh'])", t=typed) == found


def test_it_opens_narrows_and_goes_as_they_type():
    got = play("""
        for (const words of ['/', '/f', '/fz', '/f', '/', '', 'a/', '/tmp', '/tmp/a']) { await type(words); out.push(open()); }
    """)
    none = "No command begins with /{}."
    assert got == [[ALL, "/where"], ["/fresh", "/fresh"], none.format("fz"), ["/fresh", "/fresh"],
                   [ALL, "/where"], None, None, none.format("tmp"), None]


def test_each_says_what_it_does_and_fresh_says_what_is_kept():
    listed, below = play("""
        await type('/');
        out.push(Object.fromEntries(list.querySelectorAll('li').map((el) => [el.querySelector('b').textContent, el.querySelector('span').textContent])));
        out.push($$('keys').querySelectorAll('button').map((el) => el.textContent));
    """)
    assert list(listed) == ALL.split() and all(words.endswith(".") for words in listed.values())
    for kept in ("Everything said so far stays", "your decisions", "the open tickets", "the last messages", "look up the rest"):
        assert kept in listed["/fresh"]
    assert below == ["/where things stand", "/more of the answer", "/refine the backlog", "/fresh lead"]


def test_up_and_down_choose_and_go_round():
    got = play("""
        await type('/');
        for (const name of ['ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowUp']) out.push([await key(name), picked()]);
        await type('/r'); out.push(picked());
    """)
    assert got == [[True, "/more"], [True, "/refine"], [True, "/fresh"], [True, "/where"], [True, "/fresh"], "/refine"]


@pytest.mark.parametrize("name", ["Enter", "Tab"])
def test_enter_and_tab_take_the_marked_one_at_once(name):
    assert play(f"await type('/r'); out.push(await key({name!r}), posts, box.value, open());") == [
        True, ["say: Let's refine the backlog."], "", None]


def test_a_press_takes_that_one_and_so_does_the_pages_own_enter():
    """The keyboard stays in the box, or the list would be gone before the press counts."""
    got = play("""
        await type('/'); const e = event(''); $$('line').onmousedown({ ...e, target: list, preventDefault() { out.push('stays'); } });
        list.querySelectorAll('li')[3].onclick(); await settle(); out.push([...posts], box.value, open());
        await type('/w'); $$('line').onmousedown({ target: $$('send'), preventDefault() { out.push('stays'); } });
        $$('line').requestSubmit(); await settle(); out.push(posts, box.value);
    """)
    assert got == ["stays", ["fresh"], "", None, "stays", ["fresh", "say: Where do things stand?"], ""]


def test_more_asks_for_the_rest_of_the_answer_from_the_row_and_the_box():
    got = play("""
        $$('keys').querySelectorAll('button')[1].onclick(); await settle();
        await type('/more'); await key('Enter'); out.push(posts, box.value);
    """)
    assert got == [["say: Give me the rest of your last answer."] * 2, ""]


ASKED = """
let time = 1e12; Date.now = () => time;
"""
OPEN = {"id": "d", "rev": 1, "conversation": "talk", "session": "s", "ask": "a", "kind": "question", "state": "open", "question": "Build it?",
        "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}], "many": False,
        "choices": None, "words": "", "about": {}, "pick": "", "pick_why": "", "replaces": ""}


@pytest.mark.parametrize("closes, answered", [
    ("list.querySelectorAll('li')[2].onclick(); await settle();", [0, 1]),  # the first of a double press takes a command
    ("refuse(); await settle();", [0, 1]),  # the list goes by itself, just as they press it
    ("await type(''); await type('/');", [1, 2]),  # it's open again: a press there counts
    ("document.activeElement = document.body; box.onblur();", [1, 2]),  # they press beside the list: that counts
])
def test_a_press_meant_for_the_list_never_answers_the_question_behind_it(closes, answered):
    """The list lies over the question, and is gone after the first press."""
    got = play("""
        hears.then({ ...none(), rev: ++rev, entries: [{ ...one, conversation: 'talk' }], decisions: [asked] }); await settle();
        time += 5000;
        const before = globalThis.fetch; let refuse, answers_ = 0;
        globalThis.fetch = (path, given) => {
          if (path === '/api/answer') { answers_ += 1; return Promise.resolve({ ok: false, status: 409, json: async () => ({ error: 'No.' }) }); }
          return path === '/api/say' ? new Promise((then) => { refuse = () => then({ ok: false, status: 409, json: async () => ({ error: 'No.' }) }); }) : before(path, given);
        };
        const through = async () => { let goes = true; $$('talk').hears_click?.({ stopPropagation() { goes = false; }, preventDefault() {} }); if (goes) log.querySelectorAll('.opts button')[0].onclick(); await settle(); };
        await type('Mind the email'); await key('Enter'); await type('/');
        """ + closes + """
        time += 150; await through(); out.push(answers_);
        time += 600; await through(); out.push(answers_);
    """, setup=ASKED, one=entry(1, "question", "lead", decision="d"), asked=OPEN)
    assert got == answered


def test_escape_closes_it_and_leaves_what_is_written():
    """It doesn't stop the lead, and the list doesn't come back until they begin another command."""
    got = play("""
        await type('/f'); out.push(await key('Escape'), open(), box.value, posts);
        await type('/fr'); out.push(open(), await key('Escape'), await key('ArrowDown'), await key('Tab'));
        await key('Enter'); out.push(hinted(), box.value);
        await type(''); await type('/'); out.push(open());
        await key('Escape'); $$('back').onclick(); location.hash = '#talk'; $$('tree').querySelector('.lead').onclick(); await settle(); await type('/w'); out.push(open());
    """)
    assert got == [True, None, "/f", [], None, False, False, False,
                   "There's no /fr. There's /where, /more, /refine, /fresh.", "/fr", [ALL, "/where"], ["/where", "/where"]]


def test_with_nothing_found_enter_does_what_it_did():
    got = play("await type('/x'); out.push(await key('ArrowDown'), await key('Tab')); await key('Enter'); "
               "out.push(open(), hinted(), box.value, posts);")
    assert got == [False, False, None, "There's no /x. There's /where, /more, /refine, /fresh.", "/x", []]


def test_keys_that_mean_something_else_are_left_alone():
    """Shift+Tab goes back, Shift+Enter makes a line, and an input method has its own Enter."""
    got = play("await type('/'); out.push(await key('Tab', { shiftKey: true }), await key('Enter', { shiftKey: true }), "
               "await key('Enter', { isComposing: true }), await key('ArrowDown', { metaKey: true }), posts, open());")
    assert got == [False, False, False, False, [], [ALL, "/where"]]


def test_what_was_written_is_back_if_it_could_not_be_sent():
    got = play("refuses = true; await type('/wh'); await key('Enter'); "
               "out.push(posts, box.value, open(), JSON.parse(kept['ae-drafts']));")
    assert got == [["say: Where do things stand?"], "/wh", None, {"talk": "/wh"}]


def test_a_refused_message_is_not_lost_if_a_command_was_begun_meanwhile():
    """It's put back before the command, so Enter must not take that one and empty the box."""
    got = play("""
        const at_once = globalThis.fetch; let refuse;
        globalThis.fetch = (path, given) => (path === '/api/say' ? new Promise((then) => { refuse = () => then({ ok: false, status: 409, json: async () => ({ error: 'No.' }) }); }) : at_once(path, given));
        await type('Mind the email'); await key('Enter'); await type('/f'); out.push(open());
        refuse(); await settle(); out.push(open(), box.value);
        globalThis.fetch = at_once; await key('Enter'); out.push(posts);
    """)
    assert got == [["/fresh", "/fresh"], None, "Mind the email\n/f", ["say: Mind the email\n/f"]]


def test_a_message_taken_back_is_not_lost_if_a_command_was_begun_meanwhile():
    got = play("""
        entries = [one]; hears.then({ ...none(), rev: ++rev, entries }); await settle();
        const at_once = globalThis.fetch; let done;
        globalThis.fetch = (path, given) => (path === '/api/take_back' ? new Promise((then) => { done = () => then({ ok: true, status: 200, json: async () => ({}) }); }) : at_once(path, given));
        $$('above').querySelector('button').onclick(); await settle(); await type('/f'); out.push(open());
        done(); await settle(); out.push(open(), box.value);
    """, one={**entry(1, by="owner", text="Mind the email", state="waiting"), "conversation": "talk"})
    assert got == [["/fresh", "/fresh"], None, "Mind the email\n/f"]


TWO_PROJECTS = """
answers.state = () => ({ ...none(), rev, problem: '',
  projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }, { id: 'q', rev: 1, name: 'garden', folders: [], settings: '' }],
  conversations: [{ id: 'talk', rev: 1, project: 'p', seen: 99 }, { id: 'other', rev: 1, project: 'q', seen: 99 }] });
answers.conversation = (path) => ({ entries: path.includes('talk') ? entries : [], decisions: [], earlier: 0, more: false });
const place = (name) => $$('tree').querySelectorAll('.lead').find((el) => el.textContent.includes(name));
const goes = async (name) => { $$('back').onclick(); await settle(); if (name) { place(name).onclick(); await settle(); } };
const written = () => [box.value, JSON.parse(kept['ae-drafts'] || '{}')];
let reply;
"""
WAITS = {**entry(1, by="owner", text="Mind the email", state="waiting"), "conversation": "talk"}


@pytest.mark.parametrize("name, answer", [("take_back", "{ ok: true, status: 200, json: async () => ({}) }"),
                                          ("say", "{ ok: false, status: 409, json: async () => ({ error: 'No.' }) }")])
@pytest.mark.parametrize("draft", ["", "And the receipt"])
@pytest.mark.parametrize("others", ["", "Water the beds"])
@pytest.mark.parametrize("to", ["garden", "", "shop"])
def test_a_message_that_comes_back_lands_in_the_project_it_was_written_in(name, answer, draft, others, to):
    """Taken back or refused, wherever they went before ae replied. Nothing they wrote anywhere is lost."""
    away, back = play("""
        await goes('garden'); await type(others); await goes('shop');
        hears.then({ ...none(), rev: ++rev, entries: name === 'take_back' ? [one] : [] }); await settle();
        const at_once = globalThis.fetch;
        globalThis.fetch = (path, given) => (path === `/api/${name}` ? new Promise((then) => { reply = () => then(""" + answer + """); }) : at_once(path, given));
        if (name === 'say') { await type('Mind the email'); await key('Enter'); await type(draft); } else { await type(draft); $$('above').querySelector('button').onclick(); await settle(); }
        await goes('garden'); if (to !== 'garden') await goes(to);
        if (to !== 'shop') $$('name').focus(); // as on a phone
        const focused = document.activeElement;
        reply(); await settle();
        out.push([...written(), document.activeElement === focused, to ? null : place('shop').textContent.includes('draft')]);
        await goes('shop'); out.push(box.value);
    """, setup=TWO_PROJECTS, name=name, draft=draft, others=others, to=to, one=WAITS)
    whole = f"Mind the email\n{draft}" if draft else "Mind the email"
    in_box, drafts, stays, listed = away
    assert drafts == {"talk": whole, **({"other": others} if others else {})}
    assert back == whole and stays
    if to:
        assert in_box == {"garden": others, "shop": whole}[to]
    else:
        assert listed  # the list says at once that there's a draft


def test_the_first_escape_closes_the_list_and_the_second_stops_the_lead():
    got = play("""
        hears.then({ ...none(), rev: ++rev, sessions: [{ id: 's', rev, conversation: 'talk', state: 'working', why: '' }] }); await settle();
        await type('/f'); await key('Escape'); out.push([...posts]); await key('Escape'); out.push(posts, box.value);
    """)
    assert got == [[], ["stop"], "/f"]


def test_leaving_the_box_closes_it_but_leaving_the_window_does_not():
    got = play("""
        await type('/'); box.onblur(); out.push(open() !== null);
        document.activeElement = document.body; box.onblur(); out.push(open(), box.value);
        await type('/w'); $$('back').onclick(); await settle(); out.push(open(), JSON.parse(kept['ae-drafts']));
    """)
    assert got == [True, None, "/", None, {"talk": "/w"}]


def test_a_screen_reader_is_told_of_the_list_and_of_the_marked_one():
    got = play("""
        const at = () => { const id = box.attrs['aria-activedescendant'], el = id && $$(id); return [box.attrs['aria-controls'] || '', el ? el.querySelector('b').textContent : '', tell.textContent]; };
        await type('/'); out.push(at(), $$(box.attrs['aria-controls']).attrs.role, list.querySelectorAll('li').map((el) => el.attrs.role));
        await key('ArrowDown'); out.push(at());
        await type('/f'); out.push(at()); await type('/fx'); out.push(at()); await type(''); out.push(at());
    """)
    several = "4 commands. Up and down choose, Enter takes one."
    assert got == [["commandlist", "/where", several], "listbox", ["option"] * 4, ["commandlist", "/more", several],
                   ["commandlist", "/fresh", "1 command. Enter takes it."],
                   ["", "", "No command begins with /fx."], ["", "", ""]]


def test_a_draft_stays_when_a_command_below_the_box_is_pressed():
    got = play("await type('Mind the email'); $$('keys').querySelectorAll('button')[3].onclick(); await settle(); "
               "out.push(posts, box.value);")
    assert got == [["fresh"], "Mind the email"]


def test_what_is_typed_is_shown_as_text():
    assert play("await type('/<b>x'); out.push(list.querySelectorAll('b').length, open());") == [
        0, "No command begins with /<b>x."]


def test_the_marked_one_has_an_outline_where_colours_are_taken_off():
    """As in Windows' high contrast."""
    css = RULES.with_name("look.css").read_text(encoding="utf-8")
    assert re.search(r'#commands li\[aria-selected="true"\] \{[^}]*outline: 1px solid', css)


def test_the_box_says_which_list_it_has():
    html = RULES.with_name("index.html").read_text(encoding="utf-8")
    assert re.search(r'<textarea id="say"[^>]* aria-autocomplete="list"', html)
    assert re.search(r'<form id="line">\s*<div id="commands" hidden></div>', html)


def test_a_helper_that_is_at_work_after_the_turn_is_shown_and_can_be_stopped():
    got = play("""
        const helps = async (state) => {
          hears.then({ ...none(), rev: ++rev, sessions: [{ id: 's', rev, conversation: 'talk', state: 'ready', tool: 'claude' }], entries: [{ ...one, conversation: 'talk', rev, state }] }); await settle();
          out.push([$$('lead').textContent.trim(), $$('stop').hidden, !$$('live').hidden && $$('doing').textContent === 'Asking a helper: Check the tides…']);
        };
        await helps('going'); $$('stop').onclick(); await settle(); out.push(posts.splice(0)); await helps('failed');
    """, one=entry(1, "activity", "lead", "Check the tides", what="helper"))
    at_work, posted, over = got
    assert at_work[0].endswith("lead: has a helper at work") and at_work[1:] == [False, True]
    assert posted == ["stop"]
    assert over[0].endswith("lead: ready") and over[1:] == [True, False]
