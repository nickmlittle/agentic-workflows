"""The order of a flow's steps: what may be left, gone back to or skipped, and what may be done at each."""

from __future__ import annotations

from dataclasses import replace

import pytest

from ae.errors import AeError
from ae.rules import flows

ACTIONS = ("design", "plan", "build", "review", "merge")


def _all(run: flows.Run) -> dict[str, bool]:
    return {check: True for block in flows.blocks(run) for check in block.needs}


def _new(kind: str, **how: str) -> flows.Run:
    """A feature is marked front end, which its interview needs before it's left."""
    run = flows.new(kind, **how)
    return flows.mark(run, "front", "A new page.") if kind == "feature" else run


def _at(kind: str, name: str, **how: str) -> flows.Run:
    run = _new(kind, **how)
    while run.at != name:
        run = flows.advance(run, _all(run))
    return run


def _may(run: flows.Run) -> set[str]:
    return {action for action in ACTIONS if not flows.why_not_do(run, action)}


def test_the_three_flows_read_as_the_drawings_steps() -> None:
    assert {kind: [block.title for block in blocks] for kind, blocks in flows.FLOWS.items()} == {
        "bug": ["Investigate", "Fix", "Review", "Your check"],
        "feature": ["Interview", "Design", "Can it be built", "Build plan", "Plan review", "Build", "Your check"],
        "walk": ["Walk through", "Your pick", "Tickets"],
    }


def test_back_end_only_work_signs_off_an_example() -> None:
    run = replace(flows.new("feature"), face="back")
    assert [block.title for block in flows.blocks(run)][1] == "Example"
    assert flows.blocks(run)[1].signs


def test_a_new_run_is_at_its_first_step() -> None:
    run = flows.new("bug")
    assert (run.at, run.mode) == ("investigate", "prove")
    assert dict(run.states) == {"investigate": "now", "fix": "todo", "review": "todo", "check": "todo"}


@pytest.mark.parametrize("kind, mode", [("repo", "prove"), ("bug", "later")])
def test_an_unknown_flow_or_mode_is_refused(kind: str, mode: str) -> None:
    with pytest.raises(AeError):
        flows.new(kind, mode=mode)


@pytest.mark.parametrize("kind", ["bug", "feature", "walk"])
def test_no_step_is_left_while_a_check_of_its_is_false(kind: str) -> None:
    run = _new(kind)
    while run.at:
        block = next(one for one in flows.blocks(run) if one.name == run.at)
        assert block.needs
        for check in block.needs:
            for facts in ({**_all(run), check: False}, {name: True for name in _all(run) if name != check}):
                assert flows.why_not_leave(run, facts)
                with pytest.raises(AeError):
                    flows.advance(run, facts)
        assert flows.why_not_leave(run, _all(run)) == ""
        run = flows.advance(run, _all(run))
    assert set(run.states.values()) == {"done"}
    assert flows.why_not_leave(run, {})
    assert not _may(run)


def test_a_step_that_signs_something_off_cant_be_skipped() -> None:
    for run in (_at("feature", "design"), _at("walk", "tickets")):
        with pytest.raises(AeError):
            flows.skip(run, _all(run))


def test_your_check_cant_be_skipped_for_money_data_security_or_sign_in() -> None:
    run = _at("bug", "check")
    with pytest.raises(AeError):
        flows.skip(run, {"sensitive": True})
    assert flows.skip(run, {}).states["check"] == "skipped"


def test_a_skip_is_noted_and_moves_on() -> None:
    run = flows.skip(_at("bug", "review"), {})
    assert (run.at, run.states["review"], run.states["check"]) == ("check", "skipped", "now")


def test_going_back_leaves_the_later_steps_to_be_done_again() -> None:
    run = flows.back(flows.skip(_at("bug", "review"), {}), "fix")
    assert run.at == "fix"
    assert dict(run.states) == {"investigate": "done", "fix": "now", "review": "todo", "check": "todo"}


def test_a_finished_flow_can_be_gone_back_into() -> None:
    run = _at("bug", "check")
    run = flows.back(flows.advance(run, _all(run)), "investigate")
    assert (run.at, run.states["check"]) == ("investigate", "todo")


@pytest.mark.parametrize("block", ["check", "walk"])
def test_back_never_goes_forward_or_to_another_flows_step(block: str) -> None:
    with pytest.raises(AeError):
        flows.back(_at("bug", "fix"), block)


def test_a_feature_just_started_builds_nothing() -> None:
    assert flows.why_not_do(flows.new("feature"), "build")


