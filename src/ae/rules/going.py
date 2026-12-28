"""One piece of work as it goes on: whose turn it is, what each agent is asked, what comes of its
report, and how it's going, in words.

What comes next is in `workflow`, and what an agent may do in `worker`.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

from ae.errors import AeError
from ae.rules import worker, workflow
from ae.rules.decisions import ABOUT_WORK, WORK, answer_to
from ae.rules.workflow import FAILED, FINISHED, FIXED, LEFT, STOPPED, Work

Row = Mapping[str, Any]

# What ae sets a ticket to by itself, in this order. It never goes back.
IN_PROGRESS, IN_REVIEW, DONE = "in progress", "in review", "done"
STATUSES = ("", IN_PROGRESS, IN_REVIEW, DONE)

NO_NETWORK = (
    "If it can't be done without the network, don't make do with something else. Report that it isn't finished, and "
    "say in `left` what it needs the network for: the owner can open it."
)
LONGEST_CHECKS = 8_000  # letters of what the checks said, from the end
LONGEST_REMARK = 600  # letters of what someone didn't check, as another agent gets it


def turn(works: Iterable[Work]) -> Work | None:
    """The one piece of work that goes on. What has begun comes first, and then what was approved first.

    It keeps its turn while it waits for the owner. Where work is switched off none has one, and where the
    project's checks haven't passed yet nothing new gets one.
    """
    works = [one for one in works if workflow.may_go_on(one) and one.task["state"] not in (workflow.DONE, workflow.DROPPED)]
    begun = [one for one in works if has_begun(one)]
    ready = [one for one in works if one.switch and workflow.approved(one) and not workflow.why_not_yet(one.switch)]
    return min(begun or ready, key=approved_at, default=None)


def has_begun(work: Work) -> bool:
    return bool(work.task["base"]) or work.task["state"] == workflow.GOING


def approved_at(work: Work) -> str:
    return min((one["answered"] for one in work.decisions if one["kind"] == WORK and one["answered"]), default="~")


def ticket_status(work: Work) -> str:
    """What its ticket should be by now. Empty if ae has nothing to say about it."""
    if work.task["state"] == workflow.DONE:
        return DONE
    if work.task["state"] == workflow.DROPPED or not has_begun(work):
        return ""
    now = IN_REVIEW if any(one["kind"] == workflow.MERGE for one in work.decisions) else IN_PROGRESS
    return max(now, work.task["ticket_is"], key=STATUSES.index)


# What an agent is asked.


def asked(work: Work, more: Sequence[str] = ()) -> str:
    """All that a new agent has to know for this stage. `more` is what the owner has said since."""
    given, stage = workflow.given(work), work.stage
    agreed = given["agreed"]
    parts = [
        f"The work: {work.task['title']}, for ticket {work.task['ticket']}.\n\n{agreed['what'].strip()}",
        _listed("It's right when:", agreed["right"]),
    ]
    if agreed.get("not"):
        parts.append(_listed("This isn't part of it, so leave it alone:", agreed["not"]))
    if given["words"]:
        parts.append(_listed("The owner added, and it counts as much:", given["words"]))
    parts.append(_checks_told(work))
    if stage["plan"]["role"] == worker.BUILDER and not workflow.may_use_network(work):
        parts.append(NO_NETWORK)
    parts.append(_what_to_do(work, given))
    parts += [_to_put_together(work)] if _reads_last(work) and _unchecked_before(work) else []
    parts += [_failed(given["checks"])] if "checks" in given and stage["plan"]["role"] == worker.BUILDER else []
    if given.get("before"):
        parts.append(f"Someone began on this before you. How that ended: {given['before']} Look at what's there first.")
    return "\n\n".join([*parts, *more])


def asked_to_go_on(work: Work, more: Sequence[str] = ()) -> str:
    """The same for one that was at it before, and knows the work."""
    given = workflow.given(work)
    if work.last and (work.last["state"] == FINISHED or work.last["how"] in (workflow.UNFINISHED, "unreadable")):
        parts = [f"It isn't finished yet. {given.get('before', '')}".strip()]
        parts += [_failed(given["checks"])] if "checks" in given and work.stage["plan"]["role"] == worker.BUILDER else []
        parts.append("Go on from there, and report again at the end.")
    elif work.last and work.last["how"] == workflow.TOLD_MORE:
        parts = ["The owner said something as you ended. Take it in, and report again at the end."]
    else:
        parts = [worker.GO_ON]
    if work.stage["plan"]["role"] == worker.REVIEWER:
        parts.append(_checks_told(work))
    if "answered" in work.stage["plan"]["shows"] and work.to_answer:
        parts.append(_findings(work.to_answer))
    if "wanted" in given:
        parts.append(f"What the owner wants: {given['wanted'].strip()}")
    if workflow.may_use_network(work):
        parts.append("This work may use the network from now on.")
    if given["words"]:
        parts.append(_listed("What the owner added to a yes, so far:", given["words"]))
    return "\n\n".join([*parts, *more])


def told_before(said: Sequence[tuple[str, str]]) -> str:
    """What the owner said to agents at this work so far, each with its stage. One that goes on may have
    heard it, but that's not sure."""
    return _listed("The owner said this to the agents so far, and it counts as much:",
                   [f"At the {stage}: {words.strip()}" for stage, words in said])


