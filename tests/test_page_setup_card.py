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
