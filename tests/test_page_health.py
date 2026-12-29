"""The health of a project, on the page: what it says, the limit, and what comes of a press.

The real page runs in Node, as in `test_page_designs`. To see it, use `scripts/try_page.py health`.
"""

import re

import pytest
from designs_tools import played
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SHARE = {"building": 1200, "reviews": 600, "tests": 600, "owner": 32700, "waiting": 0, "rest": 900}


def told(seconds=(40, 50, 90), **more):
    runs = [{"seconds": one, "ended": f"2026-03-01T10:{at:02}:00.000Z", "busy": False} for at, one in enumerate(seconds)]
    return {"runs": runs, "limit": None, "says": [], "pieces": 1, "middle": 50, "average": 60, "share": SHARE, **more}


HEALTH = """
let told_ = first; const looks = [];
document.createElementNS = (_, tag) => document.createElement(tag);
answers.health = (path) => { looks.push(path); if (told_ === 'broken') throw new Error('no'); return told_; };
answers.test_limit = () => ({});
let trees_ = { worktrees: [], problems: [] }, cleared_ = { gone: [], stuck: [], notes: [] }; const treelooks = [];
answers.worktrees = (path) => { treelooks.push(path); if (trees_ === 'broken') throw new Error('no'); return trees_; };
answers.clear = () => { if (cleared_ === 'old') throw new Error('This list is an older one, so nothing was cleared.'); return cleared_; };
const panel = () => el('healthy'), top_ = () => el("health"), show = async () => { top_().onclick(); await settle(); };
hears.then({ ...none(), rev: ++rev, projects: [{ id: 'p', rev, name: 'shop', folders: [{ path: '/ours/shop', repository: true, there: true }], settings: '' }] }); await settle();
"""


def shows(scenario, first):
    return played(HEALTH + scenario, [], first=first)


def test_the_numbers_and_what_the_time_went_to():
    got = shows("out.push(panel().hidden, top_().textContent, looks); await show(); out.push(panel().hidden, panel().textContent, panel().querySelectorAll('rect').length);", told())
    assert got[:2] == [True, "health"] and "project=p" in got[2][0] and got[3] is False
    for words in ("50 s is the middle of the last 3 runs, and the average is 1 min.", "1 min 30 s", "Building3%20 min", "Waiting for you91%9 h 5 min",
                  "Other waiting0%0 s", "It took 10 h."):
        assert words in got[4], words
    assert sum(int(one) for one in re.findall(r"(\d+)%", got[4])) == 100
    assert "Have the lead look into it" not in got[4] and "undefined" not in got[4] and "NaN" not in got[4]


def test_slow_tests_are_said_on_the_button_and_the_lead_can_be_asked():
    got = shows("""
        out.push(top_().textContent, el('count').textContent, document.title); await show(); out.push(panel().textContent);
        await click('Have the lead look into it', panel()); out.push(posts.filter(([path]) => path.endsWith('/say')).map(([, given]) => given.text), panel().hidden);
    """, told(limit=60, says=[{"what": "slower", "was": 40, "now": 90, "busy": False}, {"what": "limit", "now": 90}]))
    assert got[0] == "health: slow tests" and got[2] == "ae"  # it isn't something that needs them
    assert "The tests take longer: 1 min 30 s now, and 40 s before." in got[3] and "ae can't tell why" in got[3]
    assert "The tests take 1 min 30 s, and you want 1 min at most." in got[3]
    (words,) = got[4]
    assert "took 40 s before" in words and "propose a ticket" in words and "without checking less" in words
    assert got[5] is True


@pytest.mark.parametrize("says, words", [
    ({"what": "slower", "was": 40, "now": 90, "busy": True}, "Other tests ran on this laptop at the same time"),
    ({"what": "share"}, "Tests take more time than building."),
])
def test_the_other_things_it_says(says, words):
    assert words in shows("await show(); out.push(panel().textContent);", told(says=[says]))[0]


