"""A walkthrough's tickets, on the owner's presses: "Make N tickets" from what they picked, and Undo.

The picks and what's signed off of them are records of `ae.service.store`, and `ae.service.fixing` makes their designs and
work. Where a project's tickets are on GitHub, what goes there is the text that the owner's page showed them.
"""

from __future__ import annotations

from typing import Callable

from ae import tickets
from ae.errors import AeError, MadeInPart
from ae.rules import fixing, planning
from ae.service.known import published, tickets_of
from ae.service.store import Store


def make_tickets(store: Store, flow: str, once: str, drop: Callable[[str], object], shown: str | None = None) -> None:
    """A ticket for each pick, in the order that F12a gives them by the files that they share. A pick that has one keeps
    it, so a press after a stop halfway makes the rest. One that's left out now loses its ticket, and `drop` stops what
    was to be made of it. `shown` is what the page said the tickets would say."""
    made_of = store.tickets_to_make(flow, once)
    if not made_of:
        return
    project, picks = made_of["project"], made_of["picks"]
    if published(project) and shown != fixing.pick_tickets_text(picks):
        raise AeError("The tickets have changed since this page showed them.", "Read them again, then press.")
    tracker = tickets_of(project)
    for one in made_of["left"]:
        for task in one["works"]:
            drop(task)
        _drop(tracker, one["ticket"], "The owner left it out of what they picked.")
        store.pick_ticketed(one["id"], "")
    # Those that have their tickets come first, so that one added since waits for them where they share a file.
    picks = sorted(picks, key=lambda one: not one["ticket"])
    items = [{"id": one["id"], "files": one["files"]} for one in picks]
    numbers = {one["id"]: one["ticket"] for one in picks if one["ticket"]}
    for item, one in zip(items, picks):
        if one["ticket"]:
            continue
        draft = tickets.Draft(
            **fixing.pick_ticket(one), status="ready",
            blocked_by=tuple(numbers[each] for each in planning.follows(items, item) if each in numbers))
        try:
            numbers[one["id"]] = tracker.new(draft).id
        except MadeInPart as error:  # it's there, so the next press mustn't make another
            store.pick_ticketed(one["id"], error.made)
            raise
        store.pick_ticketed(one["id"], numbers[one["id"]])
    store.flow_ticketed(flow, once)


def undo_tickets(store: Store, flow: str, once: str, drop: Callable[[str], object]) -> None:
    """Undo, while nothing is being built: the designers stop, the tickets are dropped, which keeps their text, and the
    flow is back at what was picked. `drop` stops a piece of work."""
    made_of = store.tickets_to_undo(flow, once)
    if not made_of:
        return
    tracker = tickets_of(made_of["project"])
    for task in made_of["works"]:
        drop(task)
    for one in made_of["picks"]:
        _drop(tracker, one["ticket"], "The owner undid the tickets that were made from their walkthrough.")
        store.pick_ticketed(one["id"], "")
    store.flow_unticketed(flow, once)


def _drop(tracker: tickets.Store, ticket: str, why: str) -> None:
    if tracker.show(ticket).status not in ("dropped", "done", "in progress"):
        tracker.drop(ticket, why)
