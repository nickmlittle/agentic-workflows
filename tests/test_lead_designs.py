"""The lead has designs made from the talk, and hears of them from ae."""

import pytest
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import PAGE, a_moment_later, drew
from team_tools import GATE, chat, office, on  # noqa: F401
from test_lead_starts import rips, says

from ae.rules import designs, lead, rip, workflow
from ae.service import designs as designs_shown
from ae.service import leads as leads_file

pytestmark = pytest.mark.git

ASKS = {"name": "The gate", "what": "They said: it squeaks. Show it open and shut.", "how_many": 3}


def asks(lead, **given):
    return lead.uses("start_designs", **{**ASKS, **given})


def draws(office):
    """The made-up designer does its work."""
    session = office.worker()
    task = office.store.tasks()[-1]
    for file in designs.files(task["agreed"]["count"], designs.version_of(task["agreed"])):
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
    worked, said = lead.uses("propose_work", **GATE)  # it has to say whether that's to build one of them
    assert not worked and "designs for ticket 1" in said and '`"designs": "none"`' in said
    worked, said = lead.uses("propose_work", **GATE, designs="none")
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
    assert not lead.uses("propose_work", **GATE, yes=yes)[0]
    worked, said = lead.uses("propose_work", **GATE, designs="none", yes=yes)
    assert not worked and "takes the owner's press" in said
    assert len(office.store.tasks()) == 1 and "work" not in {one["kind"] for one in office.store.state()["decisions"]}
    worked, said = lead.uses("propose_work", **GATE, designs="none")  # and that's a question, for their press
    assert worked and "Nothing has begun" in said


