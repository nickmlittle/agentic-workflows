"""The health of a project, for the page: how long its tests take, what the time of its work goes to, and what to say of it.

It's worked out from the same rows as `ae app --times` each time that it's asked for, and keeps nothing. What's worth saying
is up to `ae.rules.health`.
"""

from __future__ import annotations

from typing import Any, Iterable

from ae.errors import AeError
from ae.rules import health as rules
from ae.rules import workflow
from ae.service import times
from ae.service.store import Store

Row = dict[str, Any]


def of(store: Store, project: str) -> Row:
    store.project(project)  # refuses one that isn't there
    limit, rows = store.test_limit(project), times.read(store.path, lambda found: _begins(found, project))
    runs, pieces = _runs(rows, project), _pieces(rows, project)
    return {"runs": runs, "limit": limit, "says": _says(runs, limit, pieces), "pieces": len(pieces),
            **({"middle": rules.middle(took), "average": rules.average(took)} if (took := [one["seconds"] for one in runs]) else {}),
            "share": {part: sum(one[part] for one in pieces) for part in rules.PARTS}}


def set_limit(store: Store, project: str, seconds: int) -> None:
    """0 takes it away."""
    if not 0 <= seconds <= rules.LONGEST:
        raise AeError("A limit is between a second and a day.")
    store.limit_tests(project, seconds or None)


def _says(runs: list[Row], limit: int | None, pieces: list[dict[str, float]]) -> list[Row]:
    took, says = [one["seconds"] for one in runs], []
    if slower := rules.got_slower(took):
        says.append({"what": rules.SLOWER, "was": slower[0], "now": slower[1], "busy": rules.were_busy([one["busy"] for one in runs])})
    if over := rules.over_limit(took, limit):
        says.append({"what": rules.OVER_LIMIT, "now": over})
    if rules.more_than_building(pieces):
        says.append({"what": rules.MORE_THAN_BUILDING})
    return says


def _begins(rows: list[Row], project: str) -> str:
    """What agents did before this isn't needed."""
    return min((one["began"] for one in (*_ran(rows, project), *_merged(rows, project))), default="~")


def _ran(rows: list[Row], project: str) -> list[Row]:
    """The last runs of all its tests by ae itself. Only those that passed, as one that failed may have ended at once."""
    return [one for one in rows if one["kind"] == "checks" and one["of"] == project and one["how"] == "passed" and one["seconds"] != ""][-rules.RUNS:]


def _runs(rows: list[Row], project: str) -> list[Row]:
    mine = _ran(rows, project)
    tests = [(one["id"], _span(one)) for one in rows if mine and one["seconds"] and one["ended"] > mine[0]["began"]
             and (one["kind"] == "checks" or _is_agents_test(one))]
    return [{"seconds": one["seconds"], "ended": one["ended"],
             "busy": any(id != one["id"] and rules.meet(_span(one), other) for id, other in tests)}
            for one in mine]


def _merged(rows: list[Row], project: str) -> list[Row]:
    """Its last merged pieces of work. Without those from before ae kept all of it, and those in which something ended that
    nobody knows the end of, such as a turn that ae was killed in: what's missing would look like something else."""
    unknown = {one["work"] for one in rows if one["kind"] in ("turn", "checks", "question", "wait") and one["seconds"] == ""}
    unknown |= {one["work"] for one in rows if one["agent"] == workflow.DESIGNER}  # nothing was built in that, or merged
    done = [one for one in rows if one["kind"] == "work" and one["of"] == project and one["how"] == "done"
            and one["seconds"] != "" and times.BEFORE not in one["note"] and one["id"] not in unknown]
    return sorted(done, key=lambda one: one["ended"])[-rules.PIECES:]


def _pieces(rows: list[Row], project: str) -> list[dict[str, float]]:
    """What the time of each went to."""
    done = _merged(rows, project)
    its: dict[str, list[Row]] = {one["id"]: [] for one in done}
    for one in rows:
        if one["work"] in its and one["seconds"] != "":
            its[one["work"]].append(one)
    return [rules.share(_span(one), _layers(its[one["id"]])) for one in done]


def _layers(rows: list[Row]) -> list[tuple[str, list[rules.Span]]]:
    """An agent that asks the owner something waits. While a reviewer reads, ae's tests beside it cost no time of their own."""
    turns = {agent: [one for one in rows if one["kind"] == "turn" and one["agent"] == agent] for agent in workflow.AGENTS}
    asked = [_span(one) for one in rows if one["kind"] == "question" and one["agent"] in workflow.AGENTS]

    def at_work(some: Iterable[Row]) -> list[rules.Span]:
        return rules.without([_span(one) for one in some], asked)

    questions = [one for one in rows if one["kind"] == "question"]
    return [
        (rules.TESTS, at_work(one for one in rows if _is_agents_test(one))),
        (rules.BUILDING, at_work(turns[workflow.BUILDER])),
        (rules.REVIEWS, at_work(turns[workflow.REVIEWER])),
        (rules.TESTS, [_span(one) for one in rows if one["kind"] == "checks"]),
        (rules.WAITING, [_span(one) for one in rows if one["kind"] in ("wait", "github")]),
        (rules.OWNER, [_span(one) for one in questions if times.BY_ITSELF not in one["note"]]),
        (rules.WAITING, [_span(one) for one in questions]),
    ]


def _is_agents_test(one: Row) -> bool:
    return (one["kind"], one["what"]) == ("step", "tests")


def _span(one: Row) -> rules.Span:
    return times.moment(one["began"]), times.moment(one["ended"])
