"""Changes to tickets: what exactly each one does, and which of them a yes covers.

A lead proposes a named set. From each proposal `plan` makes what the owner sees and the steps that
ae would take, both from the same thing. So what's shown is what's done, however the lead puts it.

A ticket is a dictionary here, with the fields of `ae.tickets.Ticket`.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

from ae.errors import AeError
from ae.rules import designs

Row = dict[str, Any]
Tickets = Mapping[str, Mapping[str, Any]]

ADD, EDIT, DROP, JOIN, SPLIT = KINDS = ("add", "edit", "drop", "join", "split")
CLOSED = ("done", "dropped")
FIELDS = ("title", "text", "type", "priority", "status", "touches")
LINKS = ("parent", "blocked_by")
PRIORITIES = ("low", "medium", "high")  # from low to high
NUMBERS = {2: "two", 3: "three", 4: "four", 5: "five"}

# How far one is. One that's not begun has none.
GOING, MADE, FAILED = "going", "made", "failed"


def plan_all(proposed: Sequence[Mapping[str, Any]], tickets: Tickets, allowed: Mapping[str, Sequence[str]]) -> list[Row]:
    """Each with an id of its own. `allowed` is what a type, priority or status may be."""
    if not proposed:
        raise AeError("There's no change in that.")
    rows = [{"id": str(number), **plan(one, tickets, allowed)} for number, one in enumerate(proposed, 1)]
    touched: set[tuple[str, str]] = set()
    for row in rows:
        for ticket, fields in row["saw"].items():
            for field in fields:
                if (ticket, field) in touched:
                    raise AeError(f"Two of these change the {field} of ticket {ticket}.", "Make them one change.")
                touched.add((ticket, field))
    return rows


def plan(change: Mapping[str, Any], tickets: Tickets, allowed: Mapping[str, Sequence[str]]) -> Row:
    """One change: `what` it's called, what's there `now`, what's there `then`, and the `steps`.

    `saw` is what the owner's yes is based on. If that's different by then, it isn't made.
    """
    kind, why = change.get("kind"), str(change.get("why") or "").strip()
    if kind not in KINDS:
        raise AeError(f"A change is one of: {', '.join(KINDS)}.")
    if not why:
        raise AeError("Each change needs a why, for the owner.")
    made = {ADD: _add, EDIT: _edit, DROP: _drop, JOIN: _join, SPLIT: _split}[kind](change, tickets, allowed, why)
    return {"kind": kind, "why": why, "saw": {}, **made}


def covered(rows: Iterable[Row], choices: Iterable[str] | None) -> list[Row]:
    """The changes the owner said yes to: those they ticked, and no other."""
    chosen = set(choices or ())
    return [row for row in rows if row["id"] in chosen]


def to_make(rows: Iterable[Row], choices: Iterable[str] | None, outcome: Mapping[str, Row]) -> list[Row]:
    """What's left of them."""
    return [row for row in covered(rows, choices) if outcome.get(row["id"], {}).get("state") != MADE]


def may_be_for_designs(row: Row) -> bool:
    """Whether a ticket that this makes is for designs, or can turn out to be: what it's split from can have some."""
    return row["kind"] == SPLIT or row.get("designs") not in (None, designs.NONE)


def may_have_made(row: Row, how: Mapping[str, Any]) -> bool:
    """Whether the tracker can have a new ticket of this that ae has no number of: it was asked for one, and hasn't said."""
    at, steps = how.get("step"), row.get("steps") or []
    return at is not None and how["state"] != MADE and at < len(steps) and steps[at]["do"] == "new" and (
        len(how.get("made") or ()) <= sum(one["do"] == "new" for one in steps[:at]))


def made_before(rows: Iterable[Row], earlier: Iterable[Mapping[str, Any]]) -> str:
    """What of this an earlier set made already, or still makes: a new ticket of that title, or the same comment. Empty if
    nothing. `earlier` are those that the same message of the owner's was the yes to, so nothing is meant twice."""
    before: dict[tuple[str, ...], str] = {}
    for one in earlier:
        for row in covered(one["about"]["changes"], one["choices"]):
            how = one["outcome"].get(row["id"], {})
            if how.get("state") != FAILED:
                before.update({new: ", ".join(how.get("made") or ()) for new in _new_in(row)})
    for row in rows:
        for new in _new_in(row):
            if new in before:
                made = f", as {before[new]}" if before[new] else ""
                return f"“{new[-1]}” was made already on that message{made}. Leave it out."
    return ""