def told_by_owner(words: str) -> str:
    return f"The owner says: {words.strip()}"


def _what_to_do(work: Work, given: Mapping[str, Any]) -> str:
    into = given["agreed"]["into"]
    if work.stage["plan"]["role"] == worker.REVIEWER:
        since = _main_of(work)
        return (
            f"Review it, as it is in commit {given['commit']}. What it changes is in "
            f"`git diff {since}...{given['commit']}`, and it's meant for {into}. You're new to it, so look for yourself."
        )
    if "wanted" in given:
        return (
            f"It's built. The owner wants something else before it's merged:\n\n{given['wanted'].strip()}\n\nDo that "
            "and nothing more, and commit it."
        )
    if "fits" in work.stage["plan"]["shows"]:
        if "main" not in given:
            return "Repair it: the checks fail with what's new on main. Commit what you change."
        return (
            f"Repair it: what's new on {into} is in conflict with this work. Bring that in with "
            f"`git merge {given['main']}`, settle the conflicts so that both sides still do what they're meant to, "
            "and commit that."
        )
    if "answered" in work.stage["plan"]["shows"]:
        cut = "checks" in given and given["checks"]["data"].get("cut")
        if not given["findings"] and cut:
            return "It's built, and a run of the checks that was cut off left something behind. See to that."
        if not given["findings"]:  # or nobody would have to do this
            return "It's built, and the checks fail. Put that right, and commit it."
        too = "" if "checks" not in given else " See to what the checks left behind too." if cut else (
            " The checks fail as well: put that right too.")
        return f"It's built, and someone reviewed it. Fix what they found.{too}\n\n{_findings(given['findings'])}"
    return "Build it, and commit it."


def _main_of(work: Work) -> str:
    """What's last known of main. From an older one, what came in from there would look like this work's."""
    came = work.seen(workflow.MAIN)
    return came["data"]["main"] if came else work.task["base"]


def span(work: Work, stage: str = "") -> tuple[str, str]:
    """From which commit to which this work changed something, or one stage of it. Empty before it began."""
    if not work.task["base"]:
        return "", ""
    if not stage:
        return _main_of(work), work.sha
    found = next((one for one in work.stages if one["name"] == stage), None)
    if not found:
        raise AeError(f"This work has no stage called {stage}.")
    tries = [one for one in work.attempts if one["stage"] == found["id"]]
    if not tries or found["plan"]["role"] != worker.BUILDER:  # nobody else changes anything
        return work.sha, work.sha
    seen = [one["sha"] for one in work.evidence if one["stage"] == found["id"] and one["kind"] == workflow.LOOK]
    return tries[0]["sha"], found["sha"] or (seen or [tries[0]["sha"]])[-1]


def is_changing(work: Work, stage: str) -> bool:
    """Whether this stage is one where someone builds, and it isn't over."""
    now = work.stage
    return bool(stage and now and now["name"] == stage and now["plan"]["role"] == worker.BUILDER and work.tried
                and work.task["state"] == workflow.GOING)


