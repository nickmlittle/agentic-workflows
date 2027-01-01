"""Plan and backlog on the page: what it shows, and what each press asks ae to do."""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
location.hash = at;
const heard = {};
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
globalThis.matchMedia = (what) => ({ matches: phone && what.includes('899'), addEventListener() {} });
globalThis.scrollTo = () => {};
document.createElementNS = (space, tag) => document.createElement(tag);
document.querySelectorAll = () => [];
El.prototype.focus = function () { document.activeElement = this; };
const posted = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [] });
answers.now = () => ({ at: 'then', waits: [], planned: [], pressed: [], settled: [], projects: [], done: [], decided: [], opens: {}, running: 0, stopped: false, starts: [], worked: [] });
answers.live = () => view;
globalThis.fetch = async (path, given = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (!name) return { text: async () => '' };
  if (given.body) posted.push([name, JSON.parse(given.body)]);
  if (given.body && refused) return { ok: false, status: 400, json: async () => ({ error: refused }) };
  const said = given.body ? { ...(after || view), said: 'Done that.', undo: { press: 'u1', words: 'Done that.' } } : await (answers[name] || (() => ({})))(path);
  return { ok: true, status: 200, json: async () => said };
};
const main = () => document.getElementById('main');
const byF = (f) => main().querySelector(`[data-f="${f}"]`);
const tap = async (f) => { byF(f).onclick({ preventDefault() {} }); await settle(); };
const type = (f, words) => { const box = byF(f); box.value = words; box.oninput?.(); };
const submit = async (cls) => { main().querySelectorAll('form').find((one) => one.className === cls).onsubmit({ preventDefault() {} }); await settle(); };
const heads = () => main().querySelectorAll('h2').map((one) => one.textContent);
"""


def ticket(id, title, type="feature", text=""):
    return {"id": id, "title": title, "type": type, "text": text, "level": "everyday"}


BUILD = {"id": "b1", "name": "New look", "outcome": "Every page has it.", "look": "draft", "why": "", "tries": 0,
         "minutes": 0, "design": None, "checking": False,
         "tickets": [ticket("1", "New header", "improvement"), ticket("2", "Wishlist"), ticket("3", "Gift cards")]}
VIEW = {"project": "p", "problem": "", "builds": [BUILD], "backlog": [ticket("4", "Emails arrive twice", "bug")],
        "dropped": [{"id": "9", "title": "Old idea"}], "undo": None, "running": []}


def page(scenario, view=VIEW, phone=False, refused="", at="#plan/p", after=None):
    given = "".join(f"let {name} = {json.dumps(value)};\n" for name, value in
                    {"view": view, "at": at, "phone": phone, "refused": refused, "after": after}.items())
    code = f"{BROWSER}{given}{SETUP}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def test_the_projects_menu_leads_to_it_and_it_lists_builds_above_the_backlog():
    href, heads, text = page("""
        out.push(document.getElementById('side').querySelector('[data-f="plan:p"]') ? '' : 'shut');
        await (async () => { document.getElementById('side').querySelector('[data-f="menu:p"]').onclick(); await settle(); })();
        out[0] = document.getElementById('side').querySelector('[data-f="plan:p"]').attrs.href;
        out.push(heads(), main().textContent);
    """)
    assert href == "#plan/p" and heads == ["New look", "Backlog"]
    for words in "Not reviewed · 3 tickets", "Every page has it.", "1 ticket, most wanted first", "Dropped, 1", "new feature":
        assert words in text
    assert "Start building" not in text  # nothing can start before the lead has looked


@pytest.mark.parametrize("phone", [False, True])
def test_you_split_your_ui_first_example_into_two_builds_on_the_page(phone):
    """1. "You split your UI-first example into two builds on the page, without the lead"."""
    head, *rest = BUILD["tickets"]
    split = {**VIEW, "builds": [{**BUILD, "tickets": [head]},
                                {**BUILD, "id": "b2", "name": "New look: follow-up", "outcome": "", "tickets": rest}]}
    posts, said, heads, builds = page("""
        await tap('select');
        const pick = async (id) => { const box = byF(`sel:${id}`); box.checked = true; box.onchange(); await settle(); };
        await pick('2'); await tap('selallnew'); await tap('selnew');
        out.push(posted, main().textContent, heads(), main().querySelectorAll('section').map((one) => one.querySelectorAll('li').map((li) => li.dataset.ticket)));
    """, phone=phone, after=split)
    assert heads == ["New look", "New look: follow-up", "Backlog"] and builds[:2] == [["1"], ["2", "3"]]
    assert posts == [["live_move", {"project": "p", "tickets": ["2", "3"], "to": "new", "after": "b1"}]]
    assert "Done that." in said and "Undo" in said


def test_a_jotted_ticket_keeps_its_label_and_its_words_until_its_taken():
    posts, kept, words = page("""
        type('newticket', 'Saved addresses'); await tap('new:bug'); await submit('lp-adder');
        out.push(posted, byF('newticket').value, main().textContent);
    """, refused="The tickets can't be reached.")
    assert posts == [["live_add", {"project": "p", "title": "Saved addresses", "label": "bug"}]]
    assert kept == "Saved addresses" and "The tickets can't be reached." in words
    posts, kept = page("type('newticket', 'Saved addresses'); await submit('lp-adder'); out.push(posted, byF('newticket').value);")
    assert posts == [["live_add", {"project": "p", "title": "Saved addresses"}]] and kept == ""


def test_the_presses_on_a_ticket_and_undo():
    posts, = page("""
        await tap('t:4'); await tap('v:4'); await tap('add:4:b1') ;
    """.replace("add:4:b1", "to:b1") + """
        await tap('t:2'); await tap('m:2'); await tap('top'); await tap('t:2'); await tap('m:2'); await tap('here');
        await tap('t:1'); await tap('m:1'); await tap('down'); await tap('t:4'); await tap('m:4'); await tap('drop');
        await tap('dropped'); await tap('back:9'); await tap('undo');
        out.push(posted.map(([name, { project, ...rest }]) => [name, rest]));
    """)
    assert posts == [
        ["live_move", {"tickets": ["4"], "to": "b1"}],
        ["live_move", {"tickets": ["2"], "to": "b1", "top": True}],
        ["live_move", {"tickets": ["2", "3"], "to": "new", "after": "b1"}],
        ["live_move", {"tickets": ["1"], "to": "b1", "before": "3"}],
        ["live_drop", {"ticket": "4"}],
        ["live_put_back", {"ticket": "9"}],
        ["live_undo", {"press": "u1"}]]


def test_an_edit_sends_only_what_changed_and_a_split_sends_both_titles():
    posts, = page("""
        await tap('t:4'); await tap('editw:4'); type('edit:text', 'Now and then.'); await submit('lp-more');
        await tap('m:4'); await tap('split'); await submit('lp-more');
        out.push(posted.map(([name, { project, ...rest }]) => [name, rest]));
    """)
    assert posts == [["live_edit", {"ticket": "4", "text": "Now and then."}],
                     ["live_split", {"ticket": "4", "first": "Emails arrive twice: first part",
                                     "second": "Emails arrive twice: the rest"}]]


def test_several_are_added_to_a_build_and_a_build_is_cancelled():
    posts, said = page("""
        await tap('pick:b1'); const box = byF('p:4'); box.checked = true; box.onchange(); await settle(); await tap('pickadd');
        await tap('b:b1'); await tap('fin:b1'); out.push(0); out.pop();
        const panel = main().textContent; await tap('dofinish');
        out.push(posted.map(([name, { project, ...rest }]) => [name, rest]), panel);
    """)
    assert posts == [["live_move", {"tickets": ["4"], "to": "b1"}], ["live_cancel", {"build": "b1", "to": "backlog"}]]
    assert "Nothing has merged. 3 tickets not started." in said


def test_an_empty_one_says_so_and_one_that_couldnt_be_read_says_why():
    empty, = page("out.push(main().textContent);", view={**VIEW, "builds": [], "backlog": [], "dropped": []})
    assert "Nothing in the backlog" in empty
    broken, = page("out.push(main().textContent);", view={**VIEW, "builds": None, "backlog": None, "problem": "No GitHub."})
    assert "No GitHub." in broken and "Try again" in broken


def test_an_untouched_field_isnt_sent_back_over_a_newer_one_and_a_failed_undo_can_be_pressed_again():
    posts, = page("""
        await tap('t:4'); await tap('editw:4');
        view.backlog[0].text = 'Written by the lead.';
        type('edit:name', 'Emails twice'); await submit('lp-more'); out.push(posted.map(([, body]) => body));
    """)
    assert posts == [{"project": "p", "ticket": "4", "title": "Emails twice"}]
    again, = page("""
        await tap('t:4'); await tap('m:4'); await tap('drop'); refused = 'No GitHub.'; await tap('undo');
        out.push(Boolean(byF('undo')));
    """)
    assert again


def a_build(**more):
    return {**VIEW, "builds": [{**BUILD, **more}]}


@pytest.mark.parametrize("look,words,button", [
    ({"look": "draft"}, "Not reviewed · 3 tickets", "review:b1"),
    ({"look": "looking"}, "Being reviewed", None),
    ({"look": "ready", "minutes": 90}, "Not started · 3 tickets · about 1 h 30", "start:b1"),
    ({"look": "plan", "why": "It needs a plan first."}, "It needs a plan first.", "plan:b1"),
    ({"look": "question", "why": "What should change?"}, "1 question", "answer:b1"),
    ({"look": "failed", "why": "Claude is out of reach."}, "Claude is out of reach. Your ticket is kept.", "retry:b1"),
])
def test_each_build_says_where_it_stands_and_offers_one_next_step(look, words, button):
    found = page("""
        out.push(main().textContent, ['review:b1', 'start:b1', 'plan:b1', 'answer:b1', 'retry:b1'].filter((f) => byF(f)));
    """, view=a_build(**look))
    assert words in found[0] and found[1] == ([button] if button else [])


def test_asking_for_review_and_start_building_are_presses():
    posts = page("""await tap('review:b1'); out.push(posted);""")[0]
    assert posts == [["live_review", {"project": "p", "build": "b1"}]]
    posts = page("""await tap('start:b1'); out.push(posted);""", view=a_build(look="ready", minutes=30))[0]
    assert posts[0][0] == "live_start" and posts[0][1]["build"] == "b1" and posts[0][1]["once"]


def test_a_question_is_answered_on_the_build_and_counts_as_waiting():
    text, posts = page("""
        out.push(main().textContent);
        await tap('answer:b1'); type('reply:b1', 'By price.'); await submit('lp-jot lp-reply');
        out.push(posted);
    """, view=a_build(look="question", why="What should change?"))
    assert "1 waits for you" in text and "What should change?" in text
    assert posts == [["live_answer", {"project": "p", "build": "b1", "words": "By price."}]]


def test_a_started_build_shows_what_has_become_of_each_ticket_and_nothing_to_change_it():
    rows = [{"id": "1", "title": "New header", "state": "merged"}, {"id": "2", "title": "Wishlist", "state": "building"}]
    running = [{"id": "b9", "name": "New look", "outcome": "Every page has it.", "tickets": rows, "why": ""}]
    text, buttons = page("""out.push(main().textContent, ['t:1', 'm:1', 'start:b9'].filter((f) => byF(f)));""",
                         view={**VIEW, "builds": [], "running": running})
    assert "1 of 2 merged" in text and "Building" in text and buttons == []