def chosen_since(rows: Iterable[Row], pressed: Iterable[Mapping[str, Any]]) -> str:
    """Why these can't be made on a message of the owner's. `pressed` are the sets that they answered with a press after
    they wrote it: what they ticked there is made already, and what they left out they didn't want."""
    rows = list(rows)
    both = [row for row in rows if any(in_both([row], one["about"]["changes"]) for one in pressed)]
    if not both:
        return ""
    return (f"The owner chose about {_named(both)} with a press after they wrote that, so what they chose counts. Look with `tickets` "
            "what's there, and leave those out. If they should be made all the same, ask them.")


def left_open(rows: Iterable[Row], replaced: Iterable[Mapping[str, Any]]) -> str:
    """What was in the open sets that these took the place of, and isn't in these. Empty if nothing."""
    rows = list(rows)
    rest = [row for one in replaced for row in one["about"]["changes"] if not in_both([row], rows)]
    return _named(rest) if rest else ""


def _named(rows: Iterable[Row]) -> str:
    return ", ".join(f"“{row['what']}: {row['title']}”" for row in rows)


def in_both(rows: Iterable[Row], others: Iterable[Row]) -> bool:
    """Whether two sets are partly for the same: a new ticket of the same title, or a change to the same one."""
    first, second = ({step["draft"]["title"] if step["do"] == "new" else (step["ticket"],) for row in each for step in row["steps"]}
                     for each in (rows, others))
    return bool(first & second)


def _new_in(row: Row) -> list[tuple[str, ...]]:
    """What would be there twice if it was done twice."""
    return [("new", step["draft"]["title"]) if step["do"] == "new" else ("comment", step["ticket"], step["text"])
            for step in row["steps"] if step["do"] in ("new", "comment")]


def changed_since(row: Row, tickets: Tickets) -> str:
    """Why it can't be made any more as the owner saw it. Empty if it can."""
    for id, saw in row["saw"].items():
        now = tickets.get(id)
        if now is None:
            return f"Ticket {id} isn't there any more. Nothing was changed."
        different = [field for field, value in saw.items() if _plain(now[field]) != value]
        if different:
            return f"Ticket {id} has changed since you were asked: its {' and '.join(different)}. Nothing was changed."
    return ""


def is_there(step: Row, ticket: Mapping[str, Any] | None, open_tickets: Iterable[Mapping[str, Any]]) -> str:
    """Whether a step that may have been made was. Doing the other kinds twice does no harm."""
    if step["do"] == "new":
        draft = step["draft"]
        for one in open_tickets:
            if one["title"] == draft["title"] and one["text"].strip() == draft["text"].strip():
                return one["id"]
    if step["do"] == "drop" and ticket:
        return ticket["id"] if ticket["status"] == "dropped" else ""
    if step["do"] == "comment" and ticket:
        return ticket["id"] if step["text"].strip() in (one.strip() for one in ticket["comments"]) else ""
    return ""


def _add(change, tickets, allowed, why) -> Row:
    draft = _draft(change, tickets, allowed)
    return {"what": "Add a ticket", "title": draft["title"], "now": "Not there.", "then": _described(draft),
            "steps": [{"do": "new", "draft": draft}]}