def asked_to_merge(work: Work) -> list[str]:
    """The commits that the owner was asked to merge."""
    return [one["about"]["sha"] for one in work.decisions if one["kind"] == workflow.MERGE]


def about_copy(tests_run: bool) -> str:
    """For a reviewer that doesn't read in the worktree itself, as the checks run in there."""
    told = "Your folder is a copy of your own, with exactly that commit in it."
    if tests_run:
        return f"{told} What was installed for the project is linked into it, so a single test can run."
    return f"{told} What was installed for the project couldn't be linked into it. So don't run tests: only read."


def _checks_told(work: Work) -> str:
    command = work.task["agreed"]["checks"]
    if not command:
        return "The project has no command that checks it."
    left_out = work.task["agreed"].get("leaves_out")
    told = _how_checked(work, command)
    return f"{told} It leaves this out, so ae can't tell about that: {left_out} If you can't either, say so in `unchecked`." if left_out else told


def _how_checked(work: Work, command: str) -> str:
    if work.stage["plan"]["role"] == worker.BUILDER:
        return f"ae checks it, once you've reported, with: `{command}`. Don't run all of that yourself."
    ran = work.seen(workflow.CHECKS, sha=work.sha)
    if not ran or not workflow.have_run(work):
        return (f"ae checks this commit with `{command}`. It's running that now, while you read. Don't wait for it, and "
                "don't run it yourself: whoever goes on with the work gets what it says.")
    if ran["data"].get("cut"):
        return (f"ae ran `{command}` on this commit, but was stopped in the middle, so nobody knows how it ends. Don't "
                "run it yourself: ae runs it again before anything is merged.")
    told = f"ae ran `{command}` itself, on commit {ran['sha']}, and"
    if ran["passed"]:
        return f"{told} it passed. Don't run it again."
    return f"{told} it failed. {ran['data'].get('why') or ''}".strip() + (
        " Don't run it again: whoever fixes this gets what it said.")


def _failed(ran: Row) -> str:
    """What they said can have anything in it, as the project's own tests wrote it."""
    data = ran["data"]
    said = str(data.get("said") or "").strip()[-LONGEST_CHECKS:]
    why = data.get("why") or ""
    if data.get("cut"):
        return (
            "ae ran the checks, but was stopped in the middle of them, so nobody knows how they end. They left this in the "
            f"worktree: {data.get('left') or ''} If it's clearly from a test, remove it, or put it back as it was in the commit. "
            "If it could be someone's own work, leave it as it is and say so. ae then runs them again."
        )
    if data.get("code") == 0:  # an agent deletes such files, and then the next run makes them again
        return (
            f"ae ran the checks. They passed, but that doesn't count yet. {why} If such files don't belong in the "
            "project, have git ignore them in `.gitignore`, and commit that. Deleting them doesn't help, as the checks "
            "make them again."
        )
    told = f"ae ran the checks, and they failed. {why}".strip()
    return f"{told}\nThe end of what they said:\n\n{said}" if said else told


def _findings(findings: Sequence[Row]) -> str:
    """By a number, as an agent would get a long id wrong. `answers_to` counts them the same way."""
    lines = []
    for number, one in enumerate(findings, 1):
        place = f" at {one['place']}" if one["place"] else ""
        lines.append(f"{number}. ({one['weight']}{place}) {one['text']}")
        lines += [f"   They'd do this: {one['fix']}"] if one["fix"] else []
    return "\n".join(["Answer each of these by its number:", *lines])


def _reads_last(work: Work) -> bool:
    """Whether this is a review with no other after it, as far as anyone knows now."""
    after = work.stages[[one["id"] for one in work.stages].index(work.stage["id"]) + 1:]
    return work.stage["plan"]["role"] == worker.REVIEWER and not any(
        one["plan"]["role"] == worker.REVIEWER and one["state"] != workflow.SKIPPED for one in after)


def _unchecked_before(work: Work) -> list[str]:
    """What those before this stage didn't check. The page counts them the same way, see `together` in `work-rules.js`."""
    names = [one["name"] for one in work.stages]
    before = names[:names.index(work.stage["name"])]
    return [one["text"] for one in workflow.unchecked(work) if one["stage"] in before]


