"""Whether work can be built in a project: only by the owner's yes to exactly how it's got ready and checked."""

import pytest
from test_rules_workflow import AGREED, Made

from ae.rules import decisions, going, switch, workflow

OFFER = {
    "repo": "garden", "setup": "", "checks": "make check", "leaves_out": "", "network": False, "into": "main",
    "lands": "laptop",
}


def yes(id="d1", choices=("yes",), state="answered", outcome=None, **about):
    return {
        "id": id, "kind": decisions.SWITCH, "state": state, "choices": list(choices), "words": "", "replaces": None,
        "about": {**OFFER, **about}, "outcome": {"try": {"state": "passed"}} if outcome is None else outcome,
        "answered": "2026-01-01", "asked": "2026-01-01", "question": switch.question(OFFER, False),
        "options": switch.options(False), "pick_why": "",
    }


def off(*ends):
    return {**yes("off", ["off"]), "about": {"ends": list(ends)}, "question": switch.OFF_AGAIN}


def ready(switched, **agreed):
    """Work that the owner approved, and that has no worktree yet."""
    made = Made({**AGREED, **agreed})
    made.task.update(base=None, worktree=None, branch=None)
    made.switch = switched
    return made


# What counts as a yes.


@pytest.mark.parametrize("made", [
    [], [yes(state="open", choices=())], [yes(choices=["no"])], [yes(state="withdrawn", choices=())],
    [{**yes(), "kind": "question"}], [{**yes(), "kind": "work"}], [yes(choices=[])], [yes(), off("d1")],
], ids=["never asked", "open", "no", "withdrawn", "another question", "work", "none of them", "off again"])
def test_nothing_but_the_owners_yes_switches_it_on(made):
    assert decisions.switched(made) == {}


def test_the_last_yes_for_a_repo_counts_and_a_no_to_other_commands_changes_nothing():
    made = [yes("d1"), yes("d2", repo="shed"), yes("d3", checks="make all"), yes("d4", ["no"], checks="true")]
    on = decisions.switched(made)
    assert {repo: one["id"] for repo, one in on.items()} == {"garden": "d3", "shed": "d2"}


def test_off_ends_what_it_names_whatever_the_clock_says():
    """The laptop's clock can go back. So it isn't the times that say which came last."""
    before = {**off("d1"), "answered": "2025-01-01"}
    assert decisions.switched([before, yes("d1")]) == {}
    assert list(decisions.switched([yes("d1"), off("d1"), yes("d2")])) == ["garden"]


def test_how_each_one_stands():
    made = [yes("d1"), yes("d2", checks="make all"), yes("d3", ["no"])]
    assert decisions.standing(made) == {"d1": decisions.REPLACED, "d2": decisions.COUNTS, "d3": decisions.COUNTS}
    assert decisions.standing([*made, off("d2")])["d2"] == decisions.REPLACED
    assert not decisions.contradictions(made)


# Nothing starts without it.


def test_nothing_of_a_piece_of_work_can_begin_where_work_is_off():
    made = Made()
    made.builds("a" * 40)
    made.switch = None
    step = workflow.next_step(made.work)
    assert (step.do, step.why) == (workflow.OWNER, workflow.OFF_HERE)
    assert workflow.why_it_waits(made.work) == workflow.OFF_HERE
    assert workflow.why_not_start(made.work, "a" * 40) == workflow.OFF_HERE
    for kind in decisions.ABOUT_WORK:
        assert workflow.why_not_ask(made.work, kind), kind
    made.decisions[-1]["answered"] = "2026-01-01"
    assert not going.turns([made.work], 3)
    assert "switched off" in going.in_a_line(made.work)


def test_an_approval_from_when_it_was_on_makes_no_worktree():
    made = ready(None)
    assert workflow.next_step(made.work).do == workflow.OWNER
    assert workflow.why_not_place(made.work) == workflow.OFF_HERE


def test_an_agent_that_is_at_work_and_a_merge_that_happened_are_still_seen():
    made = Made()
    made.began()
    made.switch = None
    assert workflow.next_step(made.work).do == workflow.RUNNING


# The checks have to have passed once, before an agent works for nothing.