def test_a_limit_is_set_and_taken_away():
    got = shows("""
        const box = () => panel().querySelector('input'), limits = () => posts.filter(([path]) => path.endsWith('test_limit')).map(([, given]) => given);
        const gives = async (words) => { box().value = words; box().oninput(); panel().querySelector('form').onsubmit({ preventDefault() {} }); await settle(); };
        await show(); for (const wrong of ['', '0', '-5', '1.5', 'soon', '99999']) await gives(wrong); out.push(limits(), panel().textContent.includes('whole seconds'));
        told_ = { ...first, limit: 60 }; await gives('60'); out.push(limits(), String(box().value), el('tell').textContent);
        told_ = first; await click('No limit', panel()); out.push(limits().at(-1), box().value);
    """, told())
    assert got == [[], True, [{"project": "p", "seconds": 60}], "60", "The limit is 1 min.", {"project": "p", "seconds": 0}, ""]


def test_without_any_runs_or_work_it_says_so():
    got = shows("await show(); out.push(panel().textContent);", {**told(()), "pieces": 0, "share": dict.fromkeys(SHARE, 0)})[0]
    assert "hasn't run them to the end here yet" in got and "Nothing was merged here yet" in got and "NaN" not in got


def test_if_it_cannot_be_worked_out_it_says_so_and_can_be_tried_again():
    got = shows("""
        out.push(top_().textContent, looks.length); await show(); out.push(panel().textContent.includes("couldn't be worked out"), looks.length);
        told_ = { ...JSON.parse(JSON.stringify(good)) }; await click('Try again', panel()); out.push(panel().textContent.includes('the middle of'));
    """.replace("good", __import__("json").dumps(told())), "broken")
    assert got == ["health", 1, True, 2, True]


def test_it_is_asked_again_once_tests_ended_or_work_was_merged_and_not_for_all_else():
    got = shows("""
        const task = (state) => ({ id: 't', rev: ++rev, project: 'p', conversation: 'talk', ticket: '1', title: 'x', state }), next = async (some) => { hears.then({ ...none(), rev: ++rev, ...some }); await settle(); out.push(looks.length); };
        await show(); out.push(looks.length);
        await next({ tasks: [task('going')] }); await next({ evidence: [{ id: 'e', task: 't', kind: 'look' }] }); told_ = { ...first, says: [{ what: 'share' }] };
        await next({ evidence: [{ id: 'f', task: 't', kind: 'checks' }] }); out.push(top_().textContent); await next({}); await next({ tasks: [task('done')] });
    """, told())
    assert got == [2, 2, 2, 3, "health: slow tests", 3, 4]


def test_what_is_typed_while_a_limit_is_being_set_stays():
    got = shows("""
        await show(); const box = () => panel().querySelector('input'), type = (words) => { box().value = words; box().oninput(); };
        type('60'); panel().querySelector('form').onsubmit({ preventDefault() {} }); type('90'); told_ = { ...first, limit: 60 }; await settle(); out.push(String(box().value), panel().textContent.includes('No limit'));
    """, told())
    assert got == ["90", True]


# Its worktrees.


def tree(id, why="", **more):
    kind = "merged" if not why else "unmerged"
    return {"id": id, "name": f"shop-{id}", "branch": id, "changed": 1767225600, "size": 340_000_000, "whole": True, "kind": kind, "pull": 7 if not why else None,
            "why": why, "ticked": not why, "branch_goes": not why, "origin_goes": not why, "origin_stays": False, "agents": 0, **more}


TREES = {"worktrees": [tree("fix"), tree("later", kind="empty", pull=None, ticked=False), tree("search", "It isn't merged: 2 commits of it are not on main.", size=2_400_000_000, whole=False)],
         "problems": [{"name": "shop-odd", "why": "It has submodules."}]}


def shows_trees(scenario, trees=TREES, cleared=None):
    return played(HEALTH + "trees_ = given_; if (gone_) cleared_ = gone_; const boxes = () => panel().querySelectorAll('input').filter((one) => one.attrs.type === 'checkbox');"
                  " const cleared = () => posts.filter(([path]) => path.endsWith('/clear')).map(([, given]) => given);" + scenario, [], first=told(), given_=trees, gone_=cleared)


def test_only_the_merged_ones_are_ticked_and_one_with_work_in_it_has_no_box():
    got = shows_trees("out.push(treelooks.length); await show(); out.push(panel().textContent, boxes().map((one) => 'checked' in one.attrs), treelooks.length);")
    assert got[0] == 0 and got[3] == 1  # git and GitHub are asked only once it's opened
    for words in ("3 worktrees, at least 3.1 GB together. 2 can go.", "Merged, with #7. Its branch goes too, here and on GitHub.", "Nothing in it yet.", "Clear the 1 ticked",
                  "These can't be cleared here", "It isn't merged: 2 commits of it are not on main.", "at least 2.4 GB", "ae couldn't look at these", "It has submodules."):
        assert words in got[1], words
    assert got[2] == [True, False] and "undefined" not in got[1] and "NaN" not in got[1]


