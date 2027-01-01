"""A piece of work and its stages: what can happen next, and what's refused.

It all follows from the records: what the owner answered, and what ae itself saw. What an agent
says about its own work is kept for people to read, and no rule here looks at it.

Each `why_not_...` says why something can't be done now, or nothing if it can. `next_step` goes by
the same ones, so what it names is never refused.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Iterable, Mapping, Sequence

from ae.errors import AeError
from ae.rules import decisions, designs, flows, looked, reviewers
from ae.rules.decisions import DELETE, FIRST, FOLDER, HELD, KEEP, MERGE, NO, SKIP, WORK, YES

Row = Mapping[str, Any]

BUILDER, REVIEWER, AE, DESIGNER = "builder", "reviewer", "ae", "designer"
AGENTS = (BUILDER, REVIEWER)  # those that a piece of building has
REVIEWS = ("first review", "second review")  # each can have an AI tool of its own
FIX = "fix"  # what comes between those

# How a piece of work is
PROPOSED, GOING, DONE, DROPPED = "proposed", "going", "done", "dropped"
# How a stage is, besides `GOING` and `DONE`
WAITING, SKIPPED = "waiting", "skipped"
# How an attempt at a stage ended. `LOST` is one that ae was killed in
FINISHED, FAILED, STOPPED, LOST = "finished", "failed", "stopped", "lost"
ENDS = (FINISHED, FAILED, STOPPED)
LIMIT, SIGNED_OUT, NOT_NEW = "limit", "signed out", "not new"
LIMIT_REACHED = "The AI tool's usage limit is reached."
NOT_ITS_FAULT = (LIMIT, SIGNED_OUT)
UNFINISHED = "unfinished"  # the builder itself says so
TOLD_MORE = "told more"  # the owner said something that it hadn't heard yet

# What ae saw: the worktree, that only main came into it, what the agreed checks gave, that a
# reviewer's or a builder's answer could be read or a designer's designs taken, and whether main has the commit.
LOOK, MAIN, CHECKS, REVIEW, ANSWERS, MERGED = "look", "main", "checks", "review", "answers", "merged"
NAMED = 5  # files, in a question
TIDIED = ("yes", "kept")  # nothing more to do about its worktree
TOLD = ("know", "changed")  # what a proposal tells the owner. Nothing is built from it.
AS_OF = "as_of"  # how much had happened with a design as it was proposed to build it: see `designs.Idea`
# The ticket's level, as it was when the owner approved the work. It says who does it, and that one review is enough, unless the
# work is risky and that review finds a way to do harm.
LEVEL, EVERYDAY, RISKY = "level", "everyday", "risky"
EVERYDAY_LEFT_OUT = "This is everyday work, which gets one review."
NO_HARM_LEFT_OUT = "The first review found no way to lose work or data, expose secrets, or merge or delete the wrong thing."
# Work agreed before tickets had a level says instead whether it touches money, data, security, sign-in or a live system.
# Only a plain no lets the second review be left out. If nobody said, both come.
SENSITIVE = "sensitive"
LEFT_OUT = ("The first review found nothing to fix, and the lead says that this doesn't touch money, data, security, sign-in or "
            "a live system.")
# A branch that was there already, with work that ae takes up: its name, its last commit, and how many commits it has that main hadn't.
BRANCH = "branch"
DRAWN = "drawn"  # designs that this was to be built from before, each by its talk and its name. The store adds that
REPAIRS = 2  # in a row, before the owner is asked
ASKS_MERGE = "asks_merge"  # in what was agreed: started from one line, so the owner is asked before it merges
LOOKS = 2  # at last changes that no reviewer saw, for work that merges by itself. Then the owner is asked too

# How much a finding matters, and what came of it. `FIXED` is the builder's word for it: only a
# review after that has looked.
MUST, SHOULD, NOTE = "must fix", "should fix", "note"
MATTERS = (MUST, SHOULD)
OPEN, FIXED, LEFT = "open", "fixed", "left"

# What the owner can choose, besides yes and no
CHANGE, UNREVIEWED, ROUND = "change", "unreviewed", "round"
# And when it can't go on. `USE` comes before the name of an AI tool.
# `NETWORK` is only in answers from when a piece of work could be without the network.
AGAIN, NETWORK, USE, DROP = "again", "network", "use ", "drop"
TOOLS = {"claude": "Claude Code", "codex": "Codex"}

LANDS = ("laptop", "github")
OFF_HERE = "Work is switched off in this project."
STAYS_BY_NOW = ("Work in this project stays on this laptop by now, and this was agreed for GitHub. "
                "Have the lead propose it again.")
MOST_DESIGNS = 3
DESIGNS_STAY = "What a designer was asked for doesn't change. Stop it, and have other designs made."
BEING_TRIED = "The project's checks are being tried once, before anyone begins."
TRIES = 3
# Not every end counts as a try, such as a limit. But no stage begins more often than this without the owner.
STARTS = 10
COUNTS = (1, 3)  # designs to try at once. Two would be neither one that's good enough nor a real choice


# Work of a flow begins only where the flow is at a step for it: see `ae.rules.flows`. The store says why not in
# the task's `flow_waits`.
_DOES = {BUILDER: "build", REVIEWER: "review", AE: "merge", DESIGNER: "design"}


def flow_waits(run: flows.Run, paused: bool, role: str, own: bool = False) -> str:
    """Why no stage of this role begins in the work of a flow, as the owner reads it. Empty if one may."""
    if paused:
        return "It waits until you continue its flow."
    why = flows.why_not_do(run, _DOES[role], own)
    return why and f"It waits, as {why[0].lower()}{why[1:]}"


def flow_role(work: "Work", own: bool) -> str:
    """The role that a flow is asked about for this work's next stage. A bug flow's own fix that can't merge as it is
    has to go back to a builder first, so it's that which is asked about."""
    role = work.stage["plan"]["role"]
    return BUILDER if own and role == AE and _why_not_fit(work) else role


# Steps of a flow that a developer reads for, by the flow's kind and the step: see `ae.service.reading`. A reading is
# no piece of work: it takes no yes, changes nothing and has no stages.
READS = (("bug", "investigate"), ("feature", "buildable"), ("feature", "plan"), ("feature", "review"), ("feature", "check"),
         ("walk", "walk"))
# Where the developer names the screens to photograph, and ae takes the pictures: see `ae.service.pictures`.
SHOOTS = (("walk", "walk"),)
# Those of a feature's build plan. They're written and read from what was signed, so nothing of the talk goes to them.
PLANS = (("feature", "plan"), ("feature", "review"))
# Those where finding something means a question for the owner, which only their press answers.
ASKS = (("feature", "buildable"),)
# Where a developer tries what was merged. What they find waits for the owner, so nothing moves by it.
TRIALS = (("feature", "check"),)
# At a walkthrough, a designer and then a developer read about each spot that the owner pins: see `next_pin_reading`.
PIN_DESIGN, PIN_COST = "pin-design", "pin-cost"
PIN_READINGS = (PIN_DESIGN, PIN_COST)
# What ae does next to read for a step. `BEGIN` takes a developer, and the others are only records.
BEGIN, MOVE, STICK, READ_AGAIN = "begin", "move", "stick", "read again"


def next_reading(run: flows.Run, paused: bool, readings: Sequence[Row], more: bool, reviewed: bool = False) -> str:
    """What ae does next to read for the step that the flow is at. Empty for nothing.

    `readings` are those of this time at the step, in order, and `more` whether the owner said something that the last
    one wasn't told. What a reading found only counts once it's over, and nothing moves while the flow is `paused`.
    `reviewed` is whether this time's Plan review is done, its round of fixes too: the owner's press is what's next.
    """
    if (run.kind, run.at) not in READS or paused or reviewed:
        return ""
    plans, trial = (run.kind, run.at) in PLANS, (run.kind, run.at) in TRIALS
    shoots = (run.kind, run.at) in SHOOTS
    more = more and not plans and not trial
    asks = (run.kind, run.at) in ASKS
    if run.states[run.at] == "stuck":
        open_question = asks and bool(readings) and readings[-1]["state"] == DONE and readings[-1]["report"]["found"]
        return READ_AGAIN if more and not open_question else ""
    if not readings:
        return BEGIN
    last = readings[-1]
    if last["state"] == GOING:
        return ""
    if last["state"] == DONE:
        if plans:  # a review that found something gets one round of fixes
            return BEGIN if last["report"].get("findings") else MOVE
        if trial or shoots and last["report"]["found"]:
            return ""  # what comes of it is the owner's to say
        # What the owner wrote since it began can change the answer, so it's read again with that.
        return BEGIN if more else MOVE if last["report"]["found"] != asks else STICK
    # A limit passes and a restart is nobody's fault. Signed out, only the owner can put right.
    failed = sum(one["state"] == FAILED for one in readings)
    return STICK if last["state"] == FAILED and (last["how"] == SIGNED_OUT or failed >= TRIES) else BEGIN


def next_pin_reading(paused: bool, readings: Sequence[Row]) -> tuple[str, str]:
    """What's to be done about a pin, and for which reading: `BEGIN` it, or the pin is `STICK`. Nothing while one runs or
    once both have answered. `readings` are those of the pin as it's asked about now."""
    if paused:
        return "", ""
    for block in PIN_READINGS:
        its = [one for one in readings if one["block"] == block]
        if not its:
            return BEGIN, block
        if its[-1]["state"] == GOING:
            return "", block
        if its[-1]["state"] != DONE:
            failed = sum(one["state"] == FAILED for one in its)
            last = its[-1]
            return (STICK if last["state"] == FAILED and (last["how"] == SIGNED_OUT or failed >= TRIES) else BEGIN), block
    return "", ""


# The stages, as data.


def _stage(name: str, role: str, given: Sequence[str], shows: Sequence[str]) -> dict[str, Any]:
    return {"name": name, "role": role, "given": list(given), "shows": list(shows), "tries": TRIES}


def _build(name: str) -> dict[str, Any]:
    return _stage(name, BUILDER, ["agreed"], ["clean", "changed", "checks"])


def _review(name: str) -> dict[str, Any]:
    return _stage(name, REVIEWER, ["agreed", "commit"], ["unchanged", "review"])


def _fix(name: str) -> dict[str, Any]:
    return _stage(name, BUILDER, ["agreed", "findings"], ["clean", "checks", "answered"])


def plan(agents: Mapping[str, Mapping[str, str]], there: bool = False) -> list[dict[str, Any]]:
    """The stages, with the AI tool, model and effort of the builder, and of the reviewer or each review.

    That's all there is to choose. So nobody, a lead included, can propose work without a review. What's `there` already,
    on a branch that ae takes up, isn't built first.
    """
    if BUILDER not in agents or set(agents) - {BUILDER} not in ({REVIEWER}, set(REVIEWS)):
        raise AeError(f"Say which AI tool and model it is for each of these: {', '.join(AGENTS)}.")
    first, second = REVIEWS
    stages = [
        *(() if there else [_build("build")]), _review(first), _fix(FIX), _review(second), _fix("final fixes"),
        _stage("done", AE, ["approval"], ["merged"]),
    ]
    return [_with_agent(one, agents) for one in stages]


