"""A piece of work and its stages: what can happen next, and what's refused.

It all follows from the records: what the owner answered, and what ae itself saw. What an agent
says about its own work is kept for people to read, and no rule here looks at it.

Each `why_not_...` says why something can't be done now, or nothing if it can. `next_step` goes by
the same ones, so what it names is never refused.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Mapping, Sequence

from ae.errors import AeError
from ae.rules import decisions
from ae.rules.decisions import MERGE, NO, SKIP, WORK, YES

Row = Mapping[str, Any]

BUILDER, REVIEWER, AE = "builder", "reviewer", "ae"
AGENTS = (BUILDER, REVIEWER)

# How a piece of work is
PROPOSED, GOING, DONE, DROPPED = "proposed", "going", "done", "dropped"
# How a stage is, besides `GOING` and `DONE`
WAITING, SKIPPED = "waiting", "skipped"
# How an attempt at a stage ended. `LOST` is one that ae was killed in
FINISHED, FAILED, STOPPED, LOST = "finished", "failed", "stopped", "lost"
ENDS = (FINISHED, FAILED, STOPPED)
LIMIT, SIGNED_OUT, NOT_NEW = "limit", "signed out", "not new"
NOT_ITS_FAULT = (LIMIT, SIGNED_OUT)

# What ae saw: the worktree, that only main came into it, what the agreed checks gave, that a
# reviewer's or a builder's answer could be read, and whether main has the commit.
LOOK, MAIN, CHECKS, REVIEW, ANSWERS, MERGED = "look", "main", "checks", "review", "answers", "merged"

# How much a finding matters, and what came of it. `FIXED` is the builder's word for it: only a
# review after that has looked.
MUST, SHOULD, NOTE = "must fix", "should fix", "note"
MATTERS = (MUST, SHOULD)
OPEN, FIXED, LEFT = "open", "fixed", "left"

# What the owner can choose, besides yes and no
CHANGE, UNREVIEWED, ROUND = "change", "unreviewed", "round"

LANDS = ("laptop", "github")
TRIES = 3


# The stages, as data.


def _stage(name: str, role: str, given: Sequence[str], shows: Sequence[str]) -> dict[str, Any]:
    return {"name": name, "role": role, "given": list(given), "shows": list(shows), "tries": TRIES}


def _build(name: str) -> dict[str, Any]:
    return _stage(name, BUILDER, ["agreed"], ["clean", "changed", "checks"])


def _review(name: str) -> dict[str, Any]:
    return _stage(name, REVIEWER, ["agreed", "commit"], ["unchanged", "review"])


def _fix(name: str) -> dict[str, Any]:
    return _stage(name, BUILDER, ["agreed", "findings"], ["clean", "checks", "answered"])


def plan(agents: Mapping[str, Mapping[str, str]]) -> list[dict[str, Any]]:
    """The stages, with the AI tool, model and effort of each role in `agents`.

    That's all there is to choose. So nobody, a lead included, can propose work without a review.
    """
    if set(agents) != set(AGENTS):
        raise AeError(f"Say which AI tool and model it is for each of these: {', '.join(AGENTS)}.")
    stages = [
        _build("build"), _review("first review"), _fix("fix"), _review("second review"), _fix("final fixes"),
        _stage("done", AE, ["approval"], ["merged"]),
    ]
    return [_with_agent(one, agents) for one in stages]


def another_round(work: Work) -> list[dict[str, Any]]:
    """The stages of one more review, by the same AI tools. What can't be merged is repaired first."""
    agents = {one["role"]: one for one in work.task["workflow"]}
    number = work.reviews + 1
    stages = [_review(f"review {number}"), _fix(f"fixes {number}")]
    if _why_not_fit(work):
        stages.insert(0, _stage(f"repair {number}", BUILDER, ["agreed", "main"], ["clean", "checks", "fits"]))
    return [_with_agent(one, agents) for one in stages]


