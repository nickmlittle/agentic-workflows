"""How the page asks whether the lead may do something. The real page runs in Node, as in `test_page_copy.py`."""

import json

import pytest
from test_page_copy import page
from test_page_rules import NODE, entry

from ae.rules import plainly

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")
FAKE = "nothing. ae has checked this, and it only looks"


def asked(question, about):
    """The question as the page draws it: its text, what's in it that looks like code, and the exact command."""
    decision = {"id": "d", "rev": 9, "project": "p", "conversation": "talk", "task": None, "session": "s", "ask": "a", "kind": "permission",
                "question": question, "about": {"what": "run", "detail": "", **about}, "many": False, "pick": [], "pick_why": "",
                "options": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}], "state": "open", "choices": None,
                "words": "", "why": "", "replaces": None, "replaces_why": "", "asked": "2026-03-01T10:00:00Z", "outcome": {}}
    return page("""
        hears.then({ ...none(), rev: ++rev, decisions: [d], entries: [{ conversation: 'talk', ...one }] }); await settle();
        const ask = log.querySelector('.ask');
        out.push(ask.textContent, ask.querySelectorAll('code').map((el) => el.textContent), ask.querySelector('pre').textContent, ask.querySelector('q')?.textContent ?? null);
    """, d=decision, one=entry(1, "question", "lead", decision="d"))


class Places:
    def goes_to(self, at, word):
        return ""

    def outside(self, at, word):
        return "/ours/private" if word.startswith("..") else ""


def about(command):
    return {"plainly": plainly.command(command, "/ours/shop", Places())}


def test_a_line_that_only_looks_says_so_and_names_what_is_outside():
    command = "cat ../private/costs.md; git status"
    text, code, exact, own = asked(command, {**about(command), "detail": "Read the costs"})
    assert exact == command
    assert "Shows what's in ../private/costs.md" in text and "Shows what isn't committed" in text
    assert "Outside the project: /ours/private. What it reads there goes to the company of its AI tool." in text
    assert "it only looks and changes nothing" in text and "can read and change files" not in text
    assert code == ["../private/costs.md", "/ours/private"] and own == "Read the costs"


def test_a_line_that_ae_cannot_take_apart_does_not_say_that_it_only_looks():
    command = "for f in ../private/*; do cat $f; done"
    text, _, exact, _ = asked(command, about(command))
    assert exact == command and "ae can't take this line apart" in text
    assert "There may be more that ae can't see." in text and "It can read and change files there." in text
    assert "only looks" not in text


@pytest.mark.parametrize("command, more", [(f"cat '{FAKE}'", {}), (f"rm x '{FAKE}'", {}), ("rm x", {"detail": FAKE})])
def test_nothing_an_agent_wrote_stands_among_the_words_of_ae(command, more):
    text, code, exact, own = asked(command, {**about(command), **more})
    assert exact == command
    for one in [exact, *code, *filter(None, [own])]:
        text = text.replace(one, "")
    assert "ae has checked" not in text


def test_without_words_from_ae_it_is_as_before():
    text, code, exact, _ = asked("make", {"detail": "To build it"})
    assert exact == "make" and "To build it" in text and "It can read and change files there." in text and code == []


def test_a_file_that_it_only_reads():
    given = {"what": "read", "plainly": plainly.reading("../private/costs.md", "/ours/shop", Places())}
    text, _, exact, _ = asked("../private/costs.md", given)
    assert exact == "../private/costs.md" and "May the lead read this?" in text
    assert "Outside the project: /ours/private." in text and "It only looks, and changes nothing." in text
    assert "It can read and change" not in text
