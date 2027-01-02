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
const heard = globalThis.heard = {};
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
const main = () => document.getElementById('screens'); // where React's screens are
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
        const pick = async (id) => { const box = main().querySelector(`[data-row="${id}"] input`); box.checked = true; box.onchange(); await settle(); };
        await pick('2'); await tap('selallnew'); await tap('selnew');
        out.push(posted, main().textContent, heads(), main().querySelectorAll('section.group').map((one) => one.querySelectorAll('li').map((li) => li.dataset.row).filter(Boolean)));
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


def a_running(*rows, **more):
    its = {"id": "b9", "name": "New look", "outcome": "Every page has it.", "why": "", "stream": "s1", "paused": False, "left": 90,
           "follow": "New look: follow-up", "review": {"look": "", "why": "", "tries": 0, "new": 0}, "ask": None, "design": None,
           "tickets": [{"type": "", "text": "", "minutes": 30, "tried": "", **row} for row in rows], **more}
    return {**VIEW, "builds": [], "running": [its], "finished": []}


ROWS = ({"id": "1", "title": "New header", "state": "merged"}, {"id": "2", "title": "Wishlist", "state": "building", "task": "t2", "paused": False},
        {"id": "3", "title": "Gift cards", "state": "waiting"})


def test_a_running_build_says_what_has_become_of_each_ticket():
    text, found = page("""out.push(main().textContent, ['pause:b9', 'try:1', 'b:b9'].filter((f) => byF(f)));""", view=a_running(*ROWS))
    assert "1 of 3 merged · about 1 h 30 left" in text and "Building" in text and "Waiting" in text
    assert found == ["pause:b9", "try:1", "b:b9"]


def test_one_in_review_or_stuck_says_so_and_why():
    rows = ({"id": "1", "title": "One", "state": "building", "review": True, "held": ""},
            {"id": "2", "title": "Two", "state": "building", "review": False, "held": "The checks fail."})
    text = page("""await tap('t:2'); out.push(main().textContent);""", view=a_running(*rows))[0]
    assert "In review" in text and "Stuck" in text and "The checks fail." in text


def test_you_stop_a_ticket_thats_being_built_with_one_press_that_names_where_it_goes():
    """2. "You stop a ticket that's being built: it goes to that build's follow-up, and the rest carries on"."""
    words, posts = page("""await tap('t:2'); out.push(byF('stop:2').textContent); await tap('stop:2'); out.push(posted);""",
                        view=a_running(*ROWS))
    assert words == "Stop and move to New look: follow-up"
    assert posts == [["live_stop", {"project": "p", "build": "b9", "ticket": "2"}]]


def test_you_finish_a_build_with_work_left_over_and_it_goes_back_to_the_backlog():
    """4. "You finish a build with work left over, and it goes back to the backlog"."""
    text, posts = page("""await tap('b:b9'); await tap('fin:b9'); out.push(main().textContent); await tap('dofinish'); out.push(posted);""",
                       view=a_running(*ROWS))
    assert "1 ticket merged, and stay merged." in text and "What's left, 2 tickets, goes" in text
    assert posts == [["live_finish", {"project": "p", "build": "b9", "to": "backlog"}]]


def test_what_joined_is_reviewed_on_a_press_and_a_much_longer_build_asks():
    view = a_running({"id": "5", "title": "Fix the menu", "state": "new"}, review={"look": "draft", "why": "", "tries": 0, "new": 1})
    text, posts = page("""out.push(byF('review:b9').textContent); await tap('review:b9'); out.push(posted);""", view=view)
    assert text == "Review 1 new" and posts == [["live_review", {"project": "p", "build": "b9"}]]
    view = a_running({"id": "5", "title": "Redo payment", "state": "held"}, ask={"longer": 90, "total": 290, "count": 1})
    text, posts = page("""out.push(main().textContent); await tap('keep:b9'); out.push(posted);""", view=view)
    assert "New look takes 1 h 30 longer. Keep it all in this build?" in text and "1 waits for you" in text
    assert posts == [["live_keep", {"project": "p", "build": "b9"}]]


def test_a_merged_ticket_is_tried_and_a_finished_build_is_listed():
    posts = page("""await tap('try:1'); await tap('wrong:1'); out.push(posted);""", view=a_running(*ROWS))[0]
    assert posts == [["live_tried", {"project": "p", "ticket": "1", "right": False}]]
    done = {**VIEW, "finished": [{"id": "b1", "name": "Old", "outcome": "", "note": "All 1 merged.",
                                  "tickets": [{"id": "7", "title": "Header", "tried": ""}]}]}
    text = page("""await tap('done:b1'); await tap('t:7'); out.push(main().textContent);""", view=done)[0]
    assert "Old, finished. All 1 merged." in text and "Looks right" in text


