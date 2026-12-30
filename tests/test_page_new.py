"""The screen that "+ New" opens, as the real page runs it (in Node, with the stand-ins of `test_page_copy`)."""

import json
import subprocess

import pytest
from test_page_copy import BROWSER
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

# What the new page asks for. `posted` is what it sent, and `lost` how many answers to "Start chat" don't get through.
SETUP = r"""
Object.assign(kept, stored);
location.hash = at;
const heard = {};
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
  if (name === 'start_chat' && lost) { lost -= 1; throw new Error('gone'); }
  if (name === 'here') await new Promise((then) => { receipt = then; });
  const said = await (answers[name] || (() => ({ id: 'made', rev: 1, project: 'p' })))(path);
  return { ok: true, status: 200, json: async () => said };
};
const parts = () => { const start = document.getElementById('start'); return { box: start.querySelector('textarea'), where: start.querySelector('select'), form: start.querySelector('form') }; };
const write = (words) => { const { box } = parts(); box.value = words; box.oninput(); };
const submit = async () => { parts().form.onsubmit({ preventDefault() {} }); await settle(); };
const tries = () => posted.filter(([name]) => name === 'start_chat').map(([, body]) => body);
"""


def page(scenario, stored=None, at="#new", phone=False):
    given = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": stored or {}, "at": at, "phone": phone}.items())
    code = f"{BROWSER}{given}{SETUP}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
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
        parts().where.value = 'q'; await submit();
        parts().where.value = 'p'; write('Fix the till'); await submit();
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
