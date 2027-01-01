"""The three flows as data, and the order their steps go in.

A run is one piece of work going through a flow. It moves on when the checks its
step needs are true, can always go back, and allows work only at the steps meant
for it. Nothing here reads or writes: the caller says what's true.

Titles and notes are the drawing's words.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

from ae.errors import AeError

MODES = ("prove", "merge")  # "merge": the owner chose "merge it" over trying the work first


@dataclass(frozen=True)
class Block:
    name: str
    role: str
    skill: str  # "" when the step names none
    stops: bool  # waits for the owner
    needs: tuple[str, ...]  # the checks that must be true to leave it
    signs: bool  # the owner signs something off here, so it can't be skipped
    title: str
    note: str


@dataclass(frozen=True)
class Run:
    kind: str
    at: str  # the block it's at; "" once finished
    mode: str
    face: str  # "" until known, then "front" or "back"
    face_why: str
    states: Mapping[str, str]  # block: "done", "now", "skipped", "stuck" or "todo"
    signed: bool = False  # whether the owner's sign-off of its design or example counts, as that is now
    turned: bool = False  # a feature marked back end only that was found to need a screen, so it stays front end


FLOWS: dict[str, tuple[Block, ...]] = {
    "bug": (
        Block("investigate", "developer", "", False, ("found",), False,
              "Investigate", "A developer makes it happen and finds why."),
        Block("fix", "builder", "", False, ("built",), False,
              "Fix", "A builder fixes it and adds a test."),
        Block("review", "reviewer", "", False, ("reviewed", "tests_passed"), False,
              "Review", "A second model reads the change. Tests must pass."),
        Block("check", "owner", "", True, ("owner_says_it_works",), False,
              "Your check", "You try the fix before it merges."),
    ),
    "feature": (
        Block("interview", "lead", "superpowers:brainstorming", True, ("agreed",), False,
              "Interview", "The lead asks, you answer. Moves on when the outcome and what's in it are agreed."),
        Block("design", "designer", "", True, ("signed",), True,
              "Design", "You and the designer go back and forth on the screens. Moves on when you say it's right."),
        Block("buildable", "developer", "", False, ("looked",), False,
              "Can it be built",
              "A developer looks only for what's impossible, costly or missing. "
              "You hear only what would change the design."),
        Block("plan", "developer", "superpowers:writing-plans", False, ("planned",), False,
              "Build plan", "The developer writes the tickets from your approved design, their order and the files."),
        Block("review", "reviewer", "", True, ("plan_reviewed", "start_pressed"), False,
              "Plan review",
              "Someone new, who hasn't seen the talk, reads the plan. "
              "You're only asked if it changes what you approved."),
        Block("build", "builder", "", False, ("all_merged",), False,
              "Build", "Builders do the tickets, each reviewed. Moves on when all are merged."),
        Block("check", "owner", "", True, ("owner_says_it_works",), False,
              "Your check", "ae tries the whole thing against the design first. Then you do."),
    ),
    "walk": (
        Block("walk", "designer", "", True, ("walked",), False,
              "Walk through",
              "Tap a thing and say what's wrong. A designer and a developer answer about that spot."),
        Block("pick", "owner", "", True, ("chosen",), False,
              "Your pick", "What you pick becomes tickets. Stops here until you choose."),
        Block("tickets", "lead", "", True, ("signed",), True,
              "Tickets", "The lead writes them. They wait in the backlog until you start them."),
    ),
}

# The steps of a new feature since it's built as a build on Plan and backlog. One that was under way before has all of them.
BEFORE_BUILD = ("interview", "design", "buildable")

# What Design is called for work with a back end only.
_EXAMPLE = ("Example", "What goes in, what comes out, and one failure. Moves on when you sign it off.")

# What a feature's interview lacks while it has no mark: without one there's no knowing what the owner signs off next.
UNMARKED = "the lead hasn't marked it front end or back end yet, with why"
FACES = ("front", "back")

# What a worked example has, all of which takes to sign it off, each as it's called to the owner.
EXAMPLE_PARTS = {"goes_in": "what goes in", "comes_out": "what comes out", "failure": "a failure"}

# The work each step allows. Anything not listed allows none.
_ALLOWS: dict[str, dict[str, tuple[str, ...]]] = {
    "bug": {"fix": ("build",), "review": ("review",), "check": ("review", "merge")},
    "feature": {
        "design": ("design",),
        "plan": ("plan",),
        "review": ("plan",),
        "build": ("build", "review", "merge"),
    },
    "walk": {"tickets": ("design", "plan")},
}
_DOING = {
    "design": "designed",
    "plan": "planned",
    "build": "built",
    "review": "reviewed",
    "merge": "merged",
}


def blocks(run: Run) -> tuple[Block, ...]:
    """The run's steps, worded for its face."""
    return tuple(
        replace(block, title=_EXAMPLE[0], note=_EXAMPLE[1])
        if run.face == "back" and block.name == "design"
        else block
        for block in FLOWS[run.kind]
        if block.name in run.states
    )


