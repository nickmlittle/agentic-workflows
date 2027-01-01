"""The live plan of a project: its tickets in one order, most wanted first, and builds that are cut from the top. Every
function gives a new plan and the words that say what it did, and changes nothing that it was given.

The tickets are the tracker's. A plan keeps only where each stands: `backlog`, and each build's `tickets`, as numbers.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Sequence

from ae.errors import AeError

Plan = dict[str, Any]

BACKLOG, A_NEW_BUILD, FOLLOW_UP = "backlog", "new", "follow"
# `plain` are those that were given no label, and `dropped` those that were dropped from here, with what they were.
# `looked` has the tickets that the lead has looked at, each with its rough time in `minutes`; `review` what a build
# waits for from the lead, and `design` the one that its screens are built from; `running` the builds that were started,
# each with the tickets that are `in` its stream and the minutes that were `agreed`. `joining` has what was put in a
# running one since, which isn't in its stream yet, and `held` those of them that take the owner's yes, as they make it
# much longer. `stopped` were stopped part-way, `finished` are the builds that are over, and `tried` what the owner said
# of a merged ticket. `from_flows` are the new features that became builds, each with its `build` and `ticket`.
NEW: Plan = {"backlog": [], "builds": [], "plain": [], "dropped": [], "next": 1,
             "looked": {}, "review": {}, "design": {}, "running": [],
             "joining": {}, "held": [], "stopped": [], "finished": [], "tried": {}, "from_flows": {}}
# What the lead changes, and "Start building": Undo leaves these as they are.
KEPT = ("looked", "review", "design", "running", "held", "finished", "tried", "from_flows")
PRIORITIES = {"high": 0, "medium": 1, "low": 2}


def copied(plan: Plan) -> Plan:
    return json.loads(json.dumps(plan))


def seen(plan: Plan, tickets: Sequence[dict[str, Any]]) -> Plan:
    """The plan with the tickets that are there now: any that nobody placed joins the end of the backlog, and what isn't
    there is left out. `titles` is for what's said."""
    plan = copied(plan)
    titles = {one["id"]: one["title"] for one in tickets}
    placed: set[str] = set()

    def there(numbers: list[str]) -> list[str]:
        found = [one for one in numbers if one in titles and one not in placed]
        placed.update(found)
        return found

    placed.update(one["id"] for build in plan["running"] for one in build["tickets"])
    for build in plan["builds"]:
        build["tickets"] = there(build["tickets"])
    plan["builds"] = [one for one in plan["builds"] if one["tickets"]]
    plan["backlog"] = there(plan["backlog"])
    plan["joining"] = {key: found for key, numbers in plan["joining"].items() if running(plan, key) and (found := there(numbers))}
    new = sorted((one for one in tickets if one["id"] not in placed),
                 key=lambda one: (PRIORITIES.get(one["priority"], 1), len(one["id"]), one["id"]))
    plan["backlog"] += [one["id"] for one in new]
    plan["titles"] = titles
    return plan


def _build(plan: Plan, id: str) -> dict[str, Any]:
    found = next((one for one in plan["builds"] if one["id"] == id), None)
    if found is None:
        raise AeError("That build isn't there any more.", "Look at the list as it is now.")
    return found


def running(plan: Plan, id: str) -> dict[str, Any] | None:
    return next((one for one in plan["running"] if one["id"] == id), None)


def named(plan: Plan, id: str) -> str:
    """The name of a build, running or not."""
    return (running(plan, id) or _build(plan, id))["name"]


def _list(plan: Plan, key: str) -> list[str]:
    """A list that a ticket can be put on. Of a running build it's what hasn't joined it yet."""
    if running(plan, key):
        return plan["joining"].setdefault(key, [])
    return plan["backlog"] if key == BACKLOG else _build(plan, key)["tickets"]


def _where(plan: Plan, ticket: str) -> str:
    if ticket in plan["backlog"]:
        return BACKLOG
    found = next((one["id"] for one in plan["builds"] if ticket in one["tickets"]), "")
    found = found or next((key for key, numbers in plan["joining"].items() if ticket in numbers), "")
    if not found:
        raise AeError("That ticket isn't on the list any more.", "Look at the list as it is now.")
    return found


def quoted(plan: Plan, ticket: str) -> str:
    return f"“{plan['titles'][ticket]}”"


def plural(count: int) -> str:
    return f"{count} ticket{'' if count == 1 else 's'}"


def _new_build(plan: Plan, after: str, name: str) -> dict[str, Any]:
    build = {"id": f"b{plan['next']}", "from": after, "name": name, "outcome": "", "tickets": []}
    plan["next"] += 1
    if after:
        its = running(plan, after)
        found = its or _build(plan, after)
        build["name"] = f"{found['name']}: follow-up"
        plan["builds"].insert(0 if its else plan["builds"].index(found) + 1, build)
    else:
        plan["builds"].append(build)
    return build


