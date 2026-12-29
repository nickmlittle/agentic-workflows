"""A lead's question as today's page shows it: what it means, what's recommended and why."""

import pytest
from test_page_plan import PLAN
from test_page_rules import NODE
from test_page_talk import talk

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

QUESTION = {
    "id": "d", "conversation": "talk", "kind": "question", "question": "Let guests buy without an account?", "state": "open",
    "options": [{"id": "1", "label": "Add it", "detail": "3 tickets more."}, {"id": "2", "label": "Not now", "detail": "They sign in."}],
    "pick": ["2"], "pick_why": "Few orders need it.", "many": 0, "words": "", "choices": None, "outcome": {}, "replaces": None,
    "asked": "2030-01-01T10:00:00Z", "about": {"means": "3 more tickets, about 3 hours.", "reason": "The direction says one minute."},
}
SHOWN = "await comes(d); out.push(log.textContent); out.push(rows().map((one) => one.textContent));"


def test_a_question_says_what_it_means_and_which_is_recommended():
    said, answers = talk(SHOWN, d=QUESTION)
    assert "3 more tickets, about 3 hours." in said and "lead's pick" not in said
    assert "Add it" in answers[0] and "3 tickets more." in answers[0] and "recommended" not in answers[0]
    assert "Not now · recommended" in answers[1] and "They sign in." in answers[1] and "Few orders need it." in answers[1]
    assert "The direction says one minute." not in said  # the full reason isn't in the way


def test_one_from_before_still_says_that_it_was_the_leads_pick():
    said, answers = talk(SHOWN, d={**QUESTION, "about": {}})
    assert "lead's pick" in answers[1] and "recommended" not in said


def test_once_answered_the_full_reason_is_there_to_look_at():
    said, = talk("await comes(d); out.push(log.textContent);", d={**QUESTION, "state": "answered", "choices": ["1"]})
    assert "The direction says one minute." in said and "3 more tickets, about 3 hours." in said


def test_where_several_can_be_taken_the_ticked_ones_are_the_recommended_ones():
    said, = talk("await comes(d); out.push(log.textContent);", d={**QUESTION, "many": 1})
    assert "Ticked is what's recommended: Few orders need it." in said and "3 more tickets" in said and "The lead ticked" not in said


def test_a_plan_says_under_its_buttons_what_each_one_does():
    options = [{"id": "yes", "label": "Agree and start 1 ticket", "detail": "1 ticket waits for what's still open."},
               {"id": "no", "label": "Not now", "detail": "Nothing starts."}]
    answers, = talk("await comes(d); out.push(rows().map((one) => one.textContent));", d={**PLAN, "options": options})
    assert "1 ticket waits for what's still open." in answers[0] and "Nothing starts." in answers[1]