def onto_build(run: Run) -> bool:
    """Whether it's a feature that ends before building, which Plan and backlog then does."""
    return run.kind == "feature" and "plan" not in run.states


def new(kind: str, *, mode: str = "prove", whole: bool = True) -> Run:
    """`whole` is False for a feature that ends at "Can it be built"."""
    if kind not in FLOWS:
        raise AeError(f"There's no flow called {kind}.", f"Use one of: {', '.join(FLOWS)}.")
    if mode not in MODES:
        raise AeError(f"There's no mode called {mode}.", f"Use one of: {', '.join(MODES)}.")
    first, *rest = (block.name for block in FLOWS[kind] if whole or kind != "feature" or block.name in BEFORE_BUILD)
    return Run(kind, first, mode, "", "", {first: "now", **dict.fromkeys(rest, "todo")})


def run_of(kept: Mapping[str, Any]) -> Run:
    """A run from how it's kept: its own values, where each of its steps stands, and `signed`, the sign-off that counts.
    Without that, nothing counts as signed."""
    states = {one["block"]: one["state"] for one in kept["steps"]}
    return Run(kept["kind"], kept["at"], kept["mode"], kept["face"], kept["face_why"], states, bool(kept.get("signed")),
               bool(kept.get("turned")))


def designs_first(run: Run) -> bool:
    """Whether it's a bug fix, at Fix or later, that changes how a screen looks or works. That takes a design which the
    owner signs off before anything of it is built. A feature has a step of its own for that."""
    return run.kind == "bug" and run.face == "front" and run.at in ("fix", "review", "check")


def signs_first(run: Run) -> bool:
    """Whether it's a feature at its design or past it, where nothing goes on without the owner's sign-off: of a design,
    or for back end only of a worked example."""
    names = [block.name for block in FLOWS["feature"]]
    return run.kind == "feature" and run.at in names[names.index("design"):]


def _unsigned(run: Run) -> bool:
    return (designs_first(run) or signs_first(run)) and not run.signed


def _to_sign(run: Run) -> str:
    return "example" if run.face == "back" else "design"


def why_not_leave(run: Run, facts: Mapping[str, bool]) -> str:
    """Empty when the run may move on. A check that isn't in the facts is false."""
    if not run.at:
        return "The flow is finished."
    block = _current(run)
    if _unsigned(run):
        return f"{block.title} isn't finished: the {_to_sign(run)} isn't signed off yet."
    if _unmarked(run):
        return f"{block.title} isn't finished: {UNMARKED}."
    missing = [check.replace("_", " ") for check in block.needs if not facts.get(check)]
    return f"{block.title} isn't finished: still waiting for {', '.join(missing)}." if missing else ""


def advance(run: Run, facts: Mapping[str, bool]) -> Run:
    if why := why_not_leave(run, facts):
        raise AeError(why)
    return _leave(run, "done")


def back(run: Run, block: str) -> Run:
    """Go back to a step. The steps after it are to be done again."""
    names = [one.name for one in blocks(run)]
    reached = names.index(run.at) if run.at else len(names) - 1
    if block not in names[: reached + 1]:
        raise AeError(f"The flow hasn't been through a step called {block}.", "Pick an earlier step.")
    target = names.index(block)
    states = {
        **run.states,
        block: "now",
        **dict.fromkeys(names[target + 1 :], "todo"),
    }
    return replace(run, at=block, states=states)


def skip(run: Run, facts: Mapping[str, bool]) -> Run:
    """Move on without doing this step. Only the owner's press may ask for this.

    facts["sensitive"] says the work touches money, data, security or sign-in, and facts["started"] that building began.
    """
    if not run.at:
        raise AeError("The flow is finished.")
    block = _current(run)
    if block.signs or designs_first(run) and not run.signed:
        raise AeError(f"{block.title} is where you sign it off, so it can't be skipped.")
    if _unsigned(run):
        raise AeError(f"{block.title} can't be skipped: the {_to_sign(run)} isn't signed off yet.")
    if run.kind == "feature" and block.name == "plan":
        raise AeError(f"{block.title} can't be skipped, as there would be no tickets to review or build.")
    if run.kind == "feature" and block.name == "build":
        raise AeError(f"{block.title} can't be skipped: it moves on when every ticket is over.")
    if run.kind == "feature" and block.name == "review" and facts.get("started"):
        raise AeError(f"{block.title} can't be skipped: building has begun, so the whole plan is reviewed again.")
    if _unmarked(run):
        raise AeError(f"{block.title} can't be skipped: {UNMARKED}.")
    if block.name == "check" and facts.get("sensitive"):
        raise AeError("This touches money, data, security or sign-in, so your check can't be skipped.")
    return _leave(run, "skipped")