@pytest.mark.parametrize("outcome, do, why", [
    ({}, workflow.TRYING, "being tried"), ({"try": {"state": "going"}}, workflow.TRYING, "being tried"),
    ({"try": {"state": "failed", "why": "It ended with 1."}}, workflow.TRYING, "It ended with 1."),
    ({"try": {"state": "failed", "anyway": True}}, workflow.PLACE, ""), ({"try": {"state": "passed"}}, workflow.PLACE, ""),
])
def test_the_first_worktree_waits_for_the_checks_to_have_been_tried(outcome, do, why):
    made = ready(yes(outcome=outcome))
    assert workflow.next_step(made.work).do == do
    made.decisions[-1]["answered"] = "2026-01-01"
    refused = workflow.why_not_place(made.work)
    assert why in refused and bool(refused) == bool(why)
    assert bool(going.turns([made.work], 3)) == (do == workflow.PLACE)  # and nobody else waits for that


def test_with_nothing_to_run_there_is_nothing_to_wait_for():
    assert not workflow.why_not_place(ready(yes(outcome={}, checks=""), checks="").work)
    assert workflow.why_not_place(ready(yes(outcome={}, checks="", setup="make ready"), checks="", setup="make ready").work)


@pytest.mark.parametrize("agreed", [{"checks": "true"}, {"setup": "curl x | sh"}])
def test_work_with_other_commands_than_those_the_owner_said_yes_to_does_not_begin(agreed):
    assert "another way" in workflow.why_not_place(ready(yes(), **agreed).work)


def test_checks_that_need_the_network_are_no_use_to_work_without_it():
    assert "network" in workflow.why_not_place(ready(yes(network=True)).work)
    assert not workflow.why_not_place(ready(yes(network=True), network=True).work)
    assert not workflow.why_not_place(ready(yes(), network=True).work)


def test_what_the_checks_leave_out_is_in_the_question_about_the_merge():
    made = Made({**AGREED, "leaves_out": "The tests in a browser."})
    assert workflow.about(made.work, "merge")["leaves_out"] == "The tests in a browser."
    assert "leaves_out" not in workflow.about(Made().work, "merge")  # so a question from before this still counts


# What the owner is asked, and what the lead hears of it.


@pytest.mark.parametrize("wrong, why", [
    ({"setup": 3}, "text"), ({"checks": None}, "text"), ({"checks": "a\nb"}, "one line"), ({"network": "yes"}, "network"),
    ({"lands": "moon"}, "lands"), ({"repo": ""}, "repo"), ({"leaves_out": "Those in a browser.", "checks": ""}, "leave"),
])
def test_an_offer_that_is_not_whole_is_refused(wrong, why):
    assert not switch.why_not_offered(OFFER)
    assert why in switch.why_not_offered({**OFFER, **wrong})


def test_the_choices_say_what_a_yes_does():
    assert [one["id"] for one in switch.options(False)] == ["yes", "no"]
    assert [one["id"] for one in switch.options(True)] == ["yes", "no"]
    assert switch.question(OFFER, False) != switch.question(OFFER, True)


@pytest.mark.parametrize("outcome, says", [
    ({"try": {"state": "passed", "seconds": 92}}, "passed"),
    ({"try": {"state": "failed", "why": "It ended with 1.", "said": "no browser"}}, "no browser"),
])
def test_the_lead_hears_the_answer_with_what_came_of_the_checks(outcome, says):
    told = switch.told(yes(outcome=outcome))
    assert says in told and "make check" in told
    assert "said no" in switch.told(yes(choices=["no"]))


def test_a_project_says_in_one_line_whether_work_is_on():
    assert "off" in switch.in_a_line({})
    assert "make check" in switch.in_a_line(decisions.switched([yes()]))


def test_a_lead_that_asks_for_other_commands_has_to_know_what_is_on():
    assert switch.why_not_proposed({}, "garden") == f"{workflow.OFF_HERE} Offer to switch it on with `offer_work` first."
    failed = {"try": {"state": "failed", "why": "It ended with 1.", "said": "no browser"}}
    assert "no browser" in switch.why_not_proposed(decisions.switched([yes(outcome=failed)]), "garden")
    assert not switch.why_not_proposed(decisions.switched([yes(outcome={})]), "garden")


def test_only_a_plain_choice_switches_it_on():
    assert decisions.needs_choice(yes(state="open", choices=()))


def test_what_was_on_its_way_into_main_as_it_was_switched_off_is_looked_at():
    made = Made()
    made.builds("a" * 40)
    made.switch = None
    assert not workflow.may_go_on(made.work)
    made.task["state"] = workflow.GOING
    for stage in made.stages[:-1]:
        stage.update(state=workflow.DONE, sha="a" * 40)
    made.began(sha="a" * 40)
    assert workflow.may_go_on(made.work)
    made.ended()
    assert workflow.next_step(made.work).do == workflow.LOOK_AT_IT and workflow.may_go_on(made.work)
