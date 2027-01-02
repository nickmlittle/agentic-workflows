"""The screen of a merge, as the real page runs it (in Node, with the stand-ins of `stand_in`)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from stand_in import BROWSER
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

sys.path.append(str(Path(__file__).parent / "gate"))
from test_page_work import attempt, work  # noqa: E402

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
location.hash = at;
globalThis.scrollTo = () => {};
document.createElementNS = (space, tag) => document.createElement(tag);
document.querySelectorAll = () => [];
const replaced = [];
location.replace = (to) => { replaced.push(to); };
const heard = {};
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
const conversations = [{ id: 'lead', rev: 1, project: 'p', seen: 99 }];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations });
answers.now = () => ({ at: 'then', waits, planned: [], pressed: [], settled: [], projects: [], done: [], decided: [], flows: [], opens: {}, running: 1, stopped: false });
const { next, waits: held, doing, ...record } = given;
let talks = [];
answers.work = () => ({ work: record, worker_conversations: talks, next, waits: held, doing, review: null, checking: null, last_checks: null, last_times: {}, landing: null, pictures: [] });
globalThis.fetch = async (path, asked = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (!name) return { text: async () => '' };
  const said = await (answers[name] || (() => ({})))(path);
  return { ok: true, status: 200, json: async () => said };
};
const screen = () => document.getElementById('chat');
const box = () => screen().querySelector('textarea');
const step = async (name) => { screen().querySelectorAll('button').find((one) => one.getAttribute('data-f') === `step:${name}`).onclick(); await settle(); };
"""


def page(scenario, given, at="#work/t/merge", waits=()):
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"given": given, "at": at, "waits": list(waits)}.items())
    code = f"{BROWSER}{names}{SETUP}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def merging(**more):
    return work("done", [attempt("build"), attempt("first review"), attempt("fix")],
                skipped=("second review", "final fixes"), **more)


def test_the_box_of_a_merge_keeps_the_keyboard_while_it_is_typed_in():
    focused, typed = page("""
        box().focus();
        for (const words of ['W', 'Wa', 'Wait']) { box().value = words; box().oninput(); await settle(); out.push(document.activeElement === box()); }
        out.push(box().value);
    """, merging())[-2:]
    assert focused is True and typed == "Wait"


def test_the_merge_comes_back_after_a_step_that_was_left_out_was_looked_at():
    left, back = page("""
        await step('second review'); out.push([screen().querySelectorAll('p.quietline').some((one) => one.textContent.startsWith('Left out')), Boolean(box())]);
        await step('done'); out.push([screen().querySelectorAll('p.quietline').some((one) => one.textContent.startsWith('Left out')), Boolean(box())]);
    """, merging())
    assert left == [True, False] and back == [False, True]


def test_a_step_that_was_tapped_early_opens_its_agent_once_there_is_one():
    this = work("first review", [attempt("build"), attempt("first review", state="going")])
    before, after = page("""
        await step('fix'); out.push(screen().textContent.includes('Not started'));
        talks = [{ id: 'c-fix', attempt: 'fix-1' }];
        record.attempts.push({ ...record.attempts[0], id: 'fix-1', stage: 'fix', state: 'going' });
        hears.then({ ...none(), rev: ++rev }); await settle();
        out.push(replaced.at(-1) || '');
    """, this)
    assert before is True and after == "#chat/c-fix"


def test_a_merge_that_waits_on_now_has_a_way_to_its_steps():
    wait = {"decision": "d1", "kind": "merge", "project": "p", "conversation": "lead", "task": "t", "title": "No plastic",
            "question": "Merge it?", "about": {"title": "No plastic"}, "options": [{"id": "yes", "label": "Yes", "detail": ""}],
            "pick": [], "pick_why": "", "many": False, "stream": None, "ticket": "31", "plan": False}
    found, = page("""
        out.push(document.getElementById('screens').querySelector('.pane').querySelectorAll('a').map((one) => one.getAttribute('href')));
    """, merging(), at="#now/d1", waits=[wait])
    assert "#work/t/merge" in found


def test_a_piece_of_work_is_on_the_layout_of_a_talk_and_news_leaves_its_box_where_it_is():
    layout, back, kept = page("""
        const talk = screen().querySelectorAll('section').find((one) => one.className.split(' ').includes('chat'));
        out.push(Boolean(talk?.querySelector('h1') && talk.querySelector('.talk') && talk.querySelector('.steps')));
        screen().querySelectorAll('button').find((one) => one.getAttribute('aria-label') === 'Back').onclick({}); out.push(location.hash);
        location.hash = at; const had = box(); hears.then({ ...none(), rev: ++rev }); await settle(); out.push(box() === had);
    """, merging())
    assert layout is True and back == "#now" and kept is True