def take_out(plan: Plan, ticket: str) -> None:
    """Off whichever list it's on, in place."""
    _list(plan, _where(plan, ticket)).remove(ticket)
    plan["held"] = [one for one in plan["held"] if one != ticket]


def _without_empty(plan: Plan) -> None:
    plan["builds"] = [one for one in plan["builds"] if one["tickets"]]
    plan["joining"] = {key: numbers for key, numbers in plan["joining"].items() if numbers}


def move(plan: Plan, tickets: Sequence[str], to: str, before: str = "", top: bool = False, after: str = "") -> tuple[Plan, str]:
    """Tickets go to a build, the backlog or a new build: before one that's there, to the top, or else to the end. With
    `after`, the new build is that one's follow-up."""
    plan = copied(plan)
    tickets = list(dict.fromkeys(tickets))
    if not tickets:
        raise AeError("Move what?", "Pick a ticket first.")
    was = [_where(plan, one) for one in tickets]
    one = quoted(plan, tickets[0]) if len(tickets) == 1 else plural(len(tickets))
    before = "" if before in tickets else before
    # Within one list it's a change of order, and said as that.
    step = ""
    if len(tickets) == 1 and was == [to]:
        old = _list(plan, to).index(tickets[0])
        step = "to the top" if top else ""
    if to != A_NEW_BUILD:
        _list(plan, to)  # refused while nothing has been taken out
    name = plan["titles"][tickets[0]] if len(tickets) == 1 else "New build"
    new = _new_build(plan, after, name) if to == A_NEW_BUILD else None
    for each in tickets:
        take_out(plan, each)
    place = _list(plan, new["id"] if new else to)
    at = place.index(before) if before in place else 0 if top else len(place)
    place[at:at] = tickets
    _without_empty(plan)
    if new:
        said = f"Moved {one} to a follow-up." if after else f"Put {one} in a new build."
    elif was == [to] * len(tickets):
        step = step or ("up" if len(tickets) == 1 and at < old else "down")
        said = f"Moved {one} {step}."
    else:
        said = f"Moved {one} to {'the backlog' if to == BACKLOG else named(plan, to)}."
    return plan, said


def cancel(plan: Plan, build: str, to: str) -> tuple[Plan, str]:
    """A build that hasn't started goes: its tickets to the top of the backlog, or into a follow-up of it."""
    plan = copied(plan)
    found = _build(plan, build)
    rest = found["tickets"]
    if to == FOLLOW_UP:
        _new_build(plan, build, "").update(tickets=rest, outcome=found["outcome"])
        went = "into a follow-up"
    else:
        plan["backlog"][:0] = rest
        went = "to the top of the backlog"
    plan["builds"].remove(found)
    return plan, f"Cancelled {found['name']}. {plural(len(rest))} went {went}."


def rename(plan: Plan, build: str, name: str, outcome: str) -> tuple[Plan, str]:
    plan = copied(plan)
    name, outcome = " ".join(name.split()), " ".join(outcome.split())
    if not name:
        raise AeError("A build needs a name.")
    _build(plan, build).update(name=name, outcome=outcome)
    return plan, f"Renamed to {name}."


# The lead's review. A build is ready once the lead has looked at every ticket in it.

DRAFT, LOOKING, PLANNING, READY, QUESTION, PLAN = "draft", "looking", "planning", "ready", "question", "plan"
FAILED, CHECKING, CHANGED = "failed", "checking", "changed"
MOST_MINUTES = 1_000 * 60


def signature(tickets: Sequence[dict[str, Any]]) -> str:
    """What a review was about: which tickets, and what they said."""
    return hashlib.sha256(json.dumps(sorted([one["id"], one["title"], one["text"]] for one in tickets)).encode()).hexdigest()


def look(plan: Plan, build: str, tickets: Sequence[dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    """Where a build that hasn't started stands, and the review that says so, if one does. A review counts while the
    build is as it was reviewed. One of a small edit leaves it ready while the lead judges it."""
    review = plan["review"].get(build, {})
    ready = bool(tickets) and all(one["id"] in plan["looked"] for one in tickets)
    if review.get("state") == CHECKING:
        return (READY if ready else DRAFT), review
    if review and review["sig"] == signature(tickets):
        return (DRAFT if review["state"] == CHANGED else review["state"]), review
    return (READY if ready else DRAFT), {}


def much_longer(agreed: int, total: int) -> bool:
    """Whether a running build got so much longer that the owner is asked: over a quarter, and at least an hour."""
    return total > agreed * 1.25 and total >= agreed + 60


def minutes(plan: Plan, tickets: Sequence[dict[str, Any]]) -> int:
    return sum(plan["looked"].get(one["id"], {}).get("minutes", 0) for one in tickets)


def a_time(given: Any) -> int:
    if isinstance(given, bool) or not isinstance(given, (int, float)) or not 0 < given <= MOST_MINUTES:
        raise AeError("A rough time is a number of minutes.")
    return max(1, round(given))