def _to_put_together(work: Work) -> str:
    """Several agents often say the same thing, each in its own words. The owner reads it as one point."""
    before = _unchecked_before(work)
    lines = [f"{number}. {' '.join(one.split())[:LONGEST_REMARK]}" for number, one in enumerate(before, 1)]
    return "\n".join([
        "This is what those before you say that they didn't check. It's information, so judge the work for yourself:", *lines,
        "Whoever approves the merge reads all of it. So where several are about the same thing, put them together in "
        f"`together`, by their numbers. What you put in `unchecked` yourself goes on from there: the first is {len(before) + 1}. "
        "Use each number once, and leave out what stands by itself.",
    ])


def _listed(title: str, lines: Iterable[str]) -> str:
    return "\n".join([title, *(f"- {one.strip()}" for one in lines)])


# What came of it.


def how_it_ended(outcome: str, why: str, role: str, report: Mapping[str, Any], stopped: str = "") -> tuple[str, str, str]:
    """An attempt's state, how and why, from how its worker ended.

    `stopped` is why ae ended it itself, if it did. Whatever isn't the work's fault doesn't count
    against the stage.
    """
    if outcome == "reported":
        if role == worker.BUILDER and not report.get("finished"):
            left = "; ".join(report.get("left") or ()) or report.get("summary") or ""
            return FAILED, workflow.UNFINISHED, f"The builder says that it isn't finished. {left}".strip()
        return FINISHED, "", ""
    if outcome == "stopped":
        return (STOPPED, "", stopped) if stopped else (FAILED, "", why or "It was interrupted.")
    if outcome == "lost":  # the AI tool doesn't have the conversation any more. Another can begin
        return STOPPED, "lost", why
    return FAILED, "" if outcome == "failed" else outcome, why


def findings_of(report: Mapping[str, Any]) -> tuple[list[Row], bool]:
    """What a reviewer found, and whether the work is ready as it is."""
    found = list(report.get("findings") or ())
    return found, not any(one.get("weight") in workflow.MATTERS for one in found)


def answers_to(findings: Sequence[Row], report: Mapping[str, Any]) -> dict[str, Row]:
    """What a builder says came of each. One without a number that was asked for is left out."""
    asked = {str(number): one["id"] for number, one in enumerate(findings, 1)}
    found = {}
    for one in report.get("answers") or ():
        id = asked.get(str(one.get("finding") or "").strip().lstrip("#").rstrip("."))
        if id and one.get("state") in (FIXED, LEFT) and (one["state"] == FIXED or one.get("came")):
            found[id] = {"state": one["state"], "came": one.get("came") or ""}
    return found


# How it's going, for the lead to tell. From the records alone.

STATES = {
    workflow.WAITING: "not begun", workflow.GOING: "going", workflow.DONE: "done", workflow.SKIPPED: "skipped",
}
NEXT = {
    workflow.ASK: "ae is about to ask the owner", workflow.TRYING: "waits until the project's checks have passed once",
    workflow.PLACE: "ae makes its worktree",
    workflow.START: "ae is about to start it", workflow.SKIP_IT: "ae skips it, as there's nothing to do",
    workflow.RUNNING: "it's at work", workflow.LOOK_AT_IT: "ae looks at what's there",
    workflow.CHECK: "ae runs the checks", workflow.READ: "ae reads the report", workflow.FINISH: "it's finished",
    workflow.ADD_ROUND: "ae adds what comes before the merge",
}


def in_a_line(work: Work, has_turn: bool = True) -> str:
    """One piece of work, as in a list."""
    return f"- {_short(work.task['id'])} {work.task['title']} (ticket {work.task['ticket']}): {_now(work, has_turn)}"


