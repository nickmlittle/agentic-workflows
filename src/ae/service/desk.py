"""What a lead can do in ae itself: look things up, ask the owner, and propose ticket changes.

These run in the service. So a lead never has the page's key, or a way to answer for the owner.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Mapping

from ae import settings, tickets
from ae.errors import AeError
from ae.rules import backlog, decisions, lead
from ae.sessions import Tool
from ae.service.store import Store

Row = dict[str, Any]
Given = Mapping[str, Any]

LONGEST = 20_000  # letters told at once
MOST_FOUND = 20
STATUSES = tuple(one for one in tickets.STATUSES if one != "dropped")  # which has a kind of its own

TEXT = {"type": "string"}
FIELDS = {
    "title": TEXT,
    "text": {"type": "string", "description": "The whole text, as it should be"},
    "type": {"type": "string", "enum": list(tickets.TYPES)},
    "priority": {"type": "string", "enum": list(tickets.PRIORITIES)},
    "status": {"type": "string", "enum": list(STATUSES),
               "description": "done is only for what has really been delivered. To drop one, use drop"},
    "touches": {"type": "string", "description": "What part of the project, on one line"},
    "parent": {"type": "string", "description": "The epic it's part of. Empty for none"},
    "blocked_by": {"type": "array", "items": TEXT, "description": "All the tickets it waits for"},
}


def tickets_of(project: Row) -> tickets.Store:
    """A project that was made on the page has its tickets in files, under its own id."""
    name = project["settings"] or project["id"]
    chosen = settings.load_project(name) if project["settings"] else None
    return tickets.open_store(name, chosen or settings.ProjectSettings())


def as_row(ticket: tickets.Ticket) -> Row:
    return {**asdict(ticket), "comments": tuple(one.text for one in ticket.comments)}


class Desk:
    def __init__(self, store: Store, project: Row, conversation: str) -> None:
        self._store, self._project, self._conversation = store, project, conversation

    def tools(self) -> tuple[Tool, ...]:
        return (
            Tool("look_up", "Search what ae has on record: decisions and messages with all of these words. Or give "
                 "the id of one decision to read it whole. With neither, every decision.",
                 _object({"words": TEXT, "decision": TEXT}), self._look_up, "records", "words"),
            Tool("tickets", "The open tickets, one line each. Or give one's id to read it whole, with its comments.",
                 _object({"ticket": TEXT}), self._tickets, "tickets", "ticket"),
            Tool("ask_owner", "Ask the owner something that only they can decide. The answer comes later, as a "
                 "message from ae.", _object({
                     "question": TEXT,
                     "options": {"type": "array", "items": _object(
                         {"label": TEXT, "detail": {"type": "string", "description": "What it means"}}, "label")},
                     "many": {"type": "boolean", "description": "Whether they can take several"},
                     "pick": {"type": "string", "description": "The label of the one you'd take"},
                     "pick_why": {"type": "string", "description": "Why you'd take it"},
                     "replaces": {"type": "string", "description": "The id of a decision that counts now, which this "
                                  "would replace. The owner can also keep that one"},
                     "replaces_why": {"type": "string", "description": "Why it should be replaced"},
                 }, "question"), self._ask, "asks", "question"),
            Tool("write_down", "Keep something that the owner agreed to in this conversation, without being asked. "
                 "It can't answer an open question or replace a decision: use ask_owner for that.", _object({
                     "what": {"type": "string", "description": "What was agreed, in one sentence"},
                     "quote": {"type": "string", "description": "The owner's own words for it, exactly"},
                 }, "what", "quote"), self._write_down, "writes", "what"),
            Tool("propose_tickets", "Propose changes to the tickets, as one named set. The owner ticks which to "
                 "make. A set of yours that's still open is withdrawn, so put everything in this one.", _object({
                     "name": {"type": "string", "description": "What the set is for, in a few words"},
                     "why": TEXT,
                     "changes": {"type": "array", "items": _object({
                         "kind": {"type": "string", "enum": list(backlog.KINDS), "description":
                                  "add: a new ticket. edit: change one, giving only what changes. drop: close one "
                                  "that won't be done. join: close `ticket` as part of `into`. split: make `ticket` "
                                  "smaller and add `parts`"},
                         "why": {"type": "string", "description": "For the owner, in one sentence"},
                         "ticket": TEXT, "into": TEXT, "comment": {"type": "string", "description": "For edit"},
                         "parts": {"type": "array", "items": _object(FIELDS, "title")},
                         **FIELDS,
                     }, "kind", "why")},
                 }, "name", "changes"), self._propose, "proposes", "name"),
        )

    def _look_up(self, given: Given) -> str:
        made = self._store.decisions(self._project["id"])
        how = decisions.standing(made)
        if given.get("decision"):
            one = self._found(given["decision"], made)
            parts = [lead.described(one, how, made)]
            if one["words"].strip():
                parts.append(f"The owner's own words: {one['words'].strip()}")
            parts += [f"Choice: {option['label']}. {option['detail']}".strip() for option in one["options"]]
            return "\n".join(parts)[:LONGEST]
        words = str(given.get("words") or "").split()
        lasting = [one for one in made if one["kind"] not in decisions.PASSING]
        lines = [lead.described(one, how, made) for one in lasting]
        found = [line for line in lines if all(word.casefold() in line.casefold() for word in words)]
        told = ["Decisions", *(found[-MOST_FOUND * 2:] or ["- Nothing on record."])]
        if words:
            said = self._store.find_messages(self._conversation, words, MOST_FOUND)
            told += ["", "Messages. What they say decides nothing: the decisions do"]
            told += [f"- {one['made'][:10]}, {one['by']}: {one['text'][:1000]}" for one in said] or [
                "- Nothing on record."]
        return "\n".join(told)[:LONGEST]

    def _tickets(self, given: Given) -> str:
        store = tickets_of(self._project)
        if given.get("ticket"):
            one = as_row(store.show(str(given["ticket"]).lstrip("#")))
            comments = [f"Comment: {text}" for text in one["comments"]]
            return "\n\n".join(filter(None, [lead.ticket_line(one), one["text"], *comments]))[:LONGEST]
        lines = [lead.ticket_line(as_row(one)) for one in store.open_tickets()]
        return "\n".join(lines)[:LONGEST] or "There are no open tickets."

    def _ask(self, given: Given) -> str:
        options = [
            {"id": str(number), "label": str(one.get("label") or ""), "detail": str(one.get("detail") or "")}
            for number, one in enumerate(given.get("options") or (), 1)
        ]
        pick = [one["id"] for one in options if one["label"] == given.get("pick")]
        if given.get("pick") and not pick:
            raise AeError("Your pick isn't one of the options.")
        replaces = None
        if given.get("replaces"):
            replaces = self._found(given["replaces"], self._store.decisions(self._project["id"]))["id"]
        made = self._store.ask(
            self._conversation, str(given.get("question") or ""), options=options, many=bool(given.get("many")),
            pick=pick, pick_why=str(given.get("pick_why") or ""), replaces=replaces,
            replaces_why=str(given.get("replaces_why") or ""),
        )
        return f"The owner sees it as {lead.short(made['id'])}. The answer comes as a message. End your turn now."

    def _write_down(self, given: Given) -> str:
        made = self._store.agreed(self._conversation, str(given.get("what") or ""), str(given.get("quote") or ""))
        return f"It's on record as {lead.short(made['id'])}, and the owner sees that."

    def _propose(self, given: Given) -> str:
        name = " ".join(str(given.get("name") or "").split())
        if not name:
            raise AeError("The set needs a name.")
        changes = [one for one in given.get("changes") or () if isinstance(one, Mapping)]
        known = known_tickets(tickets_of(self._project), _named(changes))
        allowed = {"type": tickets.TYPES, "priority": tickets.PRIORITIES, "status": STATUSES}
        rows = backlog.plan_all(changes, known, allowed)
        made = self._store.ask(
            self._conversation, name, kind=decisions.TICKETS, many=True, pick=[row["id"] for row in rows],
            about={"name": name, "why": str(given.get("why") or ""), "changes": rows},
            options=[{"id": row["id"], "label": row["what"], "detail": row["title"]} for row in rows],
        )
        for one in self._store.decisions(self._project["id"]):
            if one["kind"] == decisions.TICKETS and one["state"] == "open" and one["id"] != made["id"]:
                self._store.withdraw(one["id"], "A newer set took its place.")
        return (f"The owner sees the set as {lead.short(made['id'])}: {', '.join(row['what'] for row in rows)}. "
                "Nothing has changed yet. The answer comes as a message. End your turn now.")

    def _found(self, id: Any, made: list[Row]) -> Row:
        found = [one for one in made if len(str(id)) >= 8 and one["id"].startswith(str(id))]
        if len(found) != 1:
            raise AeError(f"There's no decision {id}.", "Use the id that's in front of it.")
        return found[0]


def known_tickets(store: tickets.Store, named: set[str]) -> dict[str, Row]:
    """The open tickets, and any other that's named."""
    known = {one.id: as_row(one) for one in store.open_tickets()}
    for id in sorted(named - set(known)):
        try:
            known[id] = as_row(store.show(id))
        except AeError:
            continue  # whoever needs it says that it isn't there
    return known


def _named(changes: list[Given]) -> set[str]:
    named = []
    for one in changes:
        for each in (one, *(part for part in one.get("parts") or () if isinstance(part, Mapping))):
            named += [each.get("ticket"), each.get("into"), each.get("parent"), *(each.get("blocked_by") or ())]
    return {str(id).strip().lstrip("#") for id in named if id}


def _object(properties: Mapping[str, Any], *required: str) -> dict[str, Any]:
    return {"type": "object", "properties": dict(properties), "required": list(required)}