def design_plan(agent: Mapping[str, str]) -> list[dict[str, Any]]:
    """One stage and nothing after it. So nothing that a designer makes can be merged, and nothing here takes a yes."""
    return [_with_agent(_stage("design", DESIGNER, ["agreed"], ["clean", "taken"]), {DESIGNER: agent})]


def is_design(task: Row) -> bool:
    """Whether it only makes designs to try. It goes by its stages, as those say what can come of it."""
    return bool(task["workflow"]) and all(one["role"] == DESIGNER for one in task["workflow"])


def another_round(work: Work) -> list[dict[str, Any]]:
    """The stages that come before the merge now, by the same AI tools. If main moved on, a repair.
    Otherwise what the owner chose: one more review, with a repair before it if it can't be merged, or
    what they want first."""
    agents = {**{one["role"]: one for one in work.task["workflow"]}, BUILDER: agents_now(work)[BUILDER]}
    if not why_not_repair(work):
        return [_with_agent({**_repair(work), "repairs": {
            "main": work.seen(MAIN)["data"]["main"], "why": _why_not_fit(work),
            "files": list(work.seen(MAIN)["data"].get("files") or ()), "answers": _answers_to_merge(work),
        }}, agents)]
    if not why_not_look(work):
        number, seen = work.reviews + 1, _reviewed(work)[0]
        stages = [{**_review(f"look {number}"), "looks": seen}, _fix(f"fixes {number}")]
        return [_with_agent(one, agents) for one in stages]
    if _chose(work, MERGE) == FIRST:
        number = 1 + sum("wanted" in one["plan"]["given"] for one in work.stages)
        return [_with_agent(_stage(f"changes {number}", BUILDER, ["agreed", "wanted"], ["clean", "checks"]), agents)]
    number = work.reviews + 1
    stages = [_review(f"review {number}"), _fix(f"fixes {number}")]
    if _why_not_fit(work):
        stages.insert(0, _repair(work))
    return [_with_agent(one, agents) for one in stages]


def _repair(work: Work) -> dict[str, Any]:
    number = 1 + sum("fits" in one["plan"]["shows"] for one in work.stages)
    return _stage(f"repair {number}", BUILDER, ["agreed", "main"], ["clean", "checks", "fits"])


def _answers_to_merge(work: Work) -> int:
    return sum(one["kind"] == MERGE and one["state"] == "answered" for one in work.decisions)


def why_not_repair(work: Work) -> str:
    """Why ae doesn't have it repaired by itself. It does once for each new state of main, and twice
    in a row at most: then the owner says how it goes on."""
    why = _why_not_now(work) or work.task["held"]
    if why:
        return why
    if work.stage["plan"]["role"] != AE:
        return "It isn't ready to be merged."
    why = _why_not_looked_at(work) or _loose(work)
    if why:
        return why
    main = work.seen(MAIN)
    if not main or main["sha"] != work.sha or not _why_not_fit(work):
        return "It isn't main that's in the way."
    before = [one["plan"]["repairs"] for one in work.stages if one["plan"].get("repairs")]
    if any(one["main"] == main["data"]["main"] for one in before):
        return "It was repaired for what's on main now already."
    if sum(one["answers"] == _answers_to_merge(work) for one in before) >= REPAIRS:
        return "It was repaired twice in a row, and main moved on again."
    return ""


def _with_agent(stage: dict[str, Any], agents: Mapping[str, Mapping[str, str]]) -> dict[str, Any]:
    if stage["role"] == AE:
        return {**stage, "tool": AE, "model": "", "effort": ""}
    agent = agents.get(stage["name"]) or agents[stage["role"]]
    chosen = {name: agent.get(name) for name in ("tool", "model", "effort")}
    if not all(isinstance(value, str) and value.strip() for value in chosen.values()):
        raise AeError(f"Say which AI tool, model and effort the {stage['role']} has.")
    return {**stage, **chosen, **({"named": True} if agent.get("named") else {})}


def agents_now(work: Work) -> dict[str, dict[str, str]]:
    """Who builds and who does each review, as it is now. The owner may have chosen another since. Or who designs."""
    if is_design(work.task):
        return {DESIGNER: {name: work.stages[-1]["plan"][name] for name in ("tool", "model", "effort")}}
    building = [one["plan"] for one in work.stages if one["plan"]["role"] == BUILDER]
    reviews = {one["name"]: one["plan"] for one in work.stages if one["name"] in REVIEWS}
    return {
        whose: {name: plan[name] for name in ("tool", "model", "effort")}
        for whose, plan in {BUILDER: building[-1], **reviews}.items()
    }


def agent_of(stage: Row, stages: Sequence[Row]) -> dict[str, str]:
    """Who does it, by the stages that were agreed. One that was added has the last of its role."""
    named = [one for one in stages if one["name"] == stage["name"]]
    plan = (named or [one for one in stages if one["role"] == stage["plan"]["role"]])[-1]
    return {name: plan[name] for name in ("tool", "model", "effort")}


def why_not_swap(work: Work, asked: Row) -> str:
    """Why this answer doesn't give a stage another AI tool. It's the owner's yes to exactly that, so
    it only counts while all is as it was when they were asked."""
    chose = asked["choices"] or []
    if asked["kind"] != HELD or asked["state"] != "answered" or len(chose) != 1 or not chose[0].startswith(USE):
        return "You haven't chosen another AI tool."
    if asked["told"] or not still_about(work, asked):
        return "The work changed after you chose that."
    return _why_not_now(work) or _why_not_looked_at(work)


def still_about(work: Work, asked: Row) -> bool:
    """Whether what the owner chose when it waited still fits. Why it waited can be over by now, such as
    a limit, but they chose this for the same stage of the same work."""
    now = about(work, HELD)
    return all(asked["about"][name] == now[name] for name in now if name != "why")


def swapped(work: Work, asked: Row) -> dict[str, dict[str, Any]]:
    """The plans that this answer changes, by their stage: one review, the design, or all building that's left.
    What was agreed stays as it is, and so does every other stage."""
    (agent,) = [one["agent"] for one in asked["options"] if [one["id"]] == asked["choices"]]
    now = work.stage
    left = [now] if now["plan"]["role"] != BUILDER else [
        one for one in work.stages if one["plan"]["role"] == BUILDER and one["state"] in (WAITING, GOING)]
    # this takes the place of a hand-over they made before
    return {one["id"]: {**{name: its for name, its in one["plan"].items() if name != "asked"}, **agent,
                        "chosen": asked["id"]} for one in left}


def why_not_agreed(agreed: Row) -> str:
    """What's missing in what the owner would approve. It may have more in it than this."""
    right = agreed.get("right")
    if not _says(agreed.get("what")):
        return "Say what will be done."
    if not isinstance(right, list) or not right or not all(_says(one) for one in right):
        return "Say how anyone can see that it's right, as a list."
    if not isinstance(agreed.get("checks"), str):
        return "Give the command that checks it. If there is none, leave it empty."
    if not _says(agreed.get("repo")) or not _says(agreed.get("into")):
        return "Say which repo it's in, and which branch it goes into."
    if not all(isinstance(agreed.get(name, ""), str) for name in TOLD):
        return "Say what's worth knowing, and what changed, as text."
    if not isinstance(agreed.get("not", []), list) or not all(_says(one) for one in agreed.get("not", [])):
        return "Say what isn't part of it as a list."
    if type(agreed.get(SENSITIVE, True)) is not bool:
        return "Say with true or false whether it touches money, data, security, sign-in or a live system. If you aren't sure, it's true."
    if agreed.get(LEVEL, EVERYDAY) not in (EVERYDAY, RISKY):
        return f"Its level is {EVERYDAY} or {RISKY}."
    if agreed.get("lands") not in LANDS:
        return f"Say where it lands: {' or '.join(LANDS)}."
    if BRANCH in agreed:
        return _why_not_taken_up(agreed[BRANCH], agreed)
    return ""


def _why_not_taken_up(its: Any, agreed: Row) -> str:
    known = isinstance(its, Mapping) and _says(its.get("name")) and is_commit(its.get("sha")) and type(its.get("commits")) is int
    if not known or its["commits"] < 1:
        return "Say which branch is taken up, with its last commit and how many it has that aren't there yet."
    return "Work is taken up from a branch or built from a design, and not both." if agreed.get("design") else ""


def is_there(task: Row) -> bool:
    """Whether what's proposed is built already, on a branch that ae takes up. Once that has begun, what's agreed anew is
    built like any other work."""
    return BRANCH in task["agreed"] and not task["base"]


def branch_told(its: Row) -> str:
    """The branch that's taken up, by all that the yes is for."""
    count = its["commits"]
    return f"the branch {its['name']}, as it is in commit {its['sha'][:12]}, with its {'one commit' if count == 1 else f'{count} commits'}"


def why_not_take(work: Work, now: str, newer: int) -> str:
    """Why ae doesn't begin at the commit that was agreed: the branch isn't there any more. `now` is its last commit, if there
    is one, and `newer` how many came on top. What's newer is never taken without a yes. Once the owner had it carry on, knowing
    this, it begins at what they had approved."""
    its = work.task["agreed"][BRANCH]
    if now == its["sha"]:
        return ""
    where = "isn't there any more" if not now else f"is at commit {now[:12]} now, " + (
        "without that one" if not newer else "one commit further" if newer == 1 else f"{newer} commits further")
    why = f"{_moved(its)}: you approved it as it was in commit {its['sha'][:12]}, and it {where}."
    knew = any(
        one["kind"] == HELD and one["choices"] == [AGAIN] and one["about"]["version"] == work.task["version"] and why in one["about"]["why"]
        for one in work.decisions)
    return "" if knew else why


def _moved(its: Row) -> str:
    return f"The branch {its['name']} has changed"


def _has_moved(work: Work) -> bool:
    return is_there(work.task) and work.task["held"].startswith(_moved(work.task["agreed"][BRANCH]))


def why_not_more_designs(unfinished: int, since: int) -> str:
    """Why a lead can't start another designer. It needs no yes for that, so this is what keeps it from going on by itself:
    how many in the project aren't over, and how many it started since the owner last said something."""
    if unfinished >= MOST_DESIGNS:
        return "There are three designers in this project already that aren't done. Wait for one, or ask the owner which can be dropped."
    if since >= MOST_DESIGNS:
        return "You've started three designers since the owner last said something. Ask them whether they want more."
    return ""


def why_not_designed(asked: Row) -> str:
    """What's missing in what a designer is asked for."""
    if not _says(asked.get("what")):
        return "Say what the designs are of, and what the owner wants from them."
    if type(asked.get("count")) is not int or asked["count"] not in COUNTS:
        return "Ask for one design, or for three."
    if not _says(asked.get("repo")) or not _says(asked.get("into")):
        return "Say which repo it's in, and which branch it begins from."
    return ""