def _with_agent(stage: dict[str, Any], agents: Mapping[str, Mapping[str, str]]) -> dict[str, Any]:
    if stage["role"] == AE:
        return {**stage, "tool": AE, "model": "", "effort": ""}
    chosen = {name: agents[stage["role"]].get(name) for name in ("tool", "model", "effort")}
    if not all(isinstance(value, str) and value.strip() for value in chosen.values()):
        raise AeError(f"Say which AI tool, model and effort the {stage['role']} has.")
    return {**stage, **chosen}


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
    if agreed.get("lands") not in LANDS:
        return f"Say where it lands: {' or '.join(LANDS)}."
    return ""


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
        return {**this, **{name: task[name] for name in ("ticket", "title", "agreed", "workflow")}}
    if kind == SKIP:
        return {**this, "stage": work.stage["name"] if work.stage else None, "sha": work.sha}
    reviewed, _, came_in = _reviewed(work)
    mine = {one["id"] for one in work.stages}
    return {
        **this, "sha": work.sha, "checked": bool(task["agreed"]["checks"]), "fits": not _why_not_fit(work),
        "reviewed": reviewed,
        "main": came_in, "rounds": work.reviews,
        "findings": [
            one["id"] for one in work.findings
            if one["stage"] in mine and one["weight"] in MATTERS and one["state"] != FIXED
        ],
        "skipped": [one["name"] for one in work.stages if one["state"] == SKIPPED and one["skipped_by"]],
    }


def _reviewed(work: Work) -> tuple[str | None, bool, list[str]]:
    """The commit that was reviewed last, whether that review is for what's there now, and what came
    in from main since. Only main coming in, without a conflict, leaves the work as it was."""
    done = [one["sha"] for one in work.stages if "review" in one["plan"]["shows"] and one["state"] == DONE]
    reviewed = now = done[-1] if done else None
    came_in = []
    for one in work.evidence:
        if one["kind"] == MAIN and one["passed"] and now and now != work.sha and one["data"]["from"] == now:
            now = one["sha"]
            came_in.append(one["data"]["main"])
    still = now is not None and now == work.sha
    return reviewed, still, came_in if still else []


def question(work: Work, kind: str) -> str:
    title = work.task["title"]
    if kind == WORK:
        return f"Start this work: {title}?"
    if kind == SKIP:
        return f"Skip the {work.stage['name']} of {title}?"
    now = about(work, MERGE)
    said = [f"Merge {title}, as it is in commit {work.sha[:12]}?"]
    if not now["fits"]:
        said = [f"{title} can't be merged as it is. {_why_not_fit(work)} Have it repaired, and reviewed again?"]
    if not now["checked"]:
        said.append("The project has no checks, so ae checked nothing.")
    if not _reviewed(work)[1]:
        said.append("Nobody reviewed the last changes." if now["reviewed"] else "Nobody reviewed it.")
    elif now["main"]:
        said.append("Since the last review, only what was new on main came in.")
    if now["findings"]:
        count = len(now["findings"])
        said.append("1 finding wasn't fixed." if count == 1 else f"{count} findings weren't fixed.")
    said += [f"The {name} was skipped." for name in now["skipped"]]
    return " ".join(said)


def options(work: Work, kind: str) -> list[dict[str, str]]:
    no = {"id": NO, "label": "No"}
    if kind == WORK:
        return [{"id": YES, "label": "Yes, start it"}, {"id": CHANGE, "label": "Change something first"}, no]
    if kind == SKIP:
        return [{"id": YES, "label": "Yes, skip it"}, no]
    if _why_not_fit(work):
        return [{"id": ROUND, "label": "Repair it, then another review"}, no]
    return [_merges(work), {"id": ROUND, "label": "Another review first"}, no]


def _merges(work: Work) -> dict[str, str]:
    """The choice that merges it. What nobody reviewed takes another than a plain yes."""
    if _reviewed(work)[1]:
        return {"id": YES, "label": "Yes, merge it"}
    return {"id": UNREVIEWED, "label": "Merge it, though nobody reviewed the last changes"}


def _asked(work: Work, kind: str) -> Row | None:
    """The last question of a kind, if it's about what the records say now."""
    last = next((one for one in reversed(work.decisions) if one["kind"] == kind), None)
    return last if last and last["about"] == about(work, kind) else None


def _chose(work: Work, kind: str) -> str:
    """What the owner chose for exactly this, if they did."""
    asked = _asked(work, kind)
    if not asked or asked["state"] != "answered" or len(asked["choices"] or ()) != 1:
        return ""
    # "Yes, but change the title first" mustn't merge or skip anything.
    if kind in decisions.AES_OWN and asked["choices"][0] in (YES, UNREVIEWED) and _says(asked["words"]):
        return ""
    return asked["choices"][0]


