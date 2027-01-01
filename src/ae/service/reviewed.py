"""A new feature's tickets against what was reviewed. Before anything of it starts, and before a merge lands, they're
read from the tracker again. If one was added or changed, the flow goes back to Build plan, and all that's left is planned
and reviewed again. What counts is what a reviewer reads, not a status or a comment: see `ae.rules.planning`.

Each look raises an AeError if the tickets can't be read, as nothing may start blind.
"""

from __future__ import annotations

import threading
from typing import Any, Iterable

from ae import tickets
from ae.errors import AeError
from ae.rules import planning
from ae.service.known import tickets_of
from ae.service.store import Store

Row = dict[str, Any]

LONGEST_TITLE = 120
_making = threading.Lock()  # so that a press sent twice doesn't make the tickets twice


def look(store: Store, flow: str) -> bool:
    """Send the flow back if its tickets aren't as they were reviewed, or as the one who's planning them again was
    given them. Whether it went back."""
    kept, field = store.reviewed_of(flow), "reviewed"
    if not kept:
        kept, field = store.given_of(flow), "given"
    if not kept:
        return False
    now = _now(tickets_of(kept["project"]), kept["epic"], kept[field])
    found = planning.changed_since(kept[field], now, kept["epic"], kept["over"])
    return bool(found) and store.plan_again(flow, found)


def before_start(store: Store, flow: str) -> None:
    """For a press that would start something: it says so, instead."""
    if look(store, flow):
        raise AeError("The tickets changed, so the feature is planned again.", "Look at Build plan.")


def told(store: Store, flow: str) -> str:
    """What whoever plans the feature again is told of its tickets."""
    project = store.project_of(store.flow_row(flow)["conversation"])
    return store.replan_given(flow, _now(tickets_of(project)))


def wrong(store: Store, flow: str, reading: str, once: str) -> None:
    """The owner's press at Your check: what they marked "Not right" becomes tickets of this feature, and it goes back to
    Build plan for them."""
    with _making:
        found = store.wrong_at_check(flow, reading, once)
        if not found:
            return
        tracker, epic = tickets_of(found["project"]), found["epic"]
        # Those that a press which stopped halfway made already.
        there = {(one.title, one.text.strip(), one.parent): one.id for one in tracker.open_tickets()}
        why = []
        for item in found["items"]:
            title = f"Not right: {' '.join(item.split())}"[:LONGEST_TITLE]
            text = f"At your check, this wasn't right:\n\n{item}"
            number = there.get((title, text.strip(), epic)) or tracker.new(
                tickets.Draft(title, text, "bug", status="ready", parent=epic)).id
            why.append(f"You marked this “Not right”, and it's ticket {number}: {item}")
        store.plan_again(flow, why, press=once)


def leave_out(
    store: Store, works: Any, flow: str, ticket: str, words: str | None = None, said_in: str | None = None,
) -> None:
    """A ticket leaves a feature's build that's running: its work ends, and it's back in the backlog, not dropped. It's on
    the owner's press, or on their `words` in the talk of `said_in`. Asked again after the tracker failed, it finishes."""
    with _making:
        found = store.to_leave_out(flow, ticket, words, said_in)
        for task in found["works"]:
            works.drop(task, "You left it out of the build.")
        store.left_out_of_build(flow, ticket)  # first, so that no look takes the change of the ticket for one to plan again
        out_of_epic(tickets_of(found["project"]), found["epic"], ticket)
    works.unblocked()


def out_of_epic(tracker: tickets.Store, epic: str, ticket: str) -> None:
    """The tracker's part of leaving a ticket out of a build: out of its epic, ready again, and none of the others waits
    for it."""
    there = tracker.show(ticket)
    if there.parent == epic:
        tracker.edit(ticket, tickets.Changes(no_parent=True))
    if there.status in ("in progress", "in review"):
        tracker.set_status(ticket, "ready")
    for one in tracker.open_tickets():
        if one.parent == epic and ticket in one.blocked_by:
            tracker.edit(one.id, tickets.Changes(not_blocked_by=(ticket,)))


def _now(tracker: tickets.Store, epic: str = "", numbers: Iterable[str] | None = None) -> dict[str, Row]:
    """The open tickets by their numbers, as they're compared. With `numbers`, only those and the ones beneath the epic."""
    wanted = None if numbers is None else set(numbers)
    return {one.id: {**planning.as_ticket(one.title, one.text, one.touches.split(","), one.level, one.blocked_by),
                     "parent": one.parent}
            for one in tracker.open_tickets() if wanted is None or one.parent == epic or one.id in wanted}