def same_work(one: Row, other: Row, but: Sequence[str] = ()) -> bool:
    """Whether the same is built, whatever the owner is told with it and however often it's reviewed."""
    left_out = (*TOLD, AS_OF, DRAWN, LEVEL, SENSITIVE, *but)
    return all(one.get(name) == other.get(name) for name in {*one, *other} if name not in left_out)


def why_not_found(findings: Sequence[Row], ready: bool) -> str:
    """Why a reviewer's answer can't be used."""
    for one in findings:
        if one.get("weight") not in (*MATTERS, NOTE) or not _says(one.get("text")):
            return "Each finding needs a weight and what's wrong."
    matters = any(one["weight"] in MATTERS for one in findings)
    if ready and matters:
        return "It says ready, and also what has to be fixed."
    if not ready and not matters:
        return "It says not ready, but not what has to be fixed."
    return ""


# What there is to go by.


@dataclass(frozen=True)
class Work:
    """The records of one piece of work, each in the order they were made.

    `stages` are those of this version. The rest is of all versions, as a reviewer has to be new to
    the older ones too.
    """

    task: Row
    stages: Sequence[Row]
    attempts: Sequence[Row]
    evidence: Sequence[Row]
    findings: Sequence[Row]
    decisions: Sequence[Row]
    switch: Row | None = None  # the owner's yes to building in this project. Without one nothing goes on
    idea_dropped: bool = False  # of designs that are there: nothing comes of them
    idea: designs.Idea | None = None  # behind the design that it's built from, as it is now
    drawn: Sequence[str] = ()  # designs for its ticket that it says nothing about, by their names. Only until it begins
    # These are only looked at while a yes to it is still to come, or just came.
    no_words: str = ""  # why no words of the owner's start it, whenever they were taken for a yes: see `Store._why_no_words`
    unread: bool = False  # the owner wrote something about its design that the lead isn't done with
    broken: bool = False  # its design didn't open the last time that the owner's page tried

    @property
    def stage(self) -> Row | None:
        """The first one that isn't over."""
        return next((one for one in self.stages if one["state"] not in (DONE, SKIPPED)), None)

    @property
    def tried(self) -> list[Row]:
        """The attempts at this stage."""
        return [one for one in self.attempts if self.stage and one["stage"] == self.stage["id"]]

    @property
    def last(self) -> Row | None:
        return self.tried[-1] if self.tried else None

    @property
    def going(self) -> Row | None:
        return next((one for one in self.attempts if one["state"] == GOING), None)

    @property
    def look(self) -> Row | None:
        """What was in the worktree when ae last looked. A conflict with main leaves that as it was."""
        return next((
            one for one in reversed(self.evidence)
            if one["kind"] == LOOK or (one["kind"] == MAIN and one["passed"])
        ), None)

    @property
    def sha(self) -> str | None:
        """The commit that's there."""
        return self.look["sha"] if self.look else self.task["base"]

    @property
    def reviews(self) -> int:
        return sum("review" in one["plan"]["shows"] for one in self.stages)

    @property
    def to_fix(self) -> list[Row]:
        return [one for one in self.findings if one["state"] == OPEN and one["weight"] in MATTERS]

    @property
    def only_said(self) -> list[Row]:
        """What a try at this stage called fixed. Until the stage is finished, that's only a word."""
        mine = {one["id"] for one in self.tried}
        return [one for one in self.findings if one["state"] == FIXED and one["settled_by"] in mine]

    @property
    def to_answer(self) -> list[Row]:
        """What this stage has to fix, also what an earlier try at it said was fixed."""
        mine = {one["id"] for one in self.tried}
        return [
            one for one in self.findings
            if one["weight"] in MATTERS and (one["state"] == OPEN or one["settled_by"] in mine)
        ]

    def seen(self, kind: str, **more: Any) -> Row | None:
        """The last evidence of a kind, with these values."""
        return next((
            one for one in reversed(self.evidence)
            if one["kind"] == kind and all(one[name] == value for name, value in more.items())
        ), None)


# The owner's yes. A question holds all that it's about, and counts only while that's still so.


def about(work: Work, kind: str) -> dict[str, Any]:
    """What exactly the owner is asked about, as the records are now."""
    task = work.task
    this = {"task": task["id"], "version": task["version"]}
    if kind == WORK:
        code = {"code": code_of(task)} if task["agreed"].get("design") else {}
        return {**this, **{name: task[name] for name in ("ticket", "title", "agreed", "workflow")}, **code}
    if kind == SKIP:
        return {**this, "stage": work.stage["name"] if work.stage else None, "sha": work.sha}
    if kind == HELD:
        return {
            **this, "stage": work.stage["name"] if work.stage else None, "why": why_it_waits(work),
            "agreed": task["agreed"],
        }
    if kind == FOLDER:
        left = work.look["data"].get("files") if work.look else None  # only a look after the merge has them
        return {**this, "sha": work.sha, "folder": task["worktree"], "files": left or []}
    reviewed, _, came_in = _reviewed(work)
    mine = {one["id"] for one in work.stages}
    return {
        # A yes from before the owner went back in its flow is none any more.
        **({"went_back": task["went_back"]} if task.get("went_back") else {}),
        **this, "sha": work.sha, "checked": bool(task["agreed"]["checks"]), "fits": not _why_not_fit(work),
        "reviewed": reviewed,
        "main": came_in, "rounds": work.reviews,
        # So that an answer counts once, also if nothing came of it.
        "firsts": len(_firsts(work)),
        "findings": [
            one["id"] for one in work.findings
            if one["stage"] in mine and one["weight"] in MATTERS and one["state"] != FIXED
        ],
        "skipped": [one["name"] for one in work.stages if one["state"] == SKIPPED and one["skipped_by"]],
        # The agents' own word, each with its stage. ae can't tell what else they left out.
        "unchecked": unchecked(work),
        **({"leaves_out": task["agreed"]["leaves_out"]} if task["agreed"].get("leaves_out") else {}),
        "seen": seen_on_screen(work), **_screens(work),
        # What an agent put right by itself since the last review, as main had moved on.
        "repaired": [{name: one[name] for name in ("main", "why", "files")} for one in _repaired(work)],
        # Files that may hold a secret, by their names.
        **({"secrets": secret} if (secret := _secrets(work)) else {}),
        **({"design": {**{name: design[name] for name in ("set", "key", "name", "version", "one_of", "called", "look")}, "code": code_of(task)},
            "differs": differs(work)} if (design := task["agreed"].get("design")) else {}),
    }


def _screens(work: Work) -> dict[str, Any]:
    """The pictures that ae took for it, as the last look found them. `blind` says why none of them is of the files as
    they are now, also where there are older ones."""
    look = work.seen(LOOK)
    taken = (look["data"].get("screens") or []) if look else []
    if not taken:
        return {}
    pictures = [{
        **{name: one.get(name) for name in ("picture", "width", "height", "path", "shows", "by")},
        # Whether it's of the files as they are now.
        "current": looked.current(one, look["data"].get("tree") or ""),
    } for one in taken if one.get("picture") and not one.get("why")]
    found: dict[str, Any] = {"pictures": pictures} if pictures else {}
    if not any(one["current"] for one in pictures):
        found["blind"] = str(taken[-1].get("why") or "") or "Every picture is from before the last change."
    return found


def on_screen(work: Work, public: bool = False) -> list[str]:
    """What was clicked, seen and not checked, in plain words. Nothing where ae never tried to look. `public` is for
    what can leave the laptop."""
    look = work.seen(LOOK)
    data = look["data"] if look else {}
    return looked.lines(data.get("screens") or (), data.get("tree") or "", seen_on_screen(work), unchecked(work), public)


def on_screen_in_short(work: Work) -> str:
    look = work.seen(LOOK)
    data = look["data"] if look else {}
    return looked.in_short(data.get("screens") or (), data.get("tree") or "", unchecked(work))


def code_of(task: Row) -> str:
    """What stands for the design that this is built from, with all the words."""
    return designs.code(task["ticket"], task["title"], task["agreed"], (*TOLD, AS_OF, DRAWN))


def differs(work: Work) -> list[dict[str, Any]]:
    """What the agents say is other than in the design that it's built from. What was said before the last review can have been
    put right since, or that reviewer can have missed it. ae can't tell, so it stays, marked as `earlier`."""
    said = [(stage, report) for stage, report in _reports(work) if stage["version"] == work.task["version"] and report]
    reviews = [place for place, (stage, _) in enumerate(said) if "review" in stage["plan"]["shows"]]
    last = reviews[-1] if reviews else 0
    now = [{"stage": stage["name"], "text": text} for stage, report in said[last:] for text in report.get("differs") or ()]
    named = {one["text"] for one in now}
    return now + [{"stage": stage["name"], "text": text, "earlier": True} for stage, report in said[:last]
                  for text in report.get("differs") or () if text not in named]


def _how_many_differ(found: Sequence[Row]) -> str:
    now, earlier = (sum(bool(one.get("earlier")) is before for one in found) for before in (False, True))
    if not found:
        return "nothing differs from it."
    things = lambda count: "1 thing" if count == 1 else f"{count} things"  # noqa: E731
    before = f"{things(earlier)} did before the last review, which may have been put right since."
    return before if not now else f"{things(now)} {'differs' if now == 1 else 'differ'} from it" + (f", and that {before}" if earlier else ".")


def look_first(design: Row, claimed: Sequence[Row] = (), pictures: int = 0) -> str:
    """What the owner should look at themselves. Where an agent had pictures of the files as they are, that's enough, and
    they don't have to. An agent can also say that it looked, but without a picture ae can't tell."""
    listed = "; ".join(one.rstrip(".") for one in design["look"])
    if pictures:
        return (f"An agent looked at it on a screen, in {_pictures(pictures)} that ae took, so you don't have to look first. "
                f"If you want to, look at: {listed}.")
    how = "An agent says that it saw how it looks, and ae can't tell" if claimed else "No agent has seen how it looks"
    return f"{how}. Look at this first: {listed}."


def pictures_now(work: Work) -> int:
    """How many of ae's pictures are of the files as they are now."""
    return sum(one["current"] for one in _screens(work).get("pictures", ()))


def _pictures(many: int) -> str:
    return f"{many} picture{'s' if many != 1 else ''}"


def _secrets(work: Work) -> list[Row]:
    """As ae saw them when it last looked. What came in from main since is no part of the work."""
    look = work.seen(LOOK)
    return list(look["data"].get("secrets") or ()) if look else []


def _told_of_secrets(files: Sequence[Row]) -> list[str]:
    said = []
    for gone in (False, True):
        names = [" ".join(one["name"].split()) for one in files if one["gone"] == gone]
        if not names:
            continue
        one = len(names) == 1
        listed = ", ".join(names[:NAMED]) + (f" and {len(names) - NAMED} more" if len(names) > NAMED else "")
        said.append(f"Look at this first: {listed} may hold {'a secret' if one else 'secrets'}, by {'its name' if one else 'their names'}, and " + (
            f"{'was' if one else 'were'} deleted again, but {'is' if one else 'are'} still in this work's earlier commits."
            if gone else f"{'is' if one else 'are'} part of this work."))
    return said


