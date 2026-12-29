"""What a question is made of, and what the agent that recommends an answer is told and may say."""

import pytest
from gate.test_rules_workflow import AGREED, Made

from ae.errors import AeError
from ae.rules import advice, decisions, lead, workflow

OPTIONS = [{"id": "1", "label": "Add it", "detail": "3 more tickets."}, {"id": "2", "label": "Not now", "detail": "They sign in."}]


@pytest.mark.parametrize("notes, direction", [
    ("# Notes\n\n## Direction\n\nA guest buys in one minute.\n\n## Working here\n\nUse make.", "A guest buys in one minute."),
    ("## direction:\nFree to use,\nand cheap to run.\n", "Free to use,\nand cheap to run."),
    ("## Direction (the owner's, from June)\nOne minute.\n## Directions to the office\nLeft.", "One minute."),
    ("## Directions to the office\nLeft.", ""),
    ("# Direction\n\nSimple.\n\n## Why\n\nPeople leave.\n\n# Other\n\nNot this.", "Simple.\n\n## Why\n\nPeople leave."),
    ("## Where it stands\n\nThe direction is north.", ""),
    ("", ""),
])
def test_the_direction_is_what_the_notes_say_under_that_heading(notes, direction):
    assert advice.direction(notes) == direction


def test_a_very_long_direction_is_cut():
    assert len(advice.direction("## Direction\n\n" + "word " * 5000)) <= advice.MOST_DIRECTION


def test_the_one_who_recommends_has_the_direction_and_the_outcome_before_them():
    told = advice.asked(direction="A guest buys in one minute.", outcome="Anybody can buy without an account.",
                        agreed=["No phone number"], question="Let guests abroad buy?", means="3 more tickets.",
                        background="Customs asks 5 more questions.", options=OPTIONS)
    for words in ("A guest buys in one minute.", "Anybody can buy without an account.", "No phone number",
                  "Let guests abroad buy?", "3 more tickets.", "Customs asks 5 more questions.", "Add it", "Not now: They sign in."):
        assert words in told


def test_it_is_told_when_there_is_no_direction_or_outcome_on_record():
    told = advice.asked(direction="", outcome="", agreed=[], question="Which?", means="It changes the list.", background="",
                        options=OPTIONS)
    assert told.count("None on record.") == 2


def test_its_answer_is_the_choice_a_few_words_and_the_full_reason():
    found = advice.read({"choice": ["Not now"], "why": "Few orders need it.", "reason": "The direction says one minute."}, OPTIONS, False)
    assert found == {"pick": ["2"], "why": "Few orders need it.", "reason": "The direction says one minute."}


def test_it_can_say_that_it_cannot_tell():
    found = advice.read({"choice": [], "why": "", "reason": "Neither says anything on it."}, OPTIONS, False)
    assert found == {"pick": [], "why": "", "reason": "Neither says anything on it."}


@pytest.mark.parametrize("given", [
    {"choice": ["Perhaps"], "why": "x", "reason": "y"}, {"choice": ["Add it", "Not now"], "why": "x", "reason": "y"},
    {"choice": "Add it", "why": "x", "reason": "y"}, {"choice": ["Add it"], "why": "", "reason": "y"},
    {"choice": ["Add it"], "why": "x" * (advice.LONGEST_WHY + 1), "reason": "y"}, {"choice": ["Add it"], "why": "x", "reason": ""},
    {"choice": ["Add it"], "why": "x", "reason": "y" * (advice.LONGEST_REASON + 1)}, {},
])
def test_an_answer_that_cannot_be_shown_is_refused(given):
    with pytest.raises(AeError):
        advice.read(given, OPTIONS, False)


def test_several_can_be_picked_where_the_owner_can_take_several():
    found = advice.read({"choice": ["Add it", "Not now"], "why": "Both.", "reason": "Both."}, OPTIONS, True)
    assert found["pick"] == ["1", "2"]


@pytest.mark.parametrize("title, means, options", [
    ("", "It changes the list.", OPTIONS), ("Which list?", "", OPTIONS),
    ("Which " * 30, "It changes the list.", OPTIONS), ("Which list?", "It changes " * 30, OPTIONS),
    ("Which list?", "It changes the list.", [{"id": "1", "label": ""}]),
    ("Which list?", "It changes the list.", [{"id": "1", "label": "A"}, {"id": "2", "label": "A"}]),
])
def test_a_question_is_a_short_title_and_one_line_on_what_it_means(title, means, options):
    assert decisions.why_not_asked(title, means, options)


def test_a_question_that_is_one_is_asked():
    assert decisions.why_not_asked("Which list?", "It changes the list.", OPTIONS) == ""


def test_what_no_means_is_said_before_the_owner_starts_work():
    made = Made(approved=False)
    options = {one["label"]: one.get("detail") for one in workflow.options(made.work, decisions.WORK)}
    assert options["No"] == "Nothing is started, and the ticket stays as it is."
    assert options["Yes, start it"] == "It starts once it's its turn."  # not the moment a builder is free


def test_the_button_for_a_design_says_that_it_also_starts_the_build():
    design = {"set": "s", "key": "A", "name": "The list", "version": 2}
    made = Made({**AGREED, "design": design}, approved=False)
    first = workflow.options(made.work, decisions.WORK)[0]
    assert (first["label"], first["detail"]) == ("Build version 2", "This yes to the design also starts the build.")


def test_the_lead_is_told_to_give_no_pick_and_has_the_full_reason_on_record():
    assert "your pick" not in next(line for line in lead.role("Shop", True, True, False).split("\n") if "`ask_owner`" in line)
    one = {"id": "1" * 32, "kind": "question", "question": "Which?", "state": "open", "about": {"reason": "It's less work."},
           "options": [{"id": "1", "label": "Add it", "detail": ""}], "pick": ["1"], "pick_why": "Less work.", "words": "",
           "choices": None, "replaces": None, "replaces_why": "", "asked": "2030-01-01T10:00:00Z", "answered": None, "outcome": {}}
    said = lead.described(one, {one["id"]: decisions.OPEN}, [one])
    assert "Recommended to them: Add it. Less work." in said and "lead's reason" not in said
