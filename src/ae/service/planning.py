"""Makes a stream of a plan that the owner agreed to: its epic and new tickets, those from the backlog beneath it, and
sets it under way. Each thing once, also after ae was ended halfway or a second try. `ae.rules.planning` says what a plan is."""

from __future__ import annotations

import time
import traceback
from typing import Any, Callable, Iterable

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
    made = dict(before.get("tickets", {}))
    # What may be there without ae knowing: "epic", or the id of a ticket in the plan. It stays noted until its number is,
    # also after a failure, as an answer from GitHub can get lost after it made something.
    trying = before.get("trying", "")

    def note(state: str, why: str = "") -> None:
        store.outcome(decision, "made", {"state": state, "why": why, "epic": epic, "tickets": made, "trying": trying})

    stream = epic and store.stream_of(one["project"], epic)
    try:
        if why := planning.why_not_start_plain(about, bool(stream) and stream["state"] in (streams.UNDER_WAY, streams.PAUSED)):
            raise AeError(why)
        if not epic:
            tried, trying = trying == "epic", "epic"
            note(backlog.GOING)
            epic = _epic(tracker, about, tried)
            store.plan_made(plan["id"], epic=epic)
        if trying == "epic":
            trying = ""
        now = {item["id"]: item for item in plan["content"]["tickets"]}
        again = bool(about.get("again"))  # a feature's plan that was made again, for the tickets that are there too
        if again:
            _unlink(tracker, about["tickets"], made)
        for item in about["tickets"]:
            touches, blockers = _order(about["tickets"], item, made)
            if stopping():
                return store.decision(decision)  # the next start goes on from here
            id = item["id"]
            if id not in now:  # taken out of the plan since, such as one that couldn't be made
                continue
            number, fresh = made.get(id) or item.get("ticket") or now[id].get("ticket"), False
            if not number:
                tried, trying = trying == id, id
                note(backlog.GOING)
                kind = {name: now[id][name] for name in ("text", "type") if name in now[id]}  # as corrected, after a failure
                level = item.get("level") if about.get("flow") else None  # a feature's plan says how careful to be
                number, fresh = _new(tracker, epic, {**item, **kind, "level": level}, tried, touches, blockers)
            if trying == id:
                trying = ""
            made[id] = number
            store.plan_made(plan["id"], tickets={id: number})
            note(backlog.GOING)
            if not fresh:  # one that was made just now is as it should be, and GitHub may not show it yet
                if again:
                    if tracker.show(number).status in streams.OVER:
                        continue  # it stays as it was built
                    _as_planned(tracker, number, item)
                _into(tracker, epic, number)
                _put_in_order(tracker, number, touches, blockers)
                if about.get("flow") and item.get("text_said") and (said := tracker.show(number)).text.strip() != item["text"]:
                    if said.text.strip():
                        tracker.comment(number, f"What it said before the owner changed it:\n\n{said.text.strip()}")
                    tracker.edit(number, tickets.Changes(text=item["text"]))
                level = item.get("level") or tickets.EVERYDAY  # only ever raised, unless the owner set it
                if about.get("flow") and (level == tickets.RISKY or item.get("level_said")) and tracker.show(number).level != level:
                    tracker.edit(number, tickets.Changes(
                        level=level, why="The build plan marked it risky." if level == tickets.RISKY else ""))
        _write(tracker, epic, about, store.plan_wrote(plan["id"]))
        if not _under_way(store, tracker, one, plan["id"], epic, made.values(), stopping):
            return store.decision(decision)
        note(backlog.MADE)
    except AeError as error:
        if isinstance(error, MadeInPart) and trying:  # it's there, so a second try doesn't make it again
            if trying == "epic":
                epic = error.made
                store.plan_made(plan["id"], epic=epic)
            else:
                made[trying] = error.made
                store.plan_made(plan["id"], tickets={trying: error.made})
            trying = ""
        note(backlog.FAILED, f"{error} {error.next_step}".strip())
    except Exception as error:
        traceback.print_exc()
        note(backlog.FAILED, f"Something went wrong in ae: {error}")
    return store.decision(decision)


