"""The lead's commands on the new screens (ticket 362), as the real page runs them (in Node, with the stand-ins of
`test_page_new`). The words are those of `docs/drawings/355-todays-rest/v2.html`."""

import json
import subprocess

import pytest
from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
from test_page_new import NEW as SCREENS

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

CHAT = r"""
let entries_ = [], state_ = 'ready', chats = [{ id: 'c1', rev: 1, project: 'p', seen: 99, made: '1' }], attempts = [], tasks = [], down = false;
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: chats, attempts, tasks,
  sessions: [{ id: 's', rev: 1, conversation: 'c1', state: state_, tool: 'claude' }] });
answers.conversation = () => ({ entries: entries_, decisions: [], earlier: 0, more: false, of: {} });
const screen = () => document.getElementById('chat');
const box = () => screen().querySelector('textarea');
const slash = () => screen().querySelector('button.slash');
const list = () => screen().querySelector('ul.commands');
const rows = () => list().querySelectorAll('li').map((el) => [el.querySelector('b').textContent, el.querySelector('span').textContent]);
const names = () => (list() ? rows().map(([name]) => name) : null);
const marked = () => list().querySelectorAll('li').filter((el) => el.getAttribute('aria-selected') === 'true').map((el) => el.querySelector('b').textContent).join();
const type = async (words) => { box().value = words; box().hears_input(); await settle(); };
const key = async (name) => { const e = { key: name, shiftKey: false, isComposing: false, repeat: false, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } }; box().hears_keydown(e); await settle(); return e.defaultPrevented; };
const pick = async (name) => { list().querySelectorAll('li').find((el) => el.querySelector('b').textContent === name).onclick(); await settle(); };
const opens = async () => { slash().onclick(); await settle(); };
const sent = () => posted.filter(([name]) => ['say', 'fresh'].includes(name)).map(([name, body]) => (name === 'say' ? body.text : name));
const said = () => screen().textContent;
"""


def page(scenario, before="", at="#chat/c1", phone=False):
    code = (f"{BROWSER}const stored = {{}}, at = {json.dumps(at)}, phone = {json.dumps(phone)};\n{SETUP}{CHAT}{before}const out = [];\n"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle(); await settle();\n{scenario}\n"
            "process.stdout.write(JSON.stringify(out)); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def test_the_slash_button_lists_the_four_commands_as_drawn():
    listed, = page("await opens(); out.push(rows());")
    assert listed == [["/where", "Where things stand"], ["/more", "The rest of the last answer"],
                      ["/refine", "Refine the backlog"], ["/fresh", "Start a new lead. Everything said stays on this page"]]


@pytest.mark.parametrize("name, goes", [
    ("/where", "Where do things stand?"), ("/more", "Give me the rest of your last answer."),
    ("/refine", "Let's refine the backlog."), ("/fresh", "fresh")])
def test_each_does_what_it_does_on_todays_page_and_leaves_a_half_typed_message(name, goes):
    got, left, open_ = page(f"await type('half a mess'); await opens(); await pick('{name}'); out.push(sent(), box().value, names());")
    assert (got, left, open_) == ([goes], "half a mess", None)


def test_typing_narrows_it_and_enter_takes_the_marked_one_and_clears_what_was_typed():
    narrowed, marks, got, left = page("""
        await type('/'); out.push(names());
        await key('ArrowDown'); await key('ArrowDown'); out.push(marked()); await key('ArrowUp');
        await type('/re'); await key('Enter'); out.push(sent(), box().value);
    """)[0:4]
    assert narrowed == ["/where", "/more", "/refine", "/fresh"] and marks == "/refine"
    assert got == ["Let's refine the backlog."] and left == ""


def test_escape_shuts_the_list_and_pressing_the_button_again_does_too():
    shut, typed, again = page("""
        await type('/'); await key('Escape'); out.push(names(), box().value);
        await type(''); await opens(); await opens(); out.push(names());
    """)
    assert (shut, typed, again) == (None, "/", None)


def test_a_command_there_is_none_of_says_so_and_sends_nothing():
    got, left, words = page("await type('/tmp'); await key('Enter'); out.push(sent(), box().value, said());")
    assert got == [] and left == "/tmp" and "There's no /tmp. There's /where, /more, /refine, /fresh." in words


def test_fresh_while_the_lead_is_at_work_starts_none():
    got, words = page("await type('/fresh'); await key('Enter'); out.push(sent(), said());", "state_ = 'working';")
    assert got == [] and "Once it's finished, or after you stop it." in words


def test_while_ae_is_not_running_a_command_stays_in_the_box():
    got, left, words = page("""
        answers.state = () => { throw new Error('gone'); }; await stops(); await type('/where'); await key('Enter');
        out.push(sent(), box().value, said());
    """)
    assert got == [] and left == "/where" and "Nothing can be sent until ae is back." in words


def test_a_builders_chat_has_no_commands():
    none_, typed = page("out.push(slash() ?? null); await type('/'); out.push(names());", """
        chats = [{ id: 'c1', rev: 1, project: 'p', seen: 99, made: '1', attempt: 'a1' }];
        attempts = [{ id: 'a1', rev: 1, task: 't1', role: 'builder', number: 1 }];
        tasks = [{ id: 't1', rev: 1, project: 'p', title: 'Gift notes', state: 'active' }];
        answers.work = () => ({ work: { task: { ...tasks[0], held: '', paused: false, agreed: {} }, stages: [], attempts, evidence: [], findings: [], decisions: [], next: { do: 'owner' }, switch: {} }, worker_conversations: [] });
    """)
    assert (none_, typed) == (None, None)


def test_a_new_lead_can_be_asked_what_it_was_told():
    shut, opened = page("""
        out.push(said()); await screen().querySelectorAll('button').find((one) => one.textContent === 'What it was told').onclick(); await settle();
        out.push(said());
    """, "entries_ = [{ id: 'e1', conversation: 'c1', place: 1, kind: 'note', by: 'ae', text: '', state: 'done', made: '2026-01-01', data: { how: 'fresh', told: 'Your decisions: refunds go back to the card.' } }];")
    assert "A new lead starts here. Everything said so far stays on this page." in shut
    assert "refunds go back" not in shut and "refunds go back" in opened


def test_pressing_the_button_leaves_a_message_that_only_begins_like_a_command():
    opened, got, left = page("""
        await type('/tmp/notes'); await opens(); out.push(box().value);
        await pick('/where'); out.push(sent(), box().value);
    """)
    assert (opened, got, left) == ("/tmp/notes", ["Where do things stand?"], "/tmp/notes")


def test_a_half_typed_command_stays_until_one_is_taken():
    opened, shown, got, left = page("""
        await type('/re'); await opens(); out.push(box().value, names()); await opens(); await pick('/refine'); out.push(sent(), box().value);
    """)
    assert (opened, got, left) == ("/re", ["Let's refine the backlog."], "") and shown is None