def approved(work: Work) -> bool:
    return _chose(work, WORK) == YES


def why_not_ask(work: Work, kind: str) -> str:
    """Why the owner can't be asked this now. A question that's open and can't be, is withdrawn."""
    asked = _asked(work, kind)
    if asked and asked["state"] == "open":
        return "You've been asked that already."
    return why_not_about(work, kind)


def why_not_about(work: Work, kind: str) -> str:
    if kind == WORK:
        if work.task["state"] != PROPOSED:
            return "It has begun, or is over."
        return "It was approved already." if approved(work) else ""
    if kind not in decisions.AES_OWN:
        return f"There's no such question: {kind}."
    why = _why_not_now(work)
    if why:
        return why
    if kind == SKIP:
        shows = work.stage["plan"]["shows"]
        built = "changed" in shows and work.sha != work.task["base"]  # before what was agreed changed
        if not built and not {"review", "answered", "fits"} & set(shows):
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


def _why_not_now(work: Work) -> str:
    """Why nothing at all can begin."""
    if work.task["state"] in (DONE, DROPPED) or not work.stage:
        return "That work is over."
    if work.going:
        return "An agent is going at it already."
    if not approved(work):
        return "You haven't approved exactly this work."
    if not work.task["base"]:
        return "It has no worktree yet."
    return ""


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
            return f"It failed {len(_failures(work))} times."
    if not is_commit(sha) or sha != work.sha:
        return "That isn't the commit that's there."
    if nothing_to_fix(work):
        return "Nothing has to be fixed."
    if stage["plan"]["role"] != BUILDER:
        why = _why_not_checked(work)
        if why:
            return why
    if stage["plan"]["role"] == AE:
        return _why_not_fit(work) or _why_not_merge(work)
    return _why_not_carry_on(work, carry_on) if carry_on else ""


def _why_not_merge(work: Work) -> str:
    chosen, takes = _chose(work, MERGE), _merges(work)["id"]
    if chosen == takes:
        return ""
    if chosen == YES:
        return "Nobody reviewed the last changes, and the yes didn't say that it may merge without a review."
    return "You haven't approved merging exactly this commit."


def _why_not_fit(work: Work) -> str:
    """Why an agent has to work on it before it can be merged, though everything went well before."""
    main, ran = work.seen(MAIN), work.seen(CHECKS, sha=work.sha)
    if main and not main["passed"] and main["sha"] == work.sha:
        return "There's a conflict with what's new on main."
    return "The checks fail for it." if ran and not ran["passed"] and _ran(work) else ""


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
    """Why what's there can't be reviewed or merged."""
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


def _failures(work: Work) -> list[Row]:
    """The attempts that count against the stage. The last one too, if it has shown what it can."""
    return [
        one for one in work.tried
        if one["number"] > work.stage["tried_from"]
        and (one["state"] == FINISHED or (one["state"] == FAILED and one["how"] not in NOT_ITS_FAULT))
    ]


def nothing_to_fix(work: Work) -> bool:
    """Whether this stage is a fix that nobody has to do."""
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
    return "" if look["passed"] else "There are changes that aren't committed."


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
    return "" if review["passed"] else "The review couldn't be read."


def _answered(work: Work, last: Row, sha: str) -> str:
    # What an earlier try said isn't enough: it wasn't finished either.
    if any(one["state"] == OPEN or one["settled_by"] != last["id"] for one in work.to_answer):
        return "Not every finding has an answer from the last try."
    fixed = any(one["state"] == FIXED for one in work.to_answer)
    return "It says that something is fixed, but nothing changed." if fixed and sha == work.tried[0]["sha"] else ""


def _is_merged(work: Work, last: Row, sha: str) -> str:
    there = work.seen(MERGED, attempt=last["id"])
    return "" if there and there["passed"] and there["sha"] == sha == last["sha"] else "It isn't merged."