def _edit(change, tickets, allowed, why) -> Row:
    ticket = _ticket(change.get("ticket"), tickets)
    fields = _fields(change, allowed)
    comment = str(change.get("comment") or "").strip()
    id, now, then, steps = ticket["id"], [], [], []
    saw = {field: _plain(ticket[field]) for field in fields}
    fields = {field: value for field, value in fields.items() if value != saw[field]}
    for field, value in fields.items():
        now.append(f"{field.capitalize()}: {saw[field] or 'none'}")
        then.append(f"{field.capitalize()}: {value or 'none'}")
    edits = {field: value for field, value in fields.items() if field != "status"}
    edit = {"do": "edit", "ticket": id, "set": edits, "no_parent": False, "not_blocked_by": []}
    link = {"do": "link", "ticket": id, "parent": "", "blocked_by": []}
    if "parent" in change and change["parent"] != ticket["parent"]:
        parent = _known(change["parent"], tickets)
        saw["parent"] = ticket["parent"]
        now.append(f"Part of: {ticket['parent'] or 'nothing'}")
        then.append(f"Part of: {parent or 'nothing'}")
        edit["no_parent"], link["parent"] = not parent, parent
    if "blocked_by" in change:
        wanted = [_known(one, tickets) for one in change["blocked_by"] or ()]
        waits = list(ticket["blocked_by"])
        if set(wanted) != set(waits):
            saw["blocked_by"] = _plain(waits)
            now.append(f"Waits for: {', '.join(waits) or 'nothing'}")
            then.append(f"Waits for: {', '.join(wanted) or 'nothing'}")
            edit["not_blocked_by"] = [one for one in waits if one not in wanted]
            link["blocked_by"] = [one for one in wanted if one not in waits]
    if id in (link["parent"], *link["blocked_by"]):
        raise AeError(f"Ticket {id} can't be linked to itself.")
    if edits or edit["no_parent"] or edit["not_blocked_by"]:
        steps.append(edit)
    if link["parent"] or link["blocked_by"]:
        steps.append(link)
    if comment:
        steps.append({"do": "comment", "ticket": id, "text": comment})
        then.append(f"A comment: {comment}")
    if "status" in fields:
        steps.append({"do": "status", "ticket": id, "status": fields["status"]})
    fewer = bool(edit["not_blocked_by"] or edit["no_parent"] or link["parent"] and ticket["parent"])
    if not steps:
        raise AeError(f"That leaves ticket {id} as it is.")
    saw = {field: value for field, value in saw.items() if field in fields or field in LINKS}
    return {"what": _edit_named(ticket, fields, fewer, bool(comment or link["parent"] or link["blocked_by"])), "title": ticket["title"],
            "now": "\n".join(now) or "Without that comment.", "then": "\n".join(then), "steps": steps, "saw": {id: saw}}


def _edit_named(ticket: Mapping[str, Any], fields: Mapping[str, str], fewer: bool, more: bool) -> str:
    """All that it does, as the owner may not open the exact change."""
    was, to, does = ticket["priority"], fields.get("priority"), []
    if "text" in fields or "title" in fields:
        does.append("rewrite {}")
    if to and was in PRIORITIES and to in PRIORITIES:
        does.append(f"{'raise' if PRIORITIES.index(to) > PRIORITIES.index(was) else 'lower'} {{}} to {to}")
    elif to or "type" in fields or "touches" in fields:
        does.append("change {}")
    if fewer:
        does.append("change what {} belongs to or waits for")
    elif more:
        does.append("add to {}")
    if "status" in fields:
        does.append(f"set {{}} to {fields['status']}")
    first, *others = [one.format(ticket["id"] if not number else "it") for number, one in enumerate(does)]
    return ", and ".join([first[0].upper() + first[1:], *others])


def _drop(change, tickets, allowed, why) -> Row:
    ticket = _ticket(change.get("ticket"), tickets)
    return {"what": f"Close {ticket['id']} as dropped", "title": ticket["title"], "now": _state(ticket),
            "then": "Closed as dropped, so not delivered. A comment on it says why."
            + _who_waits(ticket["id"], tickets),
            "steps": [_dropping(ticket["id"], why)], "saw": _whole(ticket)}


def _join(change, tickets, allowed, why) -> Row:
    ticket, into = _ticket(change.get("ticket"), tickets), _ticket(change.get("into"), tickets)
    if ticket["id"] == into["id"]:
        raise AeError(f"Ticket {ticket['id']} can't be joined into itself.")
    steps, saw, now, then = [], _whole(ticket), [f"{ticket['id']}: {_state(ticket)}"], []
    text = str(change.get("text") or "").strip()
    if text and text != into["text"].strip():
        steps.append({"do": "edit", "ticket": into["id"], "set": {"text": text}, "no_parent": False,
                      "not_blocked_by": []})
        saw[into["id"]] = {"text": _plain(into["text"])}
        now.append(f"{into['id']}: {into['text'].strip() or 'no text'}")
        then.append(f"{into['id']}: {text}")
    else:
        now.append(f"{into['id']}: {_state(into)}")
        then.append(f"{into['id']} stays as it is.")
    then.append(f"{ticket['id']}: closed as part of {into['id']}, with a comment that says so and why."
                + _who_waits(ticket["id"], tickets))
    steps.append(_dropping(ticket["id"], f"it's part of {into['id']} now. {why}", into["id"]))
    return {"what": f"Join {ticket['id']} into {into['id']}", "title": ticket["title"],
            "now": "\n".join(now), "then": "\n".join(then), "steps": steps, "saw": saw, "of": ticket["id"], "into": into["id"]}


