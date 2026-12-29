"""The lead has designs made from the talk, and hears of them from ae."""

import pytest
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import PAGE, a_moment_later, drew
from team_tools import GATE, chat, office, on  # noqa: F401
from test_lead_starts import rips, says

from ae.rules import designs, lead, rip, workflow
from ae.service import leads as leads_file

pytestmark = pytest.mark.git

ASKS = {"name": "The gate", "what": "They said: it squeaks. Show it open and shut.", "how_many": 3}


def asks(lead, **given):
    return lead.uses("start_designs", **{**ASKS, **given})


def draws(office):
    """The made-up designer does its work."""
    session = office.worker()
    (task,) = office.store.tasks()
    for file in designs.files(task["agreed"]["count"]):
        (session.start.folder / task["agreed"]["folder"] / file).write_text(PAGE, encoding="utf-8")
    worked, told = session.uses("report", **drew(task["agreed"]["count"]))
    assert worked, told
    session.says("They're drawn.")


def hears(office, lead, words):
    """What happens together is told together, so it waits a little first."""
    def told():
        office.now += leads_file.TOGETHER
        office.team.leads.look_again()
        return [text for text in lead.got if words in text]

    return office.until(told, "the news")[0]


def test_from_a_thought_to_designs_in_the_talk_with_one_call_and_no_question(office, chat):  # noqa: F811
    lead = office.lead(chat)
    before = len(lead.got)
    worked, said = asks(lead)
    assert worked and "three designs" in said and "Claude Code" in said
    lead.says("A designer is at it.")
    draws(office)
    (made,) = office.until(lambda: office.store.state()["design_sets"], "the designs")
    assert made["conversation"] == chat and len(made["designs"]) == 3
    told = hears(office, lead, "just happened")
    assert "shown in the talk" in told and "Nothing was built" in told and told in lead.got[before:]
    assert not office.store.state()["decisions"] and not office.store.state()["switches"]


def test_the_lead_hears_at_once_of_one_that_does_not_open(office, chat):  # noqa: F811
    lead = office.lead(chat)
    asks(lead)
    lead.says("A designer is at it.")
    draws(office)
    (made,) = office.until(lambda: office.store.state()["design_sets"], "the designs")
    hears(office, lead, "just happened")
    lead.says("They're there.")
    talk = office.store.design_opened(made["id"], "C", False, "x is not defined")
    office.team.unopened(talk)
    assert "Way C (it says: “x is not defined”)" in hears(office, lead, "doesn't open")


@pytest.mark.parametrize("given, says", [
    ({"how_many": 2}, "one design, or for three"), ({"how_many": 4}, "one design, or for three"), ({"name": "x" * 99}, "name"), ({"name": " "}, "title"), ({"what": " "}, "what the designs are of"),
    ({"ticket": "99"}, "99"), ({"repo": "elsewhere"}, "Say which repo"), ({"designer": {"tool": "vim"}}, "tool")])
def test_what_it_can_not_ask_for(office, chat, given, says):  # noqa: F811
    worked, said = asks(office.lead(chat), **given)
    assert not worked and says in said, said
    assert not office.store.tasks()


def test_for_a_ticket_it_can_still_be_proposed_to_build_that(office, chat, on):  # noqa: F811
    lead = office.lead(chat)
    worked, said = asks(lead, ticket="#1", how_many=1)
    assert worked and "one design" in said
    (task,) = office.store.tasks()
    assert task["ticket"] == "1" and workflow.is_design(task)
    assert not lead.uses("propose_work", work=task["id"][:8], what="x")[0]  # that's not work to change
    worked, said = lead.uses("propose_work", **GATE)
    assert worked, said


@pytest.mark.parametrize("when", ["while the designer is at it", "once they're there, on what was said before", "that one of them is liked"])
def test_a_yes_in_the_talk_builds_no_design_and_a_designer_needs_none(office, chat, on, ran, when):  # noqa: F811
    """While the owner lets her rip, a yes in the talk starts building. For a ticket with designs it takes a press."""
    lead = office.lead(chat)
    rips(office)
    yes = says(office, chat, lead, "Have someone draw ticket 1 first")
    assert asks(lead, ticket="1", how_many=1)[0]
    lead.says("A designer is at it.")
    if when != "while the designer is at it":
        draws(office)
        office.until(lambda: office.store.tasks()[0]["state"] == "done", "the designs")
    if when == "that one of them is liked":
        yes = says(office, chat, lead, "Yes, B")
    worked, said = lead.uses("propose_work", **GATE, yes=yes)
    assert not worked and "takes the owner's press" in said
    assert len(office.store.tasks()) == 1 and "work" not in {one["kind"] for one in office.store.state()["decisions"]}
    worked, said = lead.uses("propose_work", **GATE)  # and that's a question, for their press
    assert worked and "Nothing has begun" in said


def test_a_thought_that_was_drawn_is_no_yes_to_building_what_was_drawn(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    thought = says(office, chat, lead, "I keep walking back for the milk. Show me three")
    assert asks(lead)[0]
    lead.says("A designer is at it.")
    worked, said = lead.uses("propose_work", **GATE, yes=thought)
    assert not worked and "began on “The gate”" in said
    another = says(office, chat, lead, "And do ticket 1 meanwhile")  # that's about something else
    assert lead.uses("propose_work", **GATE, yes=another)[0]


def test_dropped_designs_are_in_nobodys_way(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    assert asks(lead, ticket="1")[0]
    office.team.drop(office.store.tasks()[0]["id"])
    lead.says("Dropped.")
    a_moment_later()
    yes = says(office, chat, lead, "Never mind the drawing, just build ticket 1")
    assert lead.uses("propose_work", **GATE, yes=yes)[0]


def test_asked_for_again_it_does_not_say_that_someone_is_at_it(office, chat):  # noqa: F811
    lead = office.lead(chat)
    asks(lead)
    office.worker()
    assert "A designer makes" in asks(lead)[1]
    office.team.hold(office.store.tasks()[0]["id"])
    assert "stopped, and only the owner" in asks(lead)[1]
    office.team.carry_on(office.store.tasks()[0]["id"])
    office.until(lambda: office.store.tasks()[0]["held"] == "", "it going on")


def test_nor_once_they_are_there(office, chat):  # noqa: F811
    lead = office.lead(chat)
    asks(lead)
    lead.says("A designer is at it.")
    draws(office)
    office.until(lambda: office.store.tasks()[0]["state"] == "done", "the designs")
    assert "in the talk already" in asks(lead)[1]


@pytest.mark.parametrize("text", [rip.told(True, True), lead.role("shop", True, True, True)])
def test_the_lead_is_told_that_liking_a_design_is_no_yes_to_building_it(text):
    assert "no yes to" in text and "start_designs" in text


def test_everyday_work_says_which_ai_tool_designs_and_the_owner_can_want_another(office, chat):  # noqa: F811
    lead = office.lead(chat)
    asks(lead)
    asks(lead, name="The shed", designer={"tool": "codex"})
    assert [one["workflow"][0]["tool"] for one in office.store.tasks()] == ["claude", "codex"]


def test_in_a_folder_without_a_branch_it_asks_which(office, chat, repo, git):  # noqa: F811
    git("checkout", "--detach", cwd=repo)
    worked, said = asks(office.lead(chat))
    assert not worked and "isn't on a branch" in said
