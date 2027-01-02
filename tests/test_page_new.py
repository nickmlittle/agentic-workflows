"""The screen that "+ New" opens, as the real page runs it (in Node, with the stand-ins of `test_page_copy`)."""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

# What the new page asks for. `posted` is what it sent, and `lost` how many answers to a start don't get through.
SETUP = r"""
Object.assign(kept, stored);
location.hash = at;
const heard = globalThis.heard = {};
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
globalThis.matchMedia = (what) => ({ matches: phone && what.includes('899'), addEventListener() {} });
globalThis.scrollTo = () => {};
document.createElementNS = (space, tag) => document.createElement(tag);
document.querySelectorAll = () => [];
const posted = [];
let lost = 0, receipt = null;
answers.state = () => ({ ...none(), rev, problem: '', projects: ['p', 'q'].map((id) => ({ id, rev: 1, name: id, folders: [], settings: '' })) });
answers.now = () => ({ at: 'then', waits: [], planned: [], pressed: [], settled: [], projects: [], done: [], decided: [], opens: {}, running: 0, stopped: false });
globalThis.fetch = async (path, given = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (!name) return { text: async () => '' };
  if (given.body) posted.push([name, JSON.parse(given.body)]);
  if ((name === 'start_chat' || name === 'start_flow') && lost) { lost -= 1; throw new Error('gone'); }
  if (name === 'here') await new Promise((then) => { receipt = then; });
  const said = await (answers[name] || (() => ({ id: 'made', rev: 1, project: 'p' })))(path);
  return { ok: true, status: 200, json: async () => said };
};
const start = () => document.getElementById('screens');
// The box for one's own words, under the flows.
const parts = () => ({ box: start().querySelector('form.composer textarea'), where: start().querySelector('select[id="start-where"]'), form: start().querySelector('form.composer') });
const write = (words) => { const { box } = parts(); box.value = words; box.oninput(); };
const send_to = (project) => { const { where } = parts(); where.value = project; where.onchange(); };
const submit = async () => { parts().form.onsubmit({ preventDefault() {} }); await settle(); };
const tries = (of = 'start_chat') => posted.filter(([name]) => name === of).map(([, body]) => body);
// A flow: the choice that opens it, and what's asked under it.
const picks = () => start().querySelectorAll('button.choice');
const open = () => picks().find((one) => one.textContent.startsWith('Quick bug fix')).onclick();
const setup = () => start().querySelectorAll('form.setup').find((one) => one.querySelector('textarea[id="new-what-bug"]'));
const choose = (project) => { const where = setup().querySelector('select'); where.value = project; where.onchange(); };
const describe = (words) => { const box = setup().querySelector('textarea'); box.value = words; box.oninput(); };
const way = (value) => { const one = setup().querySelectorAll('input').find((each) => each.value === value || each.getAttribute('value') === value); one.checked = true; one.onchange(); };
const go = async () => { setup().onsubmit({ preventDefault() {} }); await settle(); };
const missing = () => setup().querySelector('p.trouble')?.textContent ?? '';
"""


def page(scenario, stored=None, at="#new", phone=False, before=""):
    given = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": stored or {}, "at": at, "phone": phone}.items())
    code = f"{BROWSER}{given}{SETUP}{before}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def test_a_try_that_wasnt_answered_is_sent_again_as_it_was_also_after_a_reload():
    """ae may have saved it, so anything else would make a second chat with the same request."""
    stored, first = page("lost = 1; write('Fix the till'); await submit(); out.push(kept, tries()[0]);")
    again, left = page("out.push(parts().box.value); await submit(); out.push(tries(), kept['ae-drafts']);", stored)[1:]
    assert first == {"project": "p", "words": "Fix the till", "once": first["once"]}
    assert again == [first] and json.loads(left) == {"new:where": "p"}


def test_an_edited_try_gets_a_chat_of_its_own_and_going_back_gets_the_first_one():
    sent, = page("""
        lost = 3;
        write('Fix the till'); await submit();
        write('Fix the till today'); await submit();
        send_to('q'); await submit();
        send_to('p'); write('Fix the till'); await submit();
        out.push(tries());
    """)
    assert [(one["project"], one["words"]) for one in sent] == [
        ("p", "Fix the till"), ("p", "Fix the till today"), ("q", "Fix the till today"), ("p", "Fix the till")]
    assert len({one["once"] for one in sent[:3]}) == 3 and sent[3] == sent[0]


@pytest.mark.parametrize("phone", [True, False])
def test_new_is_drawn_without_waiting_for_the_read_receipt(phone):
    before, on, focused, asked = page("""
        out.push(document.body.dataset.view);
        location.hash = '#new';
        heard.hashchange[0]({ oldURL: 'http://ae/new/index.html' }); await settle();
        out.push(document.body.dataset.view, document.activeElement === parts().box, posted.map(([name]) => name));
    """, at="", phone=phone)
    assert (before, on) == ("now", "new") and focused is not phone and asked == ["here"]