SHOWS: dict[str, Callable[[Work, Row, str], str]] = {
    "clean": _clean, "changed": _changed, "checks": lambda work, last, sha: _passed(work, sha),
    "fits": lambda work, last, sha: _why_not_fit(work), "unchanged": _unchanged, "review": _was_reviewed, "answered": _answered, "merged": _is_merged,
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
    why = _why_not_now(work)
    if why:
        return why
    why = _why_not_looked_at(work)
    if why or nothing_to_fix(work) or _chose(work, SKIP) == YES:
        return why
    return "Only a fix with nothing to fix is skipped. Anything else is for you to decide."


def why_not_round(work: Work) -> str:
    """Why there's no other review. Two are the most, unless the owner asks for one more."""
    if _why_not_now(work) or work.stage["plan"]["role"] != AE or _chose(work, MERGE) != ROUND:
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


def why_not_evidence(
    work: Work, kind: str, attempt: str | None, sha: str, data: Row, passed: bool = True
) -> str:
    """Why what ae saw can't be used: it's late, or for something that isn't there."""
    stage, last = work.stage, work.last
    if work.task["state"] in (DONE, DROPPED) or not stage or not work.task["base"]:
        return "There's no work going for that."
    if work.going:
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
        return _why_not_looked_at(work) or _loose(work)
    takes = {REVIEW: "review", ANSWERS: "answered"}.get(kind)
    if not takes or takes not in stage["plan"]["shows"] or not last or last["state"] != FINISHED:
        return "There's no such answer to be read now."
    return "That answer has been read." if work.seen(kind, attempt=last["id"], passed=True) else ""


def _loose(work: Work) -> str:
    return "There are changes that aren't committed." if work.look and not work.look["passed"] else ""


# What an agent is given.


def given(work: Work) -> dict[str, Any]:
    """What this stage's agent has to know, as its plan says.

    `words` are what the owner added to a yes. They're part of what was agreed, for reviewers too.
    `before` is why the last try at this stage wasn't enough, and `checks` what they gave if they fail.
    """
    agreed = work.task["agreed"]
    has: dict[str, Any] = {
        "agreed": agreed,
        "words": [
            one["words"] for one in work.decisions
            if _says(one["words"]) and (
                (one["kind"] == WORK and one["choices"] == [YES] and one["about"]["agreed"] == agreed)
                or one["id"] == work.stage["added_by"]
            )
        ],
    }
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

ASK, OWNER, PLACE, START, SKIP_IT, RUNNING, LOOK_AT_IT, CHECK, READ, FINISH, ADD_ROUND, OVER = (
    "ask", "owner", "place", "start", "skip", "running", "look", "check", "read", "finish", "round", "over"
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
    if not approved(work):
        return _ask(work, WORK, None)
    if not task["base"]:
        return Step(OWNER, None, task["held"]) if task["held"] else Step(PLACE)
    unknown = _unknown(work)
    if unknown:
        return Step(unknown, name)
    if last and not why_not_finish(work, name, work.sha):
        return Step(FINISH, name)
    if not why_not_skip(work, name):
        return Step(SKIP_IT, name, "" if _chose(work, SKIP) == YES else "Nothing had to be fixed.")
    if not why_not_round(work):
        return Step(ADD_ROUND, name)
    if task["held"]:
        return Step(OWNER, name, task["held"])
    why = why_not_start(work, work.sha)
    if not why:
        return Step(START, name)
    if stage["plan"]["role"] == AE and not _loose(work) and (_why_not_fit(work) or why == _why_not_merge(work)):
        return _ask(work, MERGE, name)
    return Step(OWNER, name, why)


def _unknown(work: Work) -> str:
    """What ae has to find out before it can tell how things are."""
    last, shows = work.last, work.stage["plan"]["shows"]
    if last and _why_not_looked_at(work) and not work.seen(MERGED, attempt=last["id"]):
        return LOOK_AT_IT
    if _loose(work) or (last and last["role"] != AE and last["state"] != FINISHED):
        return ""
    # What's reviewed or merged has to have passed too, also if someone changed it since. After a try
    # they run again, also for the same commit: they may have failed for something that's over.
    if work.stage["plan"]["role"] != BUILDER and not _ran(work):
        return CHECK
    if last and "checks" in shows and work.task["agreed"]["checks"] and not work.seen(CHECKS, attempt=last["id"]):
        return CHECK
    if last and "review" in shows and work.sha == last["sha"] and not work.seen(REVIEW, attempt=last["id"]):
        return READ
    if last and "answered" in shows and not work.seen(ANSWERS, attempt=last["id"]):
        return READ
    return ""


def _ran(work: Work) -> bool:
    command = work.task["agreed"]["checks"]
    ran = work.seen(CHECKS, sha=work.sha)
    return not command or bool(ran and ran["data"].get("command") == command)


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
