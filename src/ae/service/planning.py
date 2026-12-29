"""Makes a stream of a plan that the owner agreed to: its epic and new tickets, those from the backlog beneath it, and
sets it under way. Each thing once, also after ae was ended halfway or a second try. `ae.rules.planning` says what a plan is."""

from __future__ import annotations

import time
import traceback
from typing import Any, Callable

from ae import tickets
from ae.errors import AeError, MadeInPart
from ae.rules import backlog, decisions, planning, streams
from ae.service import streams as looking
from ae.service.store import Store

Row = dict[str, Any]

LONGEST_TITLE = 120  # letters of an epic's, from the outcome
LOOKS = 5  # for an epic that was made just now, which GitHub can take a moment to show
WAITS = 1.0  # seconds between those


def is_finished(one: Row) -> bool:
    """Whether there's nothing left to make for this answer to a plan."""
    return one["choices"] != [decisions.YES] or one["outcome"].get("made", {}).get("state") in (backlog.MADE, backlog.FAILED)


def start(store: Store, tracker: tickets.Store, decision: str, stopping: Callable[[], bool] = lambda: False) -> Row:
    """What's left of it. It notes how far it got on the decision, and why it couldn't go on."""
    one = store.decision(decision)
    if one["kind"] != decisions.PLAN or one["state"] != "answered" or one["choices"] != [decisions.YES]:
        raise AeError("The owner hasn't agreed to that.")
    before = one["outcome"].get("made", {})
    if before.get("state") == backlog.MADE:
        return one
    about, plan = one["about"], store.plan(one["about"]["plan"])
    epic = before.get("epic") or plan["content"]["epic"] or about["epic"]
    made, tried = dict(before.get("tickets", {})), before.get("trying", "")
    doing = ""  # what's being made new just now: "epic", or the id of a ticket in the plan

    def note(state: str, why: str = "", trying: str = "") -> None:
        store.outcome(decision, "made", {"state": state, "why": why, "epic": epic, "tickets": made, "trying": trying})

    try:
        if not epic:
            doing = "epic"
            note(backlog.GOING, trying=doing)
            epic = _epic(tracker, about, tried == doing)
            store.plan_made(plan["id"], epic=epic)
        known = {item["id"]: item["ticket"] for item in plan["content"]["tickets"] if item.get("ticket")}
        for item in about["tickets"]:
            if stopping():
                return store.decision(decision)  # the next start goes on from here
            id = item["id"]
            number = made.get(id) or item.get("ticket") or known.get(id)
            if not number:
                doing = id
                note(backlog.GOING, trying=doing)
                number = _new(tracker, epic, item, tried == id)
            made[id] = number
            store.plan_made(plan["id"], tickets={id: number})
            note(backlog.GOING)
            _into(tracker, epic, number)
        _write(tracker, epic, about)
        _under_way(store, tracker, one, plan["id"], epic, stopping)
        note(backlog.MADE)
    except AeError as error:
        if isinstance(error, MadeInPart):  # it's there, so a second try doesn't make it again
            if doing == "epic":
                epic = error.made
                store.plan_made(plan["id"], epic=epic)
            else:
                made[doing] = error.made
                store.plan_made(plan["id"], tickets={doing: error.made})
        note(backlog.FAILED, f"{error} {error.next_step}".strip())
    except Exception as error:
        traceback.print_exc()
        note(backlog.FAILED, f"Something went wrong in ae: {error}")
    return store.decision(decision)


def _title(outcome: str) -> str:
    title = outcome.rstrip(".")
    return title if len(title) <= LONGEST_TITLE else f"{title[:LONGEST_TITLE].rsplit(' ', 1)[0]}…"


def _epic(tracker: tickets.Store, about: Row, tried: bool) -> str:
    title, text = _title(about["outcome"]), planning.epic_text("", about)
    if tried:  # it may have been made just before ae was ended
        for one in tracker.open_tickets():
            if (one.type, one.title, one.text.strip()) == (streams.EPIC, title, text):
                return one.id
    return tracker.new(tickets.Draft(title, text, streams.EPIC, status="in progress")).id


def _new(tracker: tickets.Store, epic: str, item: Row, tried: bool) -> str:
    if tried:
        for one in tracker.open_tickets():
            if (one.title, one.text.strip()) == (item["title"], item["text"]) and one.parent in (epic, ""):
                return one.id
    return tracker.new(tickets.Draft(item["title"], item["text"], item["type"], status="ready", parent=epic)).id


def _into(tracker: tickets.Store, epic: str, number: str) -> None:
    """A ticket that's there goes beneath the epic, and is ready to be built."""
    ticket = tracker.show(number)
    if ticket.status == "dropped":
        return
    if ticket.parent != epic:
        if ticket.parent:
            other = tracker.glance(ticket.parent)
            if other.type == streams.EPIC and other.status not in streams.OVER:
                raise AeError(f"Ticket {number} is in another stream by now: {other.title}.", "A ticket is in one stream at a time.")
            tracker.edit(number, tickets.Changes(no_parent=True))
        tracker.link(number, epic)
    if ticket.status in ("idea", "needs decision", "later"):
        tracker.set_status(number, "ready")


def _write(tracker: tickets.Store, epic: str, about: Row) -> None:
    now = tracker.show(epic)
    text = planning.epic_text(now.text, about)
    if text != now.text.strip():
        tracker.edit(epic, tickets.Changes(text=text))
    if now.status != "in progress":
        tracker.set_status(epic, "in progress")


def _under_way(store: Store, tracker: tickets.Store, one: Row, plan: str, epic: str, stopping: Callable[[], bool]) -> None:
    project = one["project"]
    for again in range(LOOKS):
        why = looking.look(store, project, tracker, stopping)
        stream = store.stream_of(project, epic)
        if stream:
            break
        if stopping() or again == LOOKS - 1:
            raise AeError(f"ae made the epic {epic}, and doesn't see it yet. {why}".strip(), "Try again in a moment.")
        time.sleep(WAITS)
    phases = [phase for phase in streams.PHASES if phase in (*stream["phases"], streams.PLAN, streams.BUILD)]
    store.change_stream(stream["id"], state=streams.UNDER_WAY, phases=phases, phase=streams.BUILD)
    store.plan_made(plan, stream=stream["id"])
    talk = next(each for each in store.state()["conversations"] if each["id"] == one["conversation"])
    if not talk["stream"]:
        store.tie(talk["id"], stream["id"])