def _firsts(work: Work) -> list[Row]:
    """The stages for what the owner wanted before the merge."""
    return [one for one in work.stages if "wanted" in one["plan"]["given"]]


def _what_came_of_first(work: Work) -> str:
    """In the builder's words, if that's the last thing that the owner chose. A repair may have come after."""
    chose = [one["id"] for one in work.decisions if one["kind"] == MERGE and one["state"] == "answered"][-1:]
    before = [one for one in _firsts(work) if [one["added_by"]] == chose and one["state"] == DONE]
    if not before:
        return ""
    said = [report.get("summary") for stage, report in _reports(work) if stage["id"] == before[0]["id"]]
    tries = [one for one in work.attempts if one["stage"] == before[0]["id"]]
    changed = "" if tries and tries[0]["sha"] != before[0]["sha"] else " It changed nothing."
    return f"You wanted something else first.{changed}" + (f" The builder says: {said[0].strip()}" if said and _says(said[0]) else "")


def given_up(work: Work) -> list[Row]:
    """The stages for what the owner wanted first, and then didn't any more. What they said for those is
    over too."""
    return [one for one in _firsts(work) if one["state"] == SKIPPED]


def _repaired(work: Work) -> list[Row]:
    found: list[Row] = []
    for one in work.stages:
        if one["state"] == DONE and "review" in one["plan"]["shows"]:
            found = []
        elif one["state"] == DONE and one["plan"].get("repairs"):
            found.append(one["plan"]["repairs"])
    return found


def unchecked(work: Work) -> list[dict[str, str]]:
    """What the agents say they didn't try or couldn't judge, from the last report of each stage."""
    return [{"stage": stage["name"], "text": text} for stage, report in _reports(work) for text in [
        *(report.get("unchecked") or ()),
        # A reviewer of a fix that can't tell this hasn't checked it, so it's said before the merge.
        *(["Whether it changes how a screen looks or works."] if report.get("changes_screen") == "unsaid" else [])]]


def seen_on_screen(work: Work) -> list[dict[str, str]]:
    """What the agents say they looked at on a screen. Not from before what was agreed changed."""
    return [{"stage": stage["name"], "text": report["seen"]} for stage, report in _reports(work)
            if _says(report.get("seen")) and stage["version"] == work.task["version"]]


def _reports(work: Work) -> list[tuple[Row, Row]]:
    found = []
    for stage in work.stages:
        said = [one["said"] for one in work.attempts if one["stage"] == stage["id"] and one["state"] == FINISHED]
        report = said[-1] if said and isinstance(said[-1], Mapping) else {}
        found.append((stage, report))
    return found


def _reviewed(work: Work) -> tuple[str | None, bool, list[str]]:
    """The commit that was reviewed last, whether that review is for what's there now, and what came
    in from main since. Only main coming in, without a conflict, leaves the work as it was."""
    reviewed, now, _ = _last_review(work)
    came_in = []
    for one in work.evidence:
        if one["kind"] == MAIN and one["passed"] and now and now != work.sha and one["data"]["from"] == now:
            now = one["sha"]
            came_in.append(one["data"]["main"])
    still = now is not None and now == work.sha
    return reviewed, still, came_in if still else []


def _last_review(work: Work) -> tuple[str | None, str | None, bool]:
    """The commit that was reviewed last, and the one that counts as reviewed by it. With a level, that's after the fix that
    answers it: that isn't read again. Last, whether such a fix changed anything."""
    reviewed = now = None
    for one in work.stages:
        if one["state"] != DONE:
            continue
        if "review" in one["plan"]["shows"]:
            reviewed = now = one["sha"]
        elif LEVEL in work.task["agreed"] and now and "answered" in one["plan"]["shows"]:
            now = one["sha"]
    return reviewed, now, now != reviewed


def _who_reviewed(work: Work) -> str:
    """Who did the reviews that are done, and why them: one moved or waited for is the one to tell of."""
    read = [one for one in work.stages if one["state"] == DONE and "review" in one["plan"]["shows"]
            and one["plan"]["tool"] in reviewers.NAMES]
    if not read:
        return ""
    plans = [one["plan"] for one in read]
    moved = [plan for plan in plans if (plan.get("by") or {}).get("of", plan["tool"]) != plan["tool"]]
    waited = [plan for plan in plans if (plan.get("by") or {}).get("waited")]
    plan = (moved or waited or plans[::-1])[0]
    done = {one["id"] for one in read}
    nothing = not any(report.get("findings") for stage, report in _reports(work) if stage["id"] in done)
    return reviewers.done(plan.get("by") or {}, plan["tool"], nothing)


def review_now(work: Work) -> dict[str, Any] | None:
    """What Now and the chat say of the review it's at, when that isn't simply the first one's."""
    stage = work.stage
    if not stage or stage["plan"]["role"] != REVIEWER or stage["plan"]["tool"] not in reviewers.NAMES:
        return None
    builder = next((one["plan"]["tool"] for one in work.stages if one["plan"]["role"] == BUILDER), "")
    said = reviewers.look(stage["plan"].get("by") or {}, stage["plan"]["tool"], stage["name"], builder)
    # The page names the stage as it hands it over, and counts the limits to tell that a new try met one too
    return said and {**said, "stage": stage["id"], "tries": sum(one["how"] == LIMIT for one in work.tried)}


def second_failed(work: Work) -> str:
    """Whose turn it was, if the reviewer that took over from them stopped on an error."""
    plan = work.stage["plan"] if work.stage else {}
    by = plan.get("by") or {}
    of = by.get("of", "")
    took_over = plan.get("role") == REVIEWER and by.get("why") in ("limit", "asked") and of not in ("", plan.get("tool"))
    return of if took_over and work.last and work.last["state"] == FAILED else ""


def question(work: Work, kind: str) -> str:
    title = work.task["title"]
    if kind == WORK and (design := work.task["agreed"].get("design")):
        return f"Build {designs.which(design)}, for {title}?"
    if kind == WORK and is_there(work.task):
        return f"Take up {branch_told(work.task['agreed'][BRANCH])}, for {title}?"
    if kind == WORK:
        return f"Start this work: {title}?"
    if kind == SKIP:
        return f"Skip the {work.stage['name']} of {title}?"
    if kind == HELD and second_failed(work):
        name = reviewers.NAMES[work.stage["plan"]["tool"]][0]
        return f"{title} waits for you. The review stopped on an error. What should happen? {name} stopped before it gave its review."
    if kind == HELD:
        why = why_it_waits(work).strip()
        return f"{title} waits for you. {why}{'' if why.endswith(('.', '!', '?')) else '.'} What should happen?"
    if kind == FOLDER:
        names = [one["name"] for one in about(work, FOLDER)["files"]]
        more = f" and {len(names) - NAMED} more" if len(names) > NAMED else ""
        return (f"{title} is merged. Its folder still has {', '.join(names[:NAMED])}{more}, which "
                f"{'was' if len(names) == 1 else 'were'} never committed. What should happen to it?")
    now = about(work, MERGE)
    said = [f"Merge {title}, as it is in commit {work.sha[:12]}?"]
    if not now["fits"]:
        said = [f"{title} can't be merged as it is. {_why_not_fit(work)} Have it repaired, and reviewed again?"]
    for one in now["repaired"] if now["fits"] else ():
        clashed = f"{', '.join(one['files'])} clashed with it" if one["files"] else "the checks failed with it"
        said.append(f"Main had moved on, and {clashed}. An agent repaired that.")
    said += [who for who in [_who_reviewed(work)] if who and now["fits"]]
    said = [*_told_of_secrets(now.get("secrets", ())), *said]
    if BRANCH in work.task["agreed"]:
        said.append(f"It was taken up from {branch_told(work.task['agreed'][BRANCH])}.")
    if not now["checked"]:
        said.append("The project has no checks, so ae checked nothing.")
    if not _reviewed(work)[1]:
        said.append("Nobody reviewed the last changes." if now["reviewed"] else "Nobody reviewed it.")
    elif _last_review(work)[2]:
        said.append("The fixes weren't reviewed again.")
    elif now["main"]:
        said.append("Since the last review, only what was new on main came in.")
    if now["findings"]:
        count = len(now["findings"])
        said.append("1 finding wasn't fixed." if count == 1 else f"{count} findings weren't fixed.")
    said += [f"The {name} was skipped." for name in now["skipped"]]
    if is_left_out(work):
        said.append(f"The {REVIEWS[1]} was left out. {left_out_why(work)}")
    said += [one for one in [_what_came_of_first(work)] if one]
    said += [f"You said, as you let it go on: “{one.strip()}” No agent has done anything about that."
             for one in _said_at_the_merge(work)]
    if now["unchecked"]:
        count = len(now["unchecked"])
        said.append(f"The agents say that they couldn't check {'1 thing' if count == 1 else f'{count} things'}.")
    current = sum(one["current"] for one in now.get("pictures", ()))  # an older one shows another version
    if "design" in now:
        said += [f"It's built from {designs.which(now['design'])}. The agents say that {_how_many_differ(now['differs'])}", look_first(now["design"], [] if now.get("blind") else now["seen"], current)]
    elif current:
        said.append(f"An agent looked at it on a screen, so you don't have to look first. ae took {_pictures(current)} there, if you want to see.")
    if now.get("blind"):
        said.append(f"No agent has seen this: {now['blind']}")
        if "design" not in now:
            said.append("Look first at what it was to change.")
    return " ".join(said)


def options(work: Work, kind: str, ways: Sequence[Row] = ()) -> list[dict[str, Any]]:
    """`ways` are the AI tools there are on this laptop: each with its model and effort, and what
    doesn't hold it."""
    no = {"id": NO, "label": "No"}
    left = "Nothing is started, and the ticket stays as it is."
    if kind == WORK and (design := work.task["agreed"].get("design")):
        return [{"id": YES, "label": f"Build version {design['version']}", "detail": "This yes to the design also starts the build."},
                {"id": CHANGE, "label": "Change something first"}, {"id": NO, "label": "Not yet", "detail": left}]
    if kind == WORK:
        return [{"id": YES, "label": "Yes, take it up" if is_there(work.task) else "Yes, start it", "detail": "It starts once it's its turn."},
                {"id": CHANGE, "label": "Change something first"}, {**no, "detail": left}]
    if kind == SKIP:
        return [{"id": YES, "label": "Yes, skip it"}, no]
    if kind == HELD:
        return _ways_on(work, ways)
    if kind == FOLDER:
        count = len(about(work, FOLDER)["files"])
        return [
            {"id": KEEP, "label": "Keep the folder", "detail": "And its branch. ae leaves both alone from now on."},
            {"id": DELETE, "label": f"Delete the folder, with {'the file' if count == 1 else f'the {count} files'}",
             "detail": "They can't be got back. What git ignores in it goes too. If there's another file by then, or "
                       "one of these changed, you're asked again."},
        ]
    if _why_not_fit(work):
        return [{"id": ROUND, "label": "Repair it, then another review"}, no]
    first = {"id": FIRST, "label": "I want something else first", "detail":
             "Write what. Someone builds that, nothing is merged, and you're asked again."}
    return [_merges(work), first, {"id": ROUND, "label": "Another review first"}, no]