def mark(run: Run, face: str, why: str) -> Run:
    """Say whether a feature has a front end or only a back end, and why. After the interview, a change goes back to
    Design: what's signed off there depends on it."""
    if run.kind != "feature" or not run.at:
        raise AeError("Only a new feature that isn't finished is marked front end or back end.")
    if face not in FACES or not why.strip():
        raise AeError("Mark it front or back, and say why.")
    if face == "back" and run.turned:
        raise AeError("It can't be made back end only: it was found to need a screen change.")
    if face != run.face and run.at not in ("interview", "design"):
        run = back(run, "design")
    return replace(run, face=face, face_why=why.strip())


def needs_screen(run: Run, by: str = "developer") -> Run:
    """Someone who read, built or reviewed a feature that's marked back end only found that it needs a screen. It's front
    end from then on, and goes back to Design if it had come past it. No sign-off from before counts, and it can't be
    marked back end again. Anything else stays as it is."""
    if run.kind != "feature" or run.face != "back" or not run.at:
        return run
    if signs_first(run) and run.at != "design":
        run = back(run, "design")
    return replace(run, face="front", face_why=f"A {by} found that it needs a screen change.", turned=True, signed=False)


def why_not_sign_example(run: Run, example: Mapping[str, str]) -> str:
    """Empty when the owner may sign this worked example off. All three of its parts have to be there."""
    if run.kind != "feature" or run.at != "design" or run.face != "back":
        return "There's no example to sign off where the flow is."
    missing = [words for part, words in EXAMPLE_PARTS.items() if not str(example.get(part) or "").strip()]
    return f"The example can't be signed off: it's missing {', '.join(missing)}." if missing else ""


def why_not_start_building(run: Run, reviewed: bool) -> str:
    """Empty when the owner may press "Start building" on a feature's plan: at Plan review once that's done for the plan
    as it is, or at Build if they skipped it. Only that press has its tickets made."""
    if run.kind != "feature" or run.at not in ("review", "build"):
        return "Start building is pressed at Plan review, once the plan is reviewed."
    if not run.signed:
        return f"The {_to_sign(run)} isn't signed off yet."
    if run.at == "review" and not reviewed:
        return "The plan isn't reviewed yet."
    return ""


def merged_unchecked(run: Run) -> Run:
    """Past Your check without it, for a fix that merged by itself as the owner chose "merge it". Apart from the
    owner's own skip, nothing else passes a step over."""
    if run.kind != "bug" or run.mode != "merge" or run.at != "check":
        raise AeError("Only a fix that's set to merge passes Your check by.")
    return _leave(run, "skipped")


def why_not_do(run: Run, action: str, own: bool = False) -> str:
    """Empty when this kind of work may happen where the run is now. `own` says that it's work that ae made of what was
    found or approved in the flow itself: a bug flow's fix, or a walkthrough's pick that's signed off as it stands."""
    if action not in _DOING:
        raise AeError(f"There's no kind of work called {action}.", f"Use one of: {', '.join(_DOING)}.")
    if designs_first(run):
        if action == "design":
            return ""  # also after the sign-off, which a change then undoes
        if not run.signed and action in ("build", "review", "merge"):
            return "The design isn't signed off yet."
    if signs_first(run):
        if action == "design" and run.face == "back":
            return "It's marked back end only, so there's no screen to design."
        if action != "design" and not run.signed:
            return f"The {_to_sign(run)} isn't signed off yet."
    allowed = _ALLOWS[run.kind].get(run.at, ())
    if run.kind == "bug" and run.mode == "merge" and run.at == "review":
        allowed += ("merge",)  # there's no check to wait for
    if own and run.kind == "bug" and run.at in ("review", "check"):
        allowed += ("build",)  # what a review found, or a moved main, goes back to a builder
    if own and run.kind == "walk" and run.at == "tickets":
        allowed += ("build", "review", "merge")  # that pick is signed off, and a walkthrough has no step to go on to
    if action in allowed:
        return ""
    if not run.at:
        return f"The flow is finished, so nothing more is {_DOING[action]} in it."
    return f"The flow is at {_current(run).title}, and nothing is {_DOING[action]} at that step."


def _unmarked(run: Run) -> bool:
    return run.kind == "feature" and run.at == "interview" and not (run.face in FACES and run.face_why)


def _current(run: Run) -> Block:
    return next(block for block in blocks(run) if block.name == run.at)


def _leave(run: Run, state: str) -> Run:
    names = [block.name for block in blocks(run)]
    after = names[names.index(run.at) + 1 :]
    at = after[0] if after else ""
    states = {**run.states, run.at: state}
    if at:
        states[at] = "now"
    return replace(run, at=at, states=states)
