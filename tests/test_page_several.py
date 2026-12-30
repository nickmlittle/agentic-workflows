"""Several pieces of work at once on the page: a row for each, what each waits for, and whose question it is.

The real page runs in Node with the stand-ins of `test_page_copy`. For how it looks, open it with
`scripts/try_page.py several`.
"""

import pytest
from test_page_copy import page
from test_page_rules import NODE
from test_page_work import AGENTS, AGREED, attempt, question, work

from ae.rules import workflow

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
if (at) location.hash = at;
const bare = (one) => ({ ...one.task, project: 'p', rev });
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'lead', rev: 1, project: 'p', seen: 99 }], tasks: ones.map(bare), decisions: ones.flatMap((one) => one.decisions) });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits, ...rest } = ones.find((one) => path.includes(`id=${one.task.id}`)); return { work: { task: { ...task, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.files = () => ({ files: [], problem: '' });
const $$ = (id) => document.getElementById(id);
const jobs = () => $$('tree').querySelectorAll('.job'), said = () => jobs().map((one) => ['.title', '.step1'].map((part) => one.querySelector(part).textContent));
"""


def one(id, title, now="build", tries=(), decisions=(), **task):
    this = work(now, tries, decisions=[{**each, "id": f"{id}-{each['id']}", "task": id, "project": "p"} for each in decisions], **task)
    this["task"].update(id=id, title=title, made=f"2026-03-01T10:0{id[-1]}:00Z")
    return this


GOES = one("t1", "A till", tries=[attempt("build", state="going")])
BEHIND = one("t2", "Shorter words", state="proposed", base="", do="place",
             turn={"for": "touches", "words": 'It waits until "A till" is over, as both change src.'})
ASKS = one("t3", "Bigger pictures", tries=[attempt("build", state="going")], decisions=[question("permission")])


def seen(scenario, *works, at=""):
    return page(scenario, setup=SETUP, ones=list(works), at=at)


def test_each_has_a_row_below_its_lead_and_what_needs_the_owner_stays_in_its_place():
    rows, on = seen("""
        out.push(said()); jobs()[1].onclick(); await settle(); out.push($$('aname').textContent);
    """, GOES, BEHIND, ASKS)
    assert rows[1:] == [["Shorter words", 'Waits for "A till"'], ["Bigger pictures", "Needs you"]] and rows[0][0] == "A till"
    assert on == "Shorter words"  # a press opens that one, and no other


def test_a_question_says_whose_it_is():
    said, = seen("out.push($$('view').querySelector('.from').textContent);", GOES, ASKS, at="#inbox")
    assert said.startswith("Bigger pictures, shop · asked by ")


def test_an_answer_that_waits_for_a_place_says_so_where_it_was_given():
    turn = {"for": "place", "words": "It has your answer, and goes on with it once there's a place. Three others are at it now."}
    later = one("t3", "Bigger pictures", tries=[attempt("build", state="going")],
                decisions=[question("permission", "answered", ["yes"])], turn=turn)
    later["decisions"][0]["id"] = ASKS["decisions"][0]["id"]
    before, after = page("""
        const look = () => out.push($$('view').textContent.includes('goes on with it once there'));
        look(); ones[0] = later; rev += 1;
        hears.then({ ...none(), rev, tasks: [bare(later)], decisions: later.decisions }); await settle(); look();
    """, setup=SETUP, ones=[ASKS], later=later, at="#inbox")
    assert (before, after) == (False, True)


def test_an_agent_that_waits_with_its_answer_is_not_said_to_think():
    turn = {"for": "place", "words": "It has your answer, and goes on with it once there's a place."}
    waits = one("t1", "A till", tries=[attempt("build", state="going")], turn=turn)
    thinks = "out.push($$('view').textContent.includes('Thinking'));"
    assert seen(thinks, GOES, at="#work/t1") == [True]
    assert seen(thinks, waits, at="#work/t1") == [False]


@pytest.mark.parametrize("small, shows", [(True, "list"), (False, "part")])
def test_an_address_of_a_question_that_isnt_there_any_more_is_no_empty_page(small, shows):
    """On a small screen it's the list then, and on a wide one the first of them."""
    out = page("out.push($$('pair').dataset.one, $$('list').querySelectorAll('.pickrow').length, location.hash);",
               setup=f"globalThis.matchMedia = (what) => ({{ matches: {str(small).lower()} && what.includes('699'), addEventListener() {{}} }});\n" + SETUP, ones=[ASKS], at="#inbox/work-gone")
    assert out[:2] == [shows, 1]


BRANCH = {"name": "old-gate", "sha": "a41c0de" + "0" * 33, "commits": 3}


@pytest.mark.parametrize("taken", [True, False])
def test_work_thats_there_already_isnt_said_to_be_built(taken):
    """239: it goes on from a branch, so there's no build stage."""
    plan = [one for one in workflow.plan(AGENTS) if one["name"] != "build" or not taken]
    asks = {**question("work", title="The gate", ticket="1", agreed={**AGREED, **({"branch": BRANCH} if taken else {})}, workflow=plan), "options": []}
    this = one("t4", "The gate", decisions=[asks], state="proposed")
    said, = seen("out.push($$('view').textContent);", this, at="#inbox")
    assert ("The stages: first review, fix, second review, final fixes, done." in said) is taken
    assert ("The stages: build, first review, fix, second review, final fixes, done." in said) is not taken
    assert ("On a branch of its own, which begins at the last commit of old-gate that you see above. It goes into" in said) is taken
    assert ("Built on a branch of its own. It goes into" in said) is not taken


def test_a_project_without_a_chat_has_a_row_that_starts_one():
    """One that ae found by itself. Nothing is made till the row is pressed."""
    before, asked, after = page("""
        const rows = () => $$('tree').querySelectorAll('.lead');
        out.push(rows().map((one) => one.textContent)); rows()[0].onclick(); await settle(); out.push(asked, rows().length);
    """, setup=SETUP + r"""
const asked = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: 'shop' }] });
answers.new_chat = () => { asked.push('new_chat'); return { id: 'fresh', rev: 2, project: 'p', seen: 0 }; };
""", ones=[], at="")
    assert before == ["shopNo chat yet"]
    assert asked == ["new_chat"] and after == 1