def _ways_on(work: Work, ways: Sequence[Row]) -> list[dict[str, Any]]:
    """What the owner can choose when it can't go on by itself."""
    plan = work.stage["plan"]
    design = is_design(work.task)
    if (of := second_failed(work)) and (way := next((one for one in ways if one["tool"] == of), None)):
        name, at = reviewers.NAMES[of][0], plan["by"].get("at")
        when = f"at {at}" if at else "once it's back"
        return [{"id": AGAIN, "label": "Try again"},
                {**_another(work, way), "label": f"Wait for {name}", "detail": f"Wait for {name}: it reviews {when}."},
                {"id": DROP, "label": "Stop this work", "detail": "Its worktree and its branch stay."}]
    on = "Ask me again" if to_ask_again(work) else "Try once more" if design and _failures(work) else "Carry on"
    found: list[dict[str, Any]] = [{"id": AGAIN, "label": on}]
    if plan["role"] == AE and next_step(work).do != FINISH and _said_yes(work):
        found[0]["detail"] = "It's merged then, as you said yes to that. If you write anything, you're asked again first."
    if _has_moved(work):
        found[0]["detail"] = f"It begins at commit {work.task['agreed'][BRANCH]['sha'][:12]}, as you approved. What came after that isn't in it."
    if is_there(work.task):  # it hasn't begun, so another tool would change nothing about that
        ways = ()
    if plan["role"] != AE and approved(work):
        found += [_another(work, one) for one in ways if one["tool"] != plan["tool"]]
    if not why_not_about(work, SKIP):
        found.append({"id": SKIP, "label": f"Skip the {work.stage['name']}", "detail": "You're asked once more."})
    if design and work.task["agreed"].get("change"):
        return [*found, {"id": DROP, "label": "Leave it", "detail": "Nothing comes of this version. The earlier ones stay as they are."}]
    if design:
        return [*found, {"id": DROP, "label": "Drop the idea", "detail": "Nothing was built. What the designer made so far stays in its folder."}]
    return [*found, {"id": DROP, "label": "Stop this work", "detail": "Its worktree and its branch stay."}]


def _another(work: Work, way: Row) -> dict[str, Any]:
    """Another AI tool. Choosing it is the yes to it, so this says all that it changes."""
    label, role = TOOLS[way["tool"]], work.stage["plan"]["role"]
    what = {REVIEWER: f"does the {work.stage['name']}, and only that one", DESIGNER: "makes these designs",
            BUILDER: "does all the building and fixing from now on"}[role]
    does = {REVIEWER: "do this review", DESIGNER: "do it", BUILDER: "build"}[role]
    return {
        "id": f"{USE}{way['tool']}", "label": f"Have {label} {does}",
        "detail": f"{label} ({way['model']}, {way['effort']}) {what}. Nothing else changes. {way['not_held']}".strip(),
        "agent": {name: way[name] for name in ("tool", "model", "effort")},
    }


def _merges(work: Work) -> dict[str, str]:
    """The choice that merges it. What nobody reviewed takes another than a plain yes."""
    if _reviewed(work)[1]:
        return {"id": YES, "label": "Yes, merge it"}
    return {"id": UNREVIEWED, "label": "Merge it, though nobody reviewed the last changes"}


def _asked(work: Work, kind: str) -> Row | None:
    """The last question of a kind, if it's about what the records say now. What came of its design since is no part of
    what was asked, and an answer from before that doesn't count either."""
    if kind == WORK and why_not_this_design(work):
        return None
    last = next((one for one in reversed(work.decisions) if one["kind"] == kind), None)
    if kind == WORK and work.no_words and last and decisions.taken_for_yes(last):
        return None
    return last if last and last["about"] == about(work, kind) else None


def _chose(work: Work, kind: str) -> str:
    """What the owner chose for exactly this, if they did."""
    asked = _asked(work, kind)
    if not asked or asked["state"] != "answered" or len(asked["choices"] or ()) != 1:
        return ""
    # "Yes, but change the title first" mustn't merge or skip anything.
    if kind in decisions.AES_OWN and asked["choices"][0] in (YES, UNREVIEWED, DELETE) and _says(asked["words"]):
        return ""
    # Nor does a yes from before they said more, as they let it carry on.
    if kind == MERGE and asked["choices"][0] in (YES, UNREVIEWED) and _said_at_the_merge(work):
        return ""
    return asked["choices"][0]


def _said_at_the_merge(work: Work) -> list[str]:
    """What the owner added as they let the merge carry on, since they were last asked about it."""
    asked = [place for place, one in enumerate(work.decisions) if one["kind"] == MERGE]
    return [
        one["words"] for one in work.decisions[asked[-1] + 1 if asked else 0:]
        if one["kind"] == HELD and one["state"] == "answered" and one["choices"] != [DROP] and _says(one["words"])
        and one["about"]["stage"] == work.stage["name"] and work.stage["plan"]["role"] == AE
    ]


def added(work: Work) -> list[str]:
    """What the owner added as they had an agent try again."""
    return [one["words"] for one in work.decisions if one["kind"] == HELD and one["state"] == "answered" and _says(one["words"])
            and one["choices"][0].startswith((AGAIN, NETWORK, USE))]


def what_of_folder(work: Work) -> str:
    """What the owner chose for the folder of merged work, with exactly these files in it."""
    return _chose(work, FOLDER)


def approved(work: Work) -> bool:
    """Whether nothing has to be asked before it begins. Designs take no yes, as nothing is built."""
    return is_design(work.task) or _chose(work, WORK) == YES


def why_not_this_design(work: Work) -> str:
    """Why no yes to this work counts, as something happened with its design since that was asked. It's only so until
    building begins: what comes of the design later changes nothing for that."""
    task, design = work.task, work.task["agreed"].get("design")
    if is_design(task) or task["state"] != PROPOSED:
        return ""
    if not design:
        return "" if not work.drawn else (
            f"There are designs for this ticket: {', '.join(f'“{one}”' for one in work.drawn)}. Say in the talk which one you want, or that it's "
            "built without them. You're asked about exactly that.")
    if work.idea is None:
        return "Its design isn't on record."
    if work.idea.dropped:
        return f"You dropped the idea behind “{design['name']}”, so it isn't built. Pick it up again first."
    if work.broken:
        return f"{designs.which(design)[0].upper()}{designs.which(design)[1:]} didn't open on your page, so it isn't built. Open it once more, or tell the lead."
    if work.idea.happened == task["agreed"].get(AS_OF):
        return ""
    if work.idea.newest != design["version"]:
        return (f"There's a version {work.idea.newest} of “{design['name']}” since this was asked, or a designer is at it. Take the one that you want, "
                "and you're asked about exactly that.")
    return ASKED_ANEW


UNREAD = "The lead isn't done yet with what you wrote about this design. After that it goes on, or you're asked with it."
CHANGED_JUST_NOW = "What was agreed changed just as someone was about to begin on it."  # they begin on what's agreed now
ASKED_ANEW = "Something happened with its design since this was asked, so you're asked again."


def is_asked_anew(work: Work) -> bool:
    """Whether ae asks about the same design again by itself: it's the newest, and nobody is at another."""
    return why_not_this_design(work) == ASKED_ANEW


def why_not_ask(work: Work, kind: str) -> str:
    """Why the owner can't be asked this now. A question that's open and can't be, is withdrawn."""
    asked = _asked(work, kind)
    if asked and asked["state"] == "open":
        return "You've been asked that already."
    return why_not_about(work, kind)


def why_not_about(work: Work, kind: str) -> str:
    if is_off(work) and kind != FOLDER:
        return OFF_HERE
    if kind == WORK:
        if work.task["state"] != PROPOSED:
            return "It has begun, or is over."
        why = why_not_this_design(work)
        if why and not is_asked_anew(work):
            return why
        return "It was approved already." if approved(work) else ""
    if kind not in decisions.AES_OWN:
        return f"There's no such question: {kind}."
    if kind == HELD:
        return "" if why_it_waits(work) else "It doesn't wait for you."
    if kind == FOLDER:
        waits = work.task["state"] == DONE and work.task["tidied"] not in TIDIED and about(work, FOLDER)["files"]
        return "" if waits and not what_of_folder(work) else "Nothing is left of it to ask about."
    why = _why_not_now(work)
    if why:
        return why
    if kind == SKIP:
        shows = work.stage["plan"]["shows"]
        built = "changed" in shows and work.sha != work.task["base"]  # before what was agreed changed
        wanted = "wanted" in work.stage["plan"]["given"]  # the owner can have enough of what they wanted
        if not built and not wanted and not {"review", "answered", "fits"} & set(shows):
            return f"You can't skip this stage: {work.stage['name']}."
        return _why_not_looked_at(work) or (
            "It was approved already." if _chose(work, SKIP) == YES else "")
    if work.stage["plan"]["role"] != AE:
        return f"It isn't ready to be merged: the {work.stage['name']} comes first."
    why = _why_not_looked_at(work) or _loose(work)
    if not why and not _why_not_fit(work):
        why = _why_not_checked(work)
    return why or ("It was approved already." if _chose(work, MERGE) == _merges(work)["id"] else "")


# What's refused.


def _why_not_now(work: Work, begins: bool = True) -> str:
    """Why nothing at all can begin. Where nothing is to `begin`, as for a skip, the flow has no say."""
    if work.task["state"] in (DONE, DROPPED) or not work.stage:
        return "That work is over."
    if work.going:
        return "An agent is going at it already."
    if is_off(work):
        return OFF_HERE
    if not approved(work):
        return "You haven't approved exactly this work."
    if work.unread:
        return UNREAD
    if why_not_here(work):
        return why_not_here(work)
    if begins and work.task.get("flow_waits"):
        return work.task["flow_waits"]
    if not work.task["base"]:
        return "It has no worktree yet."
    return ""


def is_off(work: Work) -> bool:
    """Whether work is switched off for it. That's about building, so a designer can begin where nothing may be built."""
    return not work.switch and not is_design(work.task)


def why_not_here(work: Work) -> str:
    """Why the project itself doesn't let it go on, also where it had begun already."""
    if is_design(work.task):
        return ""
    if not work.switch:
        return OFF_HERE
    if work.switch["about"].get("lands") == "laptop" and work.task["agreed"].get("lands") == "github":
        return STAYS_BY_NOW
    return ""


def why_not_place(work: Work) -> str:
    """Why its worktree can't be made. That's how it begins, so its checks have to have passed here once:
    otherwise an agent works, and only then it shows that nothing can pass."""
    if work.task["state"] in (DONE, DROPPED):
        return "That work is over."
    if is_off(work):
        return OFF_HERE
    if not approved(work):
        return "You haven't approved exactly this work."
    if work.unread:
        return UNREAD
    if why_not_here(work):
        return why_not_here(work)
    if work.task["held"]:
        return work.task["held"]
    if work.task.get("flow_waits"):
        return work.task["flow_waits"]
    if is_design(work.task):  # nothing is got ready or checked for it
        return ""
    waits = why_not_yet(work.switch)
    if waits:
        return waits
    yes, agreed = work.switch["about"], work.task["agreed"]
    if any(yes[name] != (agreed.get(name) or "").strip() for name in ("setup", "checks", "leaves_out")):
        return "This project is got ready or checked another way by now. Have the lead propose the work again."
    return ""