def _now(work: Work, has_turn: bool) -> str:
    task = work.task
    if task["state"] == workflow.DONE:
        return "done and merged"
    if task["state"] == workflow.DROPPED:
        return f"stopped. {task['why']}".strip()
    if not work.switch:
        return "stands still, as work is switched off in this project"
    if not has_begun(work) and not workflow.approved(work):
        asked = [one for one in work.decisions if one["kind"] == WORK]
        answer = answer_to(asked[-1]) if asked and asked[-1]["state"] == "answered" else ""
        return f"not approved. The owner said: {answer}" if answer else "waits for the owner's approval"
    if not has_turn:
        return "approved, and waits until the work before it is over"
    now = workflow.next_step(work)
    stage = f"{now.stage}: " if now.stage else ""
    waits = workflow.why_it_waits(work)
    if waits or now.do == workflow.OWNER:
        return f"{stage}waits for the owner. {waits or now.why}"
    return stage + NEXT[now.do]


def described(work: Work, has_turn: bool = True) -> str:
    """All of one, with what was found and checked."""
    task, agreed = work.task, work.task["agreed"]
    parts = [
        in_a_line(work, has_turn),
        f"What was agreed: {agreed['what']}",
        _listed("It's right when:", agreed["right"]),
        *([_listed("What isn't part of it:", agreed["not"])] if agreed.get("not") else []),
        f"ae checks it with: {agreed['checks'] or 'nothing, as the project has no command for it'}",
        *([f"What those checks leave out, so nobody checked it: {agreed['leaves_out']}"] if agreed.get("leaves_out") else []),
        _listed("The stages:", [_stage(work, one) for one in work.stages]),
    ]
    if work.findings:
        parts.append(_listed("What the reviewers found:", [_finding(work, one) for one in work.findings]))
    ran = work.seen(workflow.CHECKS)
    if ran:
        how = "passed" if ran["passed"] else f"failed. {ran['data'].get('why') or ''}".strip()
        held = "" if ran["data"].get("held", True) else " Nothing held them on this system."
        parts.append(f"The last checks that ae ran itself, for commit {ran['sha'][:12]}: {how}.{held}".replace("..", "."))
    not_checked = [f"{one['stage']}: {one['text']}" for one in workflow.unchecked(work)]
    if not_checked:
        parts.append(_listed("What the agents say they didn't check. ae doesn't know more about that:", not_checked))
    seen = [f"{one['stage']}: {one['text']}" for one in workflow.seen_on_screen(work)]
    if seen:
        parts.append(_listed("What the agents say they looked at on a screen:", seen))
    said = [(one["role"], one["said"]) for one in work.attempts if isinstance(one["said"], Mapping) and one["said"]]
    if said:
        parts.append(_listed("What the agents said of their own work, which proves nothing:", [
            f"{role}: {report.get('summary') or ''}" for role, report in said]))
    asked = [one for one in work.decisions if one["kind"] in ABOUT_WORK and one["state"] != "withdrawn"]
    if asked:
        parts.append(_listed("What the owner was asked about it:", [
            f"{one['question']} {'Not answered yet' if one['state'] == 'open' else answer_to(one)}" for one in asked]))
    if task["tidied"] == "kept":
        parts.append("Its worktree is still there, as the owner wanted.")
    elif task["tidied"] not in ("", "yes"):
        parts.append(f"Its worktree is still there: {task['tidied']}")
    return "\n\n".join(parts)


def _stage(work: Work, stage: Row) -> str:
    tries = [one for one in work.attempts if one["stage"] == stage["id"]]
    tool = workflow.TOOLS.get(stage["plan"]["tool"], stage["plan"]["tool"])
    by = "" if stage["plan"]["role"] == workflow.AE else f", by {tool}"
    more = f", {len(tries)} tries" if len(tries) > 1 else ""
    why = f". {stage['why']}" if stage["why"] else ""
    return f"{stage['name']}{by}: {STATES[stage['state']]}{more}{why}"


def _finding(work: Work, one: Row) -> str:
    came = {workflow.OPEN: "not settled yet", FIXED: "the builder says it's fixed", LEFT: "left as it is"}[one["state"]]
    stage = next((each["name"] for each in work.stages if each["id"] == one["stage"]), "before it was changed")
    place = f" {one['place']}:" if one["place"] else ""
    return f"({stage}, {one['weight']}){place} {one['text']} Now: {came}{': ' + one['came'] if one['came'] else ''}"


def _short(id: str) -> str:
    return id[:8]