def test_new_offers_the_drawings_flows_and_those_that_can_be_started_open():
    kinds, offered, steer, shut, opened, shut_again = page("""
        out.push(start().querySelectorAll('h2').map((one) => one.textContent));
        out.push(picks().map((one) => [one.querySelector('b').textContent, one.querySelector('span').textContent, one.getAttribute('disabled') === null]));
        out.push(start().querySelectorAll('p.muted').at(-1).textContent);
        out.push(!setup());
        open(); await settle(); out.push(!setup());
        open(); await settle(); out.push(!setup());
    """)
    assert kinds == ["Flows", "Shape", "Improve", "Fix", "Steer"]
    assert offered == [
        ["New feature", "Talk it through, approve a design, then it's built.", True],
        ["App walkthrough", "Point at what's wrong with your app, and pick what to change.", True],
        ["Repo review Later", "Find old history the repo doesn't need, and pick what goes.", False],
        ["Quick bug fix", "Find why, fix it, try it.", True]]
    assert steer == "No flow here yet. Say it in your own words."
    assert (shut, opened, shut_again) == (True, False, True)


def test_a_fix_says_whats_missing_and_starts_nothing():
    first, nothing, blank, sent = page("""
        open();
        await go(); out.push(missing());
        choose('q'); await go(); out.push(missing());
        describe('   '); await go(); out.push(missing(), tries('start_flow'));
    """)
    assert (first, nothing, blank) == ("Choose a project.", "Say what goes wrong.", "Say what goes wrong.")
    assert sent == []


def test_a_fix_is_started_with_its_project_words_and_way_and_its_chat_is_opened():
    sent, at, chats, left = page("""
        open(); choose('q'); describe('  The map is grey at night  '); way('merge'); await go();
        out.push(tries('start_flow'), location.hash, tries(), kept['ae-drafts']);
    """)
    once = sent[0]["once"]
    assert sent == [{"project": "q", "kind": "bug", "words": "The map is grey at night", "mode": "merge", "once": once}]
    assert at == "#chat/made" and chats == [] and json.loads(left) == {"new:mode": "merge"}


def test_a_fix_that_wasnt_answered_is_sent_again_as_it_was_and_a_changed_one_anew():
    stored, first, told = page("""
        lost = 1; open(); choose('p'); describe('Fix the till'); await go();
        out.push(kept, tries('start_flow')[0], missing());
    """)
    assert first == {"project": "p", "kind": "bug", "words": "Fix the till", "mode": "prove", "once": first["once"]}
    assert told  # they're told that it didn't get through, where they pressed
    again, other = page("""
        open(); lost = 1; await go(); out.push(tries('start_flow')[0]);
        way('merge'); await go(); out.push(tries('start_flow')[1]);
    """, stored)
    assert again == first
    assert other["mode"] == "merge" and other["once"] != first["once"]


def test_a_fix_that_wasnt_answered_is_still_the_same_one_after_another_chat_is_started():
    """ae may have made it, so a new id would make a second chat with the same flow."""
    sent, = page("""
        lost = 1; open(); choose('p'); describe('Fix the till'); await go();
        write('Something else'); await submit();
        location.hash = '#new'; await go(); out.push(tries('start_flow'));
    """)
    assert len(sent) == 2 and sent[1] == sent[0]


def test_the_next_fix_has_its_project_picked_anew():
    before, after = page("""
        open(); choose('q'); describe('Fix the till'); out.push(setup().querySelector('select').value);
        await go(); location.hash = '#new'; heard.hashchange[0]({ oldURL: 'http://ae/new/index.html#chat/made' }); await settle(); open(); await settle(); out.push(setup().querySelector('select').value);
    """)
    assert (before, after) == ("q", "")


def test_a_new_feature_is_started_from_shape_with_its_project_and_words():
    steps, missing, sent, at = page("""
        picks().find((one) => one.textContent.startsWith('New feature')).onclick();
        await settle(); const form = start().querySelector('form.setup');
        out.push(form.querySelector('p.muted').textContent);
        const send = async () => { form.onsubmit({ preventDefault() {} }); await settle(); };
        const on = form.querySelector('select');
        on.value = 'q'; on.onchange(); await send(); out.push(form.querySelector('p.trouble').textContent);
        const what = form.querySelector('textarea'); what.value = 'Gift cards'; what.oninput(); await send();
        out.push(tries('start_flow'), location.hash);
    """)
    assert steps == "Steps: Interview, Design (or a worked example, if it's back end only), Can it be built, then a build on Plan and backlog."
    assert missing == "Say what people should be able to do."
    assert sent == [{"project": "q", "kind": "feature", "words": "Gift cards", "mode": "prove", "once": sent[0]["once"]}]
    assert at == "#chat/made"
