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