def why_not_yet(yes: Row) -> str:
    """Why nothing new begins in a project that's on: its checks haven't passed there yet."""
    how = decisions.tried(yes)
    if how == decisions.FAILED:
        why = yes["outcome"]["try"].get("why") or ""
        return f"The project's checks didn't pass when ae tried them, before anything was changed. {why}".strip()
    return BEING_TRIED if how == decisions.TRYING else ""


def why_not_start(work: Work, sha: str, carry_on: str | None = None) -> str:
    """Why the next stage can't be started from this commit. For the last one, that's the merge.

    `carry_on` is an earlier attempt whose conversation it would go on with.
    """
    why = _why_not_now(work) or work.task["held"]
    if why:
        return why
    stage, last = work.stage, work.last
    why = _why_not_looked_at(work)
    if why:
        return why
    if last:
        if not why_not_finish(work, stage["name"], work.sha):
            return "It's finished, or merged, so there's nothing to do again."
        if _unknown(work):
            return "What came of the last try isn't known yet: check that first."
        if len(_failures(work)) >= stage["plan"]["tries"]:
            what = last["why"] or why_not_finish(work, stage["name"], work.sha)
            return f"It failed {len(_failures(work))} times. {what}".strip()
        began = sum(one["number"] > stage["tried_from"] and not (one["role"] == REVIEWER and one["how"] == LIMIT)
                    for one in work.tried)  # a review that waits for usage is tried as often as it takes
        if last["role"] != AE and began >= STARTS:
            return f"It has begun {began} times and isn't done. {last['why']}".strip()
    if not is_commit(sha) or sha != work.sha:
        return "That isn't the commit that's there."
    if nothing_to_fix(work):
        return "Nothing has to be fixed."
    if needs_no_second(work):
        return left_out_why(work)
    # A review can begin before the checks have passed, as they run while it reads. A merge can't.
    why = _loose(work) if stage["plan"]["role"] == REVIEWER else _why_not_checked(work) if stage["plan"]["role"] == AE else ""
    if why:
        return why
    if stage["plan"]["role"] == AE:
        return _why_not_fit(work) or _why_not_merge(work)
    return _why_not_carry_on(work, carry_on) if carry_on else ""


def _why_not_merge(work: Work) -> str:
    chosen = _chose(work, MERGE)
    if _said_yes(work) or not why_not_by_itself(work):
        return ""
    if chosen == YES:
        return "Nobody reviewed the last changes, and the yes didn't say that it may merge without a review."
    return "You haven't approved merging exactly this commit."


def _said_yes(work: Work) -> bool:
    """The owner's own yes to merging exactly this."""
    return _chose(work, MERGE) == _merges(work)["id"]


def yes_is_gone(work: Work) -> bool:
    """For a bug flow's fix that began to merge on a yes: whether that yes stopped counting, as when the owner went back."""
    return bool(work.task.get("flow_fix")) and not _said_yes(work)


def goes_by_itself(work: Work) -> bool:
    """Whether what would let it merge now is that all of it is surely fine, and not a yes of the owner's to this."""
    return not _said_yes(work) and not why_not_by_itself(work)


def will_merge_by_itself(work: Work) -> bool:
    """Whether it merges with nothing more from the owner, also if one more review comes first."""
    return not (work.task.get("flow_asks") or _asks(work) or _why_ask(work)) and (_reviewed(work)[1] or not why_not_look(work))


def merge_has_begun(work: Work) -> bool:
    """Whether a merge of it is going, or may have landed."""
    return bool(work.last and work.last["role"] == AE and _why_not_looked_at(work))


def merged_by_itself(work: Work) -> bool:
    """Kept with the merge as it began, so it stays true whatever the owner turns on or off later."""
    last = work.attempts[-1] if work.attempts else None
    return bool(work.task["state"] == DONE and last and last["role"] == AE and last["said"].get("by_itself"))


def _asks(work: Work) -> str:
    return "You started it with one line, so merging waits for your yes." if work.task["agreed"].get(ASKS_MERGE) else ""


def why_not_by_itself(work: Work) -> str:
    """Why the owner is asked before this merges, as it can't go by itself. That main isn't broken, and that no word of theirs is
    unheard, isn't on record here: `ae.service.work` looks at those. A bug flow's fix asks too unless it's set to "merge
    it" and all of it plainly may go: the store says so in the task's `flow_asks`."""
    return work.task.get("flow_asks") or _asks(work) or _why_ask(work) or ("" if _reviewed(work)[1] else "Nobody reviewed the last changes.")


def _why_ask(work: Work) -> str:
    """The same, but for last changes that a reviewer can still look at."""
    if not approved(work):
        return "You haven't approved this work."
    if _is_open(work, MERGE):
        return "You're asked about it."
    now, mine = about(work, MERGE), {one["id"] for one in work.stages}
    if any(one["kind"] == MERGE and one["state"] == "answered" and one["about"]["version"] == now["version"]
           and (one["choices"] not in ([YES], [UNREVIEWED]) or _says(one["words"])) for one in work.decisions):
        return "You wanted something else when you were asked, so you're asked again."
    if _said_at_the_merge(work):
        return "You said something as you let it go on."
    if now["skipped"]:
        return f"The {now['skipped'][0]} was skipped."
    if sum("review" in one["plan"]["shows"] and one["state"] == DONE for one in work.stages) < len(REVIEWS) - is_left_out(work):
        return "It hasn't had both reviews."
    if any(one["stage"] in mine and one["weight"] == MUST and one["state"] != FIXED for one in work.findings):
        return "Something that must be fixed is still open."
    if LEVEL in work.task["agreed"] and harm_found(work, REVIEWS[1]) and _last_review(work)[2]:
        return "The second review still found a way to do harm, and nobody has checked the fix since."
    if not now["checked"]:
        return "The project has no checks, so ae checked nothing."
    if now.get("secrets"):
        return "A file in it may hold a secret, by its name."
    return _why_not_checked(work)


def why_not_look(work: Work) -> str:
    """Why nobody looks once more at the last changes, before it merges by itself. A reviewer who's new to it does."""
    why = _why_not_now(work) or work.task["held"]
    if why:
        return why
    if work.stage["plan"]["role"] != AE:
        return "It isn't ready to be merged."
    why = _why_not_looked_at(work) or _loose(work) or _why_not_fit(work) or _why_ask(work)
    if why:
        return why
    if _reviewed(work)[1]:
        return "A reviewer saw the last changes."
    return "" if sum("looks" in one["plan"] for one in work.stages) < LOOKS else "It was looked at once more twice, and changed again."


def needs_no_answer(work: Work) -> str:
    """The open question about merging this, if it would go on without one by now. Empty if not.

    One from before ae merged by itself still waits for them. It's marked so: see `ae.service.schema`.
    """
    if not _is_open(work, MERGE) or (_asked(work, MERGE)["outcome"] or {}).get("waits"):
        return ""
    rest = [one for one in work.decisions if one["kind"] != MERGE or one["state"] != "open"]
    return _asked(work, MERGE)["id"] if next_step(replace(work, decisions=rest)).do in (START, ADD_ROUND) else ""


def _why_not_fit(work: Work) -> str:
    """Why an agent has to work on it before it can be merged, though everything went well before."""
    main, ran = work.seen(MAIN), work.seen(CHECKS, sha=work.sha)
    if main and not main["passed"] and main["sha"] == work.sha:
        return "There's a conflict with what's new on main."
    return "The checks fail for it." if ran and not ran["passed"] and have_run(work) else ""


def _why_not_looked_at(work: Work) -> str:
    """After an agent, or a merge, nobody knows what's there until ae has looked."""
    if not work.last:
        return ""
    if work.last["role"] == AE:
        there = work.seen(MERGED, attempt=work.last["id"])
        if there and there["passed"]:
            return "It's merged."
        return "" if there else "ae has to look first whether it's merged."
    return "" if work.seen(LOOK, attempt=work.last["id"]) else "ae has to look first at what's there."


def _why_not_checked(work: Work) -> str:
    """Why what's there can't be merged."""
    return _loose(work) or _passed(work, work.sha)


def _passed(work: Work, sha: str | None) -> str:
    """Whether the checks passed for this commit: the agreed ones, and the last time they ran."""
    command = work.task["agreed"]["checks"]
    if not command:
        return ""
    ran = work.seen(CHECKS, sha=sha)
    if not ran or ran["data"].get("command") != command:
        return "The checks haven't run for this commit."
    return "" if ran["passed"] else "The checks failed for this commit."


def _known_to_fail(work: Work) -> bool:
    """Whether the agreed checks ran for the commit that's there, and failed the last time."""
    return bool(work.task["agreed"]["checks"]) and have_run(work) and bool(_passed(work, work.sha))


def _review_is_next(work: Work) -> bool:
    """Whether a reviewer reads what this stage makes. The checks run meanwhile, so it needn't wait for them."""
    left = [one for one in work.stages if one["state"] not in (DONE, SKIPPED)]
    if len(left) < 2 or left[1]["plan"]["role"] != REVIEWER:
        return False
    first_done = any(one["name"] == REVIEWS[0] and one["state"] == DONE for one in work.stages)
    return not (LEVEL in work.task["agreed"] and left[1]["name"] == REVIEWS[1] and first_done and not _wants_second(work))


def checks_beside(work: Work) -> bool:
    """Whether ae should run the checks now, while a reviewer reads the same commit."""
    going = work.going
    return bool(going) and going["role"] == REVIEWER and going["sha"] == work.sha and not work.task["held"] and not have_run(work)


def _failures(work: Work) -> list[Row]:
    """The attempts that count against the stage. The last one too, if it has shown what it can."""
    return [
        one for one in work.tried
        if one["number"] > work.stage["tried_from"]
        and (one["state"] == FINISHED or (one["state"] == FAILED and one["how"] not in NOT_ITS_FAULT))
    ]


def nothing_to_fix(work: Work) -> bool:
    """Whether this stage is a fix that nobody has to do. Checks that failed have to be put right too."""
    return _found_nothing(work) and not _known_to_fail(work)


def may_need_no_second(work: Work) -> bool:
    """Whether one review can be enough. What was agreed says so, or it isn't so."""
    agreed = work.task["agreed"]
    return LEVEL in agreed or agreed.get(SENSITIVE) is False


def harm_found(work: Work, review: str = REVIEWS[0]) -> list[Row]:
    """What a review found that could lose work or data, expose secrets, or merge or delete the wrong thing."""
    stages = {one["id"] for one in work.stages if one["name"] == review}
    return [
        finding for one in work.evidence if one["kind"] == REVIEW and one["stage"] in stages
        for finding in one["data"].get("findings") or () if finding.get("harm")]


