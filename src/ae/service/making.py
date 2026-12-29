"""Makes the ticket changes that the owner approved: those, once each, and no others."""

from __future__ import annotations

from typing import Any

from ae import tickets
from ae.errors import AeError, MadeInPart
from ae.rules import backlog, decisions
from ae.service import streams
from ae.service.desk import as_row, known_tickets
from ae.service.store import Store

Row = dict[str, Any]


def is_finished(one: Row) -> bool:
    """Whether ae has tried everything in it that was approved."""
    ended = (backlog.MADE, backlog.FAILED)
    return all(
        one["outcome"].get(row["id"], {}).get("state") in ended
        for row in backlog.covered(one["about"]["changes"], one["choices"])
    )


def make(store: Store, tracker: tickets.Store, decision: str) -> Row:
    """Each step is noted before it's taken. So if ae is killed, it knows where to look."""
    one = store.decision(decision)
    if one["kind"] != decisions.TICKETS or one["state"] != "answered":
        raise AeError("The owner hasn't approved that.")
    for row in backlog.to_make(one["about"]["changes"], one["choices"], one["outcome"]):
        before = one["outcome"].get(row["id"], {})
        if before.get("state") != backlog.FAILED:
            _make(store, tracker, decision, row, before)
    streams.look(store, one["project"], tracker)
    return store.decision(decision)


def again(store: Store, decision: str, part: str) -> None:
    """Let `make` try one that failed once more, from the step where it did."""
    one = store.decision(decision)
    before = one["outcome"].get(part, {})
    if before.get("state") != backlog.FAILED:
        raise AeError("That one didn't fail.")
    store.outcome(decision, part, {**before, "state": backlog.GOING, "why": ""})


def _make(store: Store, tracker: tickets.Store, decision: str, row: Row, before: Row) -> None:
    at, made = before.get("step", 0), list(before.get("made", ()))
    tried = began = "step" in before  # so this step may have been taken
    there_before = before.get("there")

    def note(state: str, why: str = "") -> None:
        how = {"state": state, "step": at, "made": made, "why": why} if began else {"state": state, "why": why}
        store.outcome(decision, row["id"], {**how, **({"there": there_before} if there_before is not None and state != backlog.MADE else {})})

    try:
        if not tried:
            different = backlog.changed_since(row, known_tickets(tracker, set(row["saw"])))
            if different:
                store.outcome(decision, row["id"], {"state": backlog.FAILED, "why": different})
                return
        for at in range(at, len(row["steps"])):
            step = row["steps"][at]
            if there_before is None and not tried and step["do"] == "new" and backlog.may_be_for_designs(row):
                # The tracker has the new one before ae has its number. Until then, any that isn't one of these can be it.
                there_before = [one.id for one in tracker.open_tickets()]
            began = True
            note(backlog.GOING)
            has = sum(one["do"] == "new" for one in row["steps"][:at])
            there = made[has] if step["do"] == "new" and len(made) > has else _is_there(tracker, step) if tried else ""
            tried = False
            new = there or _take(tracker, step)
            if step["do"] == "new" and len(made) == has:
                made.append(new)
        note(backlog.MADE)
    except AeError as error:
        if isinstance(error, MadeInPart) and error.made not in made:
            made.append(error.made)
        note(backlog.FAILED, f"{error} {error.next_step}".strip())
    except Exception as error:  # the others can still be made
        note(backlog.FAILED, f"Something went wrong in ae: {error}")


def _is_there(tracker: tickets.Store, step: Row) -> str:
    ticket = as_row(tracker.show(step["ticket"])) if step["do"] in ("comment", "drop") else None
    found = map(as_row, tracker.open_tickets()) if step["do"] == "new" else ()
    return backlog.is_there(step, ticket, found)


def _take(tracker: tickets.Store, step: Row) -> str:
    do, ticket = step["do"], step.get("ticket", "")
    if do == "new":
        draft = step["draft"]
        return tracker.new(tickets.Draft(**{**draft, "blocked_by": tuple(draft["blocked_by"])})).id
    if do == "edit":
        waits = tracker.show(ticket).blocked_by  # it may have been taken already
        gone = tuple(other for other in step["not_blocked_by"] if other in waits)
        changes = tickets.Changes(**step["set"], no_parent=step["no_parent"], not_blocked_by=gone)
        if changes != tickets.Changes():
            tracker.edit(ticket, changes)
    elif do == "link":
        tracker.link(ticket, step["parent"], tuple(step["blocked_by"]))
    elif do == "comment":
        tracker.comment(ticket, step["text"])
    elif do == "status":
        tracker.set_status(ticket, step["status"])
    elif do == "drop":
        tracker.drop(ticket, step["reason"], tuple(step["replaced_by"]))
    return ticket
