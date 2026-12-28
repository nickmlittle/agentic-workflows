"""What the owner says to an agent gets there: whole, and also if it was stopped."""

import pytest
from engine_tools import approved, bench, says, talk, works_on  # noqa: F401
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
    assert places == sorted(places)
    everything = "\n".join(text for _, text in approved.asked[told:])
    assert all(everything.count(f"The owner says: {words}") == 1 for words in said)


def test_it_still_waits_if_the_conversation_turns_out_to_be_gone(approved):  # noqa: F811
    approved.says_a_bit(works_on(approved))
    approved.works.hold(approved.task)
    approved.store.say(talk(approved), "Paint it green.", "")
    told = len(approved.asked)

    for tool in approved.tools.each.values():
        tool.lost = True  # it refuses to go on with one
    approved.tools.does = approved.does
    approved.works.carry_on(approved.task)
    approved.goes_on()

    assert [one["how"] for one in approved.work.attempts].count("lost") == 1
    session, heard = approved.asked[told]
    assert not session.resumed and heard.count("The owner says: Paint it green.") == 1


def test_a_long_message_arrives_whole(approved):  # noqa: F811
    words = "".join(f"{number}: the gate is green.\n" for number in range(4000)) + "The end."
    says(approved, works_on(approved), words)  # it waits until the agent has exactly this