def _wants_second(work: Work, agreed: Row | None = None) -> bool:
    """For work with a level: only risky work, and only for harm that the first review found."""
    return (agreed or work.task["agreed"])[LEVEL] == RISKY and bool(harm_found(work))


def left_out_why(work: Work) -> str:
    level = work.task["agreed"].get(LEVEL)
    return LEFT_OUT if level is None else EVERYDAY_LEFT_OUT if level == EVERYDAY else NO_HARM_LEFT_OUT


def needs_no_second(work: Work) -> bool:
    """Whether this stage is the second review and nobody has to do it. Not if the owner skipped the first, or somebody
    began on this one. Without a level, only if the first read exactly what's there now, and there was nothing to fix."""
    before = {one["name"]: one for one in work.stages if one["state"] in (DONE, SKIPPED)}
    first, fix = before.get(REVIEWS[0]), before.get(FIX)
    if not (may_need_no_second(work) and work.stage and work.stage["name"] == REVIEWS[1] and not work.tried and first and fix
            and first["state"] == DONE):
        return False
    if LEVEL in work.task["agreed"]:
        return not _wants_second(work)
    return bool(first["sha"] == work.sha and fix["state"] == SKIPPED and not fix["skipped_by"]
                and not work.to_fix and not _known_to_fail(work))


def is_left_out(work: Work) -> bool:
    """Whether the second review was, as `needs_no_second` said, and not because the owner skipped it."""
    return may_need_no_second(work) and any(
        one["name"] == REVIEWS[1] and one["state"] == SKIPPED and not one["skipped_by"] for one in work.stages)


def comes_back(work: Work, agreed: Row) -> list[str]:
    """The stages that ae left out and somebody has to do after all, once this is agreed: the second review, and the fixes after it."""
    if not is_left_out(work):
        return []
    if not (_wants_second(work, agreed) if LEVEL in agreed else agreed.get(SENSITIVE) is not False):
        return []
    second = next(place for place, one in enumerate(work.stages) if one["name"] == REVIEWS[1])
    return [one["id"] for one in work.stages[second:second + 2] if one["state"] == SKIPPED and not one["skipped_by"]]


def _found_nothing(work: Work) -> bool:
    return bool(work.stage) and "answered" in work.stage["plan"]["shows"] and not work.tried and not work.to_fix


def _why_not_carry_on(work: Work, id: str) -> str:
    before = next((one for one in work.attempts if one["id"] == id), None)
    plan = work.stage["plan"]
    if not before or (before["role"], before["tool"]) != (plan["role"], plan["tool"]) or not before["sessions"]:
        return "There's no such conversation to go on with."
    attempt = {"id": None, "stage": work.stage["id"], "role": before["role"], "sha": work.sha}
    return next(filter(None, (why_not_session(work, attempt, one) for one in before["sessions"])), "")


def why_not_session(work: Work, attempt: Row, session: str) -> str:
    """Why this conversation can't do this attempt. A reviewer has to be new to the work."""
    for one in work.attempts:
        if one["id"] == attempt["id"] or session not in one["sessions"]:
            continue
        same_review = (one["stage"], one["sha"]) == (attempt["stage"], attempt["sha"])
        if attempt["role"] == REVIEWER and not same_review:
            return "That reviewer isn't new to the work: it built, fixed or reviewed it before."
        if attempt["role"] == BUILDER and one["role"] == REVIEWER:
            return "That conversation is a reviewer's."
    return ""


# What each stage has to show, for one commit. Each says what's missing.


def _clean(work: Work, last: Row, sha: str) -> str:
    look = work.look
    if not look or look["attempt"] != last["id"] or look["sha"] != sha:
        return "ae hasn't seen that commit there."
    return _loose(work)


def _changed(work: Work, last: Row, sha: str) -> str:
    # From where this stage began, as there may be work from before what was agreed changed.
    return "Nothing was built." if sha == work.tried[0]["sha"] else ""


def _unchanged(work: Work, last: Row, sha: str) -> str:
    return _clean(work, last, sha) or ("" if sha == last["sha"] else "The work changed during the review.")


def _was_reviewed(work: Work, last: Row, sha: str) -> str:
    if not last["sessions"]:
        return "Nobody knows which conversation reviewed it."
    review = work.seen(REVIEW, attempt=last["id"])
    if not review or review["sha"] != sha:
        return "There's no review of this commit."
    if not review["passed"]:
        return "The review couldn't be read."
    # Passed or not: whoever fixes next gets both.
    return "" if have_run(work) else "The checks haven't run for this commit."


def _checked(work: Work, last: Row, sha: str) -> str:
    return "" if _review_is_next(work) and not have_run(work) else _passed(work, sha)


def _answered(work: Work, last: Row, sha: str) -> str:
    # What an earlier try said isn't enough: it wasn't finished either.
    if any(one["state"] == OPEN or one["settled_by"] != last["id"] for one in work.to_answer):
        return "Not every finding has an answer from the last try."
    fixed = any(one["state"] == FIXED for one in work.to_answer)
    return "It says that something is fixed, but nothing changed." if fixed and sha == work.tried[0]["sha"] else ""


def _taken(work: Work, last: Row, sha: str) -> str:
    seen = work.seen(ANSWERS, attempt=last["id"])
    if not seen or seen["sha"] != sha:
        return "ae hasn't looked at the designs yet."
    return "" if seen["passed"] else seen["data"].get("why") or "The designs couldn't be taken."


def _is_merged(work: Work, last: Row, sha: str) -> str:
    there = work.seen(MERGED, attempt=last["id"])
    return "" if there and there["passed"] and there["sha"] == sha == last["sha"] else "It isn't merged."


SHOWS: dict[str, Callable[[Work, Row, str], str]] = {
    "clean": _clean, "changed": _changed, "checks": _checked,
    "fits": lambda work, last, sha: _why_not_fit(work), "unchanged": _unchanged, "review": _was_reviewed, "answered": _answered,
    "taken": _taken, "merged": _is_merged,
}


def why_not_finish(work: Work, name: str, sha: str) -> str:
    """Why this stage isn't finished for this commit. An agent that says it is changes nothing."""
    stage, last = work.stage, work.last
    if not stage or stage["name"] != name or work.task["state"] in (DONE, DROPPED):
        return "That stage isn't the one that's going."
    if not last:
        return "Nobody has begun it."
    # Main has the commit or it hasn't, however the merge ended.
    if last["state"] == GOING or (last["state"] != FINISHED and last["role"] != AE):
        return "The agent hasn't finished."
    if last["role"] != AE and not approved(work):
        return "You haven't approved exactly this work."
    return next(filter(None, (SHOWS[one](work, last, sha) for one in stage["plan"]["shows"])), "")


def why_not_skip(work: Work, name: str) -> str:
    stage = work.stage
    if not stage or stage["name"] != name:
        return "That stage isn't the one that's next."
    why = _why_not_now(work, begins=False)
    if why:
        return why
    why = _why_not_looked_at(work)
    if why or why_skipped(work) or _chose(work, SKIP) == YES:
        return why
    return "Only a fix with nothing to fix is skipped, and a second review after that. Anything else is for you to decide."


def why_skipped(work: Work) -> str:
    """Why nobody has to do this stage, so that ae skips it by itself. Empty if somebody has to."""
    return "Nothing had to be fixed." if nothing_to_fix(work) else left_out_why(work) if needs_no_second(work) else ""


def why_not_round(work: Work) -> str:
    """Why there's no other review. Two are the most, unless the owner asks for one more."""
    if _why_not_now(work) or work.stage["plan"]["role"] != AE or _chose(work, MERGE) not in (ROUND, FIRST):
        return "Another review is for you to decide."
    return _why_not_looked_at(work)


def why_not_change(work: Work) -> str:
    """Why what was agreed can't be changed now. After that, nobody looks at what an agent left."""
    return why_not_drop(work) or _why_not_looked_at(work)


def why_not_drop(work: Work) -> str:
    if work.task["state"] in (DONE, DROPPED):
        return "That work is over."
    if work.going:
        return "An agent is going at it: stop it first."
    return _why_not_looked_at(work) if work.last and work.last["role"] == AE else ""


def why_not_settle(work: Work, outcomes: Mapping[str, Row]) -> str:
    """Why a builder can't say this of what was found."""
    mine = {one["id"] for one in work.tried}
    findings = {one["id"]: one for one in work.findings}
    for id, one in outcomes.items():
        if id not in findings or (findings[id]["state"] != OPEN and findings[id]["settled_by"] not in mine):
            return "There's no such finding to settle."
        if one.get("state") not in (FIXED, LEFT):
            return f"Say whether each finding is {FIXED} or {LEFT}."
        if one["state"] == LEFT and not _says(one.get("came")):
            return "Say why a finding was left as it is."
    return ""


def why_not_tick(work: Work, attempt: str, number: int, state: str, came: str = "") -> str:
    """Why a builder can't say this of a finding while it's at it. It would settle nothing: `why_not_settle` is about that."""
    if not work.going or work.going["id"] != attempt or "answered" not in work.stage["plan"]["shows"]:
        return "There's nothing to tick now."
    if not 1 <= number <= len(work.to_answer):
        return f"There's no finding {number}."
    if state not in (FIXED, LEFT, OPEN):
        return f"Say {FIXED}, {LEFT} or {OPEN}."
    return "Say why you leave it as it is." if state == LEFT and not _says(came) else ""


def why_not_evidence(
    work: Work, kind: str, attempt: str | None, sha: str, data: Row, passed: bool = True
) -> str:
    """Why what ae saw can't be used: it's late, or for something that isn't there."""
    stage, last = work.stage, work.last
    if kind == LOOK and work.task["state"] == DONE:
        return "" if sha == work.sha and "files" in data else "That isn't the commit that was merged."
    if work.task["state"] in (DONE, DROPPED) or not stage or not work.task["base"]:
        return "There's no work going for that."
    # A reviewer changes nothing in the worktree, so the checks can run there meanwhile.
    beside = kind == CHECKS and last and last["role"] == REVIEWER and last["sha"] == sha and not work.seen(LOOK, attempt=last["id"])
    if work.going and not beside:
        return "An agent is still at work."
    if attempt != (last["id"] if last else None):
        return "That's too late: it's for an earlier try."
    if not is_commit(sha):
        return "That isn't a whole commit id."
    if kind == LOOK:
        return ""
    if kind == MERGED:
        return "" if last and last["role"] == AE and last["sha"] == sha else "Nothing was to be merged as that commit."
    if sha != work.sha and not (kind == MAIN and passed):
        return "That isn't the commit that's there."
    if kind == MAIN:
        if stage["plan"]["role"] != AE or not is_commit(data.get("main")) or data.get("from") != work.sha:
            return "Main can only come into what's there, once it's ready to be merged."
        return _why_not_looked_at(work) or _loose(work)
    if kind == CHECKS:
        if data.get("command") != work.task["agreed"]["checks"]:
            return "Those aren't the checks that were agreed."
        return "" if beside else _why_not_looked_at(work) or _loose(work)
    takes = {REVIEW: {"review"}, ANSWERS: {"answered", "taken"}}.get(kind, set())
    if not takes & set(stage["plan"]["shows"]) or not last or last["state"] != FINISHED:
        return "There's no such answer to be read now."
    return "That answer has been read." if work.seen(kind, attempt=last["id"], passed=True) else ""


