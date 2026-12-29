"""A stream's plan, as the owner is asked to agree to it."""

import pytest
from test_page_rules import NODE
from test_page_talk import talk

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

PLAN = {
    "id": "d", "conversation": "talk", "kind": "plan", "question": "Agree and start: Sale prices show in the shop.", "state": "open",
    "options": [{"id": "yes", "label": "Agree and start"}, {"id": "no", "label": "Not now"}], "pick": [], "many": 0, "words": "",
    "choices": None, "outcome": {}, "replaces": None, "asked": "2030-01-01T10:00:00Z",
    "about": {
        "plan": "p", "outcome": "Sale prices show in the shop.", "hours": 4, "epic": "",
        "agreed": [{"id": "a1", "what": "It ends by itself", "chat": "talk"}],
        "tickets": [{"id": "t1", "ticket": "7", "title": "Old price crossed out", "waits": [], "chat": "talk"},
                    {"id": "t2", "title": "Price in the basket", "waits": ["o1"], "chat": "talk"}],
        "open": [{"id": "o1", "what": "Does the basket show it?", "chat": "talk"}], "new": ["t2"],
    },
}


def test_all_that_a_yes_is_to_stands_over_the_answers_and_what_is_new_is_marked():
    said, answers = talk("await comes(d); out.push(log.querySelector('.ask').textContent); out.push(rows().map((one) => one.textContent));", d=PLAN)
    for words in ("Agree and start: Sale prices show in the shop.", "It ends by itself", "2 tickets", "Old price crossed out · #7, from the backlog",
                  "Price in the basket · new · waits for: Does the basket show it? · just added", "Still open", "About 4 hours."):
        assert words in said
    assert "Old price crossed out · #7, from the backlog · just added" not in said
    assert [one.split("Agree and start")[-1] for one in answers][0] == "" and "Not now" in answers[1]


def test_tickets_that_ae_made_are_not_said_to_be_from_the_backlog_and_a_failure_shows():
    about = {**PLAN["about"], "tickets": [{"id": "t1", "ticket": "8", "title": "Banner", "text": "On top.", "waits": [], "chat": "talk"}], "new": []}
    said, = talk("await comes(d); out.push(log.textContent);", d={**PLAN, "about": about})
    assert "Banner · #8" in said and "from the backlog" not in said
    failed = {**PLAN, "state": "answered", "choices": ["yes"], "outcome": {"made": {"state": "failed", "why": "GitHub didn't answer."}}}
    assert "couldn't make all of it: GitHub didn't answer." in talk("await comes(d); out.push(log.textContent);", d=failed)[0]


def test_one_that_was_replaced_by_a_newer_one_is_not_left_in_the_talk():
    old = {**PLAN, "state": "withdrawn", "why": "The plan changed since."}
    assert talk("await comes(d); out.push(log.textContent.includes('Not answered'), log.querySelectorAll('.ask').length);", d=old) == [False, 0]
