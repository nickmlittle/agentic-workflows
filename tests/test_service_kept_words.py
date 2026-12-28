"""What the owner says to an agent that was stopped."""

import pytest
from engine_tools import approved, bench, talk, works_on  # noqa: F401
from outside import commit, programs, ran  # noqa: F401

pytestmark = pytest.mark.git


def test_all_that_was_said_while_it_was_stopped_reaches_it_once_and_in_order(approved):  # noqa: F811
    approved.says_a_bit(works_on(approved))
    approved.works.hold(approved.task)
    said = ("Paint it green.", "No, make it red.", "And oil it.")
    for words in said:
        approved.store.say(talk(approved), words, "")
    told = len(approved.asked)
    approved.tools.does = approved.does
    approved.works.carry_on(approved.task)
    approved.goes_on()

    heard = approved.asked[told][1]
    places = [heard.index(f"The owner says: {words}") for words in said]
    assert places == sorted(places) and all(heard.count(words) == 1 for words in said)