def test_you_split_a_running_build_at_a_waiting_ticket():
    rows = [{"id": str(n), "title": f"T{n}", "state": state} for n, state in enumerate(("merged", "waiting", "waiting"), 1)]
    found = page("""await tap('t:2'); await tap('m:2'); await tap('here'); out.push(posted.at(-1));""",
                 view=a_running(*rows))[0]
    assert found[0] == "live_move" and found[1]["tickets"] == ["2", "3"] and found[1]["to"] == "new"


# "Is the outcome still right?" and "Change the design", as v4 of docs/drawings/393-live-plan shows them.

def running(**more):
    return {"id": "r1", "name": "New look", "outcome": "Every page, through checkout, has it.", "why": "", "stream": "s1",
            "paused": False, "follow": "New look: follow-up", "ask": None, "design": None, "left": 30, "gone": [], "without": "",
            "redraw": False, "redesign": False, "design_chat": "", "review": {"look": "", "why": "", "tries": 0, "new": 0},
            "tickets": [{**ticket("5", "Basket"), "state": "waiting", "minutes": 30, "tried": ""},
                        {**ticket("6", "Header"), "state": "building", "minutes": 30, "tried": "", "task": "t", "paused": False}], **more}


GONE = {"gone": [{"id": "7", "title": "Checkout"}], "without": "Every page up to the basket has it."}
FOLLOW = {**BUILD, "id": "b2", "name": "New look: follow-up", "tickets": [ticket("7", "Checkout")]}


def test_the_outcome_question_says_what_was_agreed_and_offers_the_leads_outcome():
    view = {**VIEW, "builds": [FOLLOW], "running": [running(**GONE)]}
    text, posted = page("""
        out.push(main().textContent);
        await tap('newout:r1'); await tap('putback:r1');
        out.push(posted);
    """, view=view)
    for words in ("Without “Checkout”, is the outcome still right?", "You agreed to: “Every page, through checkout, has it.”",
                  "Recommended: change the outcome to “Every page up to the basket has it”, and build Checkout next.",
                  "1 waits for you"):
        assert words in text
    assert posted == [["live_outcome", {"project": "p", "build": "r1", "outcome": "Every page up to the basket has it."}],
                      ["live_put_into", {"project": "p", "build": "r1"}]]


def test_with_no_outcome_from_the_lead_they_write_it_themselves():
    view = {**VIEW, "builds": [], "running": [running(gone=GONE["gone"])]}
    text, posted = page("""
        out.push(main().textContent);
        await tap('newout:r1'); type('edit:outcome', 'Up to the basket.'); main().querySelector('[data-f="newok:r1"]');
        await (async () => { main().querySelectorAll('form').find((one) => one.textContent.includes('Save')).onsubmit({ preventDefault() {} }); await settle(); })();
        out.push(posted);
    """, view=view)
    assert "Recommended" not in text
    assert posted == [["live_outcome", {"project": "p", "build": "r1", "outcome": "Up to the basket."}]]


def test_change_the_design_says_what_waits_before_it_asks():
    design = {"redraw": True, "design_chat": "c1", "design": {"set": "d", "key": "A"}}
    view = {**VIEW, "builds": [{**FOLLOW, **design, "redesign": False}], "running": [running(**design)]}
    text, posted = page("""
        await tap('b:r1'); await tap('des:r1');
        out.push(main().textContent);
        await tap('redo:r1');
        out.push(posted);
    """, view=view)
    assert ("Change the design?2 tickets not started, in 2 builds, wait until you sign off the new one. 1 ticket being built "
            "finishes on the old one. Merged work stays.") in text
    assert posted == [["live_redesign", {"project": "p", "build": "r1"}]]


def test_while_the_design_is_changed_a_build_waits_and_offers_no_start():
    changing = {"redraw": True, "redesign": True, "design_chat": "c1", "design": {"set": "d", "key": "A"}}
    view = {**VIEW, "builds": [{**BUILD, **changing, "look": "ready", "minutes": 30}], "running": [running(**changing)]}
    (text,) = page("out.push(main().textContent);", view=view)
    assert text.count("The design is being changed. This build waits for your sign-off.") == 2
    assert "Start building" not in text and "Pause" not in text and "1 waits for you" not in text and "2 wait for you" not in text