def _unlink(tracker: tickets.Store, every: list[Row], made: dict[str, str]) -> None:
    """Before a plan that's made again is put in order, what its tickets waited for among themselves and don't now."""
    numbers = {one["id"]: number for one in every if (number := made.get(one["id"]) or one.get("ticket"))}
    for item in every:
        if not (number := numbers.get(item["id"])):
            continue
        ticket = tracker.show(number)
        wanted = {numbers.get(id) for id in planning.follows(every, item)}
        gone = tuple(one for one in ticket.blocked_by if one in set(numbers.values()) - wanted)
        if gone and ticket.status not in streams.OVER:
            tracker.edit(number, tickets.Changes(not_blocked_by=gone))


def _as_planned(tracker: tickets.Store, number: str, item: Row) -> None:
    """A ticket that's there says what the reviewed plan says of it. What it said before is kept in a comment."""
    ticket = tracker.show(number)
    level = item.get("level") or tickets.EVERYDAY
    wanted = planning.as_ticket(item["title"], item["text"], item.get("files", ()), level, ())
    has = planning.as_ticket(ticket.title, ticket.text, ticket.touches.split(","), ticket.level, ())
    changes: dict[str, str] = {}
    if wanted["title"] != has["title"]:
        changes["title"] = item["title"]
    if wanted["text"] != has["text"]:
        if has["text"]:
            tracker.comment(number, f"What it said before the plan was made again:\n\n{ticket.text.strip()}")
        changes["text"] = item["text"]
    if wanted["files"] != has["files"]:
        changes["touches"] = planning.touches(item)
    if wanted["level"] != has["level"]:
        changes.update(level=level, why="The build plan marked it risky." if level == tickets.RISKY else "")
    if changes:
        tracker.edit(number, tickets.Changes(**changes))


def add(store: Store, tracker: tickets.Store, plan: str) -> list[Row]:
    """Make the tickets that are ae's to add to a stream without asking the owner, and put each on record."""
    its = store.plan(plan)
    done = []
    every = its["content"]["tickets"]
    numbers = {one["id"]: one["ticket"] for one in every if one.get("ticket")}
    for item in store.ae_adds(plan):
        number, fresh = item.get("ticket"), False
        touches, blockers = _order(every, item, numbers)
        if not number:  # one that was made just before ae was ended, or before an answer got lost, is found again
            number, fresh = _new(tracker, its["content"]["epic"], item, True, touches, blockers)
        if not fresh:
            _into(tracker, its["content"]["epic"], number)
            _put_in_order(tracker, number, touches, blockers)
        numbers[item["id"]] = number
        store.plan_made(plan, tickets={item["id"]: number}, own=item["id"])
        # Undo drops the ticket, so it's only for one that was made just now. One that was there before is the owner's,
        # and it isn't known where in the backlog it was.
        back = (f"ae takes ticket {number} out of the plan and drops it, while no work has begun on it." if fresh
                else f"Talk about it. Ticket {number} was in the tracker before, so ae won't drop it.")
        store.record_decided(its["conversation"], f"Added ticket {number} to the stream: {item['title']}",
                             item.get("why") or "The lead added it while the stream ran.", back, its["stream"],
                             number if fresh else "", "The stream has one ticket more.")
        done.append({**item, "ticket": number})
    if done:
        looking.look(store, its["project"], tracker)
    return done


def undo(store: Store, tracker: tickets.Store, decided: str) -> Row:
    """The owner had what was decided without them undone. ae does that itself, for a ticket that it added: it takes it
    out of the plan and drops it. It's noted as undone only once that's so. Dropping keeps the ticket and its text."""
    its = store.decided(decided)
    if its["how"]:
        return its
    number = its["ticket"]
    ticket = number and tracker.show(number)
    if ticket and ticket.status != "dropped":
        epic = its["stream"] and store.stream(its["stream"])["epic"]
        if ticket.status in ("in progress", "done"):
            raise AeError(f"Work on ticket {number} has begun, so ae can't undo that.", "Talk about it instead.")
        if ticket.parent and ticket.parent != epic:
            raise AeError(f"Ticket {number} isn't in that stream any more, so ae leaves it.", "Talk about it instead.")
    store.take_out(decided)
    if ticket.status != "dropped":
        tracker.drop(number, "The owner undid its being added to the stream.")
    return store.undone(decided)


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