def test_what_is_ticked_is_cleared_and_what_came_of_it_is_said():
    got = shows_trees("""
        await show(); const box = boxes()[1]; box.checked = true; box.onchange(); await settle(); trees_ = { worktrees: [given_.worktrees[1]], problems: [] };
        await click('Clear the 2 ticked', panel()); out.push(cleared(), panel().textContent, treelooks.length);
    """, cleared={"gone": [{"name": "shop-fix", "branch": True}], "stuck": [{"name": "shop-later", "why": "It has changed since you looked."}], "notes": []})
    assert got[0] == [{"project": "p", "ids": ["fix", "later"]}]
    assert "Cleared shop-fix." in got[1] and "shop-later is still there. It has changed since you looked." in got[1] and got[2] == 2


def test_nothing_ticked_is_nothing_to_press():
    got = shows_trees("""
        await show(); const box = boxes()[0]; box.checked = false; box.onchange(); await settle();
        const one = panel().querySelectorAll('button').find((each) => each.textContent === 'Nothing is ticked'); out.push('disabled' in one.attrs, cleared());
    """)
    assert got == [True, []]


def test_a_list_that_is_too_old_is_asked_for_again():
    got = shows_trees("cleared_ = 'old'; await show(); await click('Clear the 1 ticked', panel()); out.push(treelooks.length, panel().textContent.includes('Clear the 1 ticked'), panel().textContent.includes('Cleared'));")
    assert got == [2, True, False]


def test_if_they_cannot_be_looked_at_it_says_so_and_can_be_tried_again():
    got = shows_trees("trees_ = 'broken'; await show(); out.push(panel().textContent.includes(\"couldn't be looked at\"), panel().textContent.includes('the middle of')); trees_ = given_; await click('Look again', panel()); out.push(boxes().length);")
    assert got == [True, True, 2]


def test_without_any_it_says_so():
    assert "There are none of this project in your projects folder." in shows_trees("await show(); out.push(panel().textContent);", {"worktrees": [], "problems": []})[0]


def test_what_they_unticked_stays_unticked_in_a_newer_list():
    got = shows_trees("""
        const ticks = () => boxes().map((one) => 'checked' in one.attrs), sets_ = async (on) => { const box = boxes()[0]; box.checked = on; box.onchange(); await settle(); };
        const newer = () => { trees_ = { worktrees: [{ ...given_.worktrees[0], id: `again${treelooks.length}` }], problems: [] }; };
        await show(); await sets_(false); newer(); await click('Look again', panel()); out.push(ticks());
        await sets_(true); newer(); await click('Look again', panel()); out.push(ticks());
    """)
    assert got == [[False], [True]]


@pytest.mark.parametrize("more, words", [
    ({"branch_goes": False, "origin_goes": False}, "Its branch stays."),
    ({"origin_goes": False}, "Its branch goes too."),
    ({"origin_goes": False, "origin_stays": True}, "Its branch here goes too. The one on GitHub stays."),
    ({"agents": 1}, "An agent that's done is still open there, and closed with it."),
    ({"size": 20, "whole": False}, "too big to measure quickly"),
])
def test_what_goes_with_one_is_said(more, words):
    assert words in shows_trees("await show(); out.push(panel().textContent);", {"worktrees": [tree("fix", **more)], "problems": []})[0]


def test_the_keyboard_is_not_lost_after_clearing_and_a_box_says_what_goes():
    got = shows_trees("""
        const on_ = (words) => panel().querySelectorAll('button').find((each) => each.textContent.startsWith(words)), at = () => document.activeElement.textContent;
        await show(); const box = boxes()[0]; out.push(panel().querySelectorAll('p').find((one) => (one.attrs.id || one.id) === box.attrs['aria-describedby']).textContent);
        on_('Clear the 1').focus(); await click('Clear the 1', panel()); out.push(at());
        const elsewhere = top_(); on_('Look again').focus(); const asked = click('Look again', panel()); elsewhere.focus(); await asked; out.push(document.activeElement === elsewhere);
    """)
    assert got == ["Merged, with #7. Its branch goes too, here and on GitHub.", "Look again", True]