def _loose(work: Work) -> str:
    """What isn't committed there. What the checks left doesn't hold up a review, as the reviewer reads
    the commit in a copy. Whoever builds next is told of it."""
    if not work.look or work.look["passed"]:
        return ""
    return "" if work.stage["plan"]["role"] == REVIEWER and _left_by_the_checks(work) else _not_committed(work)


def _left_by_the_checks(work: Work) -> bool:
    ran = work.seen(CHECKS, sha=work.sha)
    left = ran["data"].get("left") if ran and ran["data"].get("command") == work.task["agreed"]["checks"] else ""
    return bool(left) and left == work.look["data"].get("why")


def _not_committed(work: Work) -> str:
    """With which files and where, as sometimes only the owner can put that right. For a designer it's what's wrong
    with what it left, as ae commits that itself."""
    if is_design(work.task):
        return work.look["data"].get("why") or "ae couldn't take what's there."
    if work.look["data"].get("rewritten"):
        return work.look["data"]["why"]
    where = f" in {work.task['worktree']}" if work.task["worktree"] else ""
    return f"There are changes that aren't committed{where}. {work.look['data'].get('why') or ''}".strip()


# What an agent is given.


def given(work: Work) -> dict[str, Any]:
    """What this stage's agent has to know, as its plan says.

    `words` are what the owner added to a yes. They're part of what was agreed, for reviewers too.
    `before` is why the last try at this stage wasn't enough, and `checks` what they gave if they fail.
    """
    agreed, own = work.task["agreed"], work.stage["added_by"]
    over = given_up(work)
    # Also from a later stage that's done: a second review can come after all, see `comes_back`.
    before = {one["added_by"] for one in work.stages if (one["place"] <= work.stage["place"] or one["state"] == DONE) and one not in over}
    wanted = "wanted" in work.stage["plan"]["given"]
    has: dict[str, Any] = {
        "agreed": agreed,
        "words": [
            one["words"] for one in work.decisions
            if _says(one["words"]) and (
                (one["kind"] == WORK and one["choices"] == [YES] and same_work(one["about"]["agreed"], agreed))
                or (one["kind"] == HELD and one["choices"][0].startswith((AGAIN, NETWORK, USE))
                    and same_work(one["about"]["agreed"], agreed, ["network"])
                    and one["about"]["stage"] not in [each["name"] for each in over])
                or (one["id"] in before and not (wanted and one["id"] == own))
            )
        ],
    }
    if wanted:
        has["wanted"] = next(one["words"] for one in work.decisions if one["id"] == own)
    if "commit" in work.stage["plan"]["given"]:
        has["commit"] = work.sha
    if "findings" in work.stage["plan"]["given"]:
        has["findings"] = work.to_answer
    main, ran = work.seen(MAIN), work.seen(CHECKS, sha=work.sha)
    if "main" in work.stage["plan"]["given"] and main and not main["passed"] and main["sha"] == work.sha:
        has["main"] = main["data"]["main"]
    if ran and not ran["passed"]:
        has["checks"] = ran
    if work.last:
        has["before"] = work.last["why"] or why_not_finish(work, work.stage["name"], work.sha or "")
    return has


# What's next.

ASK, OWNER, TRYING, FLOW, PLACE, START, SKIP_IT, RUNNING, LOOK_AT_IT, CHECK, READ, FINISH, ADD_ROUND, OVER = (
    "ask", "owner", "trying", "flow", "place", "start", "skip", "running", "look", "check", "read", "finish", "round",
    "over"
)


@dataclass(frozen=True)
class Step:
    do: str
    stage: str | None = None
    why: str = ""


def next_step(work: Work) -> Step:
    """What can be done now. It's worked out afresh each time, so also after ae was killed."""
    task, stage = work.task, work.stage
    if task["state"] in (DONE, DROPPED) or not stage:
        return Step(OVER)
    name, last = stage["name"], work.last
    if work.going:
        return Step(RUNNING, name)
    if last and last["role"] == AE and not why_not_finish(work, name, last["sha"]):
        return Step(FINISH, name)  # it's merged, whatever was changed since
    if is_off(work):
        # It can have been on its way into main as they switched it off. Then they have to know whether it's there.
        landing = last and last["role"] == AE and _unknown(work) == LOOK_AT_IT
        return Step(LOOK_AT_IT, name) if landing else Step(OWNER, name if task["base"] else None, OFF_HERE)
    if not approved(work):
        waits = why_not_this_design(work)
        return Step(OWNER, None, waits) if waits and not is_asked_anew(work) else _ask(work, WORK, None)
    if work.unread:
        return Step(OWNER, None, UNREAD)
    if not task["base"]:
        if task["held"]:
            return Step(OWNER, None, task["held"])
        if why_not_here(work):
            return Step(OWNER, None, why_not_here(work))
        waits = "" if is_design(work.task) else why_not_yet(work.switch)
        if waits:
            return Step(TRYING, None, waits)
        return Step(FLOW, None, task["flow_waits"]) if task.get("flow_waits") else Step(PLACE)
    unknown = _unknown(work)
    if unknown == CHECK and task["held"]:
        return Step(OWNER, name, task["held"])
    if unknown:
        return Step(unknown, name)
    if last and not why_not_finish(work, name, work.sha):
        return Step(FINISH, name)
    if why_not_here(work):
        return Step(OWNER, name, why_not_here(work))
    if not why_not_skip(work, name):
        return Step(SKIP_IT, name, "" if _chose(work, SKIP) == YES else why_skipped(work))
    if not why_not_round(work):
        return Step(ADD_ROUND, name)
    if task["held"]:
        return Step(OWNER, name, task["held"])
    if task.get("flow_waits"):  # it's nothing to ask about: it goes on once the flow gets there
        return Step(FLOW, name, task["flow_waits"])
    why = why_not_start(work, work.sha)
    if not why:
        return Step(START, name)
    if not why_not_repair(work) or not why_not_look(work):
        return Step(ADD_ROUND, name)
    if stage["plan"]["role"] == AE and not _loose(work) and (_why_not_fit(work) or why == _why_not_merge(work)):
        return _ask(work, MERGE, name)
    return Step(OWNER, name, why)


def may_go_on(work: Work) -> bool:
    """Whether ae does anything for it by itself. Where work is off, it only sees what became of what had begun."""
    return not is_off(work) or next_step(work).do in (RUNNING, LOOK_AT_IT, FINISH)


def why_it_waits(work: Work) -> str:
    """Why it can't go on until the owner says how. Empty if it can, or if another question is open."""
    why, asked = _why_it_waits(work), _asked(work, SKIP) if work.stage else None
    if why and asked and asked["state"] == "answered" and _says(asked["words"]) and not _chose(work, SKIP):
        said = decisions.answer_to({"options": (), **asked})
        return f"{why} You were asked about skipping it, and said: {said} That's no plain yes, so it wasn't skipped."
    return why


def _why_it_waits(work: Work) -> str:
    now, held = next_step(work), work.task["held"]
    if any(_is_open(work, kind) for kind in (WORK, SKIP, MERGE)):
        return ""
    if now.do in (LOOK_AT_IT, READ, FINISH, SKIP_IT, ADD_ROUND):
        return held  # ae tried, and couldn't
    if at_limit(work) and now.do == START:  # a review's limit is never a question: see `rules.reviewers`
        return "" if work.stage["plan"]["role"] == REVIEWER else work.last["why"] or LIMIT_REACHED
    if why_not_this_design(work):
        return held
    if now.do != OWNER or not (work.task["base"] or held):  # one that's only proposed is the lead's to change
        return ""
    return now.why


def at_limit(work: Work) -> bool:
    """Whether the AI tool that has to go on is the one that reached its limit."""
    return bool(work.last) and work.last["how"] == LIMIT and work.last["tool"] == work.stage["plan"]["tool"]


def to_ask_again(work: Work) -> str:
    """The question that the owner answered with anything but a yes, if that's all that's in the way."""
    kind = MERGE if approved(work) else WORK
    asked = _asked(work, kind)
    waits = work.task["base"] and not work.task["held"] and next_step(work).do == OWNER
    return kind if waits and asked and asked["state"] == "answered" and not why_not_ask(work, kind) else ""


def _is_open(work: Work, kind: str) -> bool:
    asked = _asked(work, kind)
    return bool(asked) and asked["state"] == "open"


def _unknown(work: Work) -> str:
    """What ae has to find out before it can tell how things are."""
    last, shows = work.last, work.stage["plan"]["shows"]
    if last and _why_not_looked_at(work) and not work.seen(MERGED, attempt=last["id"]):
        return LOOK_AT_IT
    if _loose(work) or (last and last["role"] != AE and last["state"] != FINISHED):
        return ""
    # What's merged has to have passed too, also if someone changed it since. And whether a fix has to be
    # done goes by them as well, such as after a review that was skipped.
    if work.stage["plan"]["role"] == AE or _found_nothing(work):
        return "" if have_run(work) else CHECK
    if last and "checks" in shows and _have_to_run(work):
        return CHECK
    if last and "review" in shows and work.sha == last["sha"]:
        review = work.seen(REVIEW, attempt=last["id"])
        # They ran beside the review, unless ae was stopped in the middle of them.
        return READ if not review else CHECK if review["passed"] and not have_run(work) else ""
    if last and {"answered", "taken"} & set(shows) and not work.seen(ANSWERS, attempt=last["id"]):
        return READ
    return ""


def _have_to_run(work: Work) -> bool:
    """Whether ae has to run the checks before this stage can be over. After a try they run again also for
    the same commit, if they failed: that may have been for something that's over."""
    if not have_run(work):
        return not _review_is_next(work)
    return _known_to_fail(work) and not work.seen(CHECKS, attempt=work.last["id"])


def have_run(work: Work) -> bool:
    """Whether the agreed checks ran for the commit that's there. Those that ae was stopped in the middle of
    count only as long as what they left is there, so that a builder sees to it. Then they run again."""
    command = work.task["agreed"]["checks"]
    ran = work.seen(CHECKS, sha=work.sha)
    if not command or not ran or ran["data"].get("command") != command:
        return not command
    return not ran["data"].get("cut") or bool(work.look) and _left_by_the_checks(work)


def _ask(work: Work, kind: str, stage: str | None) -> Step:
    asked = _asked(work, kind)
    if not asked or asked["state"] == "withdrawn":
        return Step(ASK, stage)
    if asked["state"] == "open":
        return Step(OWNER, stage, "It waits for your answer.")
    return Step(OWNER, stage, f"You said: {decisions.answer_to({'options': (), **asked})}")


def is_commit(sha: Any) -> bool:
    """A whole id. A shorter one, or the name of a branch, could turn out to be something else."""
    return isinstance(sha, str) and bool(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", sha))


def _says(text: Any) -> bool:
    return isinstance(text, str) and bool(text.strip())