@pytest.mark.parametrize("kind, mode, at, allowed", [
    ("bug", "prove", "investigate", set()),
    ("bug", "prove", "fix", {"build"}),
    ("bug", "prove", "review", {"review"}),
    ("bug", "prove", "check", {"review", "merge"}),
    ("bug", "merge", "review", {"review", "merge"}),
    ("bug", "merge", "check", {"review", "merge"}),
    ("feature", "prove", "interview", set()),
    ("feature", "prove", "design", {"design"}),
    ("feature", "prove", "buildable", set()),
    ("feature", "prove", "plan", {"plan"}),
    ("feature", "prove", "review", {"plan"}),
    ("feature", "prove", "build", {"build", "review", "merge"}),
    ("feature", "prove", "check", set()),
    ("walk", "prove", "walk", set()),
    ("walk", "prove", "pick", set()),
    ("walk", "prove", "tickets", {"design", "plan"}),
])
def test_work_is_allowed_only_at_its_step(kind: str, mode: str, at: str, allowed: set[str]) -> None:
    assert _may(_at(kind, at, mode=mode)) == allowed


def test_a_refusal_says_where_the_flow_is() -> None:
    assert "Investigate" in flows.why_not_do(flows.new("bug"), "merge")


def test_an_unknown_action_is_refused() -> None:
    with pytest.raises(AeError):
        flows.why_not_do(flows.new("bug"), "release")


@pytest.mark.parametrize("kind, at, facts", [
    ("bug", "review", {"reviewed": True, "tests_passed": False}),
    ("feature", "review", {"plan_reviewed": True}),  # "Start building" hasn't been pressed
])
def test_one_check_alone_doesnt_move_it_on(kind: str, at: str, facts: dict[str, bool]) -> None:
    with pytest.raises(AeError):
        flows.advance(_at(kind, at), facts)


def test_plan_review_waits_for_the_owner() -> None:
    assert flows.FLOWS["feature"][4].stops


# A bug fix that changes how a screen looks or works is designed and signed off first. `face` says that it does, and
# `signed` that the sign-off still counts.


def _designing(at: str, signed: bool = False) -> flows.Run:
    return replace(_at("bug", at), face="front", signed=signed)


@pytest.mark.parametrize("at, signed, allowed", [
    ("fix", False, {"design"}),
    ("review", False, {"design"}),
    ("check", False, {"design"}),
    ("fix", True, {"design", "build"}),
    ("review", True, {"design", "review"}),
    ("check", True, {"design", "review", "merge"}),
])
def test_a_fix_that_redesigns_a_screen_cant_be_built_or_merged_without_the_press(at: str, signed: bool, allowed: set[str]) -> None:
    assert _may(_designing(at, signed)) == allowed


def test_not_even_the_fixs_own_work_is_built_before_the_sign_off() -> None:
    assert "signed off" in flows.why_not_do(_designing("review"), "build", own=True)
    assert flows.why_not_do(_designing("review", signed=True), "build", own=True) == ""


@pytest.mark.parametrize("at", ["fix", "review", "check"])
def test_no_step_of_it_is_left_while_nothing_is_signed(at: str) -> None:
    run = _designing(at)
    assert flows.why_not_leave(run, _all(run))
    assert flows.why_not_leave(replace(run, signed=True), _all(run)) == ""


def test_the_step_where_its_signed_off_cant_be_skipped() -> None:
    with pytest.raises(AeError, match="sign"):
        flows.skip(_designing("fix"), {})
    assert flows.skip(_designing("fix", signed=True), {}).states["fix"] == "skipped"


def test_a_bug_that_only_puts_a_screen_back_needs_no_design() -> None:
    assert _may(_at("bug", "fix")) == {"build"}


def test_an_interview_is_not_left_without_a_front_or_back_end_mark_and_its_reason() -> None:
    run = flows.new("feature")
    for unmarked in (run, replace(run, face="front"), replace(run, face_why="A new page.")):
        assert "front end or back end" in flows.why_not_leave(unmarked, {"agreed": True})
        with pytest.raises(AeError, match="front end or back end"):
            flows.advance(unmarked, {"agreed": True})
        with pytest.raises(AeError, match="front end or back end"):
            flows.skip(unmarked, {})  # skipping it would get past the mark just the same
    marked = flows.mark(run, "front", "A new page.")
    assert flows.advance(marked, {"agreed": True}).at == "design"
    assert flows.why_not_leave(marked, {}) == "Interview isn't finished: still waiting for agreed."


def test_a_mark_changed_after_the_interview_goes_back_to_design() -> None:
    interview = flows.mark(flows.new("feature"), "front", "A new page.")
    assert flows.mark(interview, "back", "No page.").at == "interview"
    built = flows.advance(interview, {"agreed": True})
    while built.at != "build":
        built = flows.advance(built, _all(built))
    changed = flows.mark(built, "back", "No page.")
    assert (changed.at, changed.face, changed.face_why) == ("design", "back", "No page.")
    assert [changed.states[one] for one in ("interview", "design", "buildable", "build")] == ["done", "now", "todo", "todo"]


@pytest.mark.parametrize(("kind", "face", "why"), [("bug", "front", "x"), ("feature", "side", "x"), ("feature", "front", "  ")])
def test_only_a_feature_is_marked_with_front_or_back_and_a_reason(kind: str, face: str, why: str) -> None:
    with pytest.raises(AeError):
        flows.mark(flows.new(kind), face, why)
