"""What stands where the one question about a project was: the picture, or why there's none (ticket 349)."""

import pytest
from test_page_commands import play
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

ABOUT = {"repo": "shop", "checks": "make test", "setup": "", "page_command": "npm run demo", "page_address": "http://127.0.0.1:8000/",
         "page_files": "web, demo.py", "page_setup": "npm ci", "into": "main", "lands": "laptop", "own": ["web/data.json"]}
SEEN = {"state": "passed", "task": "setup-d", "picture": "a.png", "width": 1200, "height": 800, "at": "2026-03-01T10:00:00Z"}


def yes(see, about=ABOUT):
    return {"id": "d", "conversation": "talk", "kind": "switch", "state": "answered", "choices": ["yes"], "about": about,
            "outcome": {"see": see, "try": {"state": "passed"}}}


def shown(see):
    got = play("""
        const { card, found } = await import(new URL('new/setup.js', here));
        const up = card(yes_, { tell: async () => null, draw: () => {}, down: false });
        out.push(up.textContent, found(yes_.about).textContent);
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";", yes_=yes(see))
    return got


def test_the_question_says_what_would_run_and_that_your_own_data_goes_in():
    _, asked = shown(SEEN)
    assert "npm run demo" in asked and "port 8000" in asked and "npm ci" in asked
    assert "web/data.json is your own data, not in git" in asked and "stays on this laptop" in asked


def test_a_new_project_is_set_up_with_one_yes_and_you_see_its_picture():
    said, _ = shown(SEEN)
    assert "Agents can see shop" in said and "checks passed" in said and "That's not my app" in said


def test_an_app_that_wont_start_says_why_and_lets_you_try_again():
    said, _ = shown({"state": "failed", "kind": "nostart", "why": "Nothing answered.", "said": "no module"})
    assert "Nothing answered." in said and "What it said" in said and "Try again" in said and "Have the lead fix it" in said


def test_a_changed_apps_question_still_shows_all_that_a_yes_covers():
    got = play("""
        const { changed, found } = await import(new URL('new/setup.js', here));
        out.push(changed(about).textContent, found(about).textContent);
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";",
               about={**ABOUT, "was": {"page_command": "npm start", "page_files": "web"}})
    was, now = got
    assert "npm start" in was and "npm ci" in now and "web/data.json is your own data" in now and "make test" in now


# What stands in the chat that planning began in (ticket 350).

PLANNED = {"planning": "talk", "since": "2026-03-01T09:00:00Z"}


def planning(see, about=ABOUT):
    return play("""
        const { planning, card } = await import(new URL('new/setup.js', here));
        const at = planning(yes_, { tell: async () => null, draw: () => {}, down: false });
        const where = card(yes_, { tell: async () => null, draw: () => {}, down: false });
        out.push(at ? at.textContent : '', where ? where.textContent : '');
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";",
                yes_=yes({**see, **PLANNED}, about))


def test_the_check_that_passed_is_one_line_in_the_chat_that_planning_began_in():
    said, where = planning(SEEN)
    assert said == "Checked that the app can be seen ▾"  # its picture is a press away
    assert where == ""  # it isn't told a second time where the question was


def test_if_the_app_wont_start_it_says_why_that_planning_waits_and_lets_you_try_again():
    said, _ = planning({"state": "failed", "kind": "nostart", "why": "Nothing answered.", "said": "no module"})
    assert "Nothing answered." in said and "Planning waits until a picture is taken." in said and "Try again" in said


def test_on_your_work_laptop_it_warns_you():
    said, _ = planning({"state": "cant", "why": "no"})
    assert "Agents can't look at screens on this laptop." in said and "Planning and building go on." in said


def test_a_project_with_no_screen_has_nothing_to_look_at():
    got = play("""
        const { noScreen } = await import(new URL('new/setup.js', here));
        out.push(noScreen().textContent);
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";")
    assert got == ["No screen in this project yet, so there is nothing to look at. ae sets that up when the first one appears."]


def test_now_has_a_row_that_says_planning_waits():
    got = play("""
        const { rows } = await import(new URL('new/now-rules.js', here));
        const got = { projects: [], waits: [], seeing: [
            { project: 'p', conversation: 'talk', state: 'failed' }, { project: 'q', conversation: 'other', state: 'cant' }] };
        out.push(rows(got, [{ id: 'p', name: 'shop' }, { id: 'q', name: 'api' }]).map((g) => [g.name, g.rows.map((r) => [r.name, r.says, r.stuck])]));
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";")
    assert got == [[["shop", [["Planning", "Waits: agents can't see the app", True]]],
                    ["api", [["Planning", "Goes on, though no agent can look at screens here", False]]]]]


def test_the_warning_isnt_told_twice_where_the_checks_failed_too():
    got = play("""
        const { card } = await import(new URL('new/setup.js', here));
        out.push(card(yes_, { tell: async () => null, draw: () => {}, down: false }) === null);
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";",
                yes_={**yes({"state": "cant", **PLANNED}), "outcome": {"see": {"state": "cant", **PLANNED}, "try": {"state": "failed"}}})
    assert got == [True]


def test_a_plan_that_cant_be_agreed_isnt_counted_as_waiting_for_you():
    got = play("""
        const { rows, heading } = await import(new URL('new/now-rules.js', here));
        const got = { projects: [], waits: [{ project: 'p', kind: 'plan', held: 'x', decision: 'd', title: '' }],
            seeing: [{ project: 'p', conversation: 'talk', state: 'failed' }] };
        out.push(heading(got), rows(got, [{ id: 'p', name: 'shop' }])[0].rows.map((r) => r.type));
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";")
    assert got == ["Nothing waits for you", ["planning"]]


def test_agree_and_start_is_switched_off_while_planning_waits():
    got = play("""
        const { sheet } = await import(new URL('new/sheet.js', here));
        const w = { kind: 'plan', held: 'x', decision: 'd', conversation: 'talk', question: 'Agree and start?', pick: [],
            options: [{ id: 'yes', label: 'Agree and start', detail: '' }, { id: 'no', label: 'Not now', detail: '' }],
            about: { plan: 'p', outcome: 'x', hours: 1, agreed: [], tickets: [], open: [], new: [] } };
        const ctx = { kept: { conversations: new Map() }, down: false, draw: () => {} };
        out.push(sheet(w, ctx).presses.map((one) => [one.id, Boolean(one.off)]));
        out.push(sheet({ ...w, held: undefined }, ctx).presses.map((one) => Boolean(one.off)));
    """, setup="const here = " + repr(__import__("pathlib").Path(__file__).resolve().parents[1].joinpath("src/ae/service/page/x").as_uri()) + ";")
    assert got == [[["yes", True], ["no", False]], [False, False]]
