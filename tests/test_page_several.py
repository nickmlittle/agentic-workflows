"""Several pieces of work at once on the page: a line for each, what each waits for, and whose question it is.

The real page runs in Node with the stand-ins of `test_page_copy`. For how it looks, open it with
`scripts/try_page.py several`.
"""

import pytest
from test_page_copy import page
from test_page_rules import NODE
from test_page_work import attempt, question, work

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SETUP = r"""
if (at) location.hash = at;
const bare = (one) => ({ ...one.task, project: 'p', rev });
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'lead', rev: 1, project: 'p', seen: 99 }], tasks: ones.map(bare), decisions: ones.flatMap((one) => one.decisions) });
answers.work = (path) => { const { task, stages, attempts, evidence, findings, decisions, next, waits, ...rest } = ones.find((one) => path.includes(`id=${one.task.id}`)); return { work: { task: { ...task, project: 'p', rev }, stages, attempts, evidence, findings, decisions, next, waits }, worker_conversations: [], ...rest }; };
answers.files = () => ({ files: [], problem: '' });
const $$ = (id) => document.getElementById(id);
const strips = () => $$('strip').querySelectorAll('.strip').map((one) => ['b', '.words', '.more'].map((part) => one.querySelector(part).textContent));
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


def test_each_has_a_line_of_its_own_in_the_talk_and_what_needs_the_owner_comes_first():
    [lines], on = seen("""
        $$('places').querySelectorAll('.place').at(-1).onclick(); await settle(); out.push([strips()]);
        $$('strip').querySelectorAll('.strip')[2].onclick(); await settle(); out.push($$('deskname').textContent);
    """, GOES, BEHIND, ASKS)
    assert [line[0] for line in lines] == ["Bigger pictures", "A till", "Shorter words"]
    assert lines[0][2] == "Answer" and lines[1][1].startswith("Building, since")
    assert lines[2][1:] == ['Waits until "A till" is over, as both change src', "Look in"]
    assert on == "Shorter words"  # a press opens that one, and no other


def test_each_has_a_line_in_the_list_of_projects():
    [lines] = seen("out.push($$('places').querySelectorAll('.last').map((one) => one.textContent));", GOES, BEHIND)
    assert len(lines) == 2 and lines[0].startswith("A till: Building, since")
    assert lines[1] == 'Shorter words: Waits until "A till" is over, as both change src'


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