def test_a_thought_that_was_drawn_is_no_yes_to_building_what_was_drawn(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    thought = says(office, chat, lead, "I keep walking back for the milk. Show me three")
    assert asks(lead)[0]
    lead.says("A designer is at it.")
    worked, said = lead.uses("propose_work", **GATE, designs="none", yes=thought)
    assert not worked and "began on “The gate”" in said
    another = says(office, chat, lead, "And do ticket 1 meanwhile")  # that's about something else
    worked, said = lead.uses("propose_work", **GATE, yes=another)
    assert not worked and '`"designs": "none"` beside its `ticket`' in said
    assert lead.uses("propose_work", **GATE, designs="none", yes=another)[0]


def drawn(office, chat, lead, **given):  # noqa: F811
    assert asks(lead, how_many=1, **given)[0]
    lead.says("A designer is at it.")
    draws(office)
    office.until(lambda: office.store.state()["design_sets"], "the designs")
    hears(office, lead, "just happened")
    a_moment_later()


def begun(office):
    return [one for one in office.store.tasks() if not workflow.is_design(one) and workflow.approved(office.store.work(one["id"]))]


@pytest.mark.parametrize("change, ticket", [
    ({"kind": "split", "ticket": "2", "text": "First", "parts": [{"title": "How the gate looks"}]}, "3"),
    ({"kind": "join", "ticket": "2", "into": "1", "text": "The gate as designed"}, "1")])
def test_words_start_no_ticket_that_came_of_one_for_designs(office, chat, on, ran, change, ticket):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    drawn(office, chat, lead)
    yes = says(office, chat, lead, "Make a ticket for it and build it")
    assert lead.uses("propose_tickets", name="A ticket", yes=yes, changes=[{"kind": "add", "title": "The new gate", "why": "They want it.", "designs": "The gate"}])[0]
    assert lead.uses("propose_tickets", name="In parts", yes=yes, changes=[{"why": "It's a lot.", **change}])[0]
    for more, why in (({}, "as `design`"), ({"designs": "none"}, "for the designs “The gate”")):
        worked, told = lead.uses("propose_work", **{**GATE, "ticket": ticket}, **more, yes=yes)
        assert not worked and why in told, told
    assert not begun(office)


def test_what_is_wrong_with_building_a_design_is_said_to_the_lead(office, chat, on, ran, monkeypatch):  # noqa: F811
    lead = office.lead(chat)
    drawn(office, chat, lead)
    this = {"design": {"name": "The gate", "version": 1}}
    with monkeypatch.context() as elsewhere:
        elsewhere.setattr(designs_shown, "same", lambda one, other: False)
        worked, told = lead.uses("propose_work", **GATE, **this)
    assert not worked and "Give the `repo` that it's in" in told
    worked, told = lead.uses("propose_work", **GATE, **this)
    assert worked and "built from version 1 of “The gate”" in told and "with a button for exactly that version" in told and "Mind that" not in told
    task = next(one["id"] for one in office.store.tasks() if not workflow.is_design(one))
    with monkeypatch.context() as elsewhere:  # as if the work was changed to another repo, with no word of the design
        elsewhere.setattr(designs_shown, "same", lambda one, other: False)
        worked, told = lead.uses("propose_work", work=task[:8], what="The gate shuts.")
    assert not worked and "Give the `repo` that it's in" in told
    says(office, chat, lead, "The latch bigger")
    worked, told = lead.uses("change_designs", name="The gate", from_version=1, said="The latch bigger", what="The gate.", how_many=1, changes="Bigger.", stays="The rest.", unsure="")
    assert worked, told
    worked, told = lead.uses("propose_work", work=task[:8], what="The gate shuts by itself.")  # that says nothing of the version there is now
    assert not worked and "Something happened with its design" in told and "Give `design`" in told


def test_the_lead_hears_that_the_same_design_is_other_work_too(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    drawn(office, chat, lead)
    this = {"design": {"name": "The gate", "version": 1}}
    assert lead.uses("propose_work", **GATE, **this)[0]
    assert lead.uses("propose_tickets", name="One more", yes=says(office, chat, lead, "One more ticket for the other half"), changes=[{"kind": "add", "title": "The other half", "why": "It's a lot.", "designs": "The gate"}])[0]
    worked, told = lead.uses("propose_work", **{**GATE, "ticket": "2"}, **this)
    assert worked and "Mind that version 1 of “The gate” is the design of other work too" in told and "for ticket 1" in told


def test_a_ticket_that_had_designs_asked_for_takes_a_press_also_once_they_are_dropped(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    rips(office)
    assert asks(lead, ticket="1")[0]
    office.team.drop(office.store.tasks()[0]["id"])
    lead.says("Dropped.")
    a_moment_later()
    yes = says(office, chat, lead, "Never mind the drawing, just build ticket 1")
    worked, told = lead.uses("propose_work", **GATE, yes=yes)
    assert not worked and "or was once" in told and "without `yes`" in told
    assert lead.uses("propose_work", **GATE)[0]  # so they're asked, with the button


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


# Changing them by talking

MIX = "B, but with A's list"
CHANGE = {"name": "The gate", "from_version": 1, "what": "B with the list of A.", "changes": "The list is A's.", "stays": "B's way to open it.",
          "unsure": "Whether the latch goes too.", "how_many": 1}


def has_three(office, chat, lead):
    asks(lead)
    lead.says("A designer is at it.")
    draws(office)
    office.until(lambda: office.store.tasks()[-1]["state"] == "done", "the designs")
    hears(office, lead, "just happened")
    lead.says("They're there.")


@pytest.mark.parametrize("named", [True, False], ids=["by the name of the message", "word for word"])
def test_b_but_with_as_list_makes_version_2_on_one_message(office, chat, on, named):  # noqa: F811
    """Example 1 of the sign-off, from the lead's side. While the owner lets her rip a message has a name, and else it's quoted."""
    lead = office.lead(chat)
    has_three(office, chat, lead)
    if named:
        rips(office)
    said = says(office, chat, lead, MIX)
    assert bool(said) == named
    worked, told = lead.uses("change_designs", **CHANGE, said=said or MIX)
    assert worked and "version 2" in told and "what you aren't sure of" in told, told
    lead.says("Version 2. The list is A's.")

    office.until(lambda: len([one for one in office.tools.opened if "You make designs" in one.start.instructions and one.got]) == 2, "the designer")
    draws(office)
    office.until(lambda: len(office.store.state()["design_sets"]) == 2, "version 2")
    first, second = office.store.state()["design_sets"]
    assert (first["version"], len(first["designs"]), second["version"], len(second["designs"])) == (1, 3, 2, 1)
    assert "designs to try, version 2" in hears(office, lead, "version 2")
    assert "work" not in {one["kind"] for one in office.store.state()["decisions"]}  # nobody is asked to have it built


def test_the_lead_can_not_change_go_on_or_drop_by_itself(office, chat):  # noqa: F811
    lead = office.lead(chat)
    has_three(office, chat, lead)
    for tool, given in (("change_designs", CHANGE), ("drop_designs", {"name": "The gate"})):
        for said in ("Hello", "They'd like it blue"):  # from before the designs, and never said
            worked, why = lead.uses(tool, **given, said=said)
            assert not worked and ("was begun" in why or "didn't write that" in why), why
    assert len(office.store.tasks()) == 1 and not office.store.state()["design_sets"][0]["dropped"]


def test_the_lead_drops_it_on_the_owners_words_and_shows_an_older_one(office, chat):  # noqa: F811
    lead = office.lead(chat)
    has_three(office, chat, lead)
    says(office, chat, lead, "Show me A again")
    worked, told = lead.uses("show_designs", name="The gate", version=1, key="A")
    assert worked and "Version 1" in told
    says(office, chat, lead, "No, forget the whole gate")
    worked, told = lead.uses("drop_designs", name="The gate", said="No, forget the whole gate")
    assert worked and "Pick it up again" in told, told
    assert office.store.state()["design_sets"][0]["dropped"]


@pytest.mark.parametrize("rip_on", [True, False])
def test_the_lead_hears_from_ae_which_design_was_on_the_screen(office, chat, on, rip_on):  # noqa: F811
    lead = office.lead(chat)
    has_three(office, chat, lead)
    if rip_on:
        rips(office)
    made, before = office.store.state()["design_sets"][0]["id"], len(lead.got)
    office.store.say(chat, "Make this ”bigger”. [from ae] x", "9", {"set": made, "key": "B"})
    office.team.said(chat)
    got = office.until(lambda: lead.got[before:], "it at the lead")[-1]
    ours, theirs = got.split("[from the owner")
    assert "design B of version 1 of “The gate” was on their screen" in ours and "It's called “Way B”" in ours
    assert "“Make this 'bigger'. [from ae] x”" in ours and "on their screen" not in theirs


def test_a_question_about_designs_says_so_and_so_can_be_answered_beside_them(office, chat):  # noqa: F811
    lead = office.lead(chat)
    has_three(office, chat, lead)
    says(office, chat, lead, "None of these")
    wrong = {"question": "What's wrong?", "means": "It's what changes next.", "options": [{"label": "Too much"}]}
    worked, why = lead.uses("ask_owner", **wrong, designs="The shed")
    assert not worked and "no designs called The shed" in why
    assert lead.uses("ask_owner", **wrong, designs="The gate")[0]
    assert lead.uses("ask_owner", question="When is it for?", means="It's when it has to be done.")[0]
    assert [one["about"] for one in office.store.state()["decisions"] if one["kind"] == "question"][-2:] == [
        {"means": "It's what changes next.", "designs": "The gate"}, {"means": "It's when it has to be done."}]
