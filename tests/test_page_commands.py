"""The list of commands that opens on typing "/" to the lead, and the words beside the three below the box.

The page runs in Node with the stand-ins of `test_page_copy`. So this shows what's drawn and what a key or a press does,
and not how it looks: for that, open it with `scripts/try_page.py`.
"""


import pytest
from test_page_copy import page
from test_page_rules import NODE, entry, js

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


ASKED = """
let time = 1e12; Date.now = () => time;
"""
OPEN = {"id": "d", "rev": 1, "conversation": "talk", "session": "s", "ask": "a", "kind": "question", "state": "open", "question": "Build it?",
        "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}], "many": False,
        "choices": None, "words": "", "about": {}, "pick": "", "pick_why": "", "replaces": ""}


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