def _order(every: list[Row], item: Row, numbers: dict[str, str]) -> tuple[str, tuple[str, ...]]:
    """What the plan says of this ticket's order: what it touches, and the numbers of those that it waits for."""
    return planning.touches(item), tuple(numbers[id] for id in planning.follows(every, item) if id in numbers)


def _put_in_order(tracker: tickets.Store, number: str, touches: str, blockers: tuple[str, ...]) -> None:
    """For a ticket that was there already. A new one is made with both."""
    if not touches and not blockers:
        return
    ticket = tracker.show(number)
    if ticket.status == "dropped":
        return
    if touches and ticket.touches != touches:
        tracker.edit(number, tickets.Changes(touches=touches))
    # A link from before may go the other way, and then neither would ever start.
    added = tuple(one for one in blockers if one not in ticket.blocked_by and number not in tracker.show(one).blocked_by)
    if added:
        tracker.link(number, blocked_by=added)


def _new(tracker: tickets.Store, epic: str, item: Row, tried: bool, touches: str, blockers: tuple[str, ...]) -> tuple[str, bool]:
    """Its number, and whether it was made just now."""
    if tried:
        for one in tracker.open_tickets():
            if (one.title, one.text.strip()) == (item["title"], item["text"]) and one.parent in (epic, ""):
                return one.id, False
    level = item.get("level") or tickets.EVERYDAY
    return tracker.new(tickets.Draft(item["title"], item["text"], item["type"], status="ready", parent=epic,
                                     touches=touches, blocked_by=blockers, level=level,
                                     why="The build plan marked it risky." if level == tickets.RISKY else "")).id, True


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


def _write(tracker: tickets.Store, epic: str, about: Row, wrote: set[str]) -> None:
    now = tracker.show(epic)
    text = planning.epic_text(now.text, _joining(now.text, about), wrote)
    if text != now.text.strip():
        tracker.edit(epic, tickets.Changes(text=text))
    if now.status != "in progress":
        tracker.set_status(epic, "in progress")


def _joining(text: str, about: Row) -> Row:
    """A feature that was started in a stream is built beneath it, and the stream's outcome stays as it is."""
    kept = about.get("joined") and streams.outcome(text)
    return {**about, "outcome": kept} if kept else about


def write_agreed(store: Store, tracker: tickets.Store, plan: str) -> None:
    """What's agreed is the epic's. So once there's one, what they decide later goes there too."""
    its = store.plan(plan)
    yes = its["stream"] and store.plan_yes(plan)
    if not yes:
        return
    epic = its["content"]["epic"]
    now = tracker.show(epic)
    about = {"outcome": yes["about"]["outcome"], "agreed": its["content"]["agreed"]}  # another outcome takes another yes
    text = planning.epic_text(now.text, _joining(now.text, {**about, "joined": yes["about"].get("joined")}), store.plan_wrote(plan))
    if text != now.text.strip():
        tracker.edit(epic, tickets.Changes(text=text))


def _under_way(store: Store, tracker: tickets.Store, one: Row, plan: str, epic: str, made: Iterable[str],
               stopping: Callable[[], bool]) -> bool:
    """False if ae is stopping, and the next start goes on with it."""
    project = one["project"]
    for again in range(LOOKS):
        why = looking.look(store, project, tracker, stopping)
        stream = store.stream_of(project, epic)
        if stream:
            break
        if stopping():
            return False
        if again == LOOKS - 1:
            raise AeError(f"ae made the epic {epic}, and doesn't see it yet. {why}".strip(), "Try again in a moment.")
        time.sleep(WAITS)
    phases = [phase for phase in streams.PHASES if phase in (*stream["phases"], streams.PLAN, streams.BUILD)]
    state = streams.PAUSED if stream["state"] == streams.PAUSED else streams.UNDER_WAY  # only Continue ends a pause
    store.had_when_agreed(stream["id"], made)  # only the first time: what comes in after is added
    store.change_stream(stream["id"], state=state, phases=phases, phase=streams.BUILD)
    store.plan_made(plan, stream=stream["id"])
    store.take_as_its_chat(one["conversation"], stream["id"])
    return True