def _split(change, tickets, allowed, why) -> Row:
    """The ticket keeps the first part, and the others are new."""
    ticket = _ticket(change.get("ticket"), tickets)
    parts = [one for one in change.get("parts") or () if isinstance(one, Mapping)]
    if not parts:
        raise AeError("A split needs its other parts, each a ticket.")
    drafts = [_draft(one, tickets, allowed) for one in parts]
    first = _edit({**change, "comment": ""}, tickets, allowed, why)
    number = NUMBERS.get(len(drafts) + 1, str(len(drafts) + 1))
    status = [f", and set it to {step['status']}" for step in first["steps"] if step["do"] == "status"]
    return {"what": "".join([f"Split {ticket['id']} in {number}", *status]), "title": ticket["title"],
            "now": first["now"], "then": "\n".join([first["then"], *(f"New: {_described(one)}" for one in drafts)]),
            # The new ones first, so that nothing's lost if it stops halfway.
            "steps": [*({"do": "new", "draft": one} for one in drafts), *first["steps"]], "saw": first["saw"], "of": ticket["id"]}


def _dropping(id: str, reason: str, *replaced_by: str) -> Row:
    return {"do": "drop", "ticket": id, "reason": reason, "replaced_by": list(replaced_by)}


def _who_waits(id: str, tickets: Tickets) -> str:
    waiting = [one["id"] for one in tickets.values() if id in one["blocked_by"] and one["status"] not in CLOSED]
    if not waiting:
        return ""
    return f" {' and '.join(waiting)} {'waits' if len(waiting) == 1 else 'wait'} for it, and will look free to start."


def _draft(change: Mapping[str, Any], tickets: Tickets, allowed) -> Row:
    fields = _fields(change, allowed)
    if not fields.get("title"):
        raise AeError("A new ticket needs a title.")
    usual = {"text": "", "type": "feature", "priority": "medium", "status": "idea", "touches": ""}
    return {**usual, **fields, "parent": _known(change.get("parent"), tickets),
            "blocked_by": [_known(one, tickets) for one in change.get("blocked_by") or ()]}


def _described(draft: Row) -> str:
    more = [f"part of {draft['parent']}"] if draft["parent"] else []
    more += [f"waits for {', '.join(draft['blocked_by'])}"] if draft["blocked_by"] else []
    more += [f"touches {draft['touches']}"] if draft["touches"] else []
    about = ", ".join([draft["type"], draft["priority"], draft["status"], *more])
    return "\n".join(filter(None, [f"{draft['title']} ({about})", draft["text"]]))


def _fields(change: Mapping[str, Any], allowed: Mapping[str, Sequence[str]]) -> dict[str, str]:
    found = {}
    for field in FIELDS:
        if change.get(field) is None:
            continue
        value = str(change[field]).strip()
        if field in allowed and value not in allowed[field]:
            raise AeError(f"{value!r} isn't a ticket {field}.", f"Choose from: {', '.join(allowed[field])}.")
        if field in ("title", "touches") and len(value.splitlines()) > 1:
            raise AeError(f"A ticket's {field} is one line.")
        if field == "title" and not value:
            raise AeError("A ticket needs a title.")
        found[field] = value
    return found


def _ticket(id: Any, tickets: Tickets) -> Mapping[str, Any]:
    found = tickets.get(str(id or "").strip().lstrip("#"))
    if found is None:
        raise AeError(f"There's no ticket {id}." if id else "Say which ticket.")
    if found["status"] in CLOSED:
        raise AeError(f"Ticket {found['id']} is closed already.")
    return found


def _known(id: Any, tickets: Tickets) -> str:
    id = str(id or "").strip().lstrip("#")
    if id and id not in tickets:
        raise AeError(f"There's no ticket {id}.")
    return id


def _state(ticket: Mapping[str, Any]) -> str:
    return ", ".join(filter(None, [ticket["status"], ticket["priority"]])).capitalize() + "."


def _whole(ticket: Mapping[str, Any]) -> dict[str, dict[str, str]]:
    return {ticket["id"]: {field: _plain(ticket[field]) for field in ("title", "text", "status")}}


def _plain(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ", ".join(value)
