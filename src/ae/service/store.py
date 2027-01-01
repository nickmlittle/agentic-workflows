"""Everything that reads or changes the database.

Each change is saved whole or not at all, before anyone hears of it. It gets the next `rev`, so
that a page can ask for what changed since the last one it had.

Any thread may use it, one at a time.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import re
import threading
import time
import uuid
from contextlib import contextmanager, suppress
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

from ae.errors import AeError
from ae.rules import backlog, commands, decisions, designs, fixing, flows, going, lead, oneline, planning, prototypes, rip, streams, switch, workflow
from ae.rules import now as now_rules
from ae.service import looking, schema

Row = dict[str, Any]

# What's told of each. The rest is only for the database.
TOLD = {
    "project": ("id", "name", "folders", "settings", "made", "rev"),
    "conversation": ("id", "project", "title", "made", "seen", "attempt", "stream", "away", "rev"),
    "aside": ("id", "entry", "conversation", "task", "noted", "told", "rev"),
    "session": (
        "id", "conversation", "tool", "tool_id", "state", "why", "began", "ended", "rev",
    ),
    "entry": (
        "id", "conversation", "place", "session", "kind", "by", "text", "data", "state",
        "decision", "design_set", "made", "rev",
    ),
    "design_set": (
        "id", "conversation", "name", "version", "repo", "sha", "designs", "pick", "says", "failed", "made", "task", "dropped", "rev",
    ),
    "decision": (
        "id", "project", "conversation", "session", "ask", "kind", "question", "about", "options",
        "many", "pick", "pick_why", "state", "why", "choices", "words", "asked", "answered",
        "told", "replaces", "replaces_why", "outcome", "task", "pressed", "pending", "rev",
    ),
    "task": (
        "id", "project", "conversation", "ticket", "title", "agreed", "workflow", "version", "state",
        "held", "why", "worktree", "branch", "base", "made", "ended", "tidied", "ticket_is", "turn", "stream", "paused", "flow",
        "rev",
    ),
    "stream": (
        "id", "project", "epic", "title", "outcome", "status", "state", "phases", "phase", "place", "comes_after",
        "made", "began", "ended", "had", "rev",
    ),
    "stream_ticket": ("id", "project", "ticket", "stream", "title", "status", "rev"),
    "plan": ("id", "project", "conversation", "stream", "content", "made", "rev"),
    "live": ("id", "project", "content", "rev"),
    "held_start": ("id", "project", "conversation", "entry", "line", "repo", "parts", "at", "state", "why", "made", "rev"),
    "decided": ("id", "project", "stream", "what", "why", "back", "made", "conversation", "ticket", "how", "changed", "undoing", "rev"),
    "stage": (
        "id", "task", "version", "place", "name", "plan", "state", "why", "sha", "added_by",
        "skipped_by", "tried_from", "began", "ended", "rev",
    ),
    "attempt": (
        "id", "task", "stage", "number", "role", "tool", "model", "effort", "sha", "state", "how",
        "why", "said", "sessions", "began", "ended", "rev",
    ),
    "evidence": ("id", "task", "stage", "attempt", "kind", "sha", "passed", "data", "made", "rev"),
    "finding": (
        "id", "task", "stage", "attempt", "number", "weight", "place", "text", "fix", "state",
        "came", "settled_by", "ticked", "rev",
    ),
    "news": ("id", "conversation", "task", "what", "decision", "made", "told", "rev"),
    "flow": ("id", "conversation", "kind", "mode", "at", "face", "face_why", "made", "paused", "ticket", "draft", "agreed", "still_open", "example", "example_signed", "plan", "tried", "given", "practice", "rev"),
    "flow_step": ("id", "flow", "block", "state", "changed", "press", "write_up", "rev"),
    "reading": ("id", "flow", "block", "since", "heard", "tool", "state", "how", "why", "report", "made", "ended", "rev"),
    "shoot": ("id", "flow", "since", "state", "why", "shots", "made", "rev"),
    "flow_sign": ("id", "flow", "design", "version", "key", "sha", "files", "happened", "press", "made", "rev"),
    "pin": ("id", "flow", "screen", "path", "picture", "x", "y", "notes", "asked", "press", "made", "rev"),
    "pick": ("id", "flow", "pin", "text", "face", "risky", "picked", "files", "example", "ticket", "design", "sign", "made", "rev"),
}
LISTS = {
    "projects": "project",
    "conversations": "conversation",
    "sessions": "session",
    "entries": "entry",
    "decisions": "decision",
    "design_sets": "design_set",
    "tasks": "task",
    "streams": "stream",
    "stream_tickets": "stream_ticket",
    "plans": "plan",
    "held_starts": "held_start",
    "stages": "stage",
    "attempts": "attempt",
    "evidence": "evidence",
    "findings": "finding",
}
# A worker's are told apart from a lead's, so that nobody takes one for the other.
A_LEADS = {
    "conversation": "attempt IS NULL",
    "session": "+conversation IN (SELECT id FROM conversation WHERE attempt IS NULL)",
    "entry": "+conversation IN (SELECT id FROM conversation WHERE attempt IS NULL)",
}
WORKERS = {
    "worker_conversations": "conversations", "worker_sessions": "sessions", "worker_entries": "entries",
}
UNDER_WAY = "task IN (SELECT id FROM task WHERE state NOT IN ('done', 'dropped'))"
JSON = {
    "folders", "data", "about", "options", "pick", "choices", "outcome", "agreed", "workflow", "plan",
    "sessions", "said", "shots", "turn", "designs", "failed", "ticked", "phases", "comes_after", "content", "had", "pending", "heard", "report",
    "draft", "files", "parts", "still_open", "example", "example_signed", "tried", "given", "notes", "sign", "practice",
}

TURN = "session = ? AND kind = 'turn' AND how = 'going'"

YES_OR_NO = ({"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"})
LONGEST_NAME = 100
LONGEST_ONCE = 100
STARTED = ("bug", "feature", "walk")  # the flows that can be started
FLOW_NOTE = "flow"  # a line in a chat's talk about a move of its flow. The page shows it as it is
# What a note says in "how" when it records a trouble: why no agent works in its chat. No other note is one.
TROUBLES = ("missing", "signed out", "limit", "no folder", "elsewhere", "can't start")
ASIDE = ("screen", "change")  # those of its moves after which what was signed off, or drawn, before counts no more
# Moves after which a plan that's made again waits for the owner's press: what they signed or asked for may differ.
TO_PRESS = ("back", "skip", "sign", "face", "change", "screen", "unsigned")
MOST = 500  # entries at once
TAKEN_BACK = "taken back"
SAID_OVER = 10  # seconds that Now still has what became of a pressed answer, for the pages to say it
LONGEST_YES = 2_000  # letters of the message that's kept with what it started. The message has the rest
UNNAMED = ("", "New stream")  # what a new chat is called until something is said in it
STREAM_OPENING = "I'd like to plan a new stream:"  # what the page puts in a new stream's box
ONE_LINE = "one line"  # a line in a chat's talk where a held start is: the page draws its card there

# When projects stopped getting a lead chat as they're made. Every one from before this has one.
NO_MORE_LEADS = "2026-12-30T09:54:15.000Z"
# A project's old lead chat: the first of its chats, made at the very time the project was. A quick chat can look the
# same, so there has to be more to go by: the project is from when all got one, or was made by a press, which made one
# too, or both were saved in one go and neither has changed since. Where none of that holds, the chat isn't taken for one.
OLD_LEAD = """attempt IS NULL AND once IS NULL AND title = ''
    AND rowid = (SELECT MIN(rowid) FROM conversation AS first WHERE first.project = conversation.project)
    AND EXISTS (SELECT 1 FROM project WHERE project.id = conversation.project AND project.made = conversation.made
        AND (project.made < ? OR project.once IS NOT NULL OR project.rev = conversation.rev))"""


ASKING, ANSWERED, FAILED_TO_ASK = "asking", "answered", "failed"  # see `Store.starts`


def _name_from(said: str) -> str:
    """A short name for a chat, from the first line of what's said in it, so that chats can be told apart. Nothing if
    there's nothing to name it by."""
    words = said.strip().removeprefix(STREAM_OPENING).strip().split("\n", 1)[0].split()
    name = " ".join(words[:6])
    if len(name) > 40:
        name = name[:40].rsplit(" ", 1)[0]
    cut = name != " ".join(words)
    name = name.rstrip(" .,:;!?-–")
    return name[:1].upper() + name[1:] + ("…" if cut else "") if name else ""


def with_pictures(shared: dict, count: Callable[[str], int]) -> dict:
    """A `state` or `changes` answer, with how many pictures ae took of each set's work, where it took any. So the page
    doesn't say that no agent saw a set when one did. It only reads."""
    if "design_sets" not in shared:
        return shared
    taken = [(one, count(one["task"]) if one.get("task") else 0) for one in shared["design_sets"]]
    return {**shared, "design_sets": [{**one, "pictures": many} if many else one for one, many in taken]}


class Store:
    def __init__(self, path: Path, settle: bool = True) -> None:
        """Without `settle`, what was going on when ae was killed stays as it was left. That's for whoever has to see
        or copy it first, and runs nothing."""
        self._changed = threading.Condition(threading.RLock())
        self._closed = False
        self._touched = False
        self._cannot_time = False  # it said so
        self.path, self._db = path, schema.connect(path)
        try:
            self._rev = self._db.execute("SELECT rev FROM clock").fetchone()[0]
            if settle:
                self._settle_what_was_going_on()
        except BaseException:
            self._db.close()
            raise

    def close(self) -> None:
        """Whoever waits for a change hears that there is none."""
        with self._changed:
            if not self._closed:
                self._closed = True
                self._db.close()
                self._changed.notify_all()

    # Projects and conversations.

    def make_project(
        self, name: str, folders: Iterable[str] = (), once: str = "", settings: str = ""
    ) -> Row:
        """A project with a conversation. With the `once` of an earlier one, that one.

        `settings` is what the terminal ae calls it, if that can have it too. With it, the project gets that
        conversation, which the screens don't ask for. A project that's found by `know` has none till the owner
        starts one.
        """
        name = name.strip()
        if not name or len(name) > LONGEST_NAME or not name.isprintable():
            raise AeError(f"A project's name is one line of up to {LONGEST_NAME} characters.")
        folders = list(dict.fromkeys(folders))
        with self._change():
            before = self._said_once("project", once)
            if before is None:
                for folder in folders:
                    _must_be_a_folder(folder)
                if settings and self._all("project", "settings = ?", settings):
                    raise AeError(f"{settings} is one of your projects already.")
                project = self._add_project(name, folders, once=once or None, settings=settings or None)
                conversation = self._add("conversation", project=project["id"], title="", made=project["made"])
                return {"project": project, "conversation": conversation}
            if (before["name"], before["folders"]) != (name, folders):
                raise AeError("Another project was made with that id.", "Try again.")
            conversation = self._all("conversation", "project = ?", before["id"])[0]
            return {"project": before, "conversation": conversation}

    def project_of(self, conversation: str) -> Row:
        with self._reading():
            return self._one("project", self._one("conversation", conversation)["project"])

    def project(self, id: str) -> Row:
        with self._reading():
            return self._one("project", id)

    def know(self, names: Iterable[str]) -> None:
        """Projects that ae has settings for. Those it doesn't have yet are added."""
        with self._change():
            known = {one["settings"] for one in self._all("project", "settings IS NOT NULL")}
            for name in names:
                if name not in known:
                    self._add_project(name, [], settings=name)

    def say(self, conversation: str, text: str, once: str, looking: Mapping[str, str] | None = None) -> Row:
        """The owner's message. It waits until a session has it: see `given`.

        It never answers a decision, whatever it says. A worker can be told more until its stage is
        over, also when it was stopped: whoever goes on with it is told then. `looking` is the design that they had before
        them, as `set` and `key`. That's for the lead to know, and no words of theirs.
        """
        if not text.strip():
            raise AeError("There's nothing in that message.")
        with self._change():
            attempt = self._one("conversation", conversation)["attempt"]
            before = self._said_once("entry", once)
            if before is None:
                if attempt and not self._can_be_told(attempt):
                    raise AeError("That agent is done, so it can't be told anything.", "Tell the lead instead.")
                if looking:
                    self._its_design(conversation, looking["set"], looking["key"])
                self.call_off(conversation, oneline.YOU if oneline.says_no(text) else oneline.MORE)
                its_chat = self._one("conversation", conversation)
                # Only a chat that a press made, which has its `once`: an old lead chat is known by having neither.
                unnamed = (not its_chat["attempt"] and not its_chat["stream"] and its_chat["title"] in UNNAMED
                           and self._all("conversation", "id = ? AND once IS NOT NULL", conversation))
                named = _name_from(text) if unnamed else ""
                self._put_if_new("conversation", its_chat, away=None, **({"title": named} if named else {}))
                made = self._add_entry(
                    conversation, "message", "owner", text, state="waiting", once=once or None,
                    data={"looking": dict(looking)} if looking else None,
                )
                its = self._one("attempt", attempt) if attempt else None
                if its and its["role"] == workflow.BUILDER:
                    task = self._one("task", its["task"])
                    self._add("aside", entry=made["id"], conversation=task["conversation"], task=task["id"])
                return made
            if (before["conversation"], before["text"]) != (conversation, _text(text)):
                raise AeError("Another message was sent with that id.", "Send it again.")
            return before

    def asides(self, *, task: str = "", conversation: str = "") -> list[Row]:
        """What the owner said to a builder, and it has: of a piece of work, what isn't on its ticket yet; of a lead's talk,
        what the lead hasn't heard. Each with their `words`."""
        where, whose = ("noted IS NULL AND task = ?", task) if task else ("told IS NULL AND conversation = ?", conversation)
        with self._reading():
            found = self._all("aside", f"{where} AND entry IN (SELECT id FROM entry WHERE state = 'done')", whose)
            return [{**one, "words": self._one("entry", one["entry"])["text"]} for one in found]

    def unnoted(self) -> set[str]:
        """The work that has something for its ticket."""
        with self._reading():
            return {one["task"] for one in self._all(
                "aside", "noted IS NULL AND entry IN (SELECT id FROM entry WHERE state = 'done')")}

    def noted(self, aside: str) -> None:
        with self._change():
            self._put("aside", aside, noted=_now())

    def heard_aside(self, aside: str) -> None:
        with self._change():
            self._put("aside", aside, told=_now())

    def conversation_of(self, entry: str) -> str:
        with self._reading():
            return self._one("entry", entry)["conversation"]

    def attempt_of(self, conversation: str) -> str | None:
        """The attempt whose agent this is the conversation with. None if it's the lead's."""
        with self._reading():
            return self._one("conversation", conversation)["attempt"]

    def waiting(self, conversation: str) -> list[Row]:
        """The owner's messages that no session has yet, in order."""
        with self._reading():
            return self._all(
                "entry", "state = 'waiting' AND conversation = ?", conversation, order="place"
            )

    def heard(self, attempt: str) -> tuple[list[Row], list[Row]]:
        """What the owner said to the agent of an attempt, and answered it, that it knows."""
        with self._reading():
            whose = "conversation = (SELECT id FROM conversation WHERE attempt = ?)"
            return (
                self._all("entry", f"by = 'owner' AND kind = 'message' AND state = 'done' AND {whose}", attempt,
                          order="place"),
                self._all("decision", f"kind = 'question' AND state = 'answered' AND told IS NOT NULL AND {whose}",
                          attempt, order="answered, rowid"),
            )

    def given(self, entry: str, session: str) -> None:
        with self._change():
            self._one("session", session)
            found = self._one("entry", entry)
            if found["state"] == "waiting":
                # It comes after what the agent said while it waited.
                later = self._all(
                    "entry", "conversation = ? AND place > ? AND state != 'waiting'",
                    found["conversation"], found["place"],
                )
                place = self._last_place(found["conversation"]) + 1 if later else found["place"]
                self._put("entry", entry, state="done", session=session, place=place)

    def give_back(
        self, entries: Iterable[str], answers: Iterable[str] = (), news: Iterable[str] = (), asides: Iterable[str] = ()
    ) -> None:
        """No session did anything with these messages, answers and news after all, so they wait again."""
        with self._change():
            for entry in entries:
                if self._one("entry", entry)["state"] == "done":
                    self._put("entry", entry, state="waiting", session=None)
            for answer in answers:
                self._put("decision", answer, told=None)
            for one in news:
                self._put("news", one, told=None)
            for one in asides:
                self._put("aside", one, told=None)

    def take_back(self, entry: str) -> Row:
        """The owner doesn't want to send it any more."""
        with self._change():
            found = self._one("entry", entry)
            if found["data"].get("how") == TAKEN_BACK:
                return found  # sent again
            if found["state"] != "waiting":
                raise AeError("The lead has that message already.")
            if found["data"].get("developer"):
                raise AeError("The developer has that message already.")
            return self._put("entry", entry, state="cut off", data={**found["data"], "how": TAKEN_BACK})

    # "Start it" on the Backlog. It's a message of the owner's to the lead, marked with the ticket. That one is never a
    # yes: only their press on the question that comes of it starts anything.

    def ask_start(self, project: str, ticket: str, title: str, once: str) -> Row:
        """Asks the lead to get a ticket ready. Asked again while that's going on, it's the same message."""
        with self._change():
            if self._covering(project, ticket) and not self._all("task", "project = ? AND ticket = ?", project, ticket):
                raise AeError("That one starts by itself, as you agreed with its plan.")
            self._no_work_yet(project, ticket)
            for one in self.starts():
                if (one["project"], one["ticket"], one["state"]) == (project, ticket, ASKING):
                    return self._one("entry", one["entry"])
            leads = self._all("conversation", "project = ? AND attempt IS NULL AND stream IS NULL AND away IS NULL",
                              project, order="made, rowid")
            chat = leads[0] if leads else self.new_chat(project, once=f"first-{project}")
            made = self.say(chat["id"], f"I pressed Start it on ticket {ticket}, “{title}”. Get it ready and ask me: "
                                        "propose its work without `yes`.", once)
            return self._put("entry", made["id"], data={**made["data"], "start": ticket})

    def cancel_start(self, entry: str, had: bool = False) -> None:
        """The owner doesn't want it asked any more. `had` says that the lead is being given it already. If it has it, ae
        refuses what it proposes for that ticket, until the owner writes something: see `_why_cancelled`."""
        with self._change():
            found = self._one("entry", entry)
            if "start" not in found["data"]:
                raise AeError("That isn't a ticket that you asked to start.")
            if found["state"] == "waiting" and not had:
                self.take_back(entry)
            elif found["data"].get("how") != TAKEN_BACK:
                self._put("entry", entry, data={**found["data"], "cancelled": _now()})

    def _latest_starts(self) -> dict[tuple[str, str], Row]:
        """The last press for each ticket, by project and ticket."""
        projects = {one["id"]: one["project"] for one in self._all("conversation", "attempt IS NULL")}
        return {(projects[one["conversation"]], one["data"]["start"]): one for one in self._all(
            "entry", "kind = 'message' AND by = 'owner' AND json_extract(data, '$.start') IS NOT NULL", order="made, rowid")}

    def starts(self) -> list[Row]:
        """What the owner asked to start and isn't asked about yet: `asking`, `answered` (the lead replied without
        asking) or `failed`, with why."""
        with self._reading():
            found = []
            for (project, ticket), one in self._latest_starts().items():
                chat = one["conversation"]
                if one["data"].get("cancelled") or one["data"].get("how") == TAKEN_BACK or self._all(
                        "task", "project = ? AND ticket = ? AND made >= ?", project, ticket, one["made"]):
                    continue
                state, why = ASKING, ""
                trouble = self._trouble_now(chat)
                if trouble and (trouble["data"].get("again") or trouble["made"]) >= one["made"]:
                    state, why = FAILED_TO_ASK, trouble["text"]
                elif one["state"] == "done" and self._all(
                        "entry", "conversation = ? AND place > ? AND kind = 'message' AND by = 'lead'", chat, one["place"]) \
                        and self._one("session", one["session"])["state"] != "working":
                    if self._all("entry", "conversation = ? AND kind = 'message' AND by = 'owner' AND made > ?", chat, one["made"]):
                        continue  # they've gone on talking
                    state = ANSWERED
                found.append({"project": project, "ticket": ticket, "entry": one["id"], "conversation": chat,
                              "state": state, "why": why})
            return found

    def worked_on(self) -> list[Row]:
        """The tickets that have work, proposed or going: there's nothing to start there."""
        with self._reading():
            return [{"project": one["project"], "ticket": one["ticket"]} for one in self._all(
                "task", "state IN (?, ?)", workflow.PROPOSED, workflow.GOING) if not workflow.is_design(one)]

    def _why_cancelled(self, project: str, ticket: str) -> str:
        one = self._latest_starts().get((project, ticket))
        cancelled = one and one["data"].get("cancelled")
        if not cancelled or self._all("entry", "conversation = ? AND kind = 'message' AND by = 'owner' AND made > ?",
                                      one["conversation"], cancelled):
            return ""
        return (f"They pressed Cancel on starting ticket {ticket}, so don't propose it. Do it only if they write that they "
                "want it after all.")

    def entry(self, id: str) -> Row:
        with self._reading():
            return self._one("entry", id)

    def trouble_now(self, conversation: str) -> Row | None:
        """Why no agent works here now, if that isn't known to be over: see `trouble`."""
        with self._reading():
            return self._trouble_now(conversation)

    def _had_its_turn(self, session: str) -> None:
        """Notes on each of the owner's messages that the turn that had it is over."""
        for one in self._all("entry", "session = ? AND kind = 'message' AND by = 'owner' AND state = 'done' "
                             "AND json_extract(data, '$.turn_over') IS NULL", session):
            self._put("entry", one["id"], data={**(one["data"] or {}), "turn_over": True})

    def ended_without(self, entry: str) -> bool:
        """Whether the turn that had a message of the owner's is over."""
        with self._reading():
            one = self._one("entry", entry)
            return bool((one["data"] or {}).get("turn_over")) and self._one("session", one["session"])["state"] != "working"

    def unseen(self) -> list[str]:
        """The leads' chats in which the lead said something after what the owner has had on a screen."""
        with self._reading():
            return [row[0] for row in self._db.execute(
                "SELECT DISTINCT conversation.id FROM conversation JOIN entry ON entry.conversation = conversation.id "
                "WHERE conversation.attempt IS NULL AND entry.by = 'lead' AND entry.kind = 'message' "
                "AND entry.place > conversation.seen")]

    def see(self, conversation: str, place: int) -> None:
        """The owner had this on the screen. It never goes back, and answers nothing."""
        with self._change():
            last = self._last_place(conversation)
            if min(place, last) > self._one("conversation", conversation)["seen"]:
                self._put("conversation", conversation, seen=min(place, last))

    def trouble(
        self, conversation: str, how: str, why: str = "", until: float | str = "", cut: bool = False
    ) -> None:
        """Why no agent works here now. The same again, with nothing in between, is noted once.

        `cut` is whether it came in the middle of an answer.
        """
        data = {"how": how, "until": until, "cut": cut}
        with self._change():
            now = self._trouble_now(conversation)
            if now and now["data"]["how"] == how:
                data["cut"] = cut or bool(now["data"].get("cut"))
                self._put("entry", now["id"], text=why, data={**data, "again": _now()})
            else:
                self.trouble_over(conversation)
                self._add_entry(conversation, "note", "ae", why, data=data)

    def cut_off_until(self, conversation: str) -> float | None:
        """If an answer was cut off by a limit that isn't known to be over: when it will be, or 0."""
        with self._reading():
            now = self._trouble_now(conversation)
            if not now or now["data"]["how"] != "limit" or not now["data"].get("cut"):
                return None
            until = now["data"].get("until")
            return float(until) if isinstance(until, (int, float)) else 0.0

    def trouble_over(self, conversation: str) -> None:
        with self._change():
            now = self._trouble_now(conversation)
            if now:
                self._put("entry", now["id"], data={**now["data"], "over": True})

    def _trouble_now(self, conversation: str) -> Row | None:
        found = [one for one in self._all(
            "entry", "conversation = ? AND kind = 'note' AND session IS NULL AND design_set IS NULL", conversation, order="place",
        ) if one["data"].get("how") in TROUBLES]
        return found[-1] if found and not found[-1]["data"].get("over") else None

    # Sessions.

    def begin_session(self, conversation: str, tool: str, briefing: str = "") -> Row:
        """A new agent. If there was one before, the conversation says that this one took over.

        A worker's conversation begins with what it's asked.
        """
        with self._change():
            earlier = self._all("session", "conversation = ?", conversation)
            self._one("conversation", conversation)
            made = self._add(
                "session", conversation=conversation, tool=tool, state="starting", why="",
                briefing=briefing, began=_now(),
            )
            if earlier:
                self._note(conversation, made["id"], "", {"how": "fresh", "told": briefing})
            elif briefing and self._agent_of(conversation) == "worker":
                self._note(conversation, made["id"], briefing, {"how": "asked"})
            return made

    def forget(self, session: str) -> bool:
        """The tool doesn't have its conversation. If nothing was said in it, it can begin anew."""
        with self._change():
            if self._all("entry", "session = ? AND kind = 'message'", session):
                return False
            self._put("session", session, tool_id=None)
            return True

    def last_session(self, conversation: str) -> Row | None:
        with self._reading():
            found = self._all("session", "conversation = ?", conversation, order="rowid DESC LIMIT 1")
            return found[0] if found else None

    def briefing(self, session: str) -> str:
        with self._reading():
            found = self._db.execute("SELECT briefing FROM session WHERE id = ?", (session,)).fetchone()
            return found[0]

    def resume_session(self, session: str) -> Row:
        with self._change():
            self._one("session", session)
            return self._put("session", session, state="starting", why="", ended=None)

    def record(self, session: str, event: Mapping[str, Any]) -> None:
        """What a session reports, as in `ae.sessions`. A kind that isn't kept is passed over."""
        try:
            self._keep_turn(session, event)  # first, as whoever sees that a turn is over goes on at once
        except Exception as error:  # nothing here depends on it
            self.cannot_time(error)
        self._record(session, event)

    def _record(self, session: str, event: Mapping[str, Any]) -> None:
        kind, id = event.get("kind"), str(event.get("id") or "")
        with self._change():
            conversation = self._one("session", session)["conversation"]
            agent = self._agent_of(conversation)
            going = self._going(session, id) if id else None
            if kind == "began":
                self._put("session", session, tool_id=event["session"])
                self._went_on_in(conversation, event["session"])
                if self._one("session", session)["state"] == "starting":  # not in a turn
                    self._put("session", session, state="ready")
            elif kind == "turn_began":
                self._put("session", session, state="working")
            elif kind in ("saying", "said"):
                text, state = _text(event["text"]), "going" if kind == "saying" else "done"
                if agent == "lead":  # it can be put away while its lead is at work, and this is unread
                    self._put_if_new("conversation", self._one("conversation", conversation), away=None)
                if going is None:
                    self._add_entry(
                        conversation, "message", agent, text,
                        state=state, session=session, event=id,
                    )
                else:
                    text = going["text"] + text if kind == "saying" else text
                    self._put("entry", going["id"], text=text, state=state)
            elif kind == "doing":
                self._add_entry(
                    conversation, "activity", agent, event.get("about") or "",
                    data={"what": event.get("what") or "other", **({"tests": True} if event.get("tests") else {})},  # ae says so
                    state="going", session=session, event=id,
                )
            elif kind == "did" and going:
                data = {**going["data"], "output": event.get("output") or ""}
                if event.get("kept"):  # from `ae.service.leads`, and never from the agent
                    data["kept"] = event["kept"]
                state = "done" if event.get("worked") else "failed"
                self._put("entry", going["id"], data=data, state=state, ended=_now())
            elif kind == "asks":
                self._asks(conversation, session, id, event)
            elif kind == "settled":
                dropped = event.get("how") == "dropped"
                for one in [] if dropped else self._all(
                    "decision", "state = 'answered' AND session = ? AND ask = ?", session, id
                ):
                    self.told(one["id"])
                self._nobody_waits(session, "The turn ended before you answered." if dropped
                                   else "It was settled without your answer.", id, _now())
            elif kind == "turn_ended":
                how = event.get("how") or "failed"
                self._had_its_turn(session)
                self._stopped(session, "done" if how == "finished" else "cut off", _now(), helpers=False)
                self._put("session", session, state="ready")
                if how in ("limit", "signed out"):  # it lasts, and is over when a session says so
                    self.trouble(conversation, how, event.get("why") or "", event.get("until") or "",
                                 bool(event.get("cut")))
                elif how != "finished":
                    self._note(conversation, session, event.get("why") or "",
                               {"how": how, "until": event.get("until") or ""})
            elif kind == "ended":
                why = event.get("why") or ""
                self._stopped(session, "cut off", _now())
                self._put("session", session, state="ended", why=why, ended=_now())
                last = self._all("entry", "session = ?", session, order="place DESC LIMIT 1")
                told = last and (last[0]["kind"], last[0]["text"]) == ("note", _text(why))
                if why and not told:  # when a turn ended with it, that's been said
                    self._note(conversation, session, why, {"how": "ended"})

    # Decisions.

    def ask(
        self,
        conversation: str,
        question: str,
        *,
        kind: str = "question",
        about: Mapping[str, Any] | None = None,
        options: Sequence[Mapping[str, str]] = (),
        many: bool = False,
        pick: Sequence[str] = (),
        pick_why: str = "",
        session: str | None = None,
        ask: str | None = None,
        replaces: str | None = None,
        replaces_why: str = "",
        task: str | None = None,
    ) -> Row:
        """A question for the owner. It never changes: to ask something else, ask anew.

        With a `session`, that one is held up by it, so it's withdrawn if the session goes on
        or ends. `ask` is the session's own id for what it asked.

        `replaces` is a decision that counts now, and would no longer if the owner chooses
        anything but to keep it.

        `task` is only for `ask_about`, which works out what a question about work is.
        """
        if (kind in decisions.ABOUT_WORK) != bool(task):
            raise AeError("What's asked about a piece of work comes from its records.")
        if kind == decisions.RIPS:
            raise AeError("Nobody can ask for that. It's only on record from before.")
        if replaces and not any(option.get("id") == decisions.KEEP for option in options):
            options = [*options, {"id": decisions.KEEP, "label": "Keep it as it is"}]
        ids = [option.get("id") for option in options]
        if not question.strip():
            raise AeError("There's no question in that.")
        if len(set(ids)) < len(ids) or not all(o.get("id") and o.get("label") for o in options):
            raise AeError("Each option needs an id of its own and a label.")
        if not set(pick) <= set(ids):
            raise AeError("The pick isn't one of the options.")
        with self._change():
            project = self._one("conversation", conversation)["project"]
            if replaces:
                self._can_be_replaced(replaces, project, options, many, replaces_why)
            made = self._add(
                "decision",
                project=project, task=task, replaces=replaces, replaces_why=replaces_why,
                conversation=conversation, session=session, ask=ask, kind=kind,
                question=question, about=about or {}, options=[
                    {"id": o["id"], "label": o["label"], "detail": o.get("detail") or "",
                     **({"agent": o["agent"]} if "agent" in o else {})}
                    for o in options
                ],
                many=many, pick=list(pick), pick_why=pick_why, state="open", why="",
                words="", asked=_now(),
            )
            if kind not in decisions.AES_OWN:  # it would come between the owner and the lead
                self._add_entry(
                    conversation, "question", self._agent_of(conversation), "", session=session,
                    decision=made["id"],
                )
            return made

    def answer(self, decision: str, choices: Sequence[str] | None = None, words: str = "") -> Row:
        """The owner's answer. Only for a request that names the decision, never for an agent."""
        choices = None if choices is None else list(choices)
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] == "answered":
                if (asked["choices"], asked["words"]) == (choices, words):
                    return asked  # sent again
                raise AeError("You've answered that already.")
            if asked["state"] == "withdrawn":
                raise AeError(f"That question is closed. {asked['why']}")
            self._may_answer(asked, choices, words)
            before = self._switched(asked["project"]) if asked["kind"] == decisions.SWITCH else {}
            answered = self._put(
                "decision", decision, state="answered", choices=choices, words=words,
                answered=_now(), pressed=None, pending=None,
            )
            if decisions.replaces(answered):
                for other in self._all("decision", "state = 'open' AND replaces = ?", asked["replaces"]):
                    self.withdraw(other["id"], "What it would replace has been replaced.")
            if asked["kind"] == decisions.QUESTION and "changes" in (asked["about"] or {}):
                self._change_agreed(answered)
            if asked["kind"] == decisions.PLAN and choices == [decisions.FEATURE]:
                # The new feature is there, or the answer isn't.
                feature = self.start_flow(asked["project"], "feature", planning.as_words(asked["about"]), "prove", f"plan:{decision}")
                answered = self._put("decision", decision, outcome={**answered["outcome"], "feature": feature["id"]})
                self._of_its_stream(asked, feature["id"])
            if asked["kind"] == decisions.SWITCH:
                if before != self._switched(asked["project"]):  # the lead hears of the new one, and not of the old
                    self._nobody_waits_for(before.get(asked["about"]["repo"]))
                self._look_at_questions(asked["project"])
            return answered

    def _of_its_stream(self, asked: Row, feature: str) -> None:
        """A new feature's chat is the stream's that its plan is of, or else the one that it was planned in. A stream that
        was done has more to do after all."""
        stream = (self._one("plan", asked["about"]["plan"])["stream"]
                  or self._one("conversation", asked["conversation"])["stream"])
        its = stream and self._one("stream", stream)
        if not its or its["state"] == streams.DROPPED:
            return
        self.tie(feature, its["id"])
        if its["state"] == streams.DONE:
            self._set_stream(its, streams.UNDER_WAY)

    def _may_answer(self, asked: Row, choices: list[str] | None, words: str) -> None:
        _must_fit(asked, choices, words)
        if asked["kind"] == decisions.PLAN and choices == [decisions.YES]:
            _refuse(self._why_plan_waits(asked["project"]))
        if asked["kind"] == decisions.WORK and choices == [decisions.YES]:
            _refuse(self._being_undone(asked["project"], self._one("task", asked["task"])["ticket"]))
        if asked["kind"] == decisions.WORK and asked["about"]["agreed"].get("design") and choices == [decisions.YES]:
            work = self._work(asked["task"])  # another window can have an older page, without what came just now
            _refuse(workflow.why_not_this_design(work) or (workflow.UNREAD if work.unread else ""))

    # An answer that can still be taken back. It's saved, so it isn't lost, but apart from the answer until it's settled:
    # the decision stays open with nothing in `choices` and `words`, so nothing that reads it can act on it.

    def hold_answer(self, decision: str, choices: Sequence[str] | None = None, words: str = "") -> Row:
        """The owner's answer, not to act on yet. Only for a request that names the decision, never for an agent."""
        choices = None if choices is None else list(choices)
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] == "open" and not asked["pressed"]:
                self._may_answer(asked, choices, words)
                return self._put("decision", decision, pending={"choices": choices, "words": words}, pressed=_now())
            if asked["state"] == "withdrawn":
                raise AeError(f"That question is closed. {asked['why']}")
            given = asked["pending"] if asked["state"] == "open" else asked
            if (given["choices"], given["words"]) != (choices, words):
                raise AeError("You've answered that already.")
            return asked  # sent again

    def take_answer_back(self, decision: str, pressed: str) -> Row:
        """Only the answer that was pressed then: not one that was given after it, on another page."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] == "withdrawn":
                raise AeError(f"That question is closed. {asked['why']}")
            if asked["state"] != "open":
                raise AeError("ae has your answer already, so it can't be taken back.")
            if asked["pressed"] == pressed:
                return self._put("decision", decision, pending=None, pressed=None)
            if asked["pressed"]:
                raise AeError("That answer was taken back already, and another has been given since.")
            return asked  # taken back already

    def settle_answer(self, decision: str, pressed: str | None = None) -> Row | None:
        """An answer that could be taken back becomes the answer. With `pressed`, only the one that was pressed then. The
        decision if it's answered now, so that whoever acts on it can be told."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] == "open" and asked["pressed"] and pressed in (None, asked["pressed"]):
                try:
                    self.answer(decision, asked["pending"]["choices"], asked["pending"]["words"])
                    # Which press it was stays, so that every page can say that it can't be taken back any more.
                    return self._put("decision", decision, pressed=asked["pressed"])
                except AeError:  # it can't be answered like that any more, so it's asked again
                    self._put("decision", decision, pending=None, pressed=None)
                    return None
            return asked if asked["state"] == "answered" else None

    def pressed_answers(self) -> list[Row]:
        with self._reading():
            return self._all("decision", "state = 'open' AND pressed IS NOT NULL", order="pressed, rowid")

    def _settled(self) -> list[Row]:
        """Pressed answers that were settled, or whose question was withdrawn, just now."""
        since = _ago(SAID_OVER)
        return self._all("decision", "state != 'open' AND pressed IS NOT NULL AND coalesce(answered, withdrawn, pressed) >= ?",
                         since, order="pressed, rowid")

    # Whether work can be built in a project. `ae.rules.switch` has what the owner is asked.

    def offer(self, conversation: str, about: Row) -> Row:
        """Ask the owner to have work built in a repo of this project, got ready and checked like this. A
        question about that repo that's still open is withdrawn."""
        _refuse(switch.why_not_offered(about))
        with self._change():
            if self._one("conversation", conversation)["attempt"]:
                raise AeError("That's asked in the conversation with the lead.")
            project = self._one("conversation", conversation)["project"]
            for one in self._open_offers(project):
                if one["about"]["repo"] == about["repo"]:
                    self.withdraw(one["id"], "A newer one took its place.")
            before = self._switched(project).get(about["repo"])
            on = before is not None
            if switch.app_changed(about, before):  # so that the question shows what it was
                about = {**about, "was": {name: before["about"].get(name, "") for name in ("page_command", "page_files")}}
            return self.ask(conversation, switch.question(about, on, before), kind=decisions.SWITCH, about=about,
                            options=switch.options(on, about, before))

    def switched(self, project: str) -> dict[str, Row]:
        """Repo -> the owner's yes that counts now."""
        with self._reading():
            return self._switched(project)

    def _was_on(self, project: str) -> Row | None:
        """The owner's last yes to work there, where none counts now."""
        if self._switched(project):
            return None
        yeses = [one for one in self._all("decision", "project = ? AND kind = ? AND state = 'answered'", project, decisions.SWITCH)
                 if one["choices"] == [decisions.YES]]
        return max(yeses, key=lambda one: one["asked"], default=None)

    def why_plan_waits(self, project: str) -> str:
        with self._reading():
            return self._why_plan_waits(project)

    def _why_plan_waits(self, project: str) -> str:
        if looking.never():  # nothing here can be seen, also while a check waits its turn
            return ""
        return switch.why_plan_waits(self._switched(project), self._open_offers(project))

    def switch_off(self, project: str) -> None:
        """The owner's own button. Nothing of any work there goes on from here. Whoever runs it has to be
        stopped as well."""
        with self._change():
            self._one("project", project)
            for one in self._open_offers(project):
                self.withdraw(one["id"], switch.OFF_AGAIN)
            on = self._switched(project)
            for one in on.values():
                self._nobody_waits_for(one)
            for one in self._all("task", "project = ? AND state NOT IN (?, ?)", project, workflow.DONE, workflow.DROPPED):
                if workflow.is_design(one):  # that doesn't go by the switch, so without this it would go on
                    self.hold(one["id"], going.STOPPED_BY_OWNER)
            if on:
                now = _now()
                self._add(
                    "decision", project=project, conversation=next(iter(on.values()))["conversation"], kind=decisions.SWITCH,
                    question=switch.OFF_AGAIN, about={"ends": [
                        # All of them. Without the last one, the one before it would count again.
                        one["id"] for one in self._all("decision", "project = ? AND kind = ? AND state = 'answered'",
                                                       project, decisions.SWITCH) if one["choices"] == [decisions.YES]]},
                    options=[{"id": decisions.OFF, "label": "Switch it off", "detail": ""}], many=False, pick=[],
                    pick_why="", state="answered", why="", choices=[decisions.OFF], words="", asked=now, answered=now,
                    told=now,
                )
            self._look_at_questions(project)

    # The folders outside a project that its lead may read in. A yes to one is an answer to a permission.

    def opened(self, project: str) -> dict[str, Row]:
        """Folder -> the owner's yes that counts now."""
        with self._reading():
            return self._opened(project)

    def close_folder(self, project: str, folder: str) -> None:
        """The owner's own button. From the next question on, their lead asks about it again."""
        with self._change():
            self._one("project", project)
            on = self._opened(project).get(folder)
            if not on:
                return  # sent again
            now = _now()
            self._add(
                "decision", project=project, conversation=on["conversation"], kind=decisions.READS,
                question="You closed a folder that the lead could read in.", about={"folder": folder, "ends": [
                    one["id"] for one in self._all("decision", "project = ? AND kind = ? AND state = 'answered'",
                                                   project, decisions.PERMISSION) if one["about"].get("opens") == folder]},
                options=[{"id": decisions.OFF, "label": "Take it back", "detail": ""}], many=False, pick=[], pick_why="",
                state="answered", why="", choices=[decisions.OFF], words="", asked=now, answered=now, told=now,
            )

    def _opened(self, project: str) -> dict[str, Row]:
        return decisions.opened(self._all(
            "decision", "project = ? AND kind IN (?, ?)", project, decisions.PERMISSION, decisions.READS))

    # A yes in the talk. The lead only says which message it was: see `ae.rules.rip`.

    def propose_together(self, conversation: str, pieces: Sequence[Mapping[str, Any]], yes: str = "",
                         held: Row | None = None) -> list[Row]:
        """Pieces of work, each as `propose` takes it: all of them or none. Each has a question of its own, as a yes is
        only for exactly that. The page shows them as one. With a `yes`, a message of the owner's, they're approved, and so
        with a `held` start that ran out unstopped."""
        with self._change():
            made = []
            for piece in pieces:
                project = self._one("conversation", conversation)["project"]
                _refuse(self._why_cancelled(project, piece["ticket"]))
                self._no_work_yet(project, piece["ticket"])
                made.append(self.propose(conversation, **piece))
            together = uuid.uuid4().hex
            for one in made:
                asked = self.ask_about(one["id"], decisions.WORK)
                if yes:
                    self.start_on(one["id"], yes)
                elif held:
                    self._start_held(one["id"], asked, held)
                elif len(made) > 1:
                    self.outcome(asked["id"], "together", together)
            return made

    def _start_held(self, task: str, asked: Row, held: Row) -> None:
        """The owner saw exactly these in the talk and didn't stop it. It's on record as their own message."""
        work = self._work(task)
        _refuse(workflow.OFF_HERE if not work.switch else rip.why_a_press(work.task["agreed"], work.switch))
        _refuse(workflow.why_not_about(work, decisions.WORK))
        said = self._one("entry", held["entry"])
        self._taken_for_yes(asked, [decisions.YES], {
            "entry": said["id"], "words": said["text"][:LONGEST_YES], "said": said["made"], "held": held["id"]})

    # Fixes held for a moment before they start: `ae.rules.oneline`.

    def hold_start(self, conversation: str, line: str, parts: Sequence[Row], repo: str, at: float) -> Row:
        """The lead starts these on the owner's last message, unless they stop it before `at`. One that still waits for the
        same message is replaced. Once they stopped it, or it started, that message starts nothing more."""
        line = " ".join(line.split())
        if not line:
            raise AeError("Say in one `line` what you're starting.")
        with self._change():
            found = self._one("conversation", conversation)
            if found["attempt"]:
                raise AeError("Only the lead starts work.")
            if self.waiting(conversation):
                raise AeError("The owner has written more since. Read that first, and then start what still stands.")
            mine = self._all("entry", "conversation = ? AND kind = 'message' AND by = 'owner' AND state = 'done'",
                             conversation, order="place")
            _refuse(rip.why_no_yes(mine[-1:]))
            said = mine[-1]
            for one in self._all("held_start", "conversation = ? AND entry = ?", conversation, said["id"]):
                if one["state"] != oneline.HELD and one["why"] != oneline.REPLACED:
                    raise AeError("That message started this already, or they stopped it. Ask them in the talk.")
            self.call_off(conversation, oneline.REPLACED)
            held = self._add("held_start", project=found["project"], conversation=conversation, entry=said["id"], line=line,
                             repo=repo, parts=list(parts), at=at, state=oneline.HELD, why="", made=_now())
            self._add_entry(conversation, "note", "lead", line, data={"how": ONE_LINE, "held": held["id"]})
            return held

    def held_start(self, id: str) -> Row:
        with self._reading():
            return self._one("held_start", id)

    def held_starts(self) -> list[Row]:
        with self._reading():
            return self._all("held_start", order="rowid")

    def change_held(self, id: str, was: Sequence[str], **values: Any) -> Row:
        """Only while it's still in one of the states `was`, so that a press that comes late does nothing."""
        with self._change():
            found = self._one("held_start", id)
            if found["state"] not in was:
                raise AeError("That's over already." if found["state"] != oneline.HELD else "It still waits to start.")
            return self._put("held_start", id, **values)

    def call_off(self, conversation: str, why: str) -> None:
        """Nothing that still waits there starts. With no conversation, nothing anywhere."""
        with self._change():
            where, values = ("conversation = ? AND ", (conversation,)) if conversation else ("", ())
            for one in self._all("held_start", f"{where}state = ?", *values, oneline.HELD):
                self._put("held_start", one["id"], state=oneline.DROPPED, why=why)

    def _no_work_yet(self, project: str, ticket: str) -> None:
        its = self._all("task", "project = ? AND ticket = ?", project, ticket)
        going = next((one for one in its if one["state"] in (workflow.PROPOSED, workflow.GOING) and not workflow.is_design(one)), None)
        if going:
            raise AeError(f"Ticket {ticket} has work already: {going['id'][:8]}.", "To change that, give its id as `work`.")

    def _still_counts(self, project: str, ticket: str, said: Row, agreed: Row) -> None:
        """One message starts a ticket once, also after a restart in the middle or by way of other work on it. And what the
        owner decided about it later goes before what they had written. None starts what's for designs."""
        _refuse(self._being_undone(project, ticket))
        pressed = self._latest_starts().get((project, ticket))
        if pressed and pressed["made"] >= said["said"]:
            raise AeError("They pressed Start it on that ticket, which asks you to ask them. Leave `yes` out.")
        _refuse(self._why_no_words(project, ticket, agreed, said))
        for task in self._all("task", "project = ? AND ticket = ?", project, ticket):
            about = self._all("decision", "task = ?", task["id"])
            _refuse(rip.why_not_again(task, about, said))

    def why_not_start_on(self, task: str, yes: str, agreed: Row) -> None:
        """Raises if `start_on` would once the work is changed to that."""
        with self._reading():
            work = self._work(task)
            said = self._yes(work.task["conversation"], yes)
            self._still_counts(work.task["project"], work.task["ticket"], said, agreed)
            _refuse(workflow.OFF_HERE if not work.switch else rip.why_a_press(agreed, work.switch))

    def start_on(self, task: str, yes: str) -> Row:
        """The owner agreed to this in the talk, says the lead. So it's approved exactly as it's proposed now."""
        with self._change():
            work = self._work(task)
            said = self._yes(work.task["conversation"], yes)
            self._still_counts(work.task["project"], work.task["ticket"], said, work.task["agreed"])
            _refuse(workflow.OFF_HERE if not work.switch else rip.why_a_press(work.task["agreed"], work.switch))
            _refuse(workflow.why_not_about(work, decisions.WORK))
            asked = next((one for one in work.decisions if one["kind"] == decisions.WORK and one["state"] == "open"
                          and one["about"] == workflow.about(work, decisions.WORK)), None) or self.ask_about(task, decisions.WORK)
            return self._taken_for_yes(asked, [decisions.YES], said)

    def _why_no_words(self, project: str, ticket: str, agreed: Row, said: Row | None = None) -> str:
        """The one check whether words of the owner's may start this ticket, and why not. All else asks this. If ae can't tell, they
        may not: one press too many costs the owner a second.

        It's asked as the words are taken for a yes, with `said`, and once more in the change in which the first builder begins:
        see `workflow._asked`. What the words were about is settled by then, and designs of a later thought can't be it. But the
        ticket can have become one for designs in between."""
        if agreed.get("design"):
            return "" if self._on_start_building(agreed, said) else rip.why_a_press(agreed, {})
        its = self._drawn_for(project, ticket)
        if its:
            return rip.why_no_yes_for_them(its[0][1])
        if name := self._can_be_a_new_one_for(project, ticket):
            return rip.why_no_yes_yet(name, ticket)
        if said is None or said.get("plan"):  # a press on a plan names its tickets, so it's no vague word
            return ""
        for task in self._all("task", "project = ?", project):
            if workflow.is_design(task) and (why := rip.why_no_yes_before(task, said)):
                return why
        if any(name.casefold() == designs.NONE for _, name in self._ideas(project)):  # from before that was refused
            return rip.ALSO_CALLED_NONE
        if agreed.get("designs") == designs.NONE or self._said_to_be_for_none(project, ticket):
            return ""
        why = rip.why_name_them(self._unbuilt(project), "beside its `ticket`")
        return why and f"{why}propose it without `yes`, with `design` for the version that they want."

    def _on_start_building(self, agreed: Row, said: Row | None) -> bool:
        """Whether ae made this work for "Start building", as that press had it, from the design that the owner signed
        off. Words of theirs start none of it: only the yes to its plan, which is that press."""
        start = agreed.get(fixing.STARTED_BY)
        if not start or start["what"] != agreed["what"] or said and not said.get("plan"):
            return False
        signed = self._signed(self._one("flow", start["flow"]))
        return bool(signed) and fixing.is_signed(signed, agreed)

    def make_on(
        self, conversation: str, name: str, about: Row, options: Sequence[Mapping[str, str]], yes: str
    ) -> tuple[Row, list[Row]]:
        """The same for a set of ticket changes: all in it. Whoever makes them says so with `told`.

        Also gives the open sets whose place it took, as those are partly for the same. That's in the same go, so that a
        press on one of them comes before this and counts, or finds it closed."""
        with self._change():
            said = self._yes(conversation, yes)
            sets = self._all("decision", "conversation = ? AND kind = ?", conversation, decisions.TICKETS)
            _refuse(backlog.made_before(about["changes"], [
                one for one in sets if (decisions.taken_for_yes(one) or {}).get("entry") == said["entry"]]))
            _refuse(backlog.chosen_since(about["changes"], [
                one for one in sets if one["state"] == "answered" and not decisions.taken_for_yes(one)
                and one["answered"] >= said["said"]]))
            replaced = [self.withdraw(one["id"], "A newer set took its place.") for one in sets
                        if one["state"] == "open" and backlog.in_both(about["changes"], one["about"]["changes"])]
            asked = self.ask(conversation, name, kind=decisions.TICKETS, many=True, about=about, options=options)
            return self._taken_for_yes(asked, [one["id"] for one in options], said, told=False), replaced

    def _yes(self, conversation: str, message: str) -> Row:
        """The owner's message that it names, as it's kept with what it starts."""
        mine = "conversation = ? AND kind = 'message' AND by = 'owner'"
        lead = not self._one("conversation", conversation)["attempt"] and len(message) >= rip.SHORTEST
        found = self._all("entry", f"{mine} AND substr(id, 1, ?) = ?", conversation, len(message), message) if lead else []
        _refuse(rip.why_no_yes(found))
        return {"entry": found[0]["id"], "words": found[0]["text"][:LONGEST_YES], "said": found[0]["made"]}

    def _taken_for_yes(self, asked: Row, choices: list[str], said: Row, told: bool = True) -> Row:
        """It says so for good, and never that they pressed anything. The words aren't an addition of theirs either."""
        now = _now()
        return self._put("decision", asked["id"], state="answered", choices=choices, words="", answered=now, pending=None,
                         told=now if told else None, outcome={**asked["outcome"], "yes": said})

    def anyway(self, decision: str) -> Row:
        """The owner takes a project's checks as they are, though they didn't pass when they were tried."""
        with self._change():
            one = self._one("decision", decision)
            if one not in self._switched(one["project"]).values() or decisions.tried(one) != decisions.FAILED:
                raise AeError("There are no checks there that failed when ae tried them.")
            return self.outcome(decision, "try", {**one["outcome"]["try"], "anyway": True})

    def _nobody_waits_for(self, yes: Row | None) -> None:
        """What came of its checks doesn't matter any more, so the lead isn't told of it."""
        if yes and not yes["told"]:
            self._put("decision", yes["id"], told=_now())

    def _switched(self, project: str) -> dict[str, Row]:
        return decisions.switched(self._all("decision", "project = ? AND kind = ?", project, decisions.SWITCH))

    def _open_offers(self, project: str) -> list[Row]:
        return self._all("decision", "project = ? AND kind = ? AND state = 'open'", project, decisions.SWITCH)

    def _look_at_questions(self, project: str) -> None:
        for task in self._all("task", "project = ? AND state NOT IN ('done', 'dropped')", project):
            self._close_questions(task["id"])
        self._ask_to_agree_anew(project)

    def _ask_to_agree_anew(self, project: str) -> None:
        """Where a plan is asked about. Its buttons say whether anything would start."""
        for plan in self._all("plan", "project = ?", project):
            if self._open_about(plan, decisions.PLAN):
                self._ask_to_agree(plan)

    def agreed(self, conversation: str, what: str, quote: str) -> Row:
        """Something the owner said without being asked, in their own words. It replaces nothing."""
        if not what.strip():
            raise AeError("Say what was agreed.")
        with self._change():
            project = self._one("conversation", conversation)["project"]
            said = decisions.really_said(quote, self._all(
                "entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND state = 'done'",
                conversation, order="place",
            ))
            if said is None:
                raise AeError(
                    "The owner didn't say that in this conversation, word for word.",
                    "Quote them exactly, or ask them.",
                )
            now = _now()
            made = self._add(
                "decision", project=project, conversation=conversation, kind=decisions.SAID,
                question=what, about={"entry": said["id"], "said": said["made"]}, options=[], many=False,
                pick=[], pick_why="", state="answered", why="", words=quote.strip(), asked=now,
                answered=now, told=now,
            )
            self._add_entry(conversation, "question", "lead", "", decision=made["id"])
            return made

    def outcome(self, decision: str, part: str, how: Row) -> Row:
        """How far ae is with a part of what the owner approved."""
        with self._change():
            before = self._one("decision", decision)
            now = self._put("decision", decision, outcome={**before["outcome"], part: how})
            if before["kind"] == decisions.TICKETS:
                self._ask_anew(before["project"])  # a ticket can be for designs by this
            return now

    def decision(self, id: str) -> Row:
        with self._reading():
            return self._one("decision", id)

    def decisions(self, project: str) -> list[Row]:
        """All of a project's, in the order they were asked."""
        with self._reading():
            return self._all("decision", "project = ?", project, order="asked, rowid")

    def messages(self, conversation: str, most: int) -> list[Row]:
        """The last ones, in order. Not what's waiting or was taken back."""
        with self._reading():
            return self._all(
                "entry", "conversation = ? AND kind = 'message' AND state = 'done'", conversation,
                order=f"place DESC LIMIT {int(most)}",
            )[::-1]

    def find_messages(self, conversation: str, words: Sequence[str], most: int) -> list[Row]:
        """The last ones that have every one of these words, in order."""
        with self._reading():
            has = "".join(" AND text LIKE ? ESCAPE '!'" for _ in words)
            like = [f"%{_exactly(word)}%" for word in words]
            return self._all(
                "entry", f"conversation = ? AND kind = 'message' AND state = 'done'{has}", conversation,
                *like, order=f"place DESC LIMIT {int(most)}",
            )[::-1]

    def answers(self, session: str, ask: str) -> list[Row] | None:
        """The answers to what a session asked at once, or None while one is still missing."""
        with self._reading():
            asked = self._all("decision", "session = ? AND ask = ?", session, ask)
            answered = asked and all(one["state"] == "answered" for one in asked)
            return asked if answered else None

    def asked_by(self, session: str) -> list[Row]:
        """What it asked that isn't settled: it waits for the owner, or for what they answered."""
        with self._reading():
            return self._all("decision", "session = ? AND ask IS NOT NULL AND told IS NULL AND state != 'withdrawn'", session)

    def untold(self, conversation: str) -> list[Row]:
        """The answers that no agent has yet, in order. One stays here until `told`.

        Not those to what ae asked by itself, as no agent waits for them.
        """
        with self._reading():
            return [
                one for one in self._all(
                    "decision", "state = 'answered' AND told IS NULL AND conversation = ?",
                    conversation, order="answered, rowid",
                )
                if one["kind"] not in decisions.AES_OWN
            ]

    def told(self, decision: str) -> Row:
        """An agent has the answer. If its session settles the question, that's noted by itself."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] != "answered" or asked["told"]:
                return asked
            return self._put("decision", decision, told=_now())

    def withdraw(self, decision: str, why: str) -> Row:
        """Nobody needs the answer any more. One that was given stays. One that was only pressed isn't taken, as it was
        for what's no longer so: which press it was stays, so that every page can say so."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] != "open":
                return asked
            return self._put("decision", decision, state="withdrawn", pending=None, why=why, withdrawn=_now())

    # Designs to try. Only `ae.service.designs` adds one, once it has checked all of it.

    def keep_designs(
        self, conversation: str, name: str, version: int, *, repo: str, sha: str, designs: Sequence[Row], pick: str, says: str,
        task: str | None = None,
    ) -> Row:
        """The next version of a set, and its place in the talk. The one that's there already, if it's given again.
        `task` is the designer's work, if one made it."""
        with self._change():
            if self._one("conversation", conversation)["attempt"]:
                raise AeError("Designs are shown in the conversation with the lead.")
            before = self._all("design_set", "conversation = ? AND name = ?", conversation, name, order="version")
            again = next((one for one in before if one["version"] == version), None)
            if again:
                if (again["sha"], again["designs"], again["pick"], again["says"]) != (sha, list(designs), pick, says):
                    raise AeError(f"There's a version {version} of {name} already, and it never changes.",
                                  f"Give this one as version {before[-1]['version'] + 1}.")
                return again
            if version != len(before) + 1:
                raise AeError(f"The next version of {name} is {len(before) + 1}, not {version}.")
            made = self._add("design_set", conversation=conversation, name=name, version=version, repo=repo, sha=sha,
                             designs=list(designs), pick=pick, says=says, failed={}, made=_now(), task=task)
            self._add_entry(conversation, "note", "lead", "", design_set=made["id"])
            self._something_happened(conversation, name)
            return made

    def designs(self, id: str) -> Row:
        """One version of a set. `failed` has the words about each design in it that didn't open, by its key."""
        with self._reading():
            return self._one("design_set", id)

    def design_opened(self, id: str, key: str, opened: bool, words: str = "") -> str:
        """What the page saw of it, and what the design says of itself. That can be a lie, so it's only kept.

        Its lead hears once of each design that a designer made and that doesn't open. This gives the conversation then."""
        with self._change():
            found = self._one("design_set", id)
            if key not in [one["key"] for one in found["designs"]]:
                raise AeError("There's no such design.")
            failed = {name: why for name, why in found["failed"].items() if name != key}
            if not opened:
                failed[key] = words[:designs.WORDS]
            if failed != found["failed"]:
                self._put("design_set", id, failed=failed)
            what = f"{going.UNOPENED} {key}"
            if opened or not found["task"] or self._all("news", "task = ? AND what = ?", found["task"], what):
                return ""
            self._is_news(self._one("task", found["task"]), what)
            return found["conversation"]

    # Changing them, going back and dropping the idea. A lead only does so on the owner's words: see `designs.why_not_on`.

    def ticket_of_designs(self, conversation: str, name: str) -> str:
        tasks = self._designers(conversation, name)
        return (tasks[-1]["ticket"] or "") if tasks else ""

    def ask_for_change(
        self, conversation: str, *, name: str, start: int, said: str, what: str, count: int, changes: str, stays: str, unsure: str = "",
        agent: Mapping[str, str] | None = None, words: Row | None = None,
    ) -> Row:
        """The next version of a set, by a designer again. It begins from version `start`, and all that there are stay.

        `said` is what the owner said for it: the name of their message, or their words if it has none. It takes no other
        yes, as nothing is built. Without an `agent` it's the one that designed the newest. `words` is the owner's message
        where their press asked for it, and not a lead that has read it."""
        with self._change():
            sets, tasks = self._versions(conversation, name), self._designers(conversation, name)
            if not sets and tasks:
                _refuse(self._why_not_beside(tasks[-1]))
            if not sets or not sets[-1]["task"]:
                raise self._no_such_designs(conversation, name)
            newest, last = sets[-1], tasks[-1]
            begins = next((one for one in sets if one["version"] == start), None)
            if begins is None:
                raise AeError(f"There's no version {start} of {name}. The newest is {newest['version']}.")
            _refuse(designs.why_not_changed(changes, stays, unsure))
            words = words or self._owners_words(conversation, said, name)
            stages = workflow.design_plan(agent or last["workflow"][0])
            change = {
                "version": newest["version"] + 1, "from": start, "changes": changes.strip(), "stays": stays.strip(), "unsure": unsure.strip(),
                "words": words["text"][:LONGEST_YES], "said": words["id"],
                "begins": [{part: one[part] for part in ("key", "name", "file")} for one in begins["designs"]],
            }
            before = last["agreed"]
            same = {**before.get("change", {}), "version": 0} == {**change, "version": 0} and (before["what"], before["count"]) == (what, count)
            if same and last["state"] != workflow.DROPPED:
                return last  # asked again, such as after a call that seemed to fail
            _refuse(self._why_not_beside(last))
            _refuse(self._why_not_on(words, sets, last))
            agreed = {**{part: before[part] for part in ("repo", "into", "lands")}, "what": what, "count": count, "right": [], "setup": "",
                      "checks": "", "change": change, **self._unread(conversation)}
            _refuse(workflow.why_not_designed(agreed))
            _refuse(self._why_not_more(conversation))
            if newest["dropped"]:
                self._take_up(newest)
            made = self._new_task(self._one("conversation", conversation), last["ticket"], name, agreed, stages, "")
            self._something_happened(conversation, name)
            return made

    def version_before(self, task: str) -> Row | None:
        """The version that this designer's comes after, with all the earlier ones in its commit. None for the first."""
        with self._reading():
            its = self._one("task", task)
            version = designs.version_of(its["agreed"])
            return next((one for one in self._versions(its["conversation"], its["title"]) if one["version"] == version - 1), None)

    def show_designs(self, conversation: str, name: str, version: int, key: str = "") -> Row:
        """Put a version in the talk once more, as the one to look at. Nothing else changes: the later ones stay."""
        with self._change():
            sets = self._versions(conversation, name)
            if not sets:
                raise self._no_such_designs(conversation, name)
            found = next((one for one in sets if one["version"] == version), None)
            if found is None:
                raise AeError(f"There's no version {version} of {name}. The newest is {sets[-1]['version']}.")
            if key:
                self._its_design(conversation, found["id"], key)
            self._add_entry(conversation, "note", "lead", "", design_set=found["id"], data={"how": designs.SHOWN, "key": key})
            return found

    def why_not_drop_on(self, conversation: str, name: str, said: str) -> None:
        """Raises if `drop_idea` would."""
        with self._reading():
            self._words_for_drop(conversation, name, said)

    def drop_idea(self, conversation: str, name: str, said: str | None = None) -> None:
        """Nothing comes of these designs. All of them stay, and so does what was said. The designer that's at them is stopped
        already: this puts that on record too. `said` is for a lead, as with a change: without it it's the owner's own press."""
        with self._change():
            words = "" if said is None else self._words_for_drop(conversation, name, said)
            sets, at_it = self._versions(conversation, name), self._at_it(conversation, name)
            if at_it and sets and sets[-1]["task"] == at_it["id"]:
                at_it = None  # what it made is in the talk already, and all that's left is ae's own
            if not sets and not at_it:
                raise self._no_such_designs(conversation, name)
            for asked in self._all("decision", "conversation = ? AND kind = ? AND state = 'open'", conversation, decisions.QUESTION):
                if asked["about"].get("designs") == name:
                    self.withdraw(asked["id"], "You dropped the idea that it was about." if said is None else "The idea that it was about was dropped.")
            if at_it:
                self._drop(at_it["id"], "The idea was dropped.")
            if not sets:
                self._note_dropped(at_it, words)
            elif not sets[-1]["dropped"]:
                newest = self._put("design_set", sets[-1]["id"], dropped=_now())
                self._db.execute("DELETE FROM shelf WHERE prototype = ?", (prototypes.id_of(conversation, name),))  # it goes by this now
                self._add_entry(conversation, "note", "lead" if said else "owner", "", design_set=newest["id"], data={
                    "how": designs.DROPPED, "on": words, **({"task": at_it["id"], "version": designs.version_of(at_it["agreed"])} if at_it else {})})
                self._something_happened(conversation, name)
                if said is None and newest["task"]:
                    self._is_news(self._one("task", newest["task"]), going.IDEA_DROPPED)

    def pick_up(self, entry: str) -> None:
        """The owner wants back what a note in the talk says was dropped: the idea, just as it was, or what a designer was at,
        and then one begins on that again."""
        with self._change():
            note = self._one("entry", entry)
            if note["kind"] != "note" or note["data"].get("how") != designs.DROPPED:
                raise AeError("There's nothing there to pick up again.")
            if note["design_set"]:
                return self.take_up(note["design_set"])
            its = self._one("task", note["data"]["task"])
            sets = self._versions(its["conversation"], its["title"])
            if [one for one in self._designers(its["conversation"], its["title"]) if one["made"] > its["made"] and one["state"] != workflow.DROPPED]:
                return None  # pressed twice, or it was asked for again since
            if len(sets) + 1 != designs.version_of(its["agreed"]):
                raise AeError("There are other designs of that name by now.", "Tell the lead what you want.")
            _refuse(self._why_not_more(its["conversation"], by_owner=True))
            if sets and sets[-1]["dropped"]:
                self._take_up(sets[-1])
            self._begin_again(its)
            return None

    def _begin_again(self, its: Row) -> None:
        """The same designs, by a designer that begins from the start: what the stopped one had wasn't kept."""
        agreed = {name: value for name, value in its["agreed"].items() if name != "folder"}
        told = [*agreed.get("told", ()), *workflow.added(self._work(its["id"])), *(one["text"] for one in self._all(
            "entry", "by = 'owner' AND kind = 'message' AND state IN ('done', 'waiting') AND conversation IN "
            "(SELECT id FROM conversation WHERE attempt IN (SELECT id FROM attempt WHERE task = ?))", its["id"]))]
        agreed.update({"told": told} if told else {})
        self._new_task(self._one("conversation", its["conversation"]), its["ticket"], its["title"], agreed, its["workflow"], "")
        self._something_happened(its["conversation"], its["title"])

    def take_up(self, id: str) -> None:
        """The idea is no longer dropped, by the owner's own press. That's no news if it wasn't. If a designer was stopped with
        it, the version that it was at is begun again."""
        with self._change():
            asked = self._one("design_set", id)
            its = self._versions(asked["conversation"], asked["name"])[-1]
            if its["dropped"]:
                note = next(one["data"] for one in reversed(self._all("entry", "design_set = ?", its["id"], order="place")) if one["data"].get("how") == designs.DROPPED)
                stopped = self._one("task", note["task"]) if note.get("task") else None
                if stopped:
                    _refuse(self._why_not_more(its["conversation"], by_owner=True))
                self._take_up(its, designs.version_of(stopped["agreed"]) if stopped else 0)
                if its["task"]:
                    self._is_news(self._one("task", its["task"]), going.PICKED_UP)
                if stopped:
                    self._begin_again(stopped)

    def _take_up(self, its: Row, again: int = 0) -> None:
        """`again` is the version that's begun again with it, if one is."""
        self._put("design_set", its["id"], dropped=None)
        self._add_entry(its["conversation"], "note", "owner", "", design_set=its["id"], data={"how": designs.PICKED_UP, **({"version": again} if again else {})})
        self._something_happened(its["conversation"], its["name"])

    # Building one. What's agreed then has that one version with all its words, and `workflow.why_not_this_design` says how long
    # a yes to that counts.

    def designed_in(self, conversation: str, name: str) -> str:
        """The chat whose designs of this name a lead here builds from: its own, or for the chat that a build of Plan and
        backlog started in, the one where that build's design was drawn."""
        with self._reading():
            if not self._versions(conversation, name):
                for one in self._all("decision", "conversation = ? AND kind = ?", conversation, decisions.PLAN):
                    design = (one["about"] or {}).get("design")
                    if design and design["name"] == name:
                        return design["conversation"]
            return conversation

    def to_build(self, conversation: str, name: str, version: int, key: str = "", loose: Sequence[Mapping[str, Any]] = ()) -> Row:
        """What's agreed about the design when this one is built, from the records alone. `loose` is what the lead says is still
        open in it, each with its pick, and with what the owner `said` of it if they did."""
        with self._reading():
            sets = self._versions(conversation, name)
            if not sets:
                raise self._no_such_designs(conversation, name)
            found = next((one for one in sets if one["version"] == version), None)
            if found is None:
                raise AeError(f"There's no version {version} of {name}. The newest is {sets[-1]['version']}.")
            if sets[-1]["dropped"]:
                raise AeError(f"The owner dropped the idea behind “{name}”, so it can't be built.", "They can pick it up again, with the button there. Tell them so.")
            keys = [one["key"] for one in found["designs"]]
            if not key and len(keys) > 1:
                raise AeError(f"Version {version} has {', '.join(keys)}. Say which one the owner wants, as `key`.")
            self._its_design(conversation, found["id"], key or keys[0])
            if (key or keys[0]) in found["failed"]:
                raise AeError("That one doesn't open on the owner's page, so they can't say yes to it.", "Have it made anew with `change_designs`, if they want that.")
            _refuse(designs.why_not_loose(loose))
            told = [{"what": one["what"].strip(), "pick": one["pick"].strip(), "said": self._all_they_said(conversation, str(one["said"]), name)
                     if str(one.get("said") or "").strip() else ""} for one in loose]
            change = self._one("task", found["task"])["agreed"].get("change") if found["task"] else None
            return {"design": designs.to_build(found, key or keys[0], change, told), workflow.AS_OF: self._idea(conversation, name).happened}

    def _all_they_said(self, conversation: str, said: str, name: str) -> str:
        """Someone builds by it, so nothing of it may be missing without a sign."""
        text = self._owners_words(conversation, said, name)["text"]
        if len(text) > LONGEST_YES:
            raise AeError(f"That message has more than {LONGEST_YES} letters, so it can't stand here whole.", "Leave `said` out, put what they want in `pick`, "
                          "and all that goes with it in `what` of the work.")
        return text

    def repo_of_designs(self, set: str) -> str:
        with self._reading():
            return self._one("design_set", set)["repo"]

    def why_not_apart(self, conversation: str, ticket: str, agreed: Row) -> str:
        """Why this can't be proposed without saying whether it's built from a design, as there are some for its ticket, or some
        that it could be for. Or the owner would be asked about other work than they think, with no word of a design."""
        if agreed.get("design") or agreed.get("designs") == designs.NONE:
            return ""
        with self._reading():
            project = self._one("conversation", conversation)["project"]
            its = self._drawn_for(project, ticket, open=True)
            if its:
                return (f"There are designs for ticket {ticket}: “{its[0][1]}”. Give the version that the owner wants as `design`. If they said that it's built "
                        "without those, send exactly the same again, with `\"designs\": \"none\"` beside its `ticket`.")
            why = "" if self._said_to_be_for_none(project, ticket) else rip.why_name_them(self._unbuilt(project), "beside its `ticket`")
            return why and f"{why}give the version that the owner wants as `design`."

    def unbuilt_designs(self, conversation: str) -> list[str]:
        """The designs in this project that nothing was built from as they are now, and that aren't dropped."""
        with self._reading():
            return self._unbuilt(self._one("conversation", conversation)["project"])

    def names_of_designs(self, conversation: str) -> list[str]:
        """All that aren't dropped, also what's built already: another ticket can be for the same."""
        with self._reading():
            return [name for _, name in self._ideas(self._one("conversation", conversation)["project"])]

    def built_from(self, set: str, key: str, but: str = "") -> list[Row]:
        """Other work that this same design is being built in, or was. That can be right, but nobody should do it unaware."""
        with self._reading():
            project = self._one("conversation", self._one("design_set", set)["conversation"])["project"]
            return [one for one in self._all("task", "project = ?", project) if one["id"] != but and one["state"] != workflow.DROPPED
                    and (its := one["agreed"].get("design")) and (its["set"], its["key"]) == (set, key)]

    def _idea(self, conversation: str, name: str) -> designs.Idea:
        sets, tasks = self._versions(conversation, name), self._designers(conversation, name)
        noted = [one for each in sets for one in self._all("entry", "design_set = ?", each["id"]) if one["data"].get("how") in (designs.DROPPED, designs.PICKED_UP)]
        at_it = [designs.version_of(one["agreed"]) for one in tasks if one["state"] not in (workflow.DONE, workflow.DROPPED)]
        return designs.Idea(name, max([one["version"] for one in sets] + at_it, default=0), len(sets) + len(tasks) + len(noted), bool(sets and sets[-1]["dropped"]))

    def _something_happened(self, conversation: str, name: str) -> None:
        """In the same go as that: what's asked about building one of these isn't what the owner would get any more."""
        self._ask_anew(self._one("conversation", conversation)["project"])

    def _ask_anew(self, project: str) -> None:
        """Closes each question about work that isn't what they'd get any more. ae can ask some again by itself. For one whose ticket has
        designs by now it can't, before the lead says whether it's built from them. So the lead hears that, once for each question."""
        for task in self._all("task", "project = ? AND state = ?", project, workflow.PROPOSED):
            if workflow.is_design(task):
                continue
            work = self._work(task["id"])
            asked = next((one for one in reversed(work.decisions) if one["kind"] == decisions.WORK), None)
            self._close_questions(task["id"])
            if work.drawn and asked and (asked["state"] == "open" or asked["choices"] == [decisions.YES]) and not self._all(
                    "news", "task = ? AND what = ? AND made >= ?", task["id"], going.UNSAID, asked["asked"]):
                self._is_news(task, going.UNSAID)

    def _drawn_for(self, project: str, ticket: str, open: bool = False) -> list[tuple[str, str]]:
        """The designs that are for this ticket, each by its talk and its name: they were asked for it, it was made for them, or
        they were to be built for it. That only ever grows. Nothing that comes of the designs, the work or the ticket later takes
        it away. What a ticket was split from, or was joined with, counts too. With `open`, only those that aren't dropped or built."""
        its, changes, more = {ticket}, self._ticket_changes(project), True
        while more:
            more = set()
            for row, made, _ in changes:
                if row["kind"] == backlog.JOIN and row.get("of"):
                    more |= {row["of"], row["into"]} if its & {row["of"], row["into"]} else set()
                elif row.get("of") and its & set(made):
                    more.add(row["of"])
            more -= its
            its |= more
        tasks = self._all("task", "project = ?", project)
        drawn = [(one["conversation"], one["title"]) for one in tasks if workflow.is_design(one) and one["ticket"] in its]
        drawn += [(talk, row["designs"]) for row, made, talk in changes if its & set(made) and row.get("designs") not in (None, designs.NONE)]
        for one in tasks:
            if one["ticket"] in its:
                drawn += [*map(tuple, one["agreed"].get(workflow.DRAWN, ())), *([self._idea_of(one["agreed"]["design"])] if one["agreed"].get("design") else [])]
        unbuilt = {name for name in self._ideas(project) if not self._is_built(project, name)} if open else ()
        return [one for one in dict.fromkeys(drawn) if not open or one in unbuilt]

    def _idea_of(self, design: Row) -> tuple[str, str]:
        return self._one("design_set", design["set"])["conversation"], design["name"]

    def _ideas(self, project: str) -> list[tuple[str, str]]:
        """All that designs were asked for in this project and that isn't dropped."""
        asked = [one for one in self._all("task", "project = ?", project) if workflow.is_design(one)]
        there = {(one["conversation"], one["name"]) for each in {one["conversation"] for one in asked} for one in self._all("design_set", "conversation = ?", each)}
        return [one for one in dict.fromkeys((one["conversation"], one["title"]) for one in asked if one["state"] != workflow.DROPPED or (one["conversation"], one["title"]) in there)
                if not self._idea(*one).dropped]

    def _is_built(self, project: str, idea: tuple[str, str]) -> bool:
        """Whether work from its newest version has begun, and nothing happened with it since that was agreed. Then nobody waits for
        it. Nor if its ticket was built without it, as the owner agreed to."""
        now, tasks = self._idea(*idea), [one for one in self._all("task", "project = ?", project) if one["state"] in (workflow.GOING, workflow.DONE)]
        newest = max((one["made"] for one in self._versions(*idea)), default="")
        return any(
            self._idea_of(its) == idea and its["version"] == now.newest and one["agreed"].get(workflow.AS_OF) == now.happened if (its := one["agreed"].get("design")) else
            one["state"] == workflow.DONE and one["agreed"].get("designs") == designs.NONE and newest < (one["ended"] or "") and idea in self._drawn_for(project, one["ticket"])
            for one in tasks)

    def _unbuilt(self, project: str) -> list[str]:
        return [one[1] for one in self._ideas(project) if not self._is_built(project, one)]

    def _ticket_changes(self, project: str) -> list[tuple[Row, list[str], str]]:
        """Each change to the tickets that was made or begun, with the new ones that came of it and the talk that it was in. One
        that failed before its first step changed nothing."""
        return [(row, one["outcome"][row["id"]].get("made") or [], one["conversation"])
                for one in self._all("decision", "project = ? AND kind = ?", project, decisions.TICKETS)
                for row in one["about"].get("changes", ()) if (how := (one["outcome"] or {}).get(row["id"])) and ("step" in how or how["state"] == backlog.MADE)]

    def _can_be_a_new_one_for(self, project: str, ticket: str) -> str:
        """The designs that this ticket can be for without ae knowing it, by name: the tracker was asked for a new one for them, and ae has
        no number of it. Not if this was there before that, or came of something else that ae made."""
        changes = self._ticket_changes(project)
        if ticket in {id for _, made, _ in changes for id in made}:
            return ""
        for one in self._all("decision", "project = ? AND kind = ?", project, decisions.TICKETS):
            for row in one["about"].get("changes", ()):
                how = (one["outcome"] or {}).get(row["id"])
                if how and backlog.may_be_for_designs(row) and backlog.may_have_made(row, how) and ticket not in how.get("there", ()):
                    its = [(one["conversation"], row["designs"])] if row.get("designs") else self._drawn_for(project, row["of"])
                    if its:
                        return its[0][1]
        return ""

    def _said_to_be_for_none(self, project: str, ticket: str) -> bool:
        """The lead said so as the ticket was made, of all designs that weren't built by then."""
        return any(ticket in made and row.get("designs") == designs.NONE and not set(self._unbuilt(project)) - set(row.get("beside", ()))
                   for row, made, _ in self._ticket_changes(project))

    def must_be_designs(self, conversation: str, name: str) -> None:
        """Raises if there are none of that name to ask about."""
        with self._reading():
            if not self._versions(conversation, name):
                raise self._no_such_designs(conversation, name)

    def designer_at(self, conversation: str, name: str) -> str | None:
        """The work of the designer that's making these, if one is."""
        with self._reading():
            at_it = self._at_it(conversation, name)
            return at_it["id"] if at_it else None

    def _versions(self, conversation: str, name: str) -> list[Row]:
        return self._all("design_set", "conversation = ? AND name = ?", conversation, name, order="version")

    def _designers(self, conversation: str, name: str) -> list[Row]:
        return [one for one in self._all("task", "conversation = ? AND title = ?", conversation, name) if workflow.is_design(one)]

    def _at_it(self, conversation: str, name: str) -> Row | None:
        return next((one for one in self._designers(conversation, name) if one["state"] not in (workflow.DONE, workflow.DROPPED)), None)

    def _no_such_designs(self, conversation: str, name: str) -> AeError:
        names = list(dict.fromkeys(one["name"] for one in self._all("design_set", "conversation = ? AND task IS NOT NULL", conversation)))
        return AeError(f"There are no designs called {name} that a designer made in this talk.",
                       f"There are: {', '.join(names)}." if names else "Have some made with `start_designs` first.")

    def _its_design(self, conversation: str, id: str, key: str) -> None:
        its = self._one("design_set", id)
        if its["conversation"] != conversation or key not in [one["key"] for one in its["designs"]]:
            raise AeError("There's no such design in this talk.")

    def _why_not_beside(self, last: Row) -> str:
        """One version of a set at a time, or the second wouldn't have the first in it."""
        if last["state"] in (workflow.DONE, workflow.DROPPED):
            return ""
        version = designs.version_of(last["agreed"])
        return (f"Version {version} is stopped, and only the owner lets it go on or ends it, at that work on the page. Tell them so." if last["held"]
                else f"Version {version} is being made, and the next one begins from it. Once ae tells you that it's there, ask again on the same words. "
                "If it can't wait, the owner can tell the designer, at that work on the page.")

    def _why_not_more(self, conversation: str, by_owner: bool = False) -> str:
        project = self._one("conversation", conversation)["project"]
        made, word = [one for one in self._all("task", "project = ?", project) if workflow.is_design(one)], self._owners_last_word(conversation)
        return workflow.why_not_more_designs(
            sum(one["state"] not in (workflow.DONE, workflow.DROPPED) for one in made),
            0 if by_owner else sum(one["conversation"] == conversation and one["made"] > word for one in made))

    def _owners_words(self, conversation: str, said: str, name: str) -> Row:
        """What the owner said, by the name it came to the lead with, or word for word: a message, or an answer to a question.
        Only what the lead has read counts, and nothing that they said beside designs of another name than `name`. The words
        of a choice are the lead's own, so an answer that's only that goes by its name."""
        rows = [{"id": one["id"], "text": one["text"], "quote": one["text"], "made": one["made"], "of": self._name_of((one["data"].get("looking") or {}).get("set"))} for one in self._all(
            "entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND state = 'done'", conversation)]
        for one in self._all("decision", "conversation = ? AND kind = ? AND state = 'answered' AND told IS NOT NULL", conversation, decisions.QUESTION):
            chosen = [each["label"] for each in one["options"] if each["id"] in (one["choices"] or ())]
            rows.append({"id": one["id"], "text": "\n".join(filter(None, [*chosen, one["words"]])), "quote": one["words"], "made": one["answered"],
                         "of": one["about"].get("designs", "")})
        rows.sort(key=lambda one: one["made"])
        id = said.strip().strip("[]").removeprefix("message").strip()
        named = [one for one in rows if len(id) >= rip.SHORTEST and one["id"].startswith(id)]
        found = named[0] if len(named) == 1 else decisions.really_said(said, [{**one, "text": one["quote"], "whole": one} for one in rows])
        if found and "whole" in found:
            _refuse("" if decisions.all_of_it(said, found["quote"]) else "That's only a part of what the owner wrote, and what's around it can turn it "
                    "around. Give the name of that message, if it came with one, or quote all of it.")
            found = found["whole"]
        if found is None:
            raise AeError("The owner didn't write that in this conversation.", "Give the name of their message, if it came with one. If not, quote "
                          "them word for word, or ask them.")
        if found["of"] and found["of"] != name:
            raise AeError(f"The owner said that about “{found['of']}”, and not about “{name}”.", "Ask them.")
        return found

    def _name_of(self, set: str | None) -> str:
        return self._one("design_set", set)["name"] if set else ""

    def _why_not_on(self, words: Row, sets: Sequence[Row], last: Row) -> str:
        picked = [one["made"] for each in sets for one in self._all("entry", "design_set = ?", each["id"]) if one["data"].get("how") == designs.PICKED_UP]
        return designs.why_not_on(words, designs.version_of(last["agreed"]), last["made"], sets[-1]["dropped"] or "" if sets else "", max(picked, default=""),
                                  last["agreed"].get("unread", ()))

    def _words_for_drop(self, conversation: str, name: str, said: str) -> str:
        sets, tasks = self._versions(conversation, name), self._designers(conversation, name)
        if not tasks:
            raise self._no_such_designs(conversation, name)
        words = self._owners_words(conversation, said, name)
        _refuse(self._why_not_on(words, sets, tasks[-1]))
        return words["text"][:LONGEST_YES]

    def _note_dropped(self, its: Row, words: str = "") -> None:
        """In the talk, so that the owner sees it there and can take it back."""
        self._add_entry(its["conversation"], "note", "lead" if words else "owner", "", data={
            "how": designs.DROPPED, "on": words, "task": its["id"], "name": its["title"], "version": designs.version_of(its["agreed"])})

    def unopened(self, task: str) -> list[tuple[str, str]]:
        """The designs of this work that don't open, each by its name with what it says of that."""
        with self._reading():
            return [(one["name"], found["failed"][one["key"]]) for found in self._all("design_set", "task = ?", task)
                    for one in found["designs"] if one["key"] in found["failed"]]

    def designs_of(self, project: str) -> list[Row]:
        """Every version of every set in the project, in the order they came."""
        with self._reading():
            return self._all("design_set", "conversation IN (SELECT id FROM conversation WHERE project = ?)", project)

    def shelved(self, project: str) -> dict[str, tuple[str, str]]:
        """Where the owner put a prototype by hand and when, by its id."""
        with self._reading():
            found = self._db.execute("SELECT prototype, place, made FROM shelf WHERE project = ?", (project,))
            return {id: (place, made) for id, place, made in found}

    def shelve(self, project: str, prototype: str, place: str) -> None:
        """No page is told: whoever shows them asks again."""
        with self._change():
            self._one("project", project)
            newest = {prototypes.id_of(one["conversation"], one["name"]): one for one in self.designs_of(project)}.get(prototype)
            if place == prototypes.PLAY and newest and newest["dropped"]:
                return  # dropped again, just now
            self._db.execute("DELETE FROM shelf WHERE project = ? AND prototype = ?", (project, prototype))
            self._db.execute("INSERT INTO shelf VALUES (?, ?, ?, ?)", (project, prototype, place, _now()))

    def unshelve(self, project: str, prototype: str, place: str, made: str) -> None:
        """Forgets where it was put, if that's still what `shelved` said: it can have been moved again meanwhile."""
        with self._change():
            self._db.execute("DELETE FROM shelf WHERE project = ? AND prototype = ? AND place = ? AND made = ?", (project, prototype, place, made))

    def test_limit(self, project: str) -> int | None:
        """How many seconds its tests may take, if the owner said so."""
        with self._reading():
            found = self._db.execute("SELECT seconds FROM test_limit WHERE project = ?", (project,)).fetchone()
            return found and found[0]

    def limit_tests(self, project: str, seconds: int | None) -> None:
        """No page is told: whoever shows it asks again."""
        with self._change():
            self._one("project", project)
            self._db.execute("DELETE FROM test_limit WHERE project = ?", (project,))
            if seconds:
                self._db.execute("INSERT INTO test_limit VALUES (?, ?)", (project, seconds))

    # Streams: `ae.rules.streams`. One comes from a plan or from work, and what a ticket is in is for the tickets to say.

    def know_streams(self, project: str, epics: Iterable[Mapping[str, Any]], wanted: str = "") -> None:
        """What the tickets say now: these epics, each with its `tickets`, or None if those weren't looked at. One that isn't
        among them stays as it is. A new stream is made only of an epic that has a plan or work, or that's `wanted` for one
        that's about to be made. One whose stream was cleared away needs a plan or `wanted`: the work it had doesn't
        bring it back. Nothing begins here: it's planned, whatever its epic's status."""
        with self._change():
            self._one("project", project)
            known = {one["epic"]: one for one in self._streams(project)}
            planned = {wanted, *(one["content"]["epic"] for one in self._all("plan", "project = ?", project))}
            worked = {one["ticket"] for one in self._all("task", "project = ?", project)}
            cleared = {one["epic"] for one in self._db.execute("SELECT epic FROM cleared_epic WHERE project = ?", (project,))}
            place = max((one["place"] for one in known.values()), default=0)
            now, looked = {}, set()
            for epic in epics:
                says = {"title": epic["title"], "outcome": streams.outcome(epic["text"]), "status": epic["status"]}
                its = known.get(epic["id"])
                if its is None:
                    if epic["status"] in streams.OVER:
                        continue  # it was over before anyone here heard of it
                    if epic["id"] not in planned and (epic["id"] in cleared or not any(
                            one["id"] in worked and one["type"] != streams.EPIC for one in epic["tickets"] or ())):
                        continue  # only a ticket in the backlog, or it was cleared away
                    place += 1
                    its = self._add("stream", project=project, epic=epic["id"], state=streams.PLANNED, phases=[streams.PLAN],
                                    phase=streams.PLAN, place=place, comes_after=[], made=_now(), **says)
                else:
                    self._set_stream(its, streams.after_a_look(its, epic["status"]), **says)
                if epic["tickets"] is None:
                    continue
                looked.add(its["id"])
                for ticket in epic["tickets"]:
                    if ticket["type"] != streams.EPIC:  # that's a stream of its own
                        now[ticket["id"]] = {"stream": its["id"], "title": ticket["title"], "status": ticket["status"]}
            self._sort_tickets(project, now, looked)

    def _sort_tickets(self, project: str, now: Mapping[str, Row], looked: set[str]) -> None:
        before = {one["ticket"]: one for one in self._all("stream_ticket", "project = ?", project)}
        for ticket, one in before.items():
            if ticket not in now and one["stream"] in looked:
                self._put_if_new("stream_ticket", one, stream=None)
        for ticket, its in now.items():
            if ticket in before:
                self._put_if_new("stream_ticket", before[ticket], **its)
            else:
                self._add("stream_ticket", project=project, ticket=ticket, **its)
        its = {one["ticket"]: one["stream"] for one in self._all("stream_ticket", "project = ?", project)}
        for task in self._all("task", "project = ?", project):
            if task["ticket"] in its:
                self._put_if_new("task", task, stream=its[task["ticket"]])
            elif task["ticket"] and task["stream"] in looked:
                self._put_if_new("task", task, stream=None)

    def live(self, project: str) -> Row | None:
        """Where its tickets stand on Plan and backlog. None before anything was changed there."""
        with self._reading():
            return next((one["content"] for one in self._all("live", "project = ?", project)), None)

    def set_live(self, project: str, content: Row) -> None:
        with self._change():
            its = next(iter(self._all("live", "project = ?", project)), None)
            if its:
                self._put("live", its["id"], content=content)
            else:
                self._add("live", project=project, content=content)

    def streams(self, project: str) -> list[Row]:
        """All of a project, in the order that they're to be done."""
        with self._reading():
            return self._streams(project)

    def _streams(self, project: str) -> list[Row]:
        return self._all("stream", "project = ?", project, order="place, rowid")

    def stream(self, id: str) -> Row:
        with self._reading():
            return self._one("stream", id)

    def stream_of(self, project: str, epic: str) -> Row | None:
        with self._reading():
            return next(iter(self._all("stream", "project = ? AND epic = ?", project, epic)), None)

    def tickets_of(self, stream: str) -> list[Row]:
        """Those in it, as last seen, also the ones that are done."""
        with self._reading():
            return self._all("stream_ticket", "stream = ?", stream)

    def chats_of(self, stream: str) -> list[Row]:
        with self._reading():
            return self._all("conversation", "stream = ?", stream)

    def change_stream(
        self, id: str, *, state: str | None = None, phases: Sequence[str] | None = None, phase: str | None = None,
        comes_after: Sequence[str] | None = None,
    ) -> Row:
        """How far it is, and what it waits for. What isn't given stays. It only keeps that: nothing starts or stops here."""
        with self._change():
            its = self._one("stream", id)
            state = its["state"] if state is None else state
            _refuse(streams.why_not_state(its, state))
            phases, phase = its["phases"] if phases is None else list(phases), its["phase"] if phase is None else phase
            _refuse(streams.why_not_phases(phases, phase))
            after = its["comes_after"] if comes_after is None else list(dict.fromkeys(comes_after))
            _refuse(streams.why_not_after(self._streams(its["project"]), id, after))
            return self._set_stream(its, state, phases=phases, phase=phase, comes_after=after)

    def had_when_agreed(self, stream: str, made: Iterable[str]) -> None:
        """Note, once, what's in a stream as its agreed plan is put in place: these tickets that were `made` for it, and
        those that were under its epic already. What's in it later was added."""
        with self._change():
            its = self._one("stream", stream)
            if its["had"] is None:
                there = [one["ticket"] for one in self._all("stream_ticket", "stream = ?", stream)]
                self._put("stream", stream, had=list(dict.fromkeys([*made, *there])))

    def _set_stream(self, its: Row, state: str, **values: Any) -> Row:
        paused = streams.PAUSED in (state, its["state"]) and state != its["state"]
        if state != its["state"]:
            over = state in streams.OVER
            values.update(state=state, ended=_now() if over else None)
            if state == streams.UNDER_WAY and not its["began"]:
                values["began"] = _now()
        made = self._put_if_new("stream", its, **values)
        if paused:
            self._ask_to_agree_anew(its["project"])
        return made

    def order_streams(self, project: str, first: Sequence[str]) -> list[Row]:
        """These go first, in this order. The others stay as they are, behind them."""
        with self._change():
            now, first = self._streams(project), list(dict.fromkeys(first))
            if not set(first) <= {one["id"] for one in now}:
                raise AeError("That isn't a stream of this project.")
            known = {one["id"]: one for one in now}
            for place, id in enumerate(streams.in_order(now, first), 1):
                self._put_if_new("stream", known[id], place=place)
            return self._streams(project)

    def new_chat(self, project: str, stream: str | None = None, title: str = "", once: str = "") -> Row:
        """Another conversation with a lead: a stream's, or a quick chat that's tied to nothing."""
        with self._change():
            before = self._said_once("conversation", once)
            if before:
                if before["project"] != project:
                    raise AeError("Another chat was made with that id.", "Try again.")
                return before  # by now it can have become another stream's
            self._one("project", project)
            made = self._add("conversation", project=project, title=title.strip(), made=_now(), once=once or None)
            return self.tie(made["id"], stream) if stream else made

    def start_chat(self, project: str, words: str, once: str) -> Row:
        """A quick chat with its first message, saved together or not at all. With the `once` of an earlier one, that
        one, so a page that didn't hear back can ask again. Other words or another project need another `once`."""
        with self._change():
            made = self.new_chat(project, once=once)["id"]
            self.say(made, words, once)
            return self._one("conversation", made)

    # Flows. `ae.rules.flows` has their steps, and says which moves there are.

    def start_flow(self, project: str, kind: str, words: str, mode: str, once: str, onto_build: bool = True) -> Row:
        """A chat with its first message and its flow, saved together or not at all: see `start_chat`. `once` is the owner's
        press, which is kept with the first step. With `onto_build`, a feature ends at "Can it be built" and is then a
        build on Plan and backlog. Without it, it has all its steps, as one that was started before."""
        run = flows.new(kind, mode=mode, whole=not onto_build)
        if kind not in STARTED:
            raise AeError("That flow can't be started yet.", "Say it in your own words instead.")
        with self._change():
            before = self._said_once("conversation", once)
            made = self.start_chat(project, words, once)
            if before is None:
                flow = self._add("flow", conversation=made["id"], kind=kind, mode=mode, at=run.at, face=run.face,
                                 face_why=run.face_why, made=_now())
                for block, state in run.states.items():
                    self._add("flow_step", flow=flow["id"], block=block, state=state, changed=flow["made"],
                              press=once if block == run.at else "")
            else:
                its = self.flow_of(made["id"])
                if not its or (its["kind"], its["mode"]) != (kind, mode):
                    raise AeError("Another chat was made with that id.", "Try again.")
            return made

    def flow_of(self, conversation: str) -> Row | None:
        """The chat's flow, with its steps in order. None if it has none."""
        with self._reading():
            found = self._all("flow", "conversation = ?", conversation)
            return self._with_steps(found[0]) if found else None

    def move_flow(self, flow: str, move: Callable[[flows.Run], flows.Run], press: str = "") -> Row:
        """Move a flow by one of the rules, which is asked with what's on record at that moment, so that two moves can't
        cross. `press` is the owner's press, or "" if ae moved it. A step is skipped only with a press, and a press that
        a step already has moves nothing, so a page that didn't hear back can send it again."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if press and any(step["press"] == press for step in found["steps"]):
                return found
            before = flows.run_of(found)
            after = move(before)
            if (flows.onto_build(before) and not before.at and after.at and self._built_already(found)
                    # "Change the design": a running build on its screens waits for the new sign-off.
                    and not (after.at == "design" and after.face == "front" and self._built_with_its_screens(found))):
                raise AeError("Its build has started on Plan and backlog, so its design is fixed.")
            for step in found["steps"]:
                state = after.states[step["block"]]
                if state != step["state"]:
                    if state == "skipped" and not press:
                        raise AeError("Only you can skip a step.")
                    self._put("flow_step", step["id"], state=state, changed=_now(), press=press)
            self._put_if_new("flow", found, at=after.at, face=after.face, face_why=after.face_why)
            if flows.onto_build(after) and before.at and not after.at:
                self._add_entry(found["conversation"], "note", "ae",
                                "It's on Plan and backlog now, as a build. Ask for a review there when you want it.")
            return self._with_steps(self._one("flow", flow))

    def flow_step_by_lead(self, conversation: str, at: str, write_up: str, done: bool,
                          interview: Mapping[str, Any] | None = None, example: Mapping[str, str] | None = None) -> Row:
        """Write up the step that the flow is at. `at` is the step that's meant, so that an old picture of the flow writes
        nothing. `done` is always refused, with why: see `lead.why_not_done`. `interview` is
        what a new feature's interview takes besides: `agreed`, `still_open`, `face` and `face_why`. `example` is any of
        `flows.EXAMPLE_PARTS` of a back end only feature's worked example, each in place of what's there."""
        with self._change():
            found = self.flow_of(conversation)
            if not found:
                raise AeError("This chat has no flow.")
            run = flows.run_of(found)
            _refuse(lead.why_not_at(run, at))
            if interview:
                self._interviewed(found, run, interview)
                found = self.flow_of(conversation)
                run = flows.run_of(found)
            if example:
                # Not past Example: what's signed off there only changes where it can be signed off again.
                if run.kind != "feature" or run.face != "back" or run.at not in ("interview", "design"):
                    raise AeError("Only a back end only feature has a worked example, written at its interview or at Example.")
                self._put_if_new("flow", found, example={**(found["example"] or {}), **example})
                found = self.flow_of(conversation)
                run = flows.run_of(found)
            if write_up:
                step = next(one for one in found["steps"] if one["block"] == run.at)
                self._put_if_new("flow_step", step, write_up=write_up)
            if done:
                _refuse(lead.why_not_done(run))
            return self.flow_of(conversation)

    def _interviewed(self, found: Row, run: flows.Run, said: Mapping[str, Any]) -> None:
        """What the lead says of a feature's interview. The mark is the lead's only until the owner has changed it."""
        if run.kind != "feature" or run.at != "interview":
            raise AeError("What's agreed, what's open and the front or back end mark are a new feature's interview's only.")
        values = {name: list(said[name]) for name in ("agreed", "still_open") if name in said}
        face, why = said.get("face", ""), said.get("face_why", "")
        if face or why:
            # One that was found to need a screen is nobody's to keep as back end, and the rule says so.
            if face == run.face or run.turned or not any(note["move"] == "face" for note in self._flow_notes(found)):
                after = flows.mark(run, face, why)
                values |= {"face": after.face, "face_why": after.face_why}
            else:
                raise AeError("The owner changed the mark, so it stays as they have it.")
        self._put_if_new("flow", found, **values)

    # The owner's presses on a flow. Each move of a step is also a line in the talk, which is what keeps its history:
    # a step's own row only says where it stands now. A press that's in one of those lines moves nothing again.

    def flow_skip(self, flow: str, block: str, once: str) -> Row:
        """`block` is the step that the page showed, so that an old page doesn't skip another one."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            if found["at"] != block:
                raise AeError("The flow isn't at that step any more.")
            # Nothing says yet that this work isn't about money, data, security or sign-in, so it's taken to be.
            facts = {"sensitive": True, "started": bool(found["started"])}
            moved = self.move_flow(flow, lambda run: flows.skip(run, facts), once)
            self._note_move(found, moved, "skip", block, once)
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def flow_agree(self, flow: str, once: str) -> Row:
        """"Start the design", or the example: the owner says that the interview has what's agreed. Something may still be
        open, and they go on anyway."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            if found["kind"] != "feature" or found["at"] != "interview":
                raise AeError("The flow isn't at its interview.")
            self.move_flow(flow, lambda run: flows.advance(run, {"agreed": True}), once)
            words = "example" if found["face"] == "back" else "design"
            self._add_entry(found["conversation"], "note", "owner", f"You started the {words}",
                            data={"how": FLOW_NOTE, "move": "agree", "block": "interview", "press": once})
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def flow_face(self, flow: str, face: str, once: str) -> Row:
        """The owner changes the front or back end mark, which after the interview goes back to Design."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once) or face == found["face"]:
                return found
            moved = self.move_flow(flow, lambda run: flows.mark(run, face, "You changed it."), once)
            words = "back end only" if face == "back" else "front end"
            self._add_entry(found["conversation"], "note", "owner", f"You changed it to {words}",
                            data={"how": FLOW_NOTE, "move": "face", "block": moved["at"], "press": once})
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def flow_back(self, flow: str, block: str, once: str, undo: bool = False) -> Row:
        """Go back to a step, or with `undo` put the flow where it was before that, if nothing has moved since."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            if undo:
                return self._undo_back(found, block, once)
            if found["at"] == block:
                raise AeError("The flow is already at that step.")
            moved = self.move_flow(flow, lambda run: flows.back(run, block), once)
            self._note_move(found, moved, "back", block, once)
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def _undo_back(self, found: Row, block: str, once: str) -> Row:
        last = self._last_back(found)
        if not last or last["block"] != block:
            raise AeError("The flow has moved on since, so there's nothing to undo.")
        before = {step: (state, changed, press) for step, state, changed, press in last["before"]}
        for step in found["steps"]:
            state, changed, press = before[step["block"]]
            self._put_if_new("flow_step", step, state=state, changed=changed, press=press)
        self._put_if_new("flow", found, at=last["at"])
        moved = self._with_steps(self._one("flow", found["id"]))
        self._note_move(found, moved, "undo", block, once)
        self._close_flows_questions(found["id"])
        return self._with_steps(self._one("flow", found["id"]))

    def flow_pause(self, flow: str) -> Row:
        with self._change():
            found = self._one("flow", flow)
            return self._with_steps(found if found["paused"] else self._put("flow", flow, paused=_now()))

    def flow_resume(self, flow: str) -> Row:
        with self._change():
            return self._with_steps(self._put_if_new("flow", self._one("flow", flow), paused=None))

    def _flow_notes(self, flow: Row) -> list[Row]:
        return [one["data"] for one in self._all(
            "entry", "conversation = ? AND kind = 'note'", flow["conversation"], order="place",
        ) if one["data"].get("how") == FLOW_NOTE]

    def _pressed(self, flow: Row, once: str) -> bool:
        return any(step["press"] == once for step in flow["steps"]) or any(
            note["press"] == once for note in self._flow_notes(flow))

    def _note_move(self, before: Row, after: Row, move: str, block: str, press: str) -> None:
        run = flows.run_of(after)
        title = next(one.title for one in flows.blocks(run) if one.name == block)
        today = datetime.now().astimezone()
        words = {"skip": f"You skipped {title}, {today.day} {today:%b}", "back": f"You went back to {title}",
                 "undo": f"You undid going back to {title}"}[move]
        data = {"how": FLOW_NOTE, "move": move, "block": block, "press": press}
        if move == "back":  # all that an undo needs
            data |= {"at": before["at"], "face": before["face"], "after": dict(run.states),
                     "before": [[one["block"], one["state"], one["changed"], one["press"]] for one in before["steps"]]}
        self._add_entry(before["conversation"], "note", "owner", words, data=data)

    def _last_back(self, flow: Row) -> Row | None:
        """The going back that can still be undone: the last move, with every step where it left it, and the front or back
        end mark as it was. A sign-off before that was for that mark."""
        notes = self._flow_notes(flow)
        last = notes[-1] if notes else None
        there = {one["block"]: one["state"] for one in flow["steps"]}
        same = last and last["move"] == "back" and last["after"] == there and last.get("face", flow["face"]) == flow["face"]
        return last if same else None

    def flow_mode(self, flow: str, mode: str, once: str) -> Row:
        """The owner changes their mind between "prove it to me" and "merge it", which they can until the merge begins."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            if mode not in flows.MODES:
                raise AeError(f"There's no mode called {mode}.", f"Use one of: {', '.join(flows.MODES)}.")
            if found["kind"] != "bug" or not found["at"]:
                raise AeError("This is finished, so there's nothing left to choose.")
            if found["mode"] == mode:
                return found
            task = self._fix_of(flow)
            if task and workflow.merge_has_begun(self._work(task["id"])):
                raise AeError("The merge has begun, so it's too late to change that.")
            self._put("flow", flow, mode=mode)
            words = "merge it" if mode == "merge" else "prove it to me"
            self._add_entry(found["conversation"], "note", "owner", f'You changed it to "{words}"',
                            data={"how": FLOW_NOTE, "move": "mode", "block": found["at"], "press": once})
            return self._with_steps(self._one("flow", flow))

    def _with_steps(self, flow: Row) -> Row:
        """With its steps in order, `signed`: the owner's sign-off of a design or example that counts, `turned`: whether a
        screen was found that a back end only feature needs, `screens`: the reviews that found a screen change, `seen`: what a press about the screen goes by, and `undo`: the step that going back to can
        still be undone. "" if none can."""
        screens = self._screens_found(flow)
        notes = self._flow_notes(flow)
        turned = any(note["move"] == "screen" for note in notes)
        # What the owner last chose to change in a back end only feature's example, while it still stands as it did.
        changes = [note for note in notes if note["move"] == "change" and "example" in note][-1:]
        to_change = changes[0]["choice"] if changes and flow["face"] == "back" and flow["example"] == changes[0]["example"] else ""
        # A back end only feature signs off its example, word for word as it is now. Anything else, a design.
        if flow["kind"] == "feature" and flow["face"] == "back":
            signed = bool(flow["example"]) and flow["example_signed"] == flow["example"]
        else:
            signed = self._signed(flow)
        # What reviews found, and the last sign-off and designs: if any of these is new, a page from before is out of date.
        newest = [*self._all("flow_sign", "flow = ?", flow["id"])[-1:],
                  *self._all("design_set", "conversation = ?", flow["conversation"])[-1:]]
        found = {**flow, "steps": self._all("flow_step", "flow = ?", flow["id"]), "signed": signed, "turned": turned, "to_change": to_change,
                 "asked": self._asked_of(flow),
                 "screens": screens, "seen": [*screens, *(one["id"] for one in newest)]}
        sign = flow["example"] if flow["face"] == "back" else signed and {name: signed[name] for name in ("design", "key", "sha")}
        kept = flow["plan"]
        found["approval"] = planning.approval(kept["content"], signed and sign) if kept else ""
        found["shown"] = planning.approval(kept["content"], signed and sign, kept["outcome_changed"]) if kept else ""
        yes = self._started(flow)
        # Whether what that press approved is still what's there. Until it is, nothing more of it is made or built.
        found["started"] = yes and {**yes, "same": yes["about"]["approval"] == found["approval"]}
        found["approved"] = yes and _approved(yes)  # what a plan that's made again is held against
        found["planned"] = _reviewed_plan(found)
        last = self._last_back(found)
        return {**found, "undo": last["block"] if last else ""}

    # "Start building" on a feature's plan. It's the only thing that has its tickets made and anything of them built.

    def flow_start(self, flow: str, once: str, seen: str) -> Row:
        """The owner's press, with the mark of the plan and sign-off that their page showed. It keeps the reviewed plan as a stream's plan, with their yes to it, and gives that yes:
        whoever calls has the stream and its tickets made of it, as of any yes to a plan. ae then makes the work: see
        `build_of`. Pressed again for the plan that building began from, it goes on. Once the plan was made again, the
        press is for that one."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            started = found["started"]
            if self._pressed(found, once):
                return started
            run = flows.run_of(found)
            step = next((one for one in found["steps"] if one["block"] == "review"), None)
            _refuse(flows.why_not_start_building(run, _reviewed(found, step)))
            if seen != found["shown"]:
                raise AeError("The plan or what you signed off changed since this page showed it.", "Look again, and press once more.")
            chat = found["conversation"]
            again = started and (not started["same"] or found["given"] is not None)
            if again and run.at != "review":
                raise AeError("The plan or what you signed off has changed since building began.",
                              "Go back to Build plan, so that it's planned and reviewed again.")
            if not started or again:
                if not self._switched(self._one("conversation", chat)["project"]):
                    raise AeError("Work is switched off in this project, so nothing would be built.",
                                  "Ask the lead to switch it on, then press again.")
                started = self._build_again(found) if again else self._build_first(found)
            if run.at == "review":
                self.move_flow(flow, lambda run: flows.advance(run, {"plan_reviewed": True, "start_pressed": True}), once)
            self._add_entry(chat, "note", "owner", "You started building",
                            data={"how": FLOW_NOTE, "move": "start", "block": run.at, "press": once})
            return started

    def _build_first(self, found: Row) -> Row:
        """The stream's plan of a feature's first, and the owner's yes to it."""
        chat = found["conversation"]
        talk = self._one("conversation", chat)
        content = planning.started(found["plan"]["content"], talk["title"], chat, _now())
        stream = self._live_stream(talk)
        if stream:  # it's built beneath that stream's epic, and makes no second one
            content = {**content, "epic": self._one("stream", stream)["epic"]}
        project = talk["project"]
        its = self._add("plan", project=project, conversation=chat, content=content, stream=stream, made=_now())
        asked = self.ask(chat, f"Start building: {content['outcome']}", kind=decisions.PLAN,
                         about={**planning.asked_about(content, None), "plan": its["id"], "flow": found["id"],
                                "approval": found["approval"], "joined": bool(stream)},
                         options=[{"id": decisions.YES, "label": "Start building"}])
        return self.answer(asked["id"], [decisions.YES])

    def _build_again(self, found: Row, by_itself: bool = False) -> Row:
        """The stream's plan once it's been made again, with the yes that building goes on by: the owner's press, or with
        `by_itself` their first one still, as nothing that they approved changed."""
        yes, chat = found["started"], found["conversation"]
        its = self._one("plan", yes["about"]["plan"])
        over = self._over(its["project"])
        made = yes["outcome"]["made"]["tickets"]
        done = [{**one, "ticket": made[one["id"]]} for one in yes["about"]["tickets"] if made.get(one["id"]) in over]
        again = found["plan"]["content"]
        again = {**again, "tickets": [one for one in again["tickets"] if one.get("ticket") not in over]}
        content = planning.resumed(its["content"], done, again)
        self._put("plan", its["id"], content=content, conversation=chat)
        about = {**planning.asked_about(content, None), "plan": its["id"], "flow": found["id"], "approval": found["approval"],
                 "again": True, "joined": yes["about"].get("joined", False), **({"pressed_hours": found["approved"]["hours"]} if by_itself else {})}
        words = (f"Nothing that you approved changed, so your “Start building” still counts: {content['outcome']}" if by_itself
                 else f"Start building: {content['outcome']}")
        asked = self.ask(chat, words, kind=decisions.PLAN, about=about,
                         options=[{"id": decisions.YES, "label": "Start building"}])
        self._put("flow", found["id"], given=None)
        if not by_itself:
            return self.answer(asked["id"], [decisions.YES])
        # It counts from when they pressed, so whatever they decided about some work since then still goes first.
        return self._put("decision", asked["id"], state="answered", choices=[decisions.YES], words="", answered=yes["answered"],
                         told=_now(), outcome={**asked["outcome"], "press": yes["id"]})

    def _started(self, flow: Row) -> Row | None:
        """The yes that building goes by: "Start building", or the last one since. None before that press."""
        yeses = self._all("decision", "conversation = ? AND kind = ? AND state = 'answered'", flow["conversation"], decisions.PLAN,
                          order="rowid")
        found = next((one for one in reversed(yeses) if one["about"].get("flow") == flow["id"] and one["choices"] == [decisions.YES]), None)
        out = found and self._left_out(flow)
        if not out:
            return found
        # What the owner has taken out of the build since is no part of what it goes by. The record of the yes stays.
        made = found["outcome"].get("made", {}).get("tickets", {})
        tickets = [one for one in found["about"]["tickets"] if made.get(one["id"]) not in out]
        return {**found, "about": {**found["about"], "tickets": tickets}}

    def _left_out(self, flow: Row) -> set[str]:
        """The tickets that the owner has taken out of this feature's build."""
        return {note["ticket"] for note in self._flow_notes(flow) if note["move"] == "left_out"}

    def start_build(
        self, conversation: str, build: str, outcome: str, hours: float, items: Sequence[Mapping[str, Any]],
        design: Row | None,
    ) -> Row:
        """"Start building" on Plan and backlog: a stream's plan of these tickets, and the owner's yes to it. Whoever
        calls has the stream made of it, as of any yes to a plan."""
        with self._change():
            talk = self._one("conversation", conversation)
            content = planning.change(planning.new(), {"outcome": outcome, "hours": hours, "tickets": list(items)},
                                      conversation, _now())[0]
            its = self._add("plan", project=talk["project"], conversation=conversation, content=content, stream=None,
                            made=_now())
            asked = self.ask(conversation, f"Start building: {content['outcome']}", kind=decisions.PLAN,
                             about={**planning.asked_about(content, None), "plan": its["id"], "build": build,
                                    **({"design": design} if design else {})},
                             options=[{"id": decisions.YES, "label": "Start building"}])
            return self.answer(asked["id"], [decisions.YES])

    # A build on Plan and backlog that's changed while it runs: see `ae.service.live_run`.

    def join_build(self, decision: str, items: Sequence[Mapping[str, Any]], hours: float | None = None) -> Row:
        """These tickets join the stream that the yes of `decision` started, on a yes of the owner's that covers them, also
        ones that work was stopped on before. Whoever calls has the stream made of it, as of any yes to a plan."""
        with self._change():
            first = self._one("decision", decision)
            plan = self._one("plan", first["about"]["plan"])
            given = {"tickets": list(items), **({"hours": hours} if hours else {})}
            content = planning.change(plan["content"], given, plan["conversation"], _now())[0]
            plan = self._put("plan", plan["id"], content=content)
            asked = self.ask(plan["conversation"], f"Add to the build: {content['outcome']}", kind=decisions.PLAN,
                             about={**planning.asked_about(content, first["about"]), "plan": plan["id"],
                                    "build": first["about"]["build"], "anew": [one["ticket"] for one in items]},
                             options=[{"id": decisions.YES, "label": "Add them"}])
            return self.answer(asked["id"], [decisions.YES])

    def rename_build(self, decision: str, outcome: str) -> None:
        """What the stream of a build on Plan and backlog delivers, by the owner's press. Their yes goes with the new
        words, or it would cover nothing more of the build."""
        with self._change():
            plan = self._one("plan", self._one("decision", decision)["about"]["plan"])
            self._put("plan", plan["id"], content=planning.change(plan["content"], {"outcome": outcome},
                                                                  plan["conversation"], _now())[0])
            for one in self._plan_yeses(plan):
                self._put("decision", one["id"], about={**one["about"], "outcome": outcome})

    def leave_build(self, decision: str, ticket: str) -> None:
        """A ticket leaves the stream of a build on Plan and backlog, and the yes to its plan covers it no more."""
        with self._change():
            first = self._one("decision", decision)
            plan = self._one("plan", first["about"]["plan"])
            content = plan["content"]
            gone = {one["id"] for one in content["tickets"] if one.get("ticket") == ticket}
            left = [{**one, "after": [each for each in one.get("after", ()) if each not in gone]}
                    for one in content["tickets"] if one["id"] not in gone]
            self._put("plan", plan["id"], content={**content, "tickets": left,
                                                   **({"own": [id for id in content["own"] if id not in gone]} if "own" in content else {})})
            for one in self._all("stream_ticket", "project = ? AND ticket = ?", plan["project"], ticket):
                self._put("stream_ticket", one["id"], stream=None, status="ready")

    # A ticket that the owner takes out of a build that's running: see `ae.service.reviewed.leave_out`.

    def builds_of(self, project: str) -> list[Row]:
        """The features of a project that a ticket can be left out of, or has been: the `listed` tickets of each one's
        build, and those `out` of it."""
        with self._reading():
            found = []
            for one in self._all("flow", "kind = 'feature'"):
                if self._one("conversation", one["conversation"])["project"] != project:
                    continue
                flow = self._with_steps(one)
                yes = flow["started"]
                out = [note for note in self._flow_notes(flow) if note["move"] == "left_out"]
                if not yes or flow["at"] != "build" and not out:
                    continue
                made = yes["outcome"].get("made", {}).get("tickets", {})
                found.append({
                    "flow": flow["id"], "at": flow["at"],
                    "listed": [{"id": each["id"], "title": each["title"], "ticket": made[each["id"]]}
                               for each in yes["about"]["tickets"] if each["id"] in made],
                    "out": [{"id": f"out {note['ticket']}", "title": note["title"], "ticket": note["ticket"]} for note in out]})
            return found

    def to_leave_out(self, flow: str, ticket: str, words: str | None = None, said_in: str | None = None) -> Row:
        """What taking this ticket out of the build takes: its `works` that are open. It raises if it can't be. `words` are
        the owner's, where it isn't their press, and `said_in` the chat they wrote them in, if not the feature's. One that's `out` already can be asked again, so that what a tracker
        failed at is done."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            yes = found["started"]
            made = (yes or {}).get("outcome", {}).get("made", {})
            again = bool(yes) and ticket in self._left_out(found)  # the flow may have left Build since
            if not again and ((found["kind"], found["at"]) != ("feature", "build") or made.get("state") != backlog.MADE or not yes["same"]):
                raise AeError("A ticket is left out of a feature's build while it's running.", "Look again at where the flow is.")
            if words is not None:
                self._owners(said_in or found["conversation"], {"quote": words})
            project = self._one("conversation", found["conversation"])["project"]
            about = {"project": self._one("project", project), "epic": made["epic"]}
            if again:
                return {**about, "works": []}
            planned = [made["tickets"].get(one["id"]) for one in yes["about"]["tickets"]]
            if ticket not in planned:
                raise AeError(f"Ticket {ticket} isn't in this build.")
            if ticket in self._over(project):
                raise AeError(f"Ticket {ticket} is merged or dropped already, so it can't be left out.")
            if len(planned) == 1:
                raise AeError("That's the only ticket in this build, so there'd be nothing to check.", "Pause the feature instead.")
            works = [one["id"] for one in self._all("task", "project = ? AND ticket = ? AND state IN (?, ?)", project, ticket,
                                                    workflow.PROPOSED, workflow.GOING)
                     if not workflow.is_design(one) and one["flow"] in (None, flow)]
            return {**about, "works": works}

    def left_out_of_build(self, flow: str, ticket: str) -> None:
        """Keep that this ticket is out of the build, and take it out of the stream's plan, whose yes covers it no more."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if ticket in self._left_out(found):
                return
            project = self._one("conversation", found["conversation"])["project"]
            made = found["started"]["outcome"]["made"]["tickets"]
            title = next(one["title"] for one in found["started"]["about"]["tickets"] if made.get(one["id"]) == ticket)
            plan = self._one("plan", found["started"]["about"]["plan"])
            content = plan["content"]
            gone = {one["id"] for one in content["tickets"] if ticket in (one.get("ticket"), made.get(one["id"]))}
            tickets = [{**one, "after": [each for each in one.get("after", ()) if each not in gone]}
                       for one in content["tickets"] if one["id"] not in gone]
            self._put("plan", plan["id"], content={**content, "tickets": tickets,
                                                   **({"own": [id for id in content["own"] if id not in gone]} if "own" in content else {})})
            for one in self._all("stream_ticket", "project = ? AND ticket = ?", project, ticket):
                self._put("stream_ticket", one["id"], stream=None, status="ready")
            self._add_entry(found["conversation"], "note", "owner", f"You left ticket {ticket} out of the build",
                            data={"how": FLOW_NOTE, "move": "left_out", "block": "build", "press": "",
                                  "ticket": ticket, "title": title})

    def adjust_plan(
        self, conversation: str, words: str, level: str, which: list[Any], drop: list[Any], order: list[Any],
        linked: Mapping[str, Any] = {}, wording: list[Any] = [], save: bool = True,
    ) -> tuple[list[str], list[str], str, list[tuple[str, str]]]:
        """Change this chat's recorded build plan on the owner's `words`, without writing it again. The tracker's numbers
        of the tickets taken out, what to tell them, and the epic that the feature has in the tracker, if one. The press on
        "Start building" goes by the plan as it is then. Without `save`, nothing changes."""
        with self._change():
            self._owners(conversation, {"quote": words})
            found = self.flow_of(conversation)
            skipped = bool(found) and found["at"] == "build" and not found["started"]  # the review, so it's to be pressed
            if not found or found["kind"] != "feature" or not (found["at"] == "review" or skipped) or not found["plan"]:
                raise AeError("This changes a new feature's build plan, once it's written and until “Start building”.",
                              "While it's being written, there's nothing to change yet. Do it once it's there.")
            step = next(one for one in found["steps"] if one["block"] == "review")
            if not skipped and not _reviewed(found, step):  # a round of fixes would write over it
                raise AeError("The plan's review isn't done, so this would be lost.", "Do it once the review is done.")
            kept = found["plan"]
            linked = linked if found["given"] is None else {}  # a plan made again unlinks what it turns round
            content, said, cut = planning.adjusted(kept["content"], level, which, drop, order, linked, wording)
            left = {one["id"] for one in content["tickets"]}
            gone = [one["ticket"] for one in kept["content"]["tickets"] if one["id"] not in left and one.get("ticket")]
            given = found["given"]
            if given is not None:  # or a ticket that's taken out would count as a change to the tickets
                given = {number: one for number, one in given.items() if number not in gone}
            if save:
                self._put("flow", found["id"], plan={**kept, "content": content}, given=given)
            stream = self._live_stream(self._one("conversation", conversation))
            made = (found["started"] or {}).get("outcome", {}).get("made", {})
            return gone, said, made.get("epic") or (self._one("stream", stream)["epic"] if stream else ""), cut

    # A feature whose plan was reviewed goes back to Build plan when its tickets change: see `ae.service.reviewed`.

    def reviewed_of(self, flow: str) -> Row | None:
        """What the tickets of a feature are held against while something of it may start or merge: the `reviewed` ones by
        their numbers, those that are `over`, and the spikes that have `led` back already. None at any other time."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            yes = found["started"]
            made = (yes or {}).get("outcome", {}).get("made", {})
            if (found["kind"] != "feature" or found["at"] not in ("build", "check") or found["paused"] or self.all_stopped()
                    or made.get("state") != backlog.MADE or not yes["same"]):
                return None
            project = self._one("conversation", found["conversation"])["project"]
            return {"project": self._one("project", project), "epic": made["epic"],
                    "over": self._over(project) | self._left_out(found),
                    "reviewed": planning.as_reviewed(yes["about"]["tickets"], made["tickets"]), "led": self._led_back(found)}

    def given_of(self, flow: str) -> Row | None:
        """The same for a plan that's being made again: the tickets as its writer was given them."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if found["given"] is None or not found["started"]:
                return None
            project = self._one("conversation", found["conversation"])["project"]
            return {"project": self._one("project", project), "epic": found["started"]["outcome"]["made"]["epic"],
                    "over": self._over(project) | self._left_out(found), "given": found["given"]}

    def plan_again(self, flow: str, why: Sequence[str], press: str = "", spikes: Sequence[str] = ()) -> bool:
        """Back to Build plan, as the tickets aren't what was reviewed. Nothing new starts until all of what's left is
        planned and reviewed again. With a `press`, the owner asked for it. Whether it moved."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if found["at"] not in ("review", "build", "check"):
                return False
            self.move_flow(flow, lambda run: flows.back(run, "plan"), press)
            self._add_entry(found["conversation"], "note", "owner" if press else "ae",
                            f"{' '.join(why)} So the whole plan is made and reviewed again.",
                            data={"how": FLOW_NOTE, "move": "again", "block": "plan", "press": press, "spikes": list(spikes),
                                  "why": list(why)})
            self._close_flows_questions(flow)
            return True

    def replan_given(self, flow: str, now: Mapping[str, Row]) -> str:
        """What the developer who plans a feature again is told of its tickets. `now` has the open ones of its epic, as
        the tracker has them, by their numbers. They're kept, so that a change while it's planned is seen."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            yes = found["started"]
            project = self._one("conversation", found["conversation"])["project"]
            over = self._over(project) | self._left_out(found)
            made = yes["outcome"]["made"]
            before = planning.as_reviewed(yes["about"]["tickets"], made["tickets"])
            levels = {made["tickets"][one["id"]] for one in yes["about"]["tickets"]
                      if one.get("level_said") and one["id"] in made["tickets"]}
            given = {number: {**{name: value for name, value in before.get(number, {}).items() if name in ("spike", *planning.MARKS)},
                              **({"level_said": True} if number in levels else {}),
                              **{name: value for name, value in one.items() if name != "parent"}}
                     for number, one in now.items() if one["parent"] == made["epic"] and number not in over}
            self._put("flow", flow, given=given)
            why = next((note["why"] for note in reversed(self._flow_notes(found)) if note["move"] == "again"), [])
            built = [f"- Ticket {number}: {one['title']}{self._found_out(found, number) if one['spike'] else ''}"
                     for number, one in before.items() if number in over]
            still = [f"Ticket {number}: {one['title']} ({'; '.join(filter(None, [', '.join(one['files']) and 'files: ' + ', '.join(one['files']), one['after'] and 'after ' + ', '.join(one['after']), one['level']]))})\n{one['text']}"
                     for number, one in given.items()]
            return "\n\n".join(filter(None, [
                "---", why and "What changed:\n" + "\n".join(f"- {one}" for one in why),
                "Still open:\n\n" + ("\n\n".join(still) or "None."),
                built and "Done, and left as it is:\n" + "\n".join(built)]))

    def _found_out(self, flow: Row, ticket: str) -> str:
        """What whoever built a spike said of it."""
        for task in self._all("task", "flow = ? AND ticket = ?", flow["id"], ticket):
            said = [one["said"] for one in self._all("attempt", "task = ? AND role = ?", task["id"], workflow.BUILDER) if one["said"]]
            if said and said[-1].get("summary"):
                return f" (a spike, and its builder said: {said[-1]['summary']})"
        return " (a spike)"

    def goes_on_by_itself(self, flow: str) -> bool:
        """Whether a plan that was made again is reviewed, and building goes on without a press: ae sent it back, and
        nothing that the owner approved changed."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            step = next((one for one in found["steps"] if one["block"] == "review"), None)
            if (found["kind"] != "feature" or found["at"] != "review" or found["paused"] or self.all_stopped()
                    or found["given"] is None or not found["started"] or not found["signed"] or not _reviewed(found, step)):
                return False
            moves = [note["move"] for note in self._flow_notes(found)]
            since = moves[len(moves) - moves[::-1].index("start"):] if "start" in moves else moves
            project = self._one("conversation", found["conversation"])["project"]
            return ("again" in since and not set(since) & set(TO_PRESS) and bool(self._switched(project))
                    and not planning.changes_approved(found["plan"]["content"], found["plan"]["outcome_changed"], found["approved"]))

    def go_on_building(self, flow: str) -> None:
        with self._change():
            if not self.goes_on_by_itself(flow):
                return
            found = self._with_steps(self._one("flow", flow))
            self._build_again(found, by_itself=True)
            self.move_flow(flow, lambda run: flows.advance(run, {"plan_reviewed": True, "start_pressed": True}))
            self._add_entry(found["conversation"], "note", "ae", "Nothing you approved changed, so building goes on",
                            data={"how": FLOW_NOTE, "move": "resumed", "block": "build", "press": ""})

    def unmade(self, flow: str) -> str:
        """The yes that ae gave itself for a plan made again, whose tickets aren't all made yet. "" if there's none."""
        with self._reading():
            yes = self._started(self._one("flow", flow))
            if not yes or "press" not in yes["outcome"] or yes["outcome"].get("made", {}).get("state") in (backlog.MADE, backlog.FAILED):
                return ""
            return yes["id"]

    def leaves_build(self, flow: str) -> bool:
        """Whether every ticket is over, so that the flow is about to go on to Your check. Work that's open on a ticket
        that was taken out of the plan holds nothing up."""
        with self._reading():
            made_of = self.build_of(flow)
            if not made_of:
                return False
            planned = {one["ticket"] for one in made_of["tickets"]}
            if any(one["state"] in (workflow.PROPOSED, workflow.GOING) and not workflow.is_design(one)
                   and one["ticket"] in planned for one in made_of["tasks"]):
                return False
            over = made_of["over"] | {one["ticket"] for one in made_of["tasks"] if one["state"] == workflow.DONE}
            return planned <= over

    def wrong_at_check(self, flow: str, reading: str, once: str) -> Row | None:
        """What the owner marked "Not right", for which tickets are made. None if this press did that already."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return None
            last = self._last_trial(found)
            tried = found["tried"] or {}
            items = [text for at, text in enumerate(((last or {}).get("report") or {}).get("items") or [])
                     if tried.get("marks", {}).get(str(at)) == "not"]
            if not last or last["id"] != reading or tried.get("reading") != reading or not items:
                raise AeError("Nothing there is marked “Not right”.", "Look again, and press once more.")
            project = self._one("conversation", found["conversation"])["project"]
            return {"project": self._one("project", project), "epic": found["started"]["outcome"]["made"]["epic"], "items": items}

    def feature_of(self, task: str) -> str | None:
        """The new feature whose reviewed plan this work goes by: its own flow, or for other work the one whose epic its
        ticket is part of."""
        with self._reading():
            return self._feature_of(self._one("task", task))

    def _feature_of(self, task: Row) -> str | None:
        if task["flow"] and self._one("flow", task["flow"])["kind"] == "feature":
            return task["flow"]
        if not task["stream"]:
            return None
        epic = self._one("stream", task["stream"])["epic"]
        for flow in self._all("flow", "kind = 'feature'"):
            yes = flow["at"] and self._started(flow)
            if (yes and yes["outcome"].get("made", {}).get("epic") == epic
                    and self._one("conversation", flow["conversation"])["project"] == task["project"]):
                return flow["id"]
        return None

    def _over(self, project: str) -> set[str]:
        """The tickets of a project that are merged or dropped."""
        return ({one["ticket"] for one in self._all("stream_ticket", "project = ?", project) if one["status"] in streams.OVER}
                | {one["ticket"] for one in self._all("task", "project = ? AND state = ?", project, workflow.DONE)
                   if not workflow.is_design(one)})

    def _led_back(self, flow: Row) -> set[str]:
        """The spikes that have sent this flow back once."""
        return {one for note in self._flow_notes(flow) if note["move"] == "again" for one in note["spikes"]}

    # A new feature that's built on Plan and backlog: see `ae.service.live_feature`.

    def _built_already(self, flow: Row) -> bool:
        """Whether the build that this feature became was started there."""
        project = self._one("conversation", flow["conversation"])["project"]
        plan = self.live(project) or {}
        had = plan.get("from_flows", {}).get(flow["id"])
        if not had:
            return False
        started = [each["id"] for one in [*plan.get("running", []), *plan.get("finished", [])] for each in one["tickets"]]
        return bool(set(had["tickets"]) & set(started))

    def _built_with_its_screens(self, flow: Row) -> bool:
        """Whether a build that isn't over, started or not, is built from a design of this feature's chat."""
        plan = self.live(self._one("conversation", flow["conversation"])["project"]) or {}
        designs_ = [*(one.get("design") for one in plan.get("running", ())),
                    *(plan.get("design", {}).get(one["id"]) for one in plan.get("builds", ()))]
        return any((one or {}).get("conversation") == flow["conversation"] for one in designs_)

    def redesigning(self, conversation: str) -> bool:
        """Whether the design that was drawn in this feature's chat is being changed: it's back at a step, or what was
        signed off there hasn't reached its builds on Plan and backlog yet."""
        with self._reading():
            flow = self.flow_of(conversation)
            if not flow or flow["kind"] != "feature" or not flows.onto_build(flows.run_of(flow)):
                return False
            if flow["at"]:
                return True
            project = self._one("conversation", conversation)["project"]
            had = (self.live(project) or {}).get("from_flows", {}).get(flow["id"])
            built = next((one for one in self.features_built(project) if one["flow"] == flow["id"]), None)
            return bool(had and built and built["sig"] != had["sig"])

    def _awaits_design(self, project: str, ticket: str) -> bool:
        """Whether it's in a running build whose design is being changed."""
        plan = self.live(project) or {}
        return any((design := one.get("design")) and self.redesigning(design.get("conversation", ""))
                   for one in plan.get("running", ())
                   if ticket in [*(each["id"] for each in one["tickets"]), *plan.get("joining", {}).get(one["id"], ())])

    def features_built(self, project: str) -> list[Row]:
        """The project's features that are past all their steps and build on Plan and backlog, each with the `title` and
        `text` of a ticket for the whole of it, its `outcome`, and the `design` that was signed off, or None."""
        with self._reading():
            found = []
            for one in self._all("flow", "kind = 'feature' AND at = ''"):
                talk = self._one("conversation", one["conversation"])
                flow = self._with_steps(one)
                if talk["project"] != project or not flows.onto_build(flows.run_of(flow)):
                    continue
                outcome = next((step["write_up"] for step in flow["steps"] if step["block"] == "interview"), "").strip()
                looked = next((step["write_up"] for step in flow["steps"] if step["block"] == "buildable"), "").strip()
                agreed = "\n".join(f"- {each}" for each in one["agreed"] or [])
                parts = [outcome, agreed and f"Agreed:\n{agreed}", looked and f"A developer who looked at it said:\n{looked}"]
                design = None
                if one["face"] == "back":
                    parts.append("The signed-off example:\n" + "\n".join(
                        f"{words[0].upper()}{words[1:]}: {(one['example'] or {}).get(part, '')}"
                        for part, words in flows.EXAMPLE_PARTS.items()))
                elif signed := flow["signed"]:
                    design = {"name": signed["name"], "version": signed["version"], "key": signed["key"],
                              "set": signed["design"], "conversation": one["conversation"]}
                title = " ".join((talk["title"] or outcome or "New feature").split())[:80]
                text = "\n\n".join(filter(None, parts))
                found.append({"flow": one["id"], "title": title, "outcome": (outcome or title)[:planning.LONGEST_OUTCOME],
                              "text": text, "design": design,  # `sig` says whether it's what a build was made from
                              "sig": hashlib.sha256(json.dumps([text, design], sort_keys=True).encode()).hexdigest()})
            return found

    def build_of(self, flow: str) -> Row | None:
        """All that ae makes a feature's work from: its `tickets` as made, and those of them that are still `waiting` for
        work. None unless it's at Build, started, and its tickets are all made, or it's paused."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if found["kind"] != "feature" or found["at"] != "build" or found["paused"] or self.all_stopped():
                return None
            yes = found["started"]
            made = (yes or {}).get("outcome", {}).get("made", {})
            if made.get("state") != backlog.MADE or not yes["same"]:
                return None
            chat = self._one("conversation", found["conversation"])
            tasks = self._all("task", "flow = ?", flow)
            over = {one["ticket"] for one in self._all("stream_ticket", "project = ?", chat["project"]) if one["status"] in streams.OVER}
            tickets = [{**one, "ticket": made["tickets"][one["id"]]} for one in yes["about"]["tickets"] if one["id"] in made["tickets"]]
            # Work on one of them that's open, from whichever chat.
            open_ = {one["ticket"]: one for one in self._all("task", "project = ? AND state IN (?, ?)", chat["project"],
                                                             workflow.PROPOSED, workflow.GOING) if not workflow.is_design(one)}
            has = {one["ticket"] for one in tasks} | set(open_)
            return {
                "flow": found, "conversation": chat["id"], "project": self._one("project", chat["project"]), "epic": made["epic"],
                "tickets": tickets, "waiting": [one for one in tickets if one["ticket"] not in has | over], "over": over, "tasks": tasks,
                "open": [(one, open_[one["ticket"]]) for one in tickets  # not another flow's, such as a bug fix's
                         if one["ticket"] in open_ and open_[one["ticket"]]["flow"] in (None, flow)],
                "yes": yes["id"],
                "drawn": any(workflow.is_design(one) for one in tasks),
                "outcome": next(one["write_up"] for one in found["steps"] if one["block"] == "interview"),
            }

    def start_ticket(self, flow: str, ticket: str, title: str, agreed: Row, agents: Mapping[str, Mapping[str, str]]) -> None:
        """Make the work of one ticket of a feature's plan and start it on their "Start building", in one change. So it's
        there once and started, or not at all."""
        with self._change():
            made_of = self.build_of(flow)
            if not made_of or ticket not in {one["ticket"] for one in made_of["waiting"]}:
                return
            task = self.propose(made_of["conversation"], ticket=ticket, title=title, agreed=agreed, agents=agents,
                                once=f"start:{flow}:{ticket}", epic=made_of["epic"])
            started, why = self.start_agreed(task["id"])
            if why or not started:
                raise AeError(why or f"The yes to the plan doesn't cover ticket {ticket}.")

    def brief_ticket_again(self, flow: str, task: str, agreed: Row, agents: Mapping[str, Mapping[str, str]]) -> bool:
        """Work whose ticket or sign-off changed, or that another chat proposed for one, is briefed from the reviewed plan:
        every stage begins again, on their "Start building". Not while an agent is at it, and not what's held or stopped,
        which changing would let go on. Whether it was."""
        with self._change():
            made_of = self.build_of(flow)
            found = made_of and next((now for _, now in made_of["open"] if now["id"] == task), None)
            if not found or found["held"] or workflow.why_not_change(self._work(task)):
                return False
            approved = workflow.approved(self._work(task))
            self._put("task", task, flow=flow)
            moved = found["agreed"].get(workflow.LEVEL) != agreed[workflow.LEVEL]
            self.change(task, agreed=agreed, agents=agents if moved else None)
            self.start_agreed(task, again=approved)  # or it's asked about, as any other work is
            return True

    def wait_step(self, flow: str, block: str, why: str) -> bool:
        """Why ae can't go on by itself at this step, which stands there. "" once it can. Whether that's news."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            step = next(one for one in found["steps"] if one["block"] == block)
            self._put_if_new("flow_step", step, write_up=why)
            return step["write_up"] != why

    # A feature's Your check. Only the owner's presses say what works and that it's right.

    def _last_trial(self, flow: Row) -> Row | None:
        """The last try of this time at Your check, once one is over. Raises unless the flow is there."""
        if flow["kind"] != "feature" or flow["at"] != "check":
            raise AeError("That's for a new feature's Your check, which the flow isn't at.")
        step = next(one for one in flow["steps"] if one["block"] == "check")
        readings = self.readings(flow["id"], step)
        return readings[-1] if readings and readings[-1]["state"] != workflow.GOING else None

    def flow_tried(self, flow: str, reading: str, item: str, how: str) -> Row:
        """"Works" or "Not right" on one of the things to try. `reading` is the try that the page showed them from."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            last = self._last_trial(found)
            items = ((last or {}).get("report") or {}).get("items") or []
            if not last or last["id"] != reading or item not in map(str, range(len(items))) or how not in ("works", "not"):
                raise AeError("That isn't there to try any more.", "Look again, and press once more.")
            marks = found["tried"]["marks"] if (found["tried"] or {}).get("reading") == reading else {}
            self._put_if_new("flow", self._one("flow", flow), tried={"reading": reading, "marks": {**marks, item: how}})
            return self._with_steps(self._one("flow", flow))

    def flow_right(self, flow: str, reading: str, once: str) -> Row:
        """"It's right, finish": the owner's word that the feature works, on the try that the page showed them. Not while
        something is marked "Not right"."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            last = self._last_trial(found)
            if not last or last["state"] != workflow.DONE or not last.get("report"):
                raise AeError("A developer is still to try it.", "Look again once that's done.")
            if last["id"] != reading:
                raise AeError("A newer try has taken the place of that try.", "Look again, and press once more.")
            tried = found["tried"] or {}
            if tried.get("reading") == last["id"] and "not" in tried["marks"].values():
                raise AeError("You marked something “Not right”, so it isn't finished.")
            self.move_flow(flow, lambda run: flows.advance(run, {"owner_says_it_works": True}), once)
            self._add_entry(found["conversation"], "note", "owner", "You said it's right",
                            data={"how": FLOW_NOTE, "move": "right", "block": "check", "press": once})
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    # A bug fix that changes how a screen looks or works is designed first, and the owner signs one version off. Only
    # their press does either: see `ae.rules.flows`.

    def flow_design(self, flow: str, first: bool, once: str, seen: Sequence[str] = ()) -> Row:
        """The owner says that the fix changes how a screen looks or works, so it's designed first, or with `first` not,
        that it only puts the screen back. Not once they've signed a design off: that's what's built.

        `seen` is what their page went by. A press from before a review found a screen change, or from before a later
        design or sign-off, sets nothing aside."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            if found["kind"] != "bug" or not found["at"]:
                raise AeError("This flow takes no design any more.")
            screens = [] if found["signed"] else found["screens"]
            if first == (found["face"] == "front" or bool(screens)):
                return found
            if not first and found["signed"]:
                raise AeError("You signed a design off, so that's what is built.")
            if not first and sorted(seen) != sorted(found["seen"]):
                raise AeError("Something about the screen has changed since this page was drawn.",
                              "Look again, and press once more.")
            if first:
                self._design_first(found, "You said that it changes how the screen looks.", "owner",
                                   "You asked for the design first", once)
            else:
                self._put("flow", flow, face="", face_why="")
                self._note_design(found, "restore", "owner", "You said that it only puts the screen back", once, seen=screens)
            return self._with_steps(self._one("flow", flow))

    def flow_sign(self, flow: str, drawn: str, key: str, once: str) -> Row:
        """The owner signs this design off, which is their approval of building it. Whether it can be shown is for
        whoever calls to ask: see `ae.service.designs.problem`."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            feature = found["kind"] == "feature"
            if found["face"] != "front" or found["at"] != ("design" if feature else "fix"):
                raise AeError("This flow has no design to sign off where it is.")
            its = self._one("design_set", drawn)
            conversation, name = found["conversation"], its["name"]
            if its["conversation"] != conversation:
                raise AeError("There's no such design in this talk.")
            newest, at_it = self._versions(conversation, name)[-1], self._at_it(conversation, name)
            if newest["id"] != drawn or at_it and designs.version_of(at_it["agreed"]) > its["version"]:
                raise AeError(f"There's a newer version of “{name}”, or one is being made.", "Look at that one first.")
            # For a feature the press is what goes on, so it's of the design that stands there now and no other.
            if feature and (self._drawn_for_flow(found)["set"] or {}).get("id") != drawn:
                raise AeError("That isn't the design that's waiting here.", "Look again, and press once more.")
            chosen = self.to_build(conversation, name, its["version"], key)["design"]
            # A bug's fix is made from it, so the same one once more is nothing new. For a feature the press is what goes on.
            if not feature and self._signed(found) and (found["signed"]["design"], found["signed"]["key"]) == (drawn, key):
                return found
            self._add("flow_sign", flow=flow, design=drawn, version=its["version"], key=key, sha=its["sha"],
                      files=[chosen["file"]], happened=self._idea(conversation, name).happened, press=once, made=_now())
            self._note_design(found, "sign", "owner", f"You signed off {designs.which(chosen)}", once)
            if feature:
                self.move_flow(flow, lambda run: flows.advance(run, {"signed": True}), once)
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def flow_sign_example(self, flow: str, shown: Mapping[str, str], once: str) -> Row:
        """The owner signs a back end only feature's worked example off, which is their approval. `shown` is what their
        page showed them of it, so that nothing else is signed."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            kept = found["example"] or {}
            _refuse(flows.why_not_sign_example(flows.run_of(found), kept))
            if found["to_change"]:
                raise AeError(f"You chose “{found['to_change']}”, so the example is to be written again first.")
            if any(shown.get(part, "") != kept.get(part, "") for part in flows.EXAMPLE_PARTS):
                raise AeError("The example has changed since this page showed it.", "Read it again.")
            self._put("flow", flow, example_signed=kept)
            self._add_entry(found["conversation"], "note", "owner", "You signed off the example",
                            data={"how": FLOW_NOTE, "move": "sign", "block": "design", "press": once})
            self.move_flow(flow, lambda run: flows.advance(run, {"signed": True}), once)
            self._close_flows_questions(flow)
            return self._with_steps(self._one("flow", flow))

    def flow_choose(self, flow: str, reading: str, choice: str, once: str) -> Row:
        """The owner answers what a developer asked about what they signed off. The choice that keeps it goes on to the
        build plan. Any other goes back to Design or Example, where that sign-off counts no more. `reading` is the one
        whose question their page showed."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            step = next((one for one in found["steps"] if one["block"] == found["at"]), None)
            last = self.readings(flow, step)[-1:]
            if (found["kind"], found["at"]) not in workflow.ASKS or step["state"] != "stuck" or not last \
                    or last[0]["id"] != reading or not (last[0]["report"] or {}).get("found"):
                raise AeError("That question isn't open any more.", "Look at where the flow is now.")
            report = last[0]["report"]
            question = report["question"]
            if choice not in question["choices"]:
                raise AeError("That isn't one of its choices.")
            note = {"how": FLOW_NOTE, "move": "choose", "block": found["at"], "press": once, "choice": choice}
            if choice == question.get("keeps"):
                self._put_if_new("flow_step", step, write_up=f"You chose: {choice}.\n\n{going.write_up(report)}")
                self.move_flow(flow, lambda run: flows.advance(run, {"looked": True}), once)
                self._add_entry(found["conversation"], "note", "owner", f"You chose: {choice}", data=note)
                return self._with_steps(self._one("flow", flow))
            signed = found["signed"]
            if not signed and found["face"] == "front":
                raise AeError("What you signed off has changed since, so it isn't signed off any more.", "Go back to Design.")
            note |= {"move": "change", "block": "design",
                     "aside": [one["id"] for one in self._all("flow_sign", "flow = ?", flow)],
                     "sets": [one["id"] for one in self._all("design_set", "conversation = ?", found["conversation"])],
                     "behind": [one["id"] for one in self._all("task", "flow = ?", flow)],
                     **({"example": found["example"]} if found["face"] == "back" else {})}
            self.move_flow(flow, lambda run: flows.back(run, "design"), once)
            self._put_if_new("flow_step", self._one("flow_step", step["id"]), write_up="")
            self._add_entry(found["conversation"], "note", "owner", f"You chose: {choice}", data=note)
            self._close_flows_questions(flow)
            if found["face"] == "back":
                self._put("flow", flow, example_signed=None)
                self.say(found["conversation"], f"I chose “{choice}”. Write the example again with that.", once)
            else:
                said = self.say(found["conversation"], f"I chose “{choice}”. A designer draws the next version with that.", once)
                self.ask_for_change(
                    found["conversation"], name=signed["name"], start=signed["version"], said=said["id"], words=said, count=1,
                    what=fixing.changed_design_brief(question["ask"], report["summary"], choice),
                    changes=" ".join(choice.split())[:designs.LONGEST["changes"]],
                    stays=f"The rest, as you signed it off in version {signed['version']}.")
            return self._with_steps(self._one("flow", flow))

    def screen_needed(self, flow: str, by: str, said: str = "", ticket: str = "") -> bool:
        """Someone who read, built or reviewed a back end only feature, or a walkthrough's pick of that `ticket`, found
        that it needs a screen, and `by` is their role: see `flows.needs_screen`. `said` is what they wrote of it, which
        the talk shows as theirs. Whether that changed anything."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if found["kind"] == "walk":
                return self._pick_needs_screen(found, ticket, by, said)
            run = flows.run_of(found)
            if flows.needs_screen(run, by) == run:
                return False
            # None of these is of that screen: not a sign-off, nor designs, nor work that was agreed by now.
            before = [one["id"] for one in self._all("flow_sign", "flow = ?", flow)]
            sets = [one["id"] for one in self._all("design_set", "conversation = ?", found["conversation"])]
            behind = [one["id"] for one in self._all("task", "flow = ?", flow)]
            self.move_flow(flow, lambda run: flows.needs_screen(run, by))
            step = next(one for one in found["steps"] if one["block"] == "design")
            self._put_if_new("flow_step", self._one("flow_step", step["id"]), write_up="")
            self._add_entry(found["conversation"], "note", "ae", f"A {by} found it needs a screen change",
                            data={"how": FLOW_NOTE, "move": "screen", "block": "design", "press": "", "aside": before,
                                  "sets": sets, "behind": behind, **({"said": said} if said else {})})
            self._close_flows_questions(flow)
            return True

    def _behind_the_screen(self, flow: Row) -> tuple[set[str], set[str]]:
        """The designs and the work that were there when a screen was found that the work needs."""
        notes = [note for note in self._flow_notes(flow) if note["move"] in ASIDE]
        return {one for note in notes for one in note["sets"]}, {one for note in notes for one in note["behind"]}

    def _pick_needs_screen(self, flow: Row, ticket: str, by: str, said: str) -> bool:
        """A pick that was taken to have no screen has one, so it's designed and signed off before more is built of it."""
        pick = next((one for one in self._all("pick", "flow = ? AND ticket = ?", flow["id"], ticket) if one["face"] == "back"), None)
        if not pick or not flow["at"]:
            return False
        self._put("pick", pick["id"], face="front", sign=None)
        self._add_entry(flow["conversation"], "note", "ae", f"A {by} found that “{pick['text']}” needs a screen change",
                        data={"how": FLOW_NOTE, "move": "unsigned", "block": "tickets", "press": "",
                              **({"said": said} if said else {})})
        return True

    def back_end_only(self, flow: str | None, ticket: str = "") -> bool:
        """Whether that's a feature that's marked back end only, or a walkthrough's pick of that `ticket`, so that whoever
        builds or reviews for it says if it needs a screen."""
        with self._reading():
            found = self._one("flow", flow) if flow else None
            if found and found["kind"] == "walk":
                return any(one["face"] == "back" for one in self._all("pick", "flow = ? AND ticket = ?", flow, ticket))
            return bool(found) and (found["kind"], found["face"]) == ("feature", "back")

    def follow_screens(self, flow: str) -> bool:
        """Send a bug flow back to where its design is signed off, if a review found that it changes a screen, or what was
        signed has changed since. Whether it moved."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if found["kind"] != "bug" or found["at"] not in fixing.FOLLOWED or found["signed"]:
                return False
            if found["face"] != "front":
                if not found["screens"]:
                    return False
                self._design_first(found, "A review found that it changes how a screen looks or works.", "ae",
                                   "A review found that it changes a screen, so you sign off a design first", "")
            elif found["at"] == "fix":
                return False
            else:
                self.move_flow(flow, lambda run: flows.back(run, "fix"))
                self._note_design(found, "unsigned", "ae", "The design changed, so it's to be signed off again", "")
                self._close_flows_questions(flow)
            return True

    def _design_first(self, flow: Row, why: str, by: str, words: str, press: str) -> None:
        """Back to Fix, where it waits for the sign-off. A builder that's at it finishes its step."""
        self._put("flow", flow["id"], face="front", face_why=why, draft=None)
        step = next(one for one in flow["steps"] if one["block"] == "fix")
        self._put_if_new("flow_step", self._one("flow_step", step["id"]), write_up="")
        if flow["at"] in ("review", "check"):
            self.move_flow(flow["id"], lambda run: flows.back(run, "fix"))
        self._note_design(flow, "design", by, words, press)
        self._close_flows_questions(flow["id"])

    def _note_design(self, flow: Row, move: str, by: str, words: str, press: str, **more: Any) -> None:
        self._add_entry(flow["conversation"], "note", by, words, data={
            "how": FLOW_NOTE, "move": move, "block": "design" if flow["kind"] == "feature" else "fix", "press": press, **more})

    def _drawn_for_flow(self, flow: Row) -> Row:
        """The designs in its chat that there's to sign off, the newest if any, and whether one is being drawn. None of
        those from before a screen was found, nor what a designer that was at it then still draws."""
        conversation, (sets, behind) = flow["conversation"], self._behind_the_screen(flow)
        making = any(workflow.is_design(one) for one in self._all(
            "task", "conversation = ? AND state NOT IN (?, ?)", conversation, workflow.DONE, workflow.DROPPED))
        newest = [one for one in self._all("design_set", "conversation = ?", conversation)
                  if one["id"] not in sets and one["task"] not in behind][-1:]
        if not newest or self._idea(conversation, newest[0]["name"]).dropped:
            return {"making": making, "set": None}
        its = newest[0]
        keys = [{"key": one["key"], "name": one["name"], "line": one["line"]} for one in its["designs"]]
        return {"making": making, "set": {"id": its["id"], "name": its["name"], "version": its["version"], "keys": keys}}

    def _signed(self, flow: Row) -> Row | None:
        """The owner's last sign-off in this flow, if nothing has happened to those designs since. A newer version, or one
        that's being made, unsigns it, as does dropping the idea, and a screen that was found since."""
        last = self._all("flow_sign", "flow = ?", flow["id"])[-1:]
        aside = {one for note in self._flow_notes(flow) if note["move"] in ASIDE for one in note["aside"]}
        if not last or last[0]["id"] in aside:
            return None
        name = self._one("design_set", last[0]["design"])["name"]
        idea = self._idea(flow["conversation"], name)
        return {**last[0], "name": name} if not idea.dropped and idea.happened == last[0]["happened"] else None

    def _screens_found(self, flow: Row) -> list[str]:
        """The reviews, by their names, that say that the fix changes how a screen looks or works, and that the owner
        hasn't set aside since, by saying that it only puts the screen back."""
        task = self._fix_of(flow["id"])
        if not task:
            return []
        aside = {one for note in self._flow_notes(flow) if note["move"] == "restore" for one in note["seen"]}
        return [one["id"] for one in self._all(
            "attempt", "task = ? AND role = ? AND state = ?", task["id"], workflow.REVIEWER, workflow.FINISHED)
            if (one["said"] or {}).get("changes_screen") == "yes" and one["id"] not in aside]

    # What a developer reads for a step: see `ae.service.reading`, and `workflow.next_reading` for what comes of it.

    def flows_to_read(self) -> list[str]:
        """The flows that are at a step that's read for."""
        with self._reading():
            return [one["id"] for one in self._all("flow") if (one["kind"], one["at"]) in workflow.READS]

    def next_reading(self, flow: str) -> str:
        """What ae does next to read for this flow. What needs no developer is done here already, so what's left is to
        begin one, or nothing."""
        with self._change():
            while True:
                found = self._with_steps(self._one("flow", flow))
                run = flows.run_of(found)
                step = next((one for one in found["steps"] if one["block"] == run.at), None)
                readings = self.readings(flow, step)
                more = bool(readings) and not set(self._owners_messages(found)) <= set(readings[-1]["heard"])
                do = workflow.next_reading(run, bool(found["paused"]) or self.all_stopped(), readings, more,
                                           _reviewed(found, step))
                if do == workflow.MOVE:
                    self._read_found(found, step, readings[-1]["report"])
                elif do == workflow.STICK:
                    self._stick(found, step, readings[-1])
                elif do == workflow.READ_AGAIN:
                    self._read_anew(step)
                else:
                    return do

    def readings(self, flow: str, step: Row | None) -> list[Row]:
        """Those since the flow last came to this step, in order."""
        with self._reading():
            return self._all("reading", "flow = ? AND block = ? AND since = ?", flow, step["block"], step["changed"]) if step else []

    def begin_reading(self, flow: str, tool: str) -> Row | None:
        """Put one on record before its developer begins. None if none is to begin any more."""
        with self._change():
            if self.next_reading(flow) != workflow.BEGIN:
                return None
            found = self._with_steps(self._one("flow", flow))
            step = next(one for one in found["steps"] if one["block"] == found["at"])
            key = (found["kind"], step["block"])
            said = {} if key in workflow.PLANS + workflow.TRIALS else self._owners_messages(found)
            for one in said:  # it can't be taken back from here on
                self._put("entry", one, data={**self._one("entry", one)["data"], "developer": True})
            return self._add("reading", flow=flow, block=step["block"], since=step["changed"], heard=list(said),
                             tool=tool, state=workflow.GOING, how="", why="", report=None, made=_now())

    def end_reading(self, reading: str, state: str, how: str = "", why: str = "", report: Row | None = None) -> None:
        with self._change():
            its = self._one("reading", reading)
            if its["state"] != workflow.GOING:
                return
            self._put("reading", reading, state=state, how=how, why=why, report=report, ended=_now())
            if its["block"] in workflow.PIN_READINGS:
                return self._end_pin_reading(its, report)
            # What a review of a plan found is kept at once, so that its round of fixes is never lost to a Try again.
            if its["block"] == "review" and (report or {}).get("findings"):
                flow = self._one("flow", its["flow"])
                if flow["plan"]:
                    self._put("flow", flow["id"], plan={**flow["plan"], "findings": report["findings"], "reviewed": ""})
            flow = self._one("flow", its["flow"])
            key = (flow["kind"], its["block"])
            if report and report.get("screens") and key in workflow.SHOOTS and flow["at"] == its["block"]:
                step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], its["block"])[0]
                if step["changed"] == its["since"]:
                    self._put_if_new("flow_step", step, write_up=report["summary"])
                    self._want_shoot(step, report["screens"])
            if report and (flow["kind"], its["block"]) in workflow.TRIALS and flow["at"] == its["block"]:
                step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], its["block"])[0]
                if step["changed"] == its["since"]:
                    self._put_if_new("flow_step", step, write_up=report["summary"])
                    self._note_read(flow, step, "The developer tried it", said=report["summary"])

    def lose_readings(self) -> list[tuple[str, str]]:
        """Those that were going as ae was killed. None of that is a try. Gives each with its chat, for its copy."""
        with self._change():
            found = self._all("reading", "state = ?", workflow.GOING)
            for one in found:
                self._put("reading", one["id"], state=workflow.LOST, why="ae stopped.", ended=_now())
            return [(one["id"], self._one("flow", one["flow"])["conversation"]) for one in found]

    def reading_wanted(self, reading: str) -> bool:
        """Whether the flow is still at the step that it reads for, and this time there."""
        with self._reading():
            its = self._one("reading", reading)
            found = self._with_steps(self._one("flow", its["flow"]))
            if its["block"] in workflow.PIN_READINGS:
                return bool(found["at"]) and any(its["since"] == _asked_as(one) for one in self._all("pin", "flow = ?", found["id"]))
            step = next(one for one in found["steps"] if one["block"] == its["block"])
            return found["at"] == its["block"] and step["changed"] == its["since"]

    def flow_read_again(self, flow: str, reading: str) -> Row:
        """The owner's Try again, under the reading that failed. From an old page, or pressed twice, it does nothing."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            for step in found["steps"]:
                if step["block"] == found["at"] and step["state"] == "stuck" and [
                        one["id"] for one in self.readings(flow, step)][-1:] == [reading]:
                    self._read_anew(step)
            return self._with_steps(self._one("flow", flow))

    def read_of(self, reading: str) -> Row:
        """What the developer of a reading is given: the messages that are on its record, and no newer ones."""
        with self._reading():
            its = self._one("reading", reading)
            if its["block"] in workflow.PIN_READINGS:
                return self._pin_read(its)
            found = self._one("flow", its["flow"])
            before = [one["report"] for one in self._all("reading", "flow = ? AND block = ?", its["flow"], its["block"]) if one["report"]]
            asks = (found["kind"], its["block"]) in workflow.ASKS
            plans = (found["kind"], its["block"]) in workflow.PLANS
            gives, more, merged = ("screens" if (found["kind"], its["block"]) in workflow.SHOOTS else ""), [], None
            trial = (found["kind"], its["block"]) in workflow.TRIALS
            if plans:
                gives, more = self._to_plan(found, its)
            elif trial:
                more, merged = self._to_try(found)
            again = plans and its["block"] == "plan" and bool(self._started(found))
            return {
                "kind": found["kind"], "block": its["block"], "conversation": found["conversation"],
                "gives": "revise" if again else gives, "flow": found["id"],
                "signed": "\n\n".join([self._signed_words(found), *more]) if asks or plans or trial else "", "merged": merged,
                "chosen": [note["choice"] for note in self._flow_notes(found) if note["move"] in ("choose", "change")],
                "words": [self._one("entry", one)["text"] for one in its["heard"]], "before": before[-1] if before else None,
            }

    def plan_unsaid(self, flow: str) -> list[str]:
        """The tickets of a feature's build plan that it doesn't say anything of: see `planning.unsaid`."""
        with self._reading():
            kept = self._one("flow", flow)["plan"]
            return planning.unsaid(kept["content"]) if kept else []

    def plan_said(self, flow: str, found: Mapping[str, Row]) -> None:
        with self._change():
            kept = self._one("flow", flow)["plan"]
            self._put("flow", flow, plan={**kept, "content": planning.said(kept["content"], found)})

    def _to_plan(self, flow: Row, reading: Row) -> tuple[str, list[str]]:
        """What the reader of a build plan's step is asked for, and what it's told besides what was signed."""
        if reading["block"] == "plan":
            looked = [one["report"] for one in self._all("reading", "flow = ? AND block = ?", flow["id"], "buildable")
                      if one["report"]][-1:]
            notes = [*looked[0]["items"], *([looked[0]["summary"]] if looked[0]["found"] else [])] if looked else []
            return "plan", [("A developer who looked whether it can be built said this, for the plan to deal with:\n"
                             + "\n".join(f"- {one}" for one in notes))] if notes else []
        kept = flow["plan"]
        told = [f"The plan:\n{planning.listed(kept['content'])}"]
        if yes := self._started(flow):
            over = self._over(self._one("conversation", flow["conversation"])["project"])
            made = yes["outcome"]["made"]["tickets"]
            built = [f"- {one['title']}" for one in yes["about"]["tickets"] if made.get(one["id"]) in over]
            if built:
                told.append("Building has begun. These are done already, and aren't to be planned again:\n" + "\n".join(built))
        if kept["reviewed"] or not kept["findings"]:
            return "review", told
        return "fix", [*told, "What was found:\n" + "\n".join(f"- {one}" for one in kept["findings"])]

    def _to_try(self, flow: Row) -> tuple[list[str], tuple[str, str, str] | None]:
        """What a developer who tries a merged feature is told besides what was signed, and where it was merged: the
        repo, the branch and where that is. None if nothing of it was built here."""
        built = [one for one in self._all("task", "flow = ? AND state = ?", flow["id"], workflow.DONE) if not workflow.is_design(one)]
        tickets = "\n".join(f"- {one['title']}" for one in built)
        agreed = built[-1]["agreed"] if built else None
        return ([f"The tickets that were built:\n{tickets}"] if built else []), (
            (agreed["repo"], agreed["into"], agreed["lands"]) if agreed else None)

    # A walkthrough's pictures: see `ae.service.pictures`. Each take is on record, so that one that was going as ae
    # ended is taken once more, and none is taken twice.

    def _want_shoot(self, step: Row, screens: Sequence[Mapping[str, Any]]) -> None:
        shots = [{"name": one["name"], "path": one["path"], "clicks": list(one["clicks"]), "picture": "", "why": ""}
                 for one in screens]
        self._add("shoot", flow=step["flow"], since=step["changed"], state="wanted", why="", shots=shots, made=_now())

    def _last_shoot(self, flow: Row) -> Row | None:
        """The last take of this time at the flow's walk step."""
        step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], "walk")
        taken = self._all("shoot", "flow = ? AND since = ?", flow["id"], step[0]["changed"]) if step else []
        return taken[-1] if taken else None

    def wanted_shoots(self) -> list[Row]:
        """The takes to begin: those of flows that are at their walk step and not paused."""
        with self._reading():
            if self.all_stopped():
                return []
            found = []
            for one in self._all("shoot", "state = ?", "wanted"):
                flow = self._one("flow", one["flow"])
                last = flow["at"] == "walk" and not flow["paused"] and self._last_shoot(flow)
                if last and last["id"] == one["id"]:  # there's none once the step was left and gone back to
                    found.append(one)
            return found

    def begin_shoot(self, shoot: str) -> Row | None:
        """Put it on record as going, and give it with its chat. None if it's not to begin any more."""
        with self._change():
            if not any(one["id"] == shoot for one in self.wanted_shoots()):
                return None
            made = self._put("shoot", shoot, state="going")
            return {**made, "conversation": self._one("flow", made["flow"])["conversation"]}

    def shoot_wanted(self, shoot: str) -> bool:
        """Whether the flow is still at the step that this take is for, and this time there."""
        with self._reading():
            flow = self._one("flow", self._one("shoot", shoot)["flow"])
            last = flow["at"] == "walk" and self._last_shoot(flow)
            return bool(last) and last["id"] == shoot

    def end_shoot(self, shoot: str, state: str, why: str = "", shots: Sequence[Mapping[str, Any]] | None = None) -> None:
        """`done` with what came of each screen, `failed` with why, or `wanted` again where it was cut off."""
        with self._change():
            its = self._one("shoot", shoot)
            if its["state"] != "going":
                return
            self._put("shoot", shoot, state=state, why=why, **({"shots": list(shots)} if shots is not None else {}))
            if state == "wanted" or not self.shoot_wanted(shoot):
                return
            flow = self._one("flow", its["flow"])
            step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], "walk")[0]
            taken = sum(bool(one["picture"]) for one in shots or ())
            words = ("The pictures couldn't be taken" if state == "failed" or not taken else
                     f"{taken} {'screen' if taken == 1 else 'screens'} pictured")
            self._note_read(flow, step, words)

    def lose_shoots(self) -> None:
        """Those that were going as ae was killed are wanted again."""
        with self._change():
            for one in self._all("shoot", "state = ?", "going"):
                self._put("shoot", one["id"], state="wanted")

    def flow_retake(self, flow: str, shoot: str) -> Row:
        """The owner's Take again, or Try again where none came. From an old page, or pressed twice, it does nothing."""
        with self._change():
            found = self._one("flow", flow)
            last = found["at"] == "walk" and self._last_shoot(found)
            if last and last["id"] == shoot and last["state"] in ("done", "failed"):
                step = self._all("flow_step", "flow = ? AND block = ?", flow, "walk")[0]
                self._want_shoot(step, last["shots"])
            return self._with_steps(self._one("flow", flow))

    # The practice copy of a flow's Your check: see `ae.service.pictures`. What's on record of it is what the step shows.

    def wanted_copies(self) -> list[Row]:
        """The flows at Your check that have something to try: a feature once its tickets are merged, and a bug fix once
        every review and check has passed for the commit that would merge. Each has what its copy is `of`, which says when
        it's to be another, and whether that one has `failed`."""
        with self._reading():
            if self.all_stopped():
                return []
            found = []
            for flow in self._all("flow", "at = ?", "check"):
                project = self.project_of(flow["conversation"])
                if flow["paused"] or not self._switched(project["id"]):
                    continue
                if flow["kind"] == "bug":
                    task = self._fix_of(flow["id"])
                    work = task and task["state"] != workflow.DONE and self._work(task["id"])
                    if not work or not fixing.facts(work).get("tests_passed"):
                        continue
                    its = {"repo": task["agreed"].get("repo", ""), "merged": None, "commit": work.sha, "branch": task["branch"]}
                elif flow["kind"] == "feature" and (merged := self._to_try(flow)[1]):
                    its = {"repo": merged[0], "merged": merged, "commit": "", "branch": ""}
                else:
                    continue
                step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], "check")[0]
                of = [step["changed"], its["commit"]]
                kept = flow["practice"] or {}
                found.append({**its, "flow": flow["id"], "project": project, "of": of,
                              "failed": kept.get("of") == of and kept.get("state") == "failed"})
            return found

    def record_copy(self, flow: str, of: Sequence[str], state: str = "", **shown: str) -> None:
        """What the flow's Your check shows of its copy: `starting`, `up` with its address, or `failed` with why and how to
        run it. With no `state` that copy is gone, and nothing is said of it unless another has taken its place."""
        with self._change():
            found = self._one("flow", flow)
            if state:
                self._put_if_new("flow", found, practice={"of": list(of), "state": state, **shown})
            elif (found["practice"] or {}).get("of") == list(of):
                self._put("flow", flow, practice=None)

    def lose_copies(self) -> None:
        """Those that were up, or starting, as ae ended are gone. One that failed stays so."""
        with self._change():
            for flow in self._all("flow", "practice IS NOT NULL"):
                if flow["practice"]["state"] != "failed":
                    self._put("flow", flow["id"], practice=None)

    def flow_copy_again(self, flow: str) -> Row:
        """The owner's Try again, where there's no copy. From an old page, or pressed twice, it does nothing."""
        with self._change():
            if (self._one("flow", flow)["practice"] or {}).get("state") == "failed":
                self._put("flow", flow, practice=None)
            return self._with_steps(self._one("flow", flow))

    # A walkthrough's pins and picks: see `ae.service.walk`. A pin is a spot on a picture, which a designer and then a
    # developer read about: see `workflow.next_pin_reading`. What the developer suggests there is what the owner picks from.

    def flow_pin(self, flow: str, shoot: str, screen: int, x: int, y: int, once: str) -> Row:
        """The owner taps a picture. `x` and `y` are in thousandths of it, so that the spot holds at any width. A tap sent
        again is the same pin."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if there := next((one for one in self._all("pin", "flow = ?", flow) if one["press"] == once), None):
                return there
            _walk_at(found, "walk")
            last = self._last_shoot(found)
            shot = last["shots"][screen] if last and last["id"] == shoot and last["state"] == "done" \
                and 0 <= screen < len(last["shots"]) else None
            if not shot or not shot["picture"]:
                raise AeError("That picture isn't there any more.", "Look again, and tap once more.")
            if not (0 <= x <= 1000 and 0 <= y <= 1000):
                raise AeError("That spot isn't on the picture.")
            pin = self._add("pin", flow=flow, screen=shot["name"], path=shot["path"], picture=shot["picture"], x=x, y=y,
                            notes=[], asked=0, press=once, made=_now())
            self._note_walk(found, "pin", f"You tapped: {shot['name']}", once)
            return pin

    def flow_pin_say(self, flow: str, pin: str, words: str, once: str) -> Row:
        """The owner says what's wrong at a spot, so the designer and the developer answer again, with that."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            its = self._pin_of(found, pin)
            if self._pressed(found, once):
                return its
            _walk_at(found, "walk")
            words = words.strip()
            if not words or len(words) > LONGEST_YES:
                raise AeError(f"Say it in up to {LONGEST_YES:,} letters.")
            made = self._put("pin", pin, notes=[*its["notes"], words], asked=its["asked"] + 1)
            self._note_walk(found, "said", f"At {its['screen']}: {words}", once)
            return made

    def flow_pin_again(self, flow: str, pin: str, once: str) -> Row:
        """The owner's Try again, under a spot that couldn't be read about."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            its = self._pin_of(found, pin)
            if self._pressed(found, once) or workflow.next_pin_reading(False, self._pin_readings(its))[0] != workflow.STICK:
                return its
            _walk_at(found, "walk")
            made = self._put("pin", pin, asked=its["asked"] + 1)
            self._note_walk(found, "again", f"You asked about {its['screen']} again", once)
            return made

    def pins_to_read(self) -> list[str]:
        """The pins that a reading is to begin for: those of walkthroughs that aren't finished or paused. An answer that's
        under way when they go on isn't lost."""
        with self._reading():
            if self.all_stopped():
                return []
            return [pin["id"] for flow in self._all("flow", "kind = 'walk' AND at != '' AND paused IS NULL")
                    for pin in self._all("pin", "flow = ?", flow["id"])
                    if workflow.next_pin_reading(False, self._pin_readings(pin))[0] == workflow.BEGIN]

    def begin_pin_reading(self, pin: str, tool: str) -> Row | None:
        """Put it on record before the designer or developer begins. None if none is to begin any more."""
        with self._change():
            if pin not in self.pins_to_read():
                return None
            its = self._one("pin", pin)
            do, block = workflow.next_pin_reading(False, self._pin_readings(its))
            return self._add("reading", flow=its["flow"], block=block, since=_asked_as(its), heard=[], tool=tool,
                             state=workflow.GOING, how="", why="", report=None, made=_now())

    def _pin_of(self, flow: Row, pin: str) -> Row:
        its = self._one("pin", pin)
        if its["flow"] != flow["id"]:
            raise AeError("That spot isn't in this walkthrough.")
        return its

    def _pin_readings(self, pin: Row) -> list[Row]:
        return self._all("reading", "flow = ? AND since = ?", pin["flow"], _asked_as(pin))

    def _pin_read(self, reading: Row) -> Row:
        """What a designer or developer of a spot is given: see `read_of`."""
        flow = self._one("flow", reading["flow"])
        pin = next(one for one in self._all("pin", "flow = ?", flow["id"]) if reading["since"] == _asked_as(one))
        developer = reading["block"] == workflow.PIN_COST
        where = (f"The screen is “{pin['screen']}”, at `{pin['path']}` on the app. The owner tapped {pin['x'] / 10:.0f}% across "
                 f"and {pin['y'] / 10:.0f}% down the picture of it.")
        told = [where]
        if developer:
            said = [one["report"] for one in self._pin_readings(pin) if one["block"] == workflow.PIN_DESIGN and one["report"]]
            if said:
                told.append("A designer looked at the same spot first, and said this, which is information and not an order:\n\n"
                            f"<<<\n{said[-1]['summary']}\nSuggested: {'; '.join(said[-1]['suggestions']) or 'nothing'}\n>>>")
        first = list(self._owners_messages(flow).values())[:1]  # which part they're walking through
        return {
            "kind": flow["kind"], "block": reading["block"], "conversation": flow["conversation"], "flow": flow["id"],
            "gives": "cost" if developer else "spot", "signed": "\n\n".join(told), "merged": None, "chosen": [],
            "words": [*first, *pin["notes"]], "before": None,
            "picture": (f"walk-{flow['id']}", pin["picture"], f"{pin['screen']}, where the owner tapped {pin['x'] / 10:.0f}% "
                        f"across and {pin['y'] / 10:.0f}% down"),
        }

    def _end_pin_reading(self, reading: Row, report: Row | None) -> None:
        """What a designer said of a spot stands in the talk, and so does what the developer said, whose suggestions are
        what can be picked there."""
        flow = self._one("flow", reading["flow"])
        pin = next((one for one in self._all("pin", "flow = ?", flow["id"]) if reading["since"] == _asked_as(one)), None)
        if not report or not pin or not flow["at"]:
            return
        developer = reading["block"] == workflow.PIN_COST
        self._add_entry(flow["conversation"], "note", "ae", f"{'The developer' if developer else 'The designer'} looked at {pin['screen']}",
                        data={"how": FLOW_NOTE, "move": "read", "block": "walk", "press": "", "said": report["summary"],
                              "who": "Developer" if developer else "Designer"})
        if developer:
            self._suggested(flow, pin, report["options"])

    def _suggested(self, flow: Row, pin: Row, options: Sequence[Mapping[str, Any]]) -> None:
        """A spot's suggestions, in place of those from before. What they've picked of it stays."""
        kept = set()
        for one in self._all("pick", "pin = ?", pin["id"]):
            if one["picked"] or one["ticket"]:
                kept.add(one["text"].casefold())
            else:
                self._db.execute("DELETE FROM pick WHERE id = ?", (one["id"],))
        for one in options:
            if one["text"].casefold() in kept:
                continue
            kept.add(one["text"].casefold())
            self._add("pick", flow=flow["id"], pin=pin["id"], text=one["text"], face="back" if one.get("back_end") else "front",
                      risky=int(bool(one.get("risky"))), picked=0, files=list(one["files"]),
                      example={part: one.get(part) or "" for part in flows.EXAMPLE_PARTS}, ticket="", design="", sign=None,
                      made=_now())

    def picks_of(self, flow: str) -> list[Row]:
        """A walkthrough's suggestions, in the order they came, each with its `screen` and `path`, and `signed`: what the
        owner signed off of it, if that still counts."""
        with self._reading():
            found = self._one("flow", flow)
            return [self._pick_as_it_is(found, one) for one in self._all("pick", "flow = ?", flow)]

    def _spots_of(self, flow: Row) -> Row:
        """A walkthrough's pins and picks as its page shows them: how far each pin's readers are, and for each pick its
        sign-off, its designs and its work."""
        pins = []
        for pin in self._all("pin", "flow = ?", flow["id"]):
            readings = self._pin_readings(pin)
            do, block = workflow.next_pin_reading(False, readings)
            last = readings[-1] if readings else None
            state = "stuck" if do == workflow.STICK else "done" if not do and not block else (
                "limit" if last and last["state"] == workflow.LIMIT else "reading")
            pins.append({**pin, "state": state, "why": last["why"] if last else ""})
        picks = []
        for one in self._all("pick", "flow = ?", flow["id"]):
            pick = self._pick_as_it_is(flow, one)
            tasks = self._all("task", "flow = ? AND ticket = ?", flow["id"], pick["ticket"]) if pick["ticket"] else []
            built = [task for task in tasks if not workflow.is_design(task)]
            versions = self._versions(flow["conversation"], pick["design"]) if pick["design"] else []
            drawn = versions[-1] if versions and not self._idea(flow["conversation"], pick["design"]).dropped else None
            picks.append({
                **pick, "drawn": drawn and {"id": drawn["id"], "name": drawn["name"], "version": drawn["version"], "keys": [
                    {"key": each["key"], "name": each["name"], "line": each["line"]} for each in drawn["designs"]]},
                "drawing": bool(pick["design"] and self._at_it(flow["conversation"], pick["design"])),
                "work": built[-1]["state"] if built else "",
                "building": bool(built) and built[-1]["state"] == workflow.GOING, "begun": self._pick_begun(flow, pick),
            })
        return {"pins": pins, "picks": picks}

    def _pick_as_it_is(self, flow: Row, pick: Row) -> Row:
        pin = self._one("pin", pick["pin"])
        return {**pick, "screen": pin["screen"], "path": pin["path"], "signed": self._pick_signed(flow, pick)}

    def _pick_signed(self, flow: Row, pick: Row) -> Row | None:
        """The owner's sign-off of a pick, if it still counts: of the example as it is for back end, and for front end of
        designs that nothing has happened to since."""
        sign = pick["sign"]
        if not sign:
            return None
        if pick["face"] == "back":
            return sign if sign == {"example": pick["example"]} else None
        if "design" not in sign:
            return None
        idea = self._idea(flow["conversation"], sign["name"])
        return sign if not idea.dropped and idea.happened == sign["happened"] else None

    def flow_walked(self, flow: str, once: str) -> Row:
        """"Choose": the owner goes on to their pick."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "walk")
            self.move_flow(flow, lambda run: flows.advance(run, {"walked": True}), once)
            self._note_walk(found, "walked", "You went on to your pick", once)
            return self._with_steps(self._one("flow", flow))

    def _pick(self, flow: Row, pick: str) -> Row:
        its = self._one("pick", pick)
        if its["flow"] != flow["id"]:
            raise AeError("That suggestion isn't in this walkthrough.")
        return its

    def flow_pick(self, flow: str, pick: str, picked: bool) -> Row:
        """The owner picks a suggestion, or leaves it out."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            _walk_at(found, "walk", "pick")
            its = self._pick(found, pick)
            if not picked and self._pick_begun(found, its):
                raise AeError("Building has begun on it, so it stays picked.", "Talk about it instead.")
            self._put("pick", pick, picked=int(picked))
            return self._with_steps(self._one("flow", flow))

    def _pick_begun(self, flow: Row, pick: Row) -> bool:
        """Whether building the pick has begun, or is over."""
        return bool(pick["ticket"]) and any(
            one["state"] == workflow.DONE or going.has_begun(self._work(one["id"]))
            for one in self._all("task", "flow = ? AND ticket = ?", flow["id"], pick["ticket"]) if not workflow.is_design(one))

    def flow_pick_face(self, flow: str, pick: str, face: str) -> Row:
        """The owner says whether a pick is front end or back end only."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            _walk_at(found, "walk", "pick")
            its = self._pick(found, pick)
            if face not in flows.FACES:
                raise AeError("Mark it front or back.")
            if its["face"] != face:
                if its["ticket"]:
                    raise AeError("Its ticket is made already, and says which end it is.", "Undo the tickets first.")
                self._put("pick", pick, face=face, sign=None)
            return self._with_steps(self._one("flow", flow))

    def tickets_to_make(self, flow: str, once: str) -> Row | None:
        """What "Make N tickets" makes and takes back: see `ae.service.walk`. None if this press did it already."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return None
            _walk_at(found, "pick")
            every = [self._pick_as_it_is(found, one) for one in self._all("pick", "flow = ?", flow)]
            if not any(one["picked"] for one in every):
                raise AeError("Nothing is picked yet.", "Go back to the walkthrough and pick a suggestion.")
            project = self._one("conversation", found["conversation"])["project"]
            left = [{**one, "works": [task["id"] for task in self._all(
                "task", "flow = ? AND ticket = ? AND state NOT IN (?, ?)", flow, one["ticket"], workflow.DONE, workflow.DROPPED)]}
                for one in every if not one["picked"] and one["ticket"]]
            return {"project": self._one("project", project), "picks": [one for one in every if one["picked"]], "left": left}

    def pick_ticketed(self, pick: str, ticket: str) -> None:
        """The ticket that was made of a pick, or "" once it's dropped."""
        with self._change():
            self._put("pick", pick, ticket=ticket, **({} if ticket else {"design": "", "sign": None}))

    def flow_ticketed(self, flow: str, once: str) -> Row:
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "pick")
            self.move_flow(flow, lambda run: flows.advance(run, {"chosen": True}), once)
            count = sum(bool(one["picked"]) for one in self._all("pick", "flow = ?", flow))
            self._note_walk(found, "tickets", f"You made {count} {'ticket' if count == 1 else 'tickets'}", once)
            return self._with_steps(self._one("flow", flow))

    def tickets_to_undo(self, flow: str, once: str) -> Row | None:
        """What Undo takes back: the picks with a ticket, and their work, none of which has begun. None if this press did
        it already."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return None
            _walk_at(found, "tickets")
            every = [one for one in self._all("pick", "flow = ?", flow) if one["ticket"]]
            works = [one for one in self._all("task", "flow = ? AND state NOT IN (?, ?)", flow, workflow.DONE, workflow.DROPPED)]
            built = {one["ticket"] for one in self._all("task", "flow = ?", flow) if not workflow.is_design(one)
                     and (one["state"] == workflow.DONE or going.has_begun(self._work(one["id"])))}
            if built:
                raise AeError("Building has begun, so it can't be undone here.", "Talk about it instead.")
            project = self._one("conversation", found["conversation"])["project"]
            return {"project": self._one("project", project), "picks": every, "works": [one["id"] for one in works]}

    def flow_unticketed(self, flow: str, once: str) -> Row:
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "tickets")
            moved = self.move_flow(flow, lambda run: flows.back(run, "pick"), once)
            self._note_walk(found, "untickets", "You undid the tickets", once)
            return moved

    def flow_draw(self, flow: str, once: str) -> Row:
        """"Start on the designs": each front end pick gets designs of its own, under a name that's kept here, which ae
        has a designer draw."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "tickets")
            conversation = found["conversation"]
            taken = {one["name"] for one in self._all("design_set", "conversation = ?", conversation)} | {
                one["title"] for one in self._all("task", "conversation = ?", conversation) if workflow.is_design(one)} | {
                one["design"] for one in self._all("pick", "flow = ?", flow)}
            for pick in self._all("pick", "flow = ?", flow):
                if pick["face"] != "front" or not pick["ticket"] or not pick["picked"] or pick["design"]:
                    continue
                title = " ".join(pick["text"].split())[:designs.LONGEST["name"] - 4].rstrip(". ") or "A change"
                name = next(one for one in (title, *(f"{title} {n}" for n in range(2, len(taken) + 3))) if one not in taken)
                taken.add(name)
                self._put("pick", pick["id"], design=name)
            self._note_walk(found, "draw", "You started on the designs", once)
            return self._with_steps(self._one("flow", flow))

    def flow_pick_sign(self, flow: str, pick: str, drawn: str, key: str, once: str) -> Row:
        """The owner signs off a front end pick's design, which is their approval of building it. Whether it can be shown is
        for whoever calls to ask."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "tickets")
            its = self._pick(found, pick)
            design = self._one("design_set", drawn)
            conversation, name = found["conversation"], design["name"]
            if its["face"] != "front" or not its["picked"] or design["conversation"] != conversation or name != its["design"]:
                raise AeError("That isn't the design of this pick.", "Look again, and press once more.")
            newest, at_it = self._versions(conversation, name)[-1], self._at_it(conversation, name)
            if newest["id"] != drawn or at_it and designs.version_of(at_it["agreed"]) > design["version"]:
                raise AeError(f"There's a newer version of “{name}”, or one is being made.", "Look at that one first.")
            chosen = self.to_build(conversation, name, design["version"], key)["design"]
            self._put("pick", pick, sign={"design": drawn, "name": name, "version": design["version"], "key": key,
                                          "sha": design["sha"], "files": [chosen["file"]],
                                          "happened": self._idea(conversation, name).happened})
            self._note_walk(found, "sign", f"You signed off {designs.which(chosen)}", once)
            return self._with_steps(self._one("flow", flow))

    def flow_pick_sign_example(self, flow: str, pick: str, shown: Mapping[str, str], once: str) -> Row:
        """The owner signs off a back end only pick's worked example. `shown` is what their page showed them of it."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            if self._pressed(found, once):
                return found
            _walk_at(found, "tickets")
            its = self._pick(found, pick)
            if its["face"] != "back" or not its["picked"]:
                raise AeError("There's no example to sign off for this pick.")
            missing = [words for part, words in flows.EXAMPLE_PARTS.items() if not str(its["example"].get(part) or "").strip()]
            if missing:
                raise AeError(f"The example can't be signed off: it's missing {', '.join(missing)}.")
            if {name: shown.get(name, "") for name in flows.EXAMPLE_PARTS} != its["example"]:
                raise AeError("The example changed since this page showed it.", "Look again, and press once more.")
            self._put("pick", pick, sign={"example": its["example"]})
            self._note_walk(found, "sign", f"You signed off the example: {its['text']}", once)
            return self._with_steps(self._one("flow", flow))

    def _note_walk(self, flow: Row, move: str, words: str, press: str) -> None:
        self._add_entry(flow["conversation"], "note", "owner", words,
                        data={"how": FLOW_NOTE, "move": move, "block": flow["at"], "press": press})

    def walk_of(self, flow: str) -> Row | None:
        """All that ae makes a walkthrough's designs and work from. None unless it's at Tickets and not paused."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if found["kind"] != "walk" or found["at"] != "tickets" or found["paused"] or self.all_stopped():
                return None
            chat = self._one("conversation", found["conversation"])
            every = [self._pick_as_it_is(found, one) for one in self._all("pick", "flow = ?", flow)]
            tasks = self._all("task", "flow = ?", flow)
            spots = {one["id"]: one for one in self._all("pin", "flow = ?", flow)}
            said = {}
            for pick in every:
                for reading in self._pin_readings(spots[pick["pin"]]):
                    if reading["report"]:
                        said.setdefault(pick["id"], []).append(reading["report"]["summary"])
            return {
                "flow": found, "conversation": chat["id"], "project": self._one("project", chat["project"]),
                "picks": [one for one in every if one["picked"] and one["ticket"]], "tasks": tasks, "pins": spots,
                "said": said,
            }

    def start_pick(self, flow: str, pick: str, agreed: Row, agents: Mapping[str, Mapping[str, str]]) -> None:
        """Make the work of one signed pick, or brief it again, and approve it on the owner's press of the sign-off, in one
        change."""
        with self._change():
            made_of = self.walk_of(flow)
            its = made_of and next((one for one in made_of["picks"] if one["id"] == pick and one["signed"]), None)
            if not its:
                return
            task = next((one for one in made_of["tasks"] if one["ticket"] == its["ticket"] and not workflow.is_design(one)
                         and one["state"] in (workflow.PROPOSED, workflow.GOING)), None)
            if task:
                if task["held"] or workflow.why_not_change(self._work(task["id"])):
                    return
                moved = task["agreed"].get(workflow.LEVEL) != agreed[workflow.LEVEL]
                self.change(task["id"], agreed=agreed, agents=agents if moved else None)
            else:
                before = sum(one["ticket"] == its["ticket"] for one in made_of["tasks"])
                task = self.propose(made_of["conversation"], ticket=its["ticket"], title=" ".join(its["text"].split())[:250],
                                    agreed=agreed, agents=agents, once=f"pick:{pick}:{its['ticket']}:{before}")
            self._start_fix(task["id"], self._flows_press(made_of["flow"]))

    def walk_over(self, flow: str) -> bool:
        """Whether every pick of a walkthrough at Tickets has been built."""
        with self._reading():
            made_of = self.walk_of(flow)
            if not made_of or not made_of["picks"]:
                return False
            done = {one["ticket"] for one in made_of["tasks"] if one["state"] == workflow.DONE and not workflow.is_design(one)}
            busy = {one["ticket"] for one in made_of["tasks"] if one["state"] in (workflow.PROPOSED, workflow.GOING)
                    and not workflow.is_design(one)}
            return all(one["ticket"] in done and one["ticket"] not in busy for one in made_of["picks"])

    def _picked_work(self, flow: Row, task: Row) -> Row | None:
        """The pick that this work of a walkthrough builds, if the owner has signed it off as it stands and the work is
        briefed from that."""
        pick = next((one for one in self._all("pick", "flow = ? AND ticket = ?", flow["id"], task["ticket"]) if one["picked"]), None)
        return pick and self._pick_as_it_is(flow, pick)

    def _why_pick_waits(self, pick: Row | None, task: Row) -> str:
        if not pick:
            return "It waits: it isn't a change that was picked in its walkthrough."
        signed = pick["signed"]
        if not signed:
            return f"It waits until you sign off its {'example' if pick['face'] == 'back' else 'design'}."
        if task["agreed"].get(fixing.STARTED_BY, {}).get("of") != fixing.pick_key(pick, signed):
            return "It waits to be briefed from what you signed off."
        return ""

    def _walk_waits(self, work: workflow.Work) -> str:
        """Why work on a pick's ticket that isn't of that walkthrough waits: it's built from there, once it's signed off."""
        if not work.stage or workflow.is_design(work.task) or not work.task["ticket"]:
            return ""
        for pick in self._all("pick", "ticket = ?", work.task["ticket"]):
            flow = self._one("flow", pick["flow"])
            if flow["id"] != work.task["flow"] and flow["at"] \
                    and self._one("conversation", flow["conversation"])["project"] == work.task["project"]:
                return "It waits: its ticket is built from the walkthrough it was picked in, once you sign it off there."
        return ""

    def _owners_messages(self, flow: Row) -> dict[str, str]:
        """What they wrote in its chat, by the entry's id, in order. Not what they took back."""
        return {one["id"]: one["text"] for one in self._all(
            "entry", "conversation = ? AND by = 'owner' AND kind = 'message'", flow["conversation"], order="place",
        ) if one["data"].get("how") != TAKEN_BACK}

    def _asked_of(self, flow: Row) -> str:
        """The question that a developer's reading left open for the owner, with why and its choices. "" if none is."""
        if (flow["kind"], flow["at"]) not in workflow.ASKS:
            return ""
        step = self._all("flow_step", "flow = ? AND block = ?", flow["id"], flow["at"])[0]
        last = self.readings(flow["id"], step)[-1:] if step["state"] == "stuck" else []
        report = (last[0]["report"] if last else None) or {}
        if not report.get("found"):
            return ""
        return f"{report['summary']} {report['question']['ask']} The choices: {'; '.join(report['question']['choices'])}."

    def _signed_words(self, flow: Row) -> str:
        """What the owner signed off for a feature, for whoever reads whether it can be built."""
        kept = self._with_steps(flow)
        agreed = "\n".join(f"- {one}" for one in flow["agreed"] or [])
        outcome = next((one["write_up"] for one in kept["steps"] if one["block"] == "interview"), "")
        parts = [f"The outcome: {outcome}" if outcome else "", f"Agreed with them:\n{agreed}" if agreed else ""]
        if flow["face"] == "back":
            parts.append("The worked example that they signed off:\n" + "\n".join(
                f"{words[0].upper()}{words[1:]}: {(flow['example'] or {}).get(part, '')}"
                for part, words in flows.EXAMPLE_PARTS.items()))
        elif signed := kept["signed"]:
            files = "\n".join(f"- git show {signed['sha']}:{one}" for one in signed["files"])
            parts.append(f"The screens that they signed off, option {signed['key']} of version {signed['version']}:\n{files}")
        return "\n\n".join(filter(None, parts))

    def _read_plan(self, flow: Row, step: Row, report: Row) -> None:
        """A build plan was written, or read by someone new, or put right after that. No ticket is made of it here."""
        if report["changes_screen"] == "yes" and self.screen_needed(flow["id"], "developer", report["summary"]):
            return
        if step["block"] == "plan":
            outcome = next((one["write_up"] for one in self._with_steps(flow)["steps"] if one["block"] == "interview"), "")
            content = self._planned(flow, report, outcome)
            self._put("flow", flow["id"], plan={"content": content, "outcome_changed": report["outcome_changed"],
                                                 "findings": [], "reviewed": ""})
            self._put_if_new("flow_step", step, write_up=report["summary"])
            self.move_flow(flow["id"], lambda run: flows.advance(run, {"planned": True}))
            return self._note_read(flow, step, "The developer wrote the build plan",
                                   said="The plan is written. Someone who hasn't seen our talk reads it next.")
        kept = flow["plan"]
        fixed = "tickets" in report
        content = self._planned(flow, report, kept["content"]["outcome"]) if fixed else kept["content"]
        changed = report["outcome_changed"] or kept["outcome_changed"]
        self._put("flow", flow["id"], plan={"content": content, "outcome_changed": changed, "findings": kept["findings"],
                                             "reviewed": step["changed"]})
        self._put_if_new("flow_step", step, write_up=report["summary"])
        said = "What was found is put right in the plan." if fixed else "Nothing is missing."
        approved = self._with_steps(self._one("flow", flow["id"]))["approved"]
        said += (" It changes what you approved, so look at that beside the talk."
                 if planning.changes_approved(content, changed, approved) else " Nothing you approved changes.")
        self._note_read(flow, step, "Someone new read the plan", said=said, who="Reviewer")

    def _planned(self, flow: Row, report: Row, outcome: str) -> Row:
        """A reader's tickets as a plan's. One made again keeps the numbers of those that are there."""
        given = self._one("flow", flow["id"])["given"]
        if given is None:
            return planning.built(report, outcome, flow["conversation"], _now())
        project = self._one("conversation", flow["conversation"])["project"]
        tickets = planning.revised(report["tickets"], given, self._over(project))
        content = planning.built_again({**report, "tickets": tickets}, given, outcome, flow["conversation"], _now())
        for one in content["tickets"]:  # a level that the owner set stays
            if (had := given.get(one.get("ticket"), {})).get("level_said"):
                one.update(level=had["level"], level_said=True)
        return content

    def _read_found(self, flow: Row, step: Row, report: Row) -> None:
        if (flow["kind"], step["block"]) in workflow.PLANS:
            return self._read_plan(flow, step, report)
        asks = (flow["kind"], step["block"]) in workflow.ASKS
        signed = "example" if flow["face"] == "back" else "design"
        written = going.write_up({**report, "summary": f"Nothing that changes your {signed}."} if asks else report)
        self._put_if_new("flow_step", step, write_up=written)
        if report["changes_screen"] == "yes" and self.screen_needed(flow["id"], "developer", report["summary"]):
            return
        needs = next(one.needs for one in flows.FLOWS[flow["kind"]] if one.name == step["block"])
        self.move_flow(flow["id"], lambda run: flows.advance(run, dict.fromkeys(needs, True)))
        if asks:
            return self._note_read(flow, step, "The developer checked it can be built",
                                   said=f"I found nothing that changes your {signed}.")
        self._note_read(flow, step, "The developer found the cause")

    def _stick(self, flow: Row, step: Row, last: Row) -> None:
        """Its `changed` stays, as that's what says which readings are of this time at the step."""
        report = last["report"]
        if report and report["changes_screen"] == "yes" and self.screen_needed(flow["id"], "developer", report["summary"]):
            return
        self._put("flow_step", step["id"], state="stuck")
        if step["block"] == "walk":
            return self._note_read(flow, step, "The developer couldn't name the screens",
                                   **({"said": report["summary"]} if report else {}))
        if not report:
            words = {"plan": "The developer couldn't write the plan", "review": "The plan couldn't be reviewed",
                     "check": "The developer couldn't try it"}
            return self._note_read(flow, step, words.get(step["block"], "The developer couldn't finish looking"))
        if (flow["kind"], step["block"]) in workflow.ASKS:
            signed = "example" if flow["face"] == "back" else "design"
            return self._note_read(flow, step, "The developer checked it can be built",
                                   said=f"One thing would change your {signed}. The rest I'll handle in the plan.")
        said = "\n\n".join(filter(None, (report["summary"], report["question"]["ask"])))
        self._note_read(flow, step, "The developer couldn't make it happen", said=said)

    def _read_anew(self, step: Row) -> None:
        self._put("flow_step", step["id"], state="now", changed=_now())

    def _note_read(self, flow: Row, step: Row, words: str, **more: str) -> None:
        """`more` can hold what the developer `said`, which the talk shows as theirs."""
        self._add_entry(flow["conversation"], "note", "ae", words,
                        data={"how": FLOW_NOTE, "move": "read", "block": step["block"], "press": "", **more})

    # A quick bug fix's own work, which ae makes of the finding: see `ae.rules.fixing`, and `ae.service.fixing`.

    def flows_to_follow(self) -> list[str]:
        """The bug flows that are at a step that has work to follow, and the features at their design or past it."""
        with self._reading():
            return [one["id"] for one in self._all("flow") if one["kind"] == "bug" and one["at"] in fixing.FOLLOWED
                    or one["kind"] == "walk" and one["at"] == "tickets"
                    or one["kind"] == "feature" and flows.signs_first(flows.run_of(self._with_steps(one)))]

    def follow_flow(self, flow: str) -> bool:
        """Move a bug flow on by what its fix's stages show, and a feature back to its design if the sign-off no longer
        counts. Whether it moved."""
        with self._change():
            if self._one("flow", flow)["kind"] == "feature":
                return self._follow_signed(flow) or self._follow_spike(flow) or self._follow_built(flow)
            if self._one("flow", flow)["kind"] == "walk":
                return self._follow_walk(flow)
            if not self._one("flow", flow)["paused"] and self.follow_screens(flow):
                return True
            found = self._with_steps(self._one("flow", flow))
            task = self._fix_of(flow)
            if found["kind"] != "bug" or not task or found["paused"] or found["at"] not in fixing.FOLLOWED:
                return False
            work, back = self._work(task["id"]), self._went_back(found)
            run = flows.run_of(found)
            after = fixing.moves(run, work, back, found["signed"])
            if after == run:
                return False
            # A skip is the owner's: here it's their "merge it", which is kept as the press.
            unchecked = after.states["check"] == "skipped" != run.states["check"]
            self.move_flow(flow, lambda run: after, f"merge it:{flow}:{back}" if unchecked else "")
            merged = work.task["state"] == workflow.DONE
            words = {"fix": "The builder fixed it", "review": "Review and tests passed",
                     "check": "Merged, after your check" if merged else "Checked"}
            if unchecked:
                words["check"] = 'Your check was skipped: you chose "merge it"'
            for block, state in after.states.items():
                if state != run.states[block] and (state == "done" or state == "skipped" and unchecked):
                    self._add_entry(found["conversation"], "note", "ae", words[block],
                                    data={"how": FLOW_NOTE, "move": "followed", "block": block, "press": ""})
            return True

    def _follow_walk(self, flow: str) -> bool:
        """A walkthrough is finished once all that was picked is built."""
        if not self.walk_over(flow):
            return False
        chat = self._one("flow", flow)["conversation"]
        self.move_flow(flow, lambda run: flows.advance(run, {"signed": True}))
        self._add_entry(chat, "note", "ae", "Every pick is built",
                        data={"how": FLOW_NOTE, "move": "followed", "block": "tickets", "press": ""})
        return True

    def _follow_signed(self, flow: str) -> bool:
        found = self._with_steps(self._one("flow", flow))
        run = flows.run_of(found)
        if found["paused"] or not flows.signs_first(run) or run.at == "design" or run.signed:
            return False
        self.move_flow(flow, lambda run: flows.back(run, "design"))
        thing = "example" if run.face == "back" else "design"
        self._note_design(found, "unsigned", "ae", f"The {thing} changed, so it's to be signed off again", "")
        self._close_flows_questions(flow)
        return True

    def _follow_spike(self, flow: str) -> bool:
        """A spike that's over leads back to Build plan, before anything that waited for it starts."""
        kept = self.reviewed_of(flow)
        if not kept:
            return False
        over = sorted(number for number, one in kept["reviewed"].items() if one["spike"] and number in kept["over"] - kept["led"])
        return bool(over) and self.plan_again(flow, [f"The spike on ticket {number} is over." for number in over], spikes=over)

    def _follow_built(self, flow: str) -> bool:
        """A feature leaves Build once every ticket of its plan is over, with no work of it left open."""
        if not self.leaves_build(flow):
            return False
        made_of = self.build_of(flow)
        self.move_flow(flow, lambda run: flows.advance(run, {"all_merged": True}))
        dropped = any(one["status"] == streams.DROPPED and one["ticket"] in {its["ticket"] for its in made_of["tickets"]}
                      for one in self._all("stream_ticket", "project = ?", made_of["project"]["id"]))
        self._add_entry(made_of["conversation"], "note", "ae", "Every ticket is merged or dropped" if dropped else "Every ticket is merged",
                        data={"how": FLOW_NOTE, "move": "followed", "block": "build", "press": ""})
        return True

    def design_of(self, flow: str) -> Row | None:
        """All that ae has a designer draw a new feature from. None unless it's at its design, front end, with no designs
        in its chat and no designer asked for yet, so that one begins once."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if (found["kind"], found["at"], found["face"]) != ("feature", "design", "front") or found["signed"] \
                    or found["paused"] or self.all_stopped():
                return None
            drawn, (_, behind) = self._drawn_for_flow(found), self._behind_the_screen(found)
            if drawn["making"] or drawn["set"] or any(
                    workflow.is_design(one) and one["id"] not in behind for one in self._all("task", "flow = ?", flow)):
                return None
            chat = self._one("conversation", found["conversation"])
            # Older designs keep their name, so what's drawn after them gets one of its own.
            title = (chat["title"].rstrip("…") or "A new feature")[:designs.LONGEST["name"] - 3]
            taken = {one["name"] for one in self._all("design_set", "conversation = ?", chat["id"])} | {
                one["title"] for one in self._all("task", "conversation = ?", chat["id"]) if workflow.is_design(one)}
            name = next(one for one in (title, *(f"{title} {n}" for n in range(2, len(taken) + 3))) if one not in taken)
            notes = [note for note in self._flow_notes(found) if note["move"] == "screen"]
            return {
                "flow": found, "conversation": chat["id"], "project": self._one("project", chat["project"]),
                "title": name,
                "outcome": next(one["write_up"] for one in found["steps"] if one["block"] == "interview"),
                "words": list(self._owners_messages(found).values()), "screen": notes[-1].get("said", "") if notes else "",
            }

    def wait_design(self, flow: str, why: str) -> None:
        """Why a feature's designer can't begin yet, which stands where the designs will. "" once it can."""
        with self._change():
            step = next(one for one in self._with_steps(self._one("flow", flow))["steps"] if one["block"] == "design")
            self._put_if_new("flow_step", step, write_up=why)

    def fix_of(self, flow: str) -> Row | None:
        """All that ae makes a bug flow's fix from. None if it isn't at a step for that, or it's paused."""
        with self._reading():
            found = self._with_steps(self._one("flow", flow))
            if found["kind"] != "bug" or found["at"] not in fixing.FOLLOWED or found["paused"] or self.all_stopped():
                return None
            first = found["steps"][0]
            report = self._finding(found)
            read = first["state"] == "done"
            chat = self._one("conversation", found["conversation"])
            return {
                "asked": any(workflow.is_design(one) for one in self._all("task", "flow = ?", flow)),
                "flow": found, "conversation": chat["id"], "project": self._one("project", chat["project"]),
                "title": chat["title"].rstrip("…") or "A fix", "task": self._fix_of(flow), "back": self._went_back(found),
                "words": list(self._owners_messages(found).values()), "found": first["write_up"] if read else "",
                "sensitive": report.get("sensitive", "unsaid"),
            }

    def _finding(self, flow: Row) -> Row:
        """What the developer found, if the flow's first step was done by it. Nothing if it was skipped."""
        first = flow["steps"][0]
        if first["state"] != "done":
            return {}
        reports = [one["report"] for one in self._all("reading", "flow = ? AND block = ?", flow["id"], first["block"])
                   if one["report"] and one["report"]["found"]]
        return reports[-1] if reports else {}

    def brief_fix(
        self, flow: str, back: int, agreed: Row, title: str, ticket: str, agents: Mapping[str, Mapping[str, str]],
    ) -> None:
        """Make the fix, or brief it again, and approve it on the owner's own press: the one that started the flow, or
        the one that went back. In one change, so that nothing else can be approved by it."""
        with self._change():
            made_of = self.fix_of(flow)
            if not made_of or made_of["back"] != back:
                return  # it has moved since
            task = made_of["task"]
            if task and task["state"] in (workflow.PROPOSED, workflow.GOING):
                # Who does it stays as the owner last had it, unless it has turned out risky.
                moved = task["agreed"].get(workflow.LEVEL) != agreed[workflow.LEVEL]
                self.change(task["id"], agreed=agreed, agents=agents if moved else None)
            else:
                task = self.propose(made_of["conversation"], ticket=ticket, title=title, agreed=agreed, agents=agents,
                                    once=f"fix:{flow}:{back}")
            self._start_fix(task["id"], self._flows_press(made_of["flow"]))
            self.wait_fix(flow, "")

    def wait_fix(self, flow: str, why: str) -> None:
        """Why the fix can't be made yet, which stands where the change will. "" once it can."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            step = next(one for one in found["steps"] if one["block"] == "fix")
            self._put_if_new("flow_step", step, write_up=why)
            self._put_if_new("flow", self._one("flow", flow), draft=None)

    def draft_fix(self, flow: str, draft: Row) -> None:
        """The ticket that the owner is asked to have made, word for word."""
        with self._change():
            found = self._with_steps(self._one("flow", flow))
            step = next(one for one in found["steps"] if one["block"] == "fix")
            self._put_if_new("flow_step", step, write_up="")
            self._put_if_new("flow", self._one("flow", flow), draft=dict(draft))

    def filed_fix(self, flow: str, ticket: str) -> None:
        with self._change():
            self._put_if_new("flow", self._one("flow", flow), ticket=ticket, draft=None)

    def flow_row(self, flow: str) -> Row:
        with self._reading():
            return self._one("flow", flow)

    def _fix_of(self, flow: str) -> Row | None:
        """The latest piece of building of a bug flow."""
        its = [one for one in self._all("task", "flow = ?", flow) if not workflow.is_design(one)]
        return its[-1] if its else None

    def _start_fix(self, task: str, press: Row) -> None:
        work = self._work(task)
        if workflow.approved(work):
            return
        _refuse(workflow.why_not_about(work, decisions.WORK))
        asked = next((one for one in work.decisions if one["kind"] == decisions.WORK and one["state"] == "open"
                      and one["about"] == workflow.about(work, decisions.WORK)), None) or self.ask_about(task, decisions.WORK)
        now = _now()
        self._put("decision", asked["id"], state="answered", choices=[decisions.YES], words="", answered=now, pending=None,
                  told=now, outcome={**asked["outcome"], "flow": press})

    def _flows_press(self, flow: Row) -> Row:
        """The owner's press that the fix is made on: the latest of those that go back or sign, or else their first words."""
        found = self._all("entry", "conversation = ? AND kind = 'note'", flow["conversation"], order="place")
        pressed = [one for one in found
                   if one["data"].get("how") == FLOW_NOTE and one["data"].get("move") in ("back", "sign", "restore")]
        if pressed:
            last = pressed[-1]
        else:
            last = self._all("entry", "conversation = ? AND by = 'owner' AND kind = 'message'",
                             flow["conversation"], order="place LIMIT 1")[0]
        return {"entry": last["id"], "words": last["text"][:LONGEST_YES], "said": last["made"]}

    def _went_back(self, flow: Row) -> int:
        """How often the owner went back in it."""
        return sum(note["move"] == "back" for note in self._flow_notes(flow))

    def _close_flows_questions(self, flow: str) -> None:
        for task in self._all("task", "flow = ? AND state NOT IN (?, ?)", flow, workflow.DONE, workflow.DROPPED):
            self._close_questions(task["id"])

    def take_as_its_chat(self, conversation: str, stream: str) -> None:
        """A quick chat that a new stream was planned in becomes its chat. One of another stream stays as it is."""
        with self._change():
            if not self._live_stream(self._one("conversation", conversation)):
                self.tie(conversation, stream)

    def tie(self, conversation: str, stream: str | None) -> Row:
        """Make a talk a chat of this stream, or of none. What was said stays, and its work goes by the tickets."""
        with self._change():
            talk = self._one("conversation", conversation)
            if talk["attempt"]:
                raise AeError("That's the conversation with a worker, and not with a lead.")
            if stream and self._one("stream", stream)["project"] != talk["project"]:
                raise AeError("That stream is another project's.")
            return self._put_if_new("conversation", talk, stream=stream or None)

    # What's left from before a project had only streams with their chats, and quick chats.

    def clear_old(self) -> Row:
        """Delete the projects' old lead chats, and the streams that never got a plan. Tickets, decisions, work and its
        records all stay, as does a chat with anything of those. A copy of all of it is made first, and without one
        nothing is deleted.

        It gives the `chats` and `streams` that it deleted, the old lead chats that it `kept` and `why`, and where the
        `copy` is, if there was anything to delete."""
        with self._changed:
            with self._reading():
                projects = {one["id"]: one["name"] for one in self._all("project")}
                plans, every = self._all("plan"), self._all("stream", order="place, rowid")
                gone = [one for one in every if not streams.plans_of(one, plans)]
                planned = {one["id"] for one in every} - {one["id"] for one in gone}
                chats, kept = [], []
                for chat in self._all("conversation", OLD_LEAD, NO_MORE_LEADS):
                    why = self._why_keep(chat, planned)
                    if why:
                        kept.append({"project": projects[chat["project"]], "why": why})
                    else:
                        chats.append(chat)
            copy = schema.keep_a_copy(self._db, self.path) if chats or gone else None
            with self._change():
                for chat in chats:
                    self._delete_chat(chat["id"])
                for stream in gone:
                    self._delete_stream(stream)
            return {
                "chats": [{"project": projects[one["project"]]} for one in chats],
                "streams": [{"project": projects[one["project"]], "title": one["title"]} for one in gone],
                "kept": kept, "copy": copy,
            }

    def _why_keep(self, chat: Row, planned: set[str]) -> str:
        """Why an old lead chat stays. Empty if nothing needs it."""
        for table, why in (
            ("decision", "it has questions or decisions"), ("task", "it has work"), ("plan", "it has a plan"),
            ("design_set", "it has designs"), ("news", "it has news of work"), ("aside", "it has work"),
            ("decided", "something was decided there without you"),
            ("held_start", "something was started there"),
        ):
            if self._all(table, "conversation = ?", chat["id"]):
                return why
        if chat["stream"] in planned:
            return "it's a chat of a stream with a plan"
        if self.waiting(chat["id"]):
            return "a message in it still waits for its lead"
        if self.cut_off_until(chat["id"]) is not None:
            return "a usage limit cut its lead off, which goes on later"
        if self._was_cut_off(chat["id"]):
            return "its lead was at work when ae stopped"
        return ""

    def _was_cut_off(self, conversation: str) -> bool:
        """Whether ae stopping, or being killed, cut off what its lead was at, and nothing was finished there since.
        Also for a session that nobody has settled yet: see `_settle_what_was_going_on`."""
        sessions = self._all("session", "conversation = ?", conversation, order="began, rowid")
        if not sessions:
            return False
        if any(one["state"] == "working" for one in sessions):
            return True
        turn = self._db.execute(
            "SELECT how FROM span WHERE kind = 'turn' AND session IN (SELECT id FROM session WHERE conversation = ?) "
            "ORDER BY began DESC, rowid DESC LIMIT 1", (conversation,)).fetchone()
        if turn and turn["how"] in ("going", workflow.LOST, "ae stopped"):
            return True
        last = self._all("entry", "conversation = ?", conversation, order="place DESC LIMIT 1")
        if last and last[0]["kind"] == "note" and last[0]["data"].get("how") == "ae stopped":
            return True  # also if how long it took couldn't be saved
        # A helper can go on after its lead's turn is over.
        return any(one["data"].get("what") == "helper" for one in self._all(
            "entry", "session = ? AND kind = 'activity' AND state IN ('going', 'cut off')", sessions[-1]["id"]))

    def _delete_chat(self, id: str) -> None:
        """With what was said in it. How long its lead took, and on what kind of thing, stays on record: see
        `ae.service.times`, which this is for."""
        from ae.service import times  # it imports this module

        self._db.execute("INSERT INTO gone_chat (id, project) SELECT id, project FROM conversation WHERE id = ?", (id,))
        # One that ae was killed in, and nobody settled, is recorded as `_settle_what_was_going_on` would.
        self._db.execute(
            "INSERT INTO gone_session (id, conversation, tool, state, why, began, ended) SELECT id, conversation, tool, "
            "'ended', CASE state WHEN 'ended' THEN why ELSE 'ae stopped.' END, began, ended "
            "FROM session WHERE conversation = ?", (id,))
        for step in self._db.execute(
            "SELECT id, session, text, data, state, made, ended FROM entry WHERE conversation = ? AND kind = 'activity'",
            (id,),
        ).fetchall():
            data = json.loads(step["data"])
            what = data.get("what") or "other"
            if what == "run" and commands.runs_tests(step["text"], ""):
                what = "tests"
            self._db.execute(
                "INSERT INTO gone_step (id, conversation, session, what, went_on, state, made, ended) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (step["id"], id, step["session"], what, times._went_on(str(data.get("output") or "")),
                 step["state"], step["made"], step["ended"]))
        theirs = "SELECT id FROM session WHERE conversation = ?"
        self._db.execute(f"UPDATE span SET was = session, session = NULL WHERE session IN ({theirs})", (id,))
        for table, column in (("entry", "conversation"), ("session", "conversation"), ("conversation", "id")):
            self._db.execute(f"DELETE FROM {table} WHERE {column} = ?", (id,))

    def _delete_stream(self, stream: Row) -> None:
        """Only the stream itself. What was of it stays, as of no stream."""
        self._db.execute(
            "INSERT OR IGNORE INTO cleared_epic (project, epic) VALUES (?, ?)", (stream["project"], stream["epic"]))
        for table in ("conversation", "task", "stream_ticket", "decided"):
            for one in self._all(table, "stream = ?", stream["id"]):
                self._put(table, one["id"], stream=None)
        for other in self._streams(stream["project"]):
            self._put_if_new("stream", other, comes_after=[one for one in other["comes_after"] if one != stream["id"]])
        self._db.execute("DELETE FROM stream WHERE id = ?", (stream["id"],))

    def put_away(self, conversation: str, away: bool) -> Row:
        """Out of the way, with all that was said kept. Saying something there brings it back, whether it's the owner or
        its lead, and so does news for its lead."""
        with self._change():
            talk = self._one("conversation", conversation)
            if talk["attempt"]:
                raise AeError("That's the conversation with a worker, and not with a lead.")
            if bool(talk["away"]) == away:
                return talk
            return self._put("conversation", conversation, away=_now() if away else None)

    def _live_stream(self, talk: Row) -> str | None:
        """The stream that a talk is a chat of. One of a stream that was dropped is a quick chat again, so it has none,
        and it becomes the chat of the next stream that's planned in it."""
        its = talk["stream"]
        return its if its and self._one("stream", its)["state"] != streams.DROPPED else None

    def _stream_for(self, talk: Row, ticket: str, epic: str | None) -> str | None:
        """The stream of new work: its ticket's. Without a ticket, such as designs for a thought, the talk's."""
        if not ticket:
            return self._live_stream(talk)
        if epic is not None:
            found = self._all("stream", "project = ? AND epic = ? AND state != ?", talk["project"], epic, streams.DROPPED)
            its = found[0]["id"] if found else None
            for one in self._all("stream_ticket", "project = ? AND ticket = ?", talk["project"], ticket):
                self._put_if_new("stream_ticket", one, stream=its)  # or a look would go by what was seen earlier
            return its
        its = self._all("stream_ticket", "project = ? AND ticket = ?", talk["project"], ticket)
        return its[0]["stream"] if its else None

    # A stream's plan, while it's made and after: `ae.rules.planning`. The yes to it is a decision.

    def plans(self, project: str) -> list[Row]:
        """All of a project's, the one that was changed last first."""
        with self._reading():
            return self._all("plan", "project = ?", project, order="rev DESC, rowid DESC")

    def plan(self, id: str) -> Row:
        with self._reading():
            return self._one("plan", id)

    def change_plan(
        self, conversation: str, given: Mapping[str, Any], *, plan: str = "", epic: str = "", another: bool = False,
        advice: Row | None = None, epics: Iterable[Mapping[str, Any]] | None = None,
    ) -> Row:
        """What the lead adds to a plan in this talk, or changes. The owner is asked once that takes their yes: what's
        agreed only by their own words, and a change to it only by their answer.

        Which plan it is: the one that's named, the one of the `epic` that's there already, or else the one that was changed
        in this talk last. With `another`, or if there's none, a new one.

        `epics` is what the tickets say, if the `epic` is no stream yet: it becomes one only if the plan is saved."""
        with self._change():
            talk = self._one("conversation", conversation)
            if talk["attempt"]:
                raise AeError("A plan is made in the conversation with the lead.")
            its = None if another else self.plan_in(conversation, plan, epic)
            if epics is not None:
                self.know_streams(talk["project"], epics, wanted=epic)
            stream = self.stream_of(talk["project"], epic) if epic else None
            if epic and not stream:
                raise AeError(f"There's no stream with the epic {epic}.", "It's an epic that's open. Look with `tickets`.")
            content = its["content"] if its else planning.new((stream or {}).get("outcome", ""), epic)
            given = dict(given)
            opened = {one["id"]: one["added"] for one in content["open"]}
            for name in ("agreed", "settled"):
                given[name] = [self._owners(conversation, one, opened.get(one.get("open"), "")) for one in given.get(name) or ()]
            had = {one["id"] for one in content["tickets"]}
            content, against = planning.change(content, given, conversation, _now())
            if its and "hours" not in given and self._answered_to(its)[0] and any(one["id"] not in had for one in content["tickets"]):
                raise AeError("They agreed to a rough time, and this adds a ticket.", "Say in `hours` how long all of it takes now.")
            if its:
                its = self._put_if_new("plan", its, content=content, conversation=conversation)
            else:
                its = self._add("plan", project=talk["project"], conversation=conversation, content=content,
                                stream=stream["id"] if stream else None, made=_now())
            # The chat that a new stream is planned in becomes its chat. One of a stream that was begun stays as it is.
            if its["stream"] and not self._live_stream(talk) and self._one("stream", its["stream"])["state"] == streams.PLANNED:
                self.tie(conversation, its["stream"])
            if against:
                self._ask_to_change(its, against, advice)
            self._ask_to_agree(its)
            return its

    def stream_talked_about(self, conversation: str) -> Row | None:
        """The stream that this is a chat of, if it's one's."""
        with self._reading():
            stream = self._live_stream(self._one("conversation", conversation))
            return self._one("stream", stream) if stream else None

    def plan_in(self, conversation: str, plan: str = "", epic: str = "") -> Row | None:
        """The one that `change_plan` would change in this talk."""
        with self._reading():
            talk = self._one("conversation", conversation)
            all = self.plans(talk["project"])
            if plan:
                found = [one for one in all if len(plan) >= 8 and one["id"].startswith(plan)]
                if len(found) != 1:
                    raise AeError(f"There's no plan {plan}.")
                return found[0]
            if epic:
                return next((one for one in all if one["content"]["epic"] == epic), None)
            # A dropped stream's plan is only changed by name, or a new one planned here would go into it.
            over = {one["id"] for one in self._streams(talk["project"]) if one["state"] == streams.DROPPED}
            mine = self._live_stream(talk)
            return (next((one for one in all if one["conversation"] == talk["id"] and one["stream"] not in over), None)
                    or next((one for one in all if mine and one["stream"] == mine), None))

    def _owners(self, conversation: str, given: Mapping[str, Any], since: str = "") -> Row:
        """What's given as agreed, once it's sure that the owner decided it. What settles an open point they wrote `since`
        it was one."""
        given = dict(given)
        if given.get("decision"):
            project = self._one("conversation", conversation)["project"]
            made = self._all("decision", "project = ?", project)
            found = [one for one in made if len(str(given["decision"])) >= 8 and one["id"].startswith(str(given["decision"]))]
            if (len(found) != 1 or found[0]["kind"] not in (decisions.QUESTION, decisions.SAID)
                    or decisions.standing(made)[found[0]["id"]] != decisions.COUNTS):
                raise AeError(f"{given['decision']} isn't a decision of the owner's that counts now.")
            words = found[0]["words"].strip()
            if not found[0]["choices"] and (not words or decisions.is_a_question(words, words)):
                raise AeError("The owner took none of the choices there, or asked something back. That decides nothing.",
                              "Answer them, and keep it open until they decide.")
            return {**given, "decision": found[0]["id"]}
        quote = str(given.get("quote") or "")
        said = decisions.really_said(quote, self._all(
            "entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND state = 'done' AND made >= ?", conversation, since,
            order="place"))
        if said is None:
            raise AeError("Only what the owner decided is agreed, and they didn't say that in this conversation, word for word.",
                          "Quote them exactly, give the id of the question they answered, or keep it open.")
        if decisions.is_a_question(quote, said["text"]):
            raise AeError("The owner asked that. A question of theirs decides nothing.", "Answer them, and keep it open until they decide.")
        return given

    def would_ask_to_change(self, plan: str, changes: list[Row]) -> list[Row]:
        """All that the owner would be asked about if these were wanted: those that they haven't answered too."""
        with self._reading():
            for one in self._open_about(self._one("plan", plan), decisions.QUESTION):
                changes = planning.merged(one["about"]["changes"], changes)
            return changes

    def _ask_to_change(self, plan: Row, changes: list[Row], advice: Row | None = None) -> None:
        """One question for all that would change what's agreed, also what was asked about before and isn't answered.

        `advice` is what another agent recommends, on the `changes` that it was told of. On others it says nothing."""
        for one in self._open_about(plan, decisions.QUESTION):
            changes = planning.merged(one["about"]["changes"], changes)
            self.withdraw(one["id"], "The lead asks about it together with more.")
        question, means, options = planning.change_asked(changes)
        about = {"plan": plan["id"], "changes": changes, "means": means}
        its = advice if advice and advice["changes"] == changes else {}
        self.ask(plan["conversation"], question, about={**about, **({"reason": its["reason"]} if its else {})},
                 options=options, pick=its.get("pick", ()), pick_why=its.get("why", ""))

    def _change_agreed(self, answered: Row) -> None:
        if answered["choices"] != [decisions.YES]:
            return
        plan = self._one("plan", answered["about"]["plan"])
        content = planning.apply(plan["content"], answered["about"]["changes"], answered["conversation"], _now())
        self._ask_to_agree(self._put_if_new("plan", plan, content=content))

    def _open_about(self, plan: Row, kind: str) -> list[Row]:
        return [one for one in self._all("decision", "project = ? AND kind = ? AND state = 'open'", plan["project"], kind)
                if one["about"].get("plan") == plan["id"]]

    def _answered_to(self, plan: Row) -> tuple[Row | None, Row | None]:
        """What the owner last agreed to, and what they last said not now to, if that was after it."""
        answered = self._all("decision", "project = ? AND kind = ? AND state = 'answered'", plan["project"], decisions.PLAN,
                             order="answered, rowid")
        yes = no = None
        for one in answered:
            if one["about"]["plan"] == plan["id"]:
                yes, no = (one, None) if one["choices"] == [decisions.YES] else (yes, one)
        return yes, no

    def _ask_to_agree(self, plan: Row) -> None:
        """So that the question that's open, if one, is about the plan as it is."""
        content, asked = plan["content"], self._open_about(plan, decisions.PLAN)
        yes, no = self._answered_to(plan)
        needed = not planning.why_not_ask(content) and planning.needs_yes(content, yes and yes["about"], no and no["about"])
        last = (asked[-1:] or [no or yes])[0]
        about = {**planning.asked_about(content, last and last["about"]), "plan": plan["id"]}
        stream = plan["stream"] and self._one("stream", plan["stream"])
        options = planning.agree_options(content, yes and yes["about"], bool(self._switched(plan["project"])),
                                         bool(stream) and stream["state"] == streams.PAUSED,
                                         bool(stream) and stream["state"] in (streams.UNDER_WAY, streams.PAUSED))
        same = needed and asked and all(asked[-1]["about"][name] == about[name] for name in about if name != "new") and [
            (one["label"], one["detail"]) for one in asked[-1]["options"]] == [(one["label"], one["detail"]) for one in options]
        if asked and not self._all("entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND made > ?",
                                   plan["conversation"], asked[-1]["asked"]):
            still = {one["id"] for name in planning.PARTS for one in about[name]}  # they haven't been back to see those
            about["new"] = [id for id in dict.fromkeys([*about["new"], *asked[-1]["about"]["new"]]) if id in still]
        for one in asked:
            if not same or one is not asked[-1]:
                self.withdraw(one["id"], "The plan changed since.")
        if not needed or same:
            return
        if stream and stream["status"] == going.IN_PROGRESS and stream["state"] == streams.PLANNED:
            about["elsewhere"] = True  # begun on another laptop, as far as its epic says
        start = next((words for words in ("Agree and start", "Start it as a new feature")
                      if options[0]["label"].startswith(words)), "Agree")
        self.ask(plan["conversation"], f"{start}: {content['outcome']}", kind=decisions.PLAN, about=about, options=options)

    def plan_made(self, id: str, *, epic: str = "", tickets: Mapping[str, str] | None = None, stream: str | None = None,
                  own: str = "") -> Row:
        """What ae has made of it, noted as soon as it's there, so that nothing is made twice."""
        with self._change():
            plan = self._one("plan", id)
            content = {**plan["content"], "epic": epic or plan["content"]["epic"]}
            content["tickets"] = [{**one, "ticket": tickets[one["id"]]} if one["id"] in (tickets or {}) else one
                                  for one in content["tickets"]]
            if own:  # one that ae added without asking
                content["own"] = list(dict.fromkeys([*content.get("own", ()), own]))
            return self._put_if_new("plan", plan, content=content, **({"stream": stream} if stream else {}))

    def ae_adds(self, plan: str) -> list[Row]:
        """The tickets of a stream under way that ae adds to it now, without asking. None while the owner is asked to change
        what's agreed, as they may be for that."""
        with self._reading():
            its = self._one("plan", plan)
            yes, no = self._answered_to(its)
            stream = its["stream"] and self._one("stream", its["stream"])
            if (not stream or stream["state"] not in (streams.UNDER_WAY, streams.PAUSED) or self._open_about(its, decisions.QUESTION)
                    or not yes or yes["outcome"].get("made", {}).get("state") != backlog.MADE):
                return []
            return planning.adds(its["content"], yes["about"], no and no["about"])

    def declined(self, plan: str) -> list[str]:
        """The titles of the tickets in a plan that the owner said not now to after their yes."""
        with self._reading():
            its = self._one("plan", plan)
            yes, no = self._answered_to(its)
            return [one["title"] for one in planning.declined(its["content"], yes and yes["about"], no and no["about"])]

    def record_decided(self, conversation: str, what: str, why: str, back: str, stream: str | None = None,
                       ticket: str = "", changed: str = "") -> Row:
        """Something that was added or decided without the owner, with what it takes to undo it. `ticket` is the one
        that was added by it, if one was."""
        with self._change():
            talk = self._one("conversation", conversation)
            return self._add("decided", project=talk["project"], stream=stream or self._live_stream(talk), what=what, why=why,
                             back=back, made=_now(), conversation=conversation, ticket=ticket or None, changed=changed)

    def decided(self, id: str) -> Row:
        with self._reading():
            return self._one("decided", id)

    def keep(self, decided: str) -> Row:
        """The owner kept what was decided without them. What they pressed first stands, this or Undo."""
        with self._change():
            row = self._one("decided", decided)
            return row if row["how"] else self._put("decided", decided, how="kept", undoing=None)

    def look_again(self, decided: str) -> Row:
        """The owner went back to one that they kept, to look at it again. Keeping did nothing but note it, so nothing is
        lost. One that was undone stays undone."""
        with self._change():
            row = self._one("decided", decided)
            return self._put("decided", decided, how=None) if row["how"] == "kept" else row

    def take_out(self, decided: str) -> None:
        """The first half of an Undo, before the ticket is dropped: it's noted that it's being undone, so that nothing can
        begin on the ticket from here on. Nothing is removed yet. If the ticket can't be dropped, Undo can be pressed
        again, or Keep, which leaves all as it was."""
        with self._change():
            row = self._one("decided", decided)
            tasks = self._all("task", "project = ?", row["project"])
            tickets = self._all("stream_ticket", "project = ?", row["project"])
            if not now_rules.can_undo(row, tasks, tickets):
                raise AeError("ae can't undo that now without the risk of losing work.", "Talk about it instead.")
            self._put("decided", decided, undoing=_now())

    def _being_undone(self, project: str, ticket: str) -> str:
        """Why nothing begins on this ticket, if an Undo of it hasn't finished."""
        found = self._all("decided", "project = ? AND ticket = ? AND how IS NULL AND undoing IS NOT NULL", project, ticket)
        return going.UNDOING if found else ""

    def undone(self, decided: str) -> Row:
        """The second half: the ticket is dropped, so no plan covers it any more, work on it that was only proposed is
        dropped, and it's undone. The lead is told, as a message of the owner's."""
        with self._change():
            row = self._one("decided", decided)
            if row["how"]:
                return row
            number, project = row["ticket"], row["project"]
            for plan in self.plans(project):
                content = plan["content"]
                gone = {one["id"] for one in content["tickets"] if one.get("ticket") == number}
                if gone:
                    left = {**content, "tickets": [one for one in content["tickets"] if one["id"] not in gone]}
                    if "own" in content:
                        left["own"] = [id for id in content["own"] if id not in gone]
                    self._put("plan", plan["id"], content=left)
            for task in self._all("task", "project = ? AND ticket = ?", project, number):
                if task["state"] == workflow.PROPOSED:
                    self.drop(task["id"], "You undid its being added to the stream.")
            for one in self._all("stream_ticket", "project = ? AND ticket = ?", project, number):
                self._put("stream_ticket", one["id"], status=streams.DROPPED)
            self.say(row["conversation"], f"I undid this: {row['what']}\nae has taken ticket {row['ticket']} out of the "
                     "plan and dropped it. Don't add it again unless I ask.", f"undo:{decided}")
            return self._put("decided", decided, how="undone", undoing=None)

    def start_agreed(self, task: str, again: bool = False) -> tuple[bool, str]:
        """Start a piece of work on the owner's yes to its stream's plan. Whether that was one for it, and if it was but
        something else stands in the way, what that is. With `again`, the work was approved before and is only briefed
        anew, so that yes started it already."""
        with self._change():
            work = self._work(task)
            covering = self._covering(work.task["project"], work.task["ticket"])
            if not covering:
                return False, ""
            yes, plan = covering  # the first that had it, so that what they stopped since stays stopped
            if yes["about"].get("flow") not in (None, work.task["flow"]):
                return False, ""  # "Start building" starts only its own flow's work, which waits if the plan changes
            said = {"entry": yes["id"], "words": yes["question"], "said": yes["answered"], "plan": plan}
            try:
                if not again:
                    self._still_counts(work.task["project"], work.task["ticket"], said, work.task["agreed"])
                agreed = work.task["agreed"]
                if self._on_start_building(agreed, said):
                    agreed = {name: value for name, value in agreed.items() if name != "design"}
                _refuse(workflow.OFF_HERE if not work.switch else rip.why_a_press(agreed, work.switch))
                _refuse(workflow.why_not_about(work, decisions.WORK))
            except AeError as error:
                return False, str(error)
            asked = next((one for one in work.decisions if one["kind"] == decisions.WORK and one["state"] == "open"
                          and one["about"] == workflow.about(work, decisions.WORK)), None) or self.ask_about(task, decisions.WORK)
            self._taken_for_yes(asked, [decisions.YES], said)
            return True, ""

    def free_tickets(self, plan: str) -> list[str]:
        """Those that the yes to this plan covers, and that have no work yet."""
        with self._reading():
            its = self._one("plan", plan)
            has = {task["ticket"] for task in self._all("task", "project = ?", its["project"])}
            tickets = [one["ticket"] for one in its["content"]["tickets"] if one.get("ticket") and one["ticket"] not in has]
            return [one for one in tickets if (self._covering(its["project"], one) or (None, ""))[1] == plan]

    def _covering(self, project: str, ticket: str) -> tuple[Row, str] | None:
        for plan in self.plans(project):
            # A pause only keeps it from beginning, so their yes still counts for it.
            if not plan["stream"] or self._one("stream", plan["stream"])["state"] not in (streams.UNDER_WAY, streams.PAUSED):
                continue
            made = [one for one in self._plan_yeses(plan) if one["outcome"].get("made", {}).get("state") == backlog.MADE]
            if made and planning.covers(made[-1]["about"], made[-1]["outcome"]["made"]["tickets"], plan["content"], ticket):
                # A feature's plan that was made again counts anew: what it has for a ticket was reviewed since.
                first = made[-1] if made[-1]["about"].get("flow") else next(
                    (one for one in made if ticket in one["outcome"]["made"]["tickets"].values()), made[-1])
                # Put into a build on Plan and backlog by a press since: that counts, also after work on it was stopped.
                first = next((one for one in reversed(made) if ticket in one["about"].get("anew", ())), first)
                return first, plan["id"]
        return None

    def _plan_yeses(self, plan: Row) -> list[Row]:
        return [one for one in self._all("decision", "project = ? AND kind = ? AND state = 'answered'", plan["project"],
                                         decisions.PLAN, order="answered, rowid")
                if one["about"]["plan"] == plan["id"] and one["choices"] == [decisions.YES]]

    def plan_yes(self, plan: str) -> Row | None:
        """The owner's last yes to this plan."""
        with self._reading():
            return next(reversed(self._plan_yeses(self._one("plan", plan))), None)

    def plan_wrote(self, plan: str) -> set[str]:
        """What ae can have written into the epic's text for this plan, also what's since been changed."""
        with self._reading():
            its = self._one("plan", plan)
            wrote = set()
            for one in self._plan_yeses(its):
                wrote |= {one["about"]["outcome"], *(each["what"] for each in one["about"]["agreed"])}
            for one in self._all("decision", "project = ? AND kind = ? AND state = 'answered'", its["project"], decisions.QUESTION):
                if (one["about"] or {}).get("plan") == plan and one["choices"] == [decisions.YES]:
                    wrote |= {each["was"] for each in one["about"]["changes"]}
            return wrote

    def make_again(self, decision: str) -> Row:
        """Once more what couldn't be made. Until the lead has heard how it went, the next start goes on with it."""
        with self._change():
            one = self._one("decision", decision)
            how = {**one["outcome"]["made"], "state": backlog.GOING, "why": ""}
            return self._put("decision", decision, told=None, outcome={**one["outcome"], "made": how})

    # Pieces of work. `ae.rules.workflow` decides what can be done, and nothing here does it anyway.

    def propose(
        self,
        conversation: str,
        *,
        ticket: str,
        title: str,
        agreed: Row,
        agents: Mapping[str, Mapping[str, str]],
        once: str = "",
        epic: str | None = None,
    ) -> Row:
        """A piece of work, with its stages. Nothing begins before the owner said yes: see `ask_about`.

        `agents` has the AI tool, model and effort of each role. `epic` is what the ticket is part of, for whoever just read it.
        """
        stages = workflow.plan(agents, workflow.BRANCH in agreed)
        _must_describe(ticket, title, agreed)
        with self._change():
            found = self._one("conversation", conversation)
            if found["attempt"]:
                raise AeError("Work is proposed in the conversation with the lead.")
            if agreed["repo"] not in self._switched(found["project"]):
                raise AeError(workflow.OFF_HERE)
            _refuse(self.why_not_apart(conversation, ticket, agreed))
            return self._new_task(found, ticket, title, agreed, stages, once, epic)

    def ask_for_designs(self, conversation: str, *, ticket: str, title: str, agreed: Row, agent: Mapping[str, str], once: str = "",
                        epic: str | None = None, pressed: bool = False) -> Row:
        """Designs to try, for a ticket or for only a thought. It takes no yes, as nothing is built. So its stages come
        from here alone, and none of them can merge.

        Their name is the title. A set of that name that's there, or being made, stays the only one. `pressed` is that the
        owner's press asks for them, so it isn't a lead going on by itself."""
        stages = workflow.design_plan(agent)
        _must_have_a_title(title)
        _refuse(len(title) > designs.LONGEST["name"] and f"Give the designs a name of up to {designs.LONGEST['name']} letters.")
        _refuse(title.strip().casefold() == designs.NONE and f"Designs can't be called {title.strip()}: that word says that something is for no designs.")
        _refuse(workflow.why_not_designed(agreed))
        with self._change():
            found = self._one("conversation", conversation)
            if found["attempt"]:
                raise AeError("Designs are asked for in the conversation with the lead.")
            before = self._said_once("task", once) or next((
                one for one in self._all("task", "conversation = ?", conversation)
                if one["title"] == title and workflow.is_design(one) and one["state"] != workflow.DROPPED), None)
            if before and (before["ticket"], before["title"], before["workflow"]) == (ticket, title, stages) and all(
                    before["agreed"].get(name) == value for name, value in agreed.items()):
                return before  # asked again, such as after a call that seemed to fail
            if before or self._all("design_set", "conversation = ? AND name = ?", conversation, title):
                raise AeError(f"There are designs called {title} already, and what's there never changes.", "To change them, use `change_designs`. For something else, give it another name.")
            _refuse(self._why_not_more(conversation, pressed))
            made = self._new_task(found, ticket, title, {**agreed, **self._unread(conversation)}, stages, once, epic)
            self._ask_anew(found["project"])
            return made

    def _unread(self, conversation: str) -> Row:
        """What the owner said that no lead has had yet as designs are begun. It can't have been for those."""
        said = [one["id"] for one in self._all("entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND state = 'waiting'", conversation)]
        said += [one["id"] for one in self._all("decision", "conversation = ? AND kind = ? AND state = 'answered' AND told IS NULL", conversation, decisions.QUESTION)]
        return {"unread": said} if said else {}

    def _owners_last_word(self, conversation: str) -> str:
        """When they last wrote something there, or answered what they were asked."""
        said = self._all("entry", "conversation = ? AND by = 'owner' AND kind = 'message'", conversation)
        answered = self._all("decision", "conversation = ? AND kind = ? AND state = 'answered'", conversation, decisions.QUESTION)
        return max([one["made"] for one in said] + [one["answered"] for one in answered], default="")

    def _new_task(self, found: Row, ticket: str, title: str, agreed: Row, stages: list[Row], once: str, epic: str | None = None) -> Row:
        """Inside a change. `found` is the conversation."""
        with self._change():
            conversation = found["id"]
            before = self._said_once("task", once)
            if before:
                same = (before["conversation"], before["ticket"]) == (conversation, ticket)
                if before["version"] == 1:  # it hasn't been changed since
                    same = same and (before["title"], before["agreed"], before["workflow"]) == (title, agreed, stages)
                if not same:
                    raise AeError("Another piece of work was proposed with that id.", "Try again.")
                return before
            flow = self._all("flow", "conversation = ?", conversation)  # made in a flow's chat, it's of that flow
            task = self._add(
                "task", project=found["project"], conversation=conversation, ticket=ticket, title=title,
                agreed=agreed, workflow=stages, version=1, state=workflow.PROPOSED, held="", why="",
                made=_now(), once=once or None, stream=self._stream_for(found, ticket, epic),
                flow=flow[0]["id"] if flow else None,
            )
            self._lay_out(task)
            return task

    def change(
        self,
        task: str,
        *,
        title: str | None = None,
        agreed: Row | None = None,
        agents: Mapping[str, Mapping[str, str]] | None = None,
    ) -> Row:
        """Propose it anew, for another yes. If what was agreed changes, every stage begins again."""
        with self._change():
            work = self._work(task)
            before = work.task
            _refuse(workflow.is_design(before) and workflow.DESIGNS_STAY)
            title = before["title"] if title is None else title
            agreed = before["agreed"] if agreed is None else agreed
            # So may another AI tool have been chosen.
            chosen = any("chosen" in one["plan"] for one in work.stages)
            there = not any(one["name"] == "build" for one in before["workflow"])  # also once it has begun
            stages_now = workflow.plan(workflow.agents_now(work), there) if chosen else before["workflow"]
            stages = stages_now if agents is None else workflow.plan(agents, there)
            _must_describe(before["ticket"], title, agreed)
            # The owner may have chosen another AI tool for some of it since. Only what's left can change.
            same = agents is None or all(
                workflow.agent_of(one, stages).items() <= one["plan"].items() for one in work.stages
                if one["plan"]["role"] != workflow.AE and one["state"] in (workflow.WAITING, workflow.GOING)
            )
            if same and (title, agreed, stages) == (before["title"], before["agreed"], stages_now):
                return before
            _refuse(self._why_not_this_version(before, agreed))
            _refuse(workflow.why_not_change(work))
            _refuse(before["base"] and agreed.get(workflow.BRANCH) != before["agreed"].get(workflow.BRANCH)
                    and "It has begun, so it can't go over to another branch or to newer commits. Propose that as other work, once this is over.")
            built = workflow.is_there({**before, "agreed": agreed})  # what's agreed anew once it has begun isn't
            if not workflow.same_work(agreed, before["agreed"]) and built == any(one["name"] == "build" for one in stages):
                stages = workflow.plan(agents or workflow.agents_now(work), built)
            if before["state"] == workflow.GOING and work.idea and agreed.get("design") == before["agreed"]["design"]:
                agreed = {**agreed, workflow.AS_OF: work.idea.happened}  # what came of it since changed nothing for this. The new yes is from now on
            if not before["base"]:
                _refuse(self.why_not_apart(before["conversation"], before["ticket"], agreed))
            was, now = before["agreed"].get("design"), agreed.get("design")
            drawn = [list(one) for one in before["agreed"].get(workflow.DRAWN, ())]
            if was and (not now or self._idea_of(now) != self._idea_of(was)) and list(self._idea_of(was)) not in drawn:
                drawn.append(list(self._idea_of(was)))  # so that ae still knows what this ticket is for
            agreed = {**agreed, workflow.DRAWN: drawn} if drawn else agreed
            version = before["version"] + 1
            after = self._put(
                "task", task, title=title, agreed=agreed, workflow=stages, version=version,
                state=workflow.PROPOSED, held="",
            )
            if not workflow.same_work(agreed, before["agreed"]):
                why = "What was agreed changed."
                for one in work.stages:
                    if one["state"] in (workflow.WAITING, workflow.GOING):
                        self._put("stage", one["id"], state=workflow.SKIPPED, why=why, ended=_now())
                still_open = [one for one in work.findings if one["state"] == workflow.OPEN]
                for one in (*still_open, *work.only_said):
                    self._put("finding", one["id"], state=workflow.LEFT, came=why)
                self._lay_out(after)
            else:
                back = workflow.comes_back(work, agreed)
                for one in work.stages:
                    if one["id"] in back:
                        self._put("stage", one["id"], state=workflow.WAITING, why="", sha=None, ended=None)
                    plan, over = one["plan"], one["state"] in (workflow.DONE, workflow.SKIPPED) and one["id"] not in back
                    tried = [each["number"] for each in work.attempts if each["stage"] == one["id"]]
                    self._put(
                        "stage", one["id"], version=version, tried_from=max(tried, default=0),
                        plan=plan if over or agents is None else {**plan, **workflow.agent_of(one, stages)},
                    )
            self._close_questions(task)
            return after

    def swap(self, task: str, decision: str) -> None:
        """Another AI tool, as the owner chose on that question. It's their yes to that, and to nothing else."""
        with self._change():
            work, asked = self._work(task), self._one("decision", decision)
            _refuse(asked["task"] != task and "That's about other work.")
            _refuse(workflow.why_not_swap(work, asked))
            for stage, plan in workflow.swapped(work, asked).items():
                tried = [one["number"] for one in work.attempts if one["stage"] == stage]
                self._put("stage", stage, plan=plan, tried_from=max(tried, default=0))
            self._put("task", task, held="")

    def ask_about(
        self, task: str, kind: str, pick: Sequence[str] = (), pick_why: str = "", ways: Sequence[Row] = (),
        also: str = "",
    ) -> Row:
        """Ask the owner to approve the work, to skip its next stage or to merge it.

        What exactly they're asked about comes from the records, and their yes is only for that.
        `ways` are the AI tools that could go on with work that waits: see `workflow.options`. `also` is
        something that the owner should know with it.
        """
        with self._change():
            work = self._work(task)
            _refuse(workflow.why_not_ask(work, kind))
            if kind == decisions.WORK and workflow.is_asked_anew(work):
                self._put("task", task, agreed={**work.task["agreed"], workflow.AS_OF: work.idea.happened})
                work = self._work(task)
            asked = self.ask(
                work.task["conversation"], f"{workflow.question(work, kind)} {also}".strip(), kind=kind, task=task,
                about=workflow.about(work, kind), options=workflow.options(work, kind, ways), pick=pick,
                pick_why=pick_why,
            )
            before = [one for one in work.decisions if one["kind"] == decisions.WORK]
            if kind == decisions.WORK and before and before[-1]["outcome"].get("together") and _same_but_who(before[-1], asked):
                asked = self.outcome(asked["id"], "together", before[-1]["outcome"]["together"])
            if kind in decisions.AES_OWN and going.is_news(work, kind):
                self._is_news(work.task, kind, asked["id"])
            return asked

    def placed(self, task: str, worktree: str, branch: str, base: str, folder: str = "", there: Row | None = None) -> Row:
        """Where it's done, and the commit it began from. That's settled once. `folder` is where in there a designer's
        files go. `there` is what ae saw there, if that's more than what's on main: its `sha`, and the `secrets` in it. It's in the
        same change, or a reviewer could begin on nothing."""
        with self._change():
            work = self._work(task)
            place: Row = {"worktree": worktree, "branch": branch, "base": base}
            if folder:
                place["agreed"] = {**work.task["agreed"], "folder": folder}
            if work.task["base"]:
                if any(work.task[name] != value for name, value in place.items()):
                    raise AeError("That work has a worktree already.")
                return work.task
            _refuse(workflow.why_not_place(work))
            if not workflow.is_commit(base) or not worktree or not branch:
                raise AeError("Say where the work is, and give the whole id of the commit it begins from.")
            placed = self._put("task", task, **place)
            if there:
                self._see(task, workflow.LOOK, there["sha"], True, {"why": "", "secrets": there["secrets"]}, None)
            return placed

    def review_by(self, task: str, stage: str, plan: Mapping[str, Any]) -> None:
        """Who does this review now, by the owner's order of reviewers and who is out of usage."""
        with self._change():
            if self._one("stage", stage)["task"] == task:
                self._put("stage", stage, plan=dict(plan))

    def start(self, task: str, sha: str, carry_on: str | None = None, ours: Row | None = None, told: str = "") -> Row:
        """An attempt at the next stage, from the commit that's there. Say so here before it begins.

        For the last stage that's the merge. An agent's attempt has a conversation of its own.
        `carry_on` is an earlier attempt, whose conversation with the AI tool this one goes on with.
        `ours` is what ae has to say of a merge that goes by itself. Then it's kept as that, and never as a yes of theirs to this.
        `told` is `workflow.code_of` what the agent is about to be told. If that isn't what's agreed any more, nobody begins.
        """
        with self._change():
            work = self._work(task)
            if told and told != workflow.code_of(work.task):
                raise AeError(workflow.CHANGED_JUST_NOW)
            _refuse(workflow.why_not_start(work, sha, carry_on))
            _refuse(self.why_paused(task))  # it may have been pressed just now
            stage, plan = work.stage, work.stage["plan"]
            before = [self._one("attempt", carry_on)["sessions"][-1]] if carry_on else []
            now, said = _now(), {}
            if plan["role"] == workflow.AE and ours is not None and workflow.goes_by_itself(work):
                said = {**ours, "by_itself": True}
            attempt = self._add(
                "attempt", task=task, stage=stage["id"], number=len(work.tried) + 1, role=plan["role"],
                tool=plan["tool"], model=plan["model"], effort=plan["effort"], sha=sha,
                state=workflow.GOING, how="", why="", said=said, sessions=before, began=now,
            )
            if plan["role"] != workflow.AE:
                self._add(
                    "conversation", project=work.task["project"], title=stage["name"], made=now,
                    attempt=attempt["id"],
                )
            self._put("stage", stage["id"], state=workflow.GOING, began=stage["began"] or now)
            self._put("task", task, state=workflow.GOING)
            self._close_questions(task)
            return attempt

    def talk_of(self, attempt: str) -> Row:
        """The conversation with the agent of an attempt."""
        with self._reading():
            found = self._all("conversation", "attempt = ?", attempt)
            if not found:
                raise AeError("No agent did that.")
            return found[0]

    def ended(self, attempt: str, state: str, how: str = "", why: str = "", said: Any = None) -> Row:
        """An agent stopped, or the merge did. The first time counts: what comes later changes nothing.

        `said` is what the agent says it did. It's for people to read, and finishes no stage. If the
        owner said something that it never heard, it isn't finished either.
        """
        if state not in workflow.ENDS:
            raise AeError(f"An attempt doesn't end as {state!r}.")
        with self._change():
            found = self._one("attempt", attempt)
            if found["state"] != workflow.GOING:
                return found
            if (state == workflow.FINISHED or how == workflow.UNFINISHED) and self._not_heard(attempt):
                state, how = workflow.STOPPED, workflow.TOLD_MORE
                why = "You said something that it hadn't heard yet."
            return self._put("attempt", attempt, state=state, how=how, why=why, said=said or found["said"], ended=_now())

    def declared(self, attempt: str, answers: Mapping[str, Any]) -> Row:
        """What a fix's reviewer says that it touches and changes, or what a builder or reviewer says of needing a screen,
        as soon as it's said, however the attempt ends. It only ever holds things back: see `fixing.why_asks` and
        `screen_needed`, whose words come as `summary`."""
        with self._change():
            answers = dict(answers)
            summary = answers.pop("summary", "")
            said = self._one("attempt", attempt)["said"] or {}
            kept = self._put("attempt", attempt, said={**said, **answers})
            task = answers.get("needs_screen") and self._one("task", kept["task"])
            if task and task["flow"]:
                self.screen_needed(task["flow"], kept["role"], summary, task["ticket"])
            return kept

    def saw(
        self, task: str, kind: str, sha: str, passed: bool, data: Row | None = None,
        attempt: str | None = None,
    ) -> Row:
        """What ae saw itself, for this commit. Never pass on what an agent says about that.

        `attempt` is the last one at this stage, or None before the first. If there has been another
        since, this comes too late.

        A look says what's there now. So look and say so in one go, and never send an old one again.
        """
        if passed and kind in (workflow.REVIEW, workflow.ANSWERS):
            raise AeError("Those are kept with what they say.")
        with self._change():
            return self._see(task, kind, sha, passed, data or {}, attempt)

    def reviewed(self, attempt: str, sha: str, findings: Sequence[Row], ready: bool) -> Row:
        """What a reviewer found, once ae could read it."""
        harm = any(one.get("harm") for one in findings)
        ready = ready and not harm
        found = [
            {"weight": workflow.MUST if one.get("harm") else one.get("weight"), **{name: one.get(name) or "" for name in ("place", "text", "fix")},
             **({"harm": True} if one.get("harm") else {})}
            for one in findings
        ]
        _refuse(workflow.why_not_found(found, ready))
        with self._change():
            seen, again = self._answer_of(attempt, workflow.REVIEW, sha, {"ready": ready, "findings": found})
            if not again:
                for number, one in enumerate(found, 1):
                    self._add(
                        "finding", task=seen["task"], stage=seen["stage"], attempt=attempt, number=number,
                        state=workflow.OPEN, came="", **{name: said for name, said in one.items() if name != "harm"},
                    )
            return seen

    def settled(self, attempt: str, outcomes: Mapping[str, Row]) -> Row:
        """What a builder says came of each finding: fixed, or left as it is and why."""
        with self._change():
            work = self._work(self._one("attempt", attempt)["task"])
            seen, again = self._answer_of(attempt, workflow.ANSWERS, work.sha or "", {"outcomes": dict(outcomes)})
            if not again:
                _refuse(workflow.why_not_settle(work, outcomes))
                for id, one in outcomes.items():
                    self._put(
                        "finding", id, state=one["state"], came=one.get("came") or "", settled_by=attempt
                    )
            return seen

    def took_designs(self, attempt: str, made: str) -> Row:
        """That ae took a designer's designs, as this set. They're in the talk by then."""
        with self._change():
            work = self._work(self._one("attempt", attempt)["task"])
            if self._one("design_set", made)["task"] != work.task["id"]:
                raise AeError("Those are the designs of other work.")
            return self._answer_of(attempt, workflow.ANSWERS, work.sha or "", {"designs": made})[0]

    def tick(self, attempt: str, number: int, state: str, came: str = "") -> Row:
        """What a builder says of one finding while it's at work, by the number it was given. The finding stays as it
        is: only what it reports at the end settles it. With `open` it takes back what it said."""
        with self._change():
            work = self._work(self._one("attempt", attempt)["task"])
            asked = work.to_answer
            _refuse(workflow.why_not_tick(work, attempt, number, state, came))
            one, said = asked[number - 1], None if state == workflow.OPEN else {"state": state, "came": came, "attempt": attempt}
            return one if one["ticked"] == said else self._put("finding", one["id"], ticked=said)

    def finish(self, task: str, stage: str, sha: str) -> Row:
        """The stage is over, if ae saw everything it has to show for this commit."""
        with self._change():
            work = self._work(task)
            for one in work.stages:
                if (one["name"], one["state"], one["sha"]) == (stage, workflow.DONE, sha):
                    return one  # said again
            _refuse(workflow.why_not_finish(work, stage, sha))
            done = self._put("stage", work.stage["id"], state=workflow.DONE, sha=sha, ended=_now())
            if done["id"] == work.stages[-1]["id"]:
                self._put("task", task, state=workflow.DONE, held="", ended=_now())
                self._is_news(work.task, going.DESIGNED if workflow.is_design(work.task) else going.MERGED)
            self._close_questions(task)
            return done

    def skip(self, task: str, stage: str) -> Row:
        """Only a fix with nothing to fix, a second review that isn't needed then, or what the owner said yes to."""
        with self._change():
            work = self._work(task)
            _refuse(workflow.why_not_skip(work, stage))
            why = workflow.why_skipped(work)
            asked = None if why else self._last_asked(work, decisions.SKIP)
            for one in work.only_said:
                self._put("finding", one["id"], state=workflow.OPEN, came="", settled_by=None)
            skipped = self._put(
                "stage", work.stage["id"], state=workflow.SKIPPED, sha=work.sha, ended=_now(), skipped_by=asked,
                why=why or "You said that it can be skipped.",
            )
            self._close_questions(task)
            return skipped

    def another_round(self, task: str) -> list[Row]:
        """What comes before the merge now: as the owner chose when asked, a repair as main moved on, or
        one more look at the last changes before it merges by itself."""
        with self._change():
            work = self._work(task)
            by_itself = not (workflow.why_not_repair(work) and workflow.why_not_look(work))
            _refuse("" if by_itself else workflow.why_not_round(work))
            asked, last = None if by_itself else self._last_asked(work, decisions.MERGE), work.stages[-1]
            new = workflow.another_round(work)
            self._put("stage", last["id"], place=last["place"] + len(new))
            return [
                self._add_stage(work.task, plan, place, added_by=asked)
                for place, plan in enumerate(new, last["place"])
            ]

    def hold(self, task: str, why: str) -> Row:
        """Nothing new starts until `carry_on`. An agent that's at work has to be stopped as well."""
        if not why.strip():
            raise AeError("Say why it's held.")
        with self._change():
            work = self._work(task)
            _refuse_if_over(work)
            held = self._put("task", task, held=why)
            asked = [one for one in work.decisions if one["kind"] == decisions.WORK]
            if asked:  # when, as what the owner wrote before that can't start it again: see `rip.why_not_again`
                self.outcome(asked[-1]["id"], "stopped", _now())
            self._close_questions(task)
            return held

    def carry_on(self, task: str) -> Row:
        """The owner lets it go on, also a stage that failed too often. Never for an agent."""
        with self._change():
            work = self._work(task)
            _refuse_if_over(work)
            if work.last:
                self._put("stage", work.stage["id"], tried_from=work.last["number"])
            on = self._put("task", task, held="") if work.task["held"] else work.task
            self._close_questions(task)
            return on

    def pause(self, task: str) -> Row:
        """Nothing new begins in it until `resume`. What's at work finishes, and why it's held stays."""
        with self._change():
            work = self._work(task)
            _refuse_if_over(work)
            return work.task if work.task["paused"] else self._put("task", task, paused=_now())

    def resume(self, task: str) -> Row:
        """The owner's Continue for this piece of work. A pause of its stream stays."""
        with self._change():
            return self._put_if_new("task", self._one("task", task), paused=None)

    def stop_all(self, stop: bool = True) -> None:
        """All work, until it's called with False. Each pause of a piece of work or of a stream stays as it is."""
        with self._change():
            if stop:
                self.call_off("", oneline.STOPPED)
                done = self._db.execute("INSERT OR IGNORE INTO stopped VALUES (1, ?)", (_now(),))
            else:
                done = self._db.execute("DELETE FROM stopped")
            self._touched |= done.rowcount > 0  # so that `changes` says it, to every page that's open

    def all_stopped(self) -> bool:
        with self._reading():
            return self._db.execute("SELECT 1 FROM stopped").fetchone() is not None

    def why_paused(self, task: str) -> str:
        """What a page says of work that's paused, by itself or with its stream. Empty if it isn't."""
        with self._reading():
            its = self._one("task", task)
            if self.all_stopped():
                return going.ALL_STOPPED
            if its["paused"]:
                return going.PAUSED
            if self._being_undone(its["project"], its["ticket"]):
                return going.UNDOING
            # What has begun finishes on the old design.
            if its["state"] == workflow.PROPOSED and not its["base"] and self._awaits_design(its["project"], its["ticket"]):
                return going.REDESIGN
            return going.STREAM_PAUSED if its["stream"] and self._one("stream", its["stream"])["state"] == streams.PAUSED else ""

    def drop(self, task: str, why: str) -> Row:
        """It won't be done. Its records and its worktree stay."""
        with self._change():
            before = self._one("task", task)
            dropped = self._drop(task, why)
            if workflow.is_design(before) and before["state"] != workflow.DROPPED:
                self._note_dropped(dropped)
            return dropped

    def _drop(self, task: str, why: str) -> Row:
        with self._change():
            work = self._work(task)
            if work.task["state"] == workflow.DROPPED:
                return work.task
            _refuse(workflow.why_not_drop(work))
            dropped = self._put("task", task, state=workflow.DROPPED, why=why, held="", ended=_now())
            self._close_questions(task)
            return dropped

    def work(self, task: str) -> workflow.Work:
        """All that's on record of a piece of work. `workflow.next_step` says what comes next."""
        with self._reading():
            return self._work(task)

    def news(self, conversation: str) -> list[Row]:
        """What happened with the work that its lead doesn't know yet, in order. Only what's still so: a question
        that's closed or answered by now is none any more. An agent can ask several at once, and waits for all."""
        with self._reading():
            return [one for one in self._all(
                "news", "told IS NULL AND conversation = ? AND (decision IS NULL OR decision IN "
                "(SELECT one.id FROM decision one JOIN decision still ON still.id = one.id "
                "OR (still.session = one.session AND still.ask = one.ask) WHERE still.state = 'open'))", conversation)
                if one["what"] != going.UNSAID or self._work(one["task"]).drawn]

    def heard_news(self, id: str) -> None:
        with self._change():
            self._put("news", id, told=_now())

    def attempt(self, id: str) -> Row:
        with self._reading():
            return self._one("attempt", id)

    def tasks(self, project: str | None = None) -> list[Row]:
        """A project's, or everyone's."""
        with self._reading():
            return self._all("task", "project = ?", project) if project else self._all("task")

    def after(self, task: str, *, tidied: str | None = None, ticket_is: str | None = None) -> Row:
        """What ae did around the work itself, so that it isn't done again."""
        done = {name: value for name, value in (("tidied", tidied), ("ticket_is", ticket_is)) if value is not None}
        with self._change():
            its = self._one("task", task)
            for one in self._all("stream_ticket", "project = ? AND ticket = ?", its["project"], its["ticket"]) if ticket_is else ():
                self._put_if_new("stream_ticket", one, status=ticket_is)
            return self._put("task", task, **done)

    def wait(self, task: str, turn: Mapping[str, str] | None) -> None:
        """What it waits for besides the owner, for whoever wants to know. None if it needn't wait. What ae
        does never goes by this."""
        with self._change():
            if self._one("task", task)["turn"] != turn:
                self._put("task", task, turn=turn)

    def last_pass(self, project: str, kind: str, command: str) -> Row | None:
        """The last time that this command passed, for any of the project's work. One that failed may have
        ended at once, so it doesn't tell how long it takes."""
        with self._reading():
            return next(iter(self._all(
                "evidence", "kind = ? AND passed AND json_extract(data, '$.command') = ? "
                "AND task IN (SELECT id FROM task WHERE project = ?)", kind, command, project,
                order="made DESC, rowid DESC LIMIT 1",
            )), None)

    def talks(self, task: str) -> list[Row]:
        """The conversations with its agents, in the order they began."""
        with self._reading():
            self._one("task", task)
            return self._all("conversation", "attempt IN (SELECT id FROM attempt WHERE task = ?)", task)

    def has_worked(self, attempt: str) -> bool:
        """Whether its agent has said or done anything, so that there's something to go on with."""
        with self._reading():
            return bool(self._all(
                "entry", "by = 'worker' AND conversation = (SELECT id FROM conversation WHERE attempt = ?)", attempt,
                order="rowid LIMIT 1",
            ))

    # How long things take, if they have no record of their own. The work never depends on it: what can't be
    # saved here is left out, and ae says so once. `ae.service.times` reads it.

    def begins(
        self, kind: str, what: str = "", *, project: str | None = None, task: str | None = None,
        session: str | None = None, began: str = "",
    ) -> str:
        """It begins now, or began then. Gives what to end it by."""
        id = uuid.uuid4().hex
        self._time(
            "INSERT INTO span (id, kind, what, project, task, stage, session, began, how) VALUES (?, ?, ?, "
            "COALESCE(?, (SELECT project FROM task WHERE id = ?)), ?, "
            "(SELECT id FROM stage WHERE task = ? AND state = 'going' ORDER BY rowid DESC LIMIT 1), ?, ?, 'going')",
            id, kind, what, project, task, task, task, session, began or _now(),
        )
        return id

    def over(self, span: str, how: str) -> None:
        """The first time counts."""
        self._time("UPDATE span SET ended = ?, how = ? WHERE id = ? AND how = 'going'", _now(), how, span)

    def took(self, task: str, kinds: Sequence[str]) -> list[Row]:
        """How long these parts of one piece of work took, or have taken so far, in the order they began."""
        with self._reading():
            return [dict(one) for one in self._db.execute(
                "SELECT kind, began, ended, how, round((julianday(COALESCE(ended, ?)) - julianday(began)) * 86400, 1) AS seconds "
                f"FROM span WHERE task = ? AND kind IN ({', '.join('?' * len(kinds))}) ORDER BY rowid", (_now(), task, *kinds))]

    def last_times(self, task: str) -> dict[str, int]:
        """How many seconds each stage took the last time that one of the project's other work was through it, by
        its name: what its agents were at it, or for a merge what ae was."""
        with self._reading():
            return {one["name"]: round(one["seconds"]) for one in self._db.execute(
                "SELECT stage.name AS name, SUM((julianday(attempt.ended) - julianday(attempt.began)) * 86400) AS seconds "
                "FROM stage JOIN task ON task.id = stage.task JOIN attempt ON attempt.stage = stage.id "
                "WHERE task.project = (SELECT project FROM task WHERE id = ?) AND task.id != ? "
                "AND stage.state = 'done' AND attempt.ended IS NOT NULL "
                "GROUP BY stage.id ORDER BY stage.ended, stage.rowid", (task, task))}

    def _keep_turn(self, session: str, event: Mapping[str, Any]) -> None:
        kind = event.get("kind")
        if kind == "turn_began":
            self._time(f"UPDATE span SET how = 'lost' WHERE {TURN}", session)  # one whose end couldn't be saved
            self.begins("turn", session=session)
        elif kind == "used":
            self._time(f"UPDATE span SET used = ? WHERE {TURN}", _json(_used(event)), session)
        elif kind in ("turn_ended", "ended"):
            how = event.get("how") or "failed" if kind == "turn_ended" else "stopped"
            self._time(f"UPDATE span SET ended = ?, how = ? WHERE {TURN}", _now(), how, session)

    def _time(self, statement: str, *values: Any) -> None:
        """In a change of its own, not the work's. SQLite can drop all of a change, such as with a full disk."""
        try:
            with self._change():
                self._db.execute(statement, values)
        except (AeError, sqlite3.Error) as error:
            if not self._closed:
                self.cannot_time(error)

    def cannot_time(self, error: Exception) -> None:
        """The work goes on. It's said once, in the window that ae runs in."""
        if not self._cannot_time:
            self._cannot_time = True
            with suppress(Exception):  # that window may be gone
                print(f"ae can't keep how long things take. The work goes on without. {error}", file=sys.stderr)

    # For a page.

    def state(self) -> dict[str, Any]:
        """All but what was said, and only the open decisions. For more of a piece of work: `work`."""
        with self._reading():
            return {
                "rev": self._rev,
                "projects": self._all("project"),
                "conversations": self._all("conversation", A_LEADS["conversation"]),
                "sessions": self._all("session", A_LEADS["session"]),
                "decisions": self._all("decision", "state = 'open'"),
                "design_sets": self._all("design_set"),
                # Where work can be built, and how it's got ready and checked there.
                "switches": [yes for one in self._all("project") for yes in self._switched(one["id"]).values()],
                "opened": [yes for one in self._all("project") for yes in self._opened(one["id"]).values()],
                # And for a project where it's off now, how it was last set up.
                "was_on": [last for one in self._all("project") if (last := self._was_on(one["id"]))],
                "tasks": self._all("task"),
                "streams": self._all("stream", order="place, rowid"),
                "stream_tickets": self._all("stream_ticket"),
                "plans": self._all("plan"),
                "held_starts": self._all("held_start"),
                # Of work that isn't over, so that a page knows whose question it is.
                "attempts": self._all("attempt", UNDER_WAY),
                "worker_conversations": self._all(
                    "conversation", f"attempt IN (SELECT id FROM attempt WHERE {UNDER_WAY})"),
                "worker_sessions": self._all("session", "+conversation IN (SELECT id FROM conversation WHERE "
                                             f"attempt IN (SELECT id FROM attempt WHERE {UNDER_WAY}))"),
            }

    def records_of_now(self) -> dict[str, Any]:
        """What `ae.rules.now` goes by, all from one moment: `state`, and how far each piece of work is."""
        with self._reading():
            stages = self._db.execute(
                "SELECT task, version, place, name, state, "
                "round((julianday(ended) - julianday(began)) * 86400, 1) AS seconds FROM stage")
            state = self.state()
            approved = {one["task"] for one in self._db.execute(
                "SELECT task FROM decision WHERE kind = ? AND state = 'answered'", (decisions.WORK,))}
            return {
                **state, "at": _now(), "since": self.here(), "stages": [dict(one) for one in stages],
                "latest": self._latest_steps(),
                # Seconds that agents have been at each piece of work, all their tries together. The time between two
                # tries doesn't count, and a wait for the owner's answer inside one does.
                "worked": dict(self._db.execute(
                    "SELECT task, CAST(round(sum(max(0, julianday(coalesce(ended, 'now')) - julianday(began))) * 86400) "
                    "AS INTEGER) FROM attempt GROUP BY task").fetchall()),
                "no_pictures": looking.never(),
                "decided": self._all("decided"), "stopped": self.all_stopped(), "builds": self._build_streams(),
                "pressed": self.pressed_answers(), "settled": self._settled(),
                # The answers that an open question would change.
                "replaced": {one["id"]: one for asked in state["decisions"] if asked["replaces"]
                             for one in self._all("decision", "id = ?", asked["replaces"])},
                "flows": [{**self._with_steps(one), "readings": self._all("reading", "flow = ?", one["id"]),
                           "drawn": self._drawn_for_flow(one), "shoot": self._last_shoot(one),
                           "spots": self._spots_of(one) if one["kind"] == "walk" else None} for one in self._all("flow")],
                "fixes": self._fixes_shown(),
                # When the limit is over that each piece of work's agent met last, where its tool said.
                "limits": {one["task"]: one["until"] for one in self._db.execute(
                    "SELECT attempt.task, json_extract(entry.data, '$.until') AS until FROM entry "
                    "JOIN conversation ON entry.conversation = conversation.id JOIN attempt ON conversation.attempt = attempt.id "
                    "WHERE entry.kind = 'note' AND json_extract(entry.data, '$.how') = 'limit' ORDER BY entry.rowid")},
                # The builder's latest chat of each piece of work, also of work that's over.
                "built": {one["task"]: one["id"] for one in self._db.execute(
                    "SELECT attempt.task, conversation.id FROM conversation JOIN attempt ON conversation.attempt = attempt.id "
                    "WHERE attempt.role = 'builder' ORDER BY attempt.rowid, conversation.rowid")},
                # Also of approved work that hasn't begun, or can't: it still counts as proposed, and Now has a row for it.
                "works": {one["id"]: self._work(one["id"]) for one in state["tasks"]
                          if one["state"] == workflow.GOING or (one["state"] == workflow.PROPOSED and (
                              one["held"] or one["paused"] or one["flow"] or one["id"] in approved))},
            }

    def _build_streams(self) -> list[str]:
        """The streams that run a build of Plan and backlog: those of the plans that "Start building" made there."""
        return [one["stream"] for one in self._db.execute(
            "SELECT DISTINCT plan.stream FROM plan JOIN decision ON json_extract(decision.about, '$.plan') = plan.id "
            "WHERE json_extract(decision.about, '$.build') IS NOT NULL AND plan.stream IS NOT NULL")]

    def _latest_steps(self) -> dict[str, Row]:
        """For each piece of work with an agent at it: the last thing that agent did or said."""
        found = self._db.execute(
            "SELECT attempt.task, entry.kind, entry.text, entry.data, entry.state FROM attempt "
            "JOIN conversation ON conversation.attempt = attempt.id "
            "JOIN entry ON entry.conversation = conversation.id "
            "WHERE attempt.state = ? AND entry.kind IN ('activity', 'message') AND entry.by != 'owner' "
            "ORDER BY attempt.rowid, conversation.rowid, entry.place", (workflow.GOING,))
        latest = {}
        for one in found:
            data = json.loads(one["data"])
            latest[one["task"]] = {"kind": one["kind"], "text": one["text"], "state": one["state"],
                                   "what": data.get("what") or "", "tests": bool(data.get("tests"))}
        return latest

    def _fixes_shown(self) -> dict[str, Row]:
        """Bug flow -> what its page says of its fix."""
        found = {}
        for flow in self._all("flow", "kind = 'bug'"):
            if task := self._fix_of(flow["id"]):
                # A merged fix that the owner opened again is history: another is to be made.
                if task["state"] == workflow.DONE and flow["at"] in ("investigate", "fix") and (
                        task["agreed"].get(fixing.BRIEFED, 0) != self._went_back(flow)):
                    continue
                work = self._work(task["id"])
                found[flow["id"]] = fixing.shown(work)
                if work.task["agreed"].get("lands") == "github" and work.task["state"] != workflow.DONE:
                    found[flow["id"]]["pull_request"] = f"{work.task['title']}\n\n{going.pull_request(work)}"
        return found

    @property
    def closed(self) -> bool:
        return self._closed

    def here(self) -> str:
        """Up to when the owner has seen what was done. Empty if they never were on Now."""
        with self._reading():
            found = self._db.execute("SELECT seen FROM here").fetchone()
            return found[0] if found else ""

    def was_here(self, at: str) -> str:
        """The owner saw what there was up to then, the `at` of what Now showed them. It never goes back."""
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z", at):
            raise AeError("That's no time that ae gave.")
        with self._change():
            seen = max(self.here(), min(at, _now()))
            self._db.execute("INSERT OR REPLACE INTO here VALUES (1, ?)", (seen,))
            return seen

    def conversation(self, id: str, before: int | None = None, most: int = 100) -> dict[str, Any]:
        """Its last entries, or the last ones before a place, and the decisions among them.

        There's no `rev` to go on from, as other things may have changed too: that's `state`'s.
        A worker's also comes with whose it is, as `state` leaves that out once the work is over.
        """
        most = max(1, min(most, MOST))
        with self._reading():
            talk = self._one("conversation", id)
            whose = {}
            if talk["attempt"]:
                attempt = self._one("attempt", talk["attempt"])
                whose = {"of": {"conversations": [talk], "attempts": [attempt], "tasks": [self._one("task", attempt["task"])]}}
            found = self._all(
                "entry", "conversation = ? AND place < ?", id,
                2**62 if before is None else before, order=f"place DESC LIMIT {most + 1}",
            )
            entries = found[:most][::-1]
            return {
                **whose,
                "entries": entries,
                "decisions": [
                    self._one("decision", one["decision"]) for one in entries if one["decision"]
                ],
                "more": len(found) > most,
                "earlier": self._db.execute(
                    "SELECT COUNT(*) FROM entry WHERE conversation = ? AND kind = 'message' AND place < ?",
                    (id, entries[0]["place"] if entries else 0),
                ).fetchone()[0],
            }

    def changes(self, after: int, wait: float = 0) -> dict[str, Any]:
        """Whatever changed after that `rev`, each once and as it is now.

        If nothing did, it waits up to `wait` seconds for something. What's said to and by a worker is
        in lists of its own.
        """
        end = time.monotonic() + wait
        with self._changed:
            if after > self._rev:
                raise AeError("That's from another start of ae.", "Load the page again.")
            while not self._closed and self._rev == after and time.monotonic() < end:
                self._changed.wait(end - time.monotonic())
            if self._closed or self._rev == after:
                return {"rev": after, **{name: [] for name in (*LISTS, *WORKERS)}}
            return {
                "rev": self._rev,
                **{name: self._changed_since(after, name) for name in LISTS},
                **{worker: self._changed_since(after, name, False) for worker, name in WORKERS.items()},
            }

    def _changed_since(self, after: int, name: str, leads: bool = True) -> list[Row]:
        table = LISTS[name]
        whose = A_LEADS.get(table, "1")
        # Each `+` keeps SQLite from going through all there is, when only a little has changed.
        return self._all(
            table, f"rev > ? AND {'' if leads else 'NOT '}({whose})", after, order="+rowid"
        )

    # Inside a change.

    def _is_news(self, task: Row, what: str, decision: str | None = None) -> None:
        """For the lead, in the same go as what happened. So it's never told twice, or not at all. A chat that was put
        away is brought back, or what the lead then says would be out of sight."""
        self._add("news", conversation=task["conversation"], task=task["id"], what=what, decision=decision, made=_now())
        self._put_if_new("conversation", self._one("conversation", task["conversation"]), away=None)

    @contextmanager
    def _reading(self) -> Iterator[None]:
        with self._changed:
            if self._closed:
                raise AeError("ae is stopping.")
            yield

    @contextmanager
    def _change(self) -> Iterator[None]:
        with self._reading():
            if self._db.in_transaction:  # part of a larger one
                yield
                return
            self._touched = False
            try:
                self._db.execute("BEGIN IMMEDIATE")
                yield
                if self._touched:
                    self._db.execute("UPDATE clock SET rev = ?", (self._rev + 1,))
                self._db.execute("COMMIT")
            except BaseException as error:
                if self._db.in_transaction:
                    self._db.execute("ROLLBACK")
                if isinstance(error, sqlite3.Error):
                    raise AeError(f"Can't save that: {error}", "Nothing was changed.") from error
                raise
            if self._touched:
                self._rev += 1
                self._changed.notify_all()

    def _all(self, table: str, where: str = "1", *values: Any, order: str = "rowid") -> list[Row]:
        columns = ", ".join(TOLD[table])
        rows = self._db.execute(
            f"SELECT {columns} FROM {table} WHERE {where} ORDER BY {order}", values
        )
        return [_told(row) for row in rows]

    def _one(self, table: str, id: str) -> Row:
        found = self._all(table, "id = ?", id)
        if not found:
            raise AeError(f"There's no such {table}.")
        return found[0]

    def _said_once(self, table: str, once: str) -> Row | None:
        if len(once) > LONGEST_ONCE:
            raise AeError("That id is too long.")
        found = self._all(table, "once = ?", once) if once else []
        return found[0] if found else None

    def _add(self, table: str, **values: Any) -> Row:
        id = uuid.uuid4().hex
        self._write(f"INSERT INTO {table} ({{}}, id) VALUES ({{}}, ?)", values, id)
        return self._one(table, id)

    def _put(self, table: str, id: str, **values: Any) -> Row:
        self._write(f"UPDATE {table} SET ({{}}) = ({{}}) WHERE id = ?", values, id)
        return self._one(table, id)

    def _put_if_new(self, table: str, now: Row, **values: Any) -> Row:
        """No page hears of what's the same as it was."""
        different = {name: value for name, value in values.items() if now[name] != value}
        return self._put(table, now["id"], **different) if different else now

    def _write(self, statement: str, values: Row, id: str) -> None:
        values = {**values, "rev": self._rev + 1}
        kept = [
            _json(value) if name in JSON and value is not None
            else _text(value) if isinstance(value, str) else value
            for name, value in values.items()
        ]
        marks = ", ".join("?" * len(kept))
        self._db.execute(statement.format(", ".join(values), marks), (*kept, id))
        self._touched = True

    def _can_be_told(self, attempt: str) -> bool:
        found = self._one("attempt", attempt)
        if found["state"] in (workflow.GOING, workflow.FINISHED):
            return found["state"] == workflow.GOING
        work = self._work(found["task"])
        return bool(work.last) and work.last["id"] == attempt and work.task["state"] == workflow.GOING

    def _not_heard(self, attempt: str) -> bool:
        return bool(self._all(
            "entry", "state = 'waiting' AND conversation = (SELECT id FROM conversation WHERE attempt = ?)", attempt))

    def _agent_of(self, conversation: str) -> str:
        return "worker" if self._one("conversation", conversation)["attempt"] else "lead"

    def _work(self, task: str) -> workflow.Work:
        found = self._one("task", task)
        chosen = found["agreed"].get("design")
        new = found["state"] == workflow.PROPOSED and not workflow.is_design(found)
        attempts = self._all("attempt", "task = ?", task)
        its = self._one("design_set", chosen["set"]) if chosen else None
        work = workflow.Work(
            task=found,
            stages=self._all("stage", "task = ? AND version = ?", task, found["version"], order="place"),
            **{
                name: self._all(table, "task = ?", task)
                for name, table in LISTS.items() if name in ("attempts", "evidence", "findings", "decisions")
            },
            switch=self._switched(found["project"]).get(found["agreed"].get("repo")),
            idea_dropped=workflow.is_design(found) and any(one["dropped"] for one in self._versions(found["conversation"], found["title"])[-1:]),
            idea=self._idea(its["conversation"], chosen["name"]) if its else None,
            drawn=[name for _, name in self._drawn_for(found["project"], found["ticket"], open=True)]
            if new and not attempts and not chosen and found["agreed"].get("designs") != designs.NONE else (),
            no_words=self._why_no_words(found["project"], found["ticket"], found["agreed"]) if new else "",
            unread=bool(new and its) and self._is_unread(task, its["conversation"], chosen["name"]),
            broken=bool(new and its and chosen["key"] in its["failed"]),
        )
        says = self._flow_says(work)
        return replace(work, task={**found, **says}) if says else work  # only when there's something to say

    def _flow_says(self, work: workflow.Work) -> Row:
        """What the flow of this work says of it: `flow_waits`, why its next stage doesn't begin, and for a bug flow's
        fix, `flow_fix`, `went_back`, and `flow_asks`, why it doesn't merge by itself. `asked_why` is that for one that
        the owner set to "merge it"."""
        task = work.task
        if not task["flow"]:
            waits = self._feature_waits(work)
            return {"flow_waits": waits} if waits else {}
        flow = self._with_steps(self._one("flow", task["flow"]))
        if flow["kind"] == "walk" and not workflow.is_design(task):
            return self._walk_says(flow, work)
        run, own, says = flows.run_of(flow), flow["kind"] == "bug" and not workflow.is_design(task), {}
        if own and not run.signed and flow["screens"]:
            run = replace(run, face="front")  # also before ae has moved the flow
        back = self._went_back(flow) if own else 0
        # A yes to merging counts no more once they've gone back, or said or signed anything about its screen.
        if turns := back + (sum(one["move"] in ("design", "restore", "sign") for one in self._flow_notes(flow)) if own else 0):
            says["went_back"] = turns
        if own:
            says["flow_fix"] = True
            if flow["mode"] == "prove":
                says["flow_asks"] = "You chose to try it first."
            else:
                # All that a reviewer reported, also where the work was briefed again before ae had read it.
                reviews = [one["said"] for one in work.attempts if one["role"] == workflow.REVIEWER and one["said"]]
                why = fixing.why_asks(run, self._finding(flow), reviews)
                if why:
                    says["flow_asks"] = says["asked_why"] = f'You chose "merge it", but ae asks first. {why}'
        if not work.stage:
            return says
        waits = workflow.flow_waits(run, bool(flow["paused"]), workflow.flow_role(work, own), own)
        if not waits and own and run.at == "fix" and task["agreed"].get(fixing.BRIEFED, 0) != back:
            waits = "It waits to be briefed again, as you went back."
        if not waits and own:
            waits = fixing.why_not_built(run, flow["signed"], task["agreed"])
        if not waits and flow["kind"] == "feature" and not workflow.is_design(task):
            waits = self._why_agreed_anew(flow, task)
        elif not waits:
            waits = self._feature_waits(work)  # its ticket can be part of a feature, as a bug fix's
        if waits:
            says["flow_waits"] = waits
        return says

    def _walk_says(self, flow: Row, work: workflow.Work) -> Row:
        """What a walkthrough says of work that builds: only a pick's own, signed off as it stands, may go on."""
        if not work.stage:
            return {}
        pick = self._picked_work(flow, work.task)
        waits = self._why_pick_waits(pick, work.task)
        run = flows.run_of(flow)
        waits = waits or workflow.flow_waits(run, bool(flow["paused"]), workflow.flow_role(work, True), True)
        waits = waits or self._walk_waits(work)
        return {"flow_waits": waits} if waits else {}

    def _feature_waits(self, work: workflow.Work) -> str:
        """Why work that isn't of a new feature's flow waits, if it's on a ticket of one: it goes by that feature's plan.
        Or of a walkthrough's pick."""
        if waits := self._walk_waits(work):
            return waits
        id = work.stage and not workflow.is_design(work.task) and self._feature_of(work.task)
        if not id:
            return ""
        flow = self._with_steps(self._one("flow", id))
        run, yes = flows.run_of(flow), flow["started"]
        if not run.at or run.at == "check":
            return ""
        waits = workflow.flow_waits(run, bool(flow["paused"]), workflow.flow_role(work, False))
        # ae takes over what another chat proposed for one of its tickets, but not what's another flow's.
        if not waits and not work.task["flow"] and work.task["ticket"] in yes["outcome"].get("made", {}).get("tickets", {}).values():
            waits = "It waits to be briefed from the feature's reviewed plan."
        return waits

    def _why_agreed_anew(self, flow: Row, task: Row) -> str:
        """Why a feature's work waits: building began from another plan or sign-off. Or to be agreed again: a screen was found that the feature needs, and this isn't agreed
        with the one that's signed off, or it's agreed from an older version of the design. New work goes for it too, or
        what waits could be proposed once more without it."""
        if flow["started"] and not flow["started"]["same"]:
            return "It waits: building began from an earlier plan or sign-off, and this one differs."
        if yes := flow["started"]:
            made = yes["outcome"].get("made", {})
            if made.get("state") != backlog.MADE:
                return "It waits for the plan's tickets to be made."
            item = next((one for one in yes["about"]["tickets"] if made["tickets"].get(one["id"]) == task["ticket"]), None)
            if not item:
                return "It waits: its ticket isn't part of this feature any more."
            signed_now = flow["signed"] if flow["face"] == "front" else None
            example = flow["example"] if flow["face"] == "back" else None
            if not fixing.is_briefed(task["agreed"], item, signed_now, example):
                return "It waits to be briefed again, as its ticket or what you signed off changed."
        signed, named = flow["signed"] if flow["face"] == "front" else None, task["agreed"].get("design")
        older = bool(signed and named) and named["name"] == signed["name"]
        if not (flow["turned"] or older) or signed and fixing.is_signed(signed, task["agreed"]):
            return ""
        return "It waits to be agreed again with the design you signed off. Ask the lead to do that."

    def _why_not_this_version(self, task: Row, agreed: Row) -> str:
        """Why the fix of a flow that's designed first can't be agreed with this design, or with none."""
        flow = self._one("flow", task["flow"]) if task["flow"] else None
        if not flow or flow["kind"] != "bug" or flow["face"] != "front":
            return ""
        signed, named = self._signed(flow), agreed.get("design")
        if signed:
            return "" if fixing.is_signed(signed, agreed) else (
                f"The owner signed off version {signed['version']} of its design, so work that's built from anything else is refused.")
        return "No design is signed off yet, so none can be named." if named and named != task["agreed"].get("design") else ""

    def _is_unread(self, task: str, conversation: str, name: str) -> bool:
        """Whether the owner wrote something beside this design that its lead isn't done with: it doesn't have it yet, or got it
        after they were last asked, and is still at it."""
        asked = [one["id"] for one in self._all("decision", "task = ? AND kind = ?", task, decisions.WORK)][-1:]
        since = max((one["place"] for id in asked for one in self._all("entry", "decision = ?", id)), default=0)
        for one in self._all("entry", "conversation = ? AND by = 'owner' AND kind = 'message' AND state IN ('waiting', 'done')", conversation):
            if self._name_of((one["data"].get("looking") or {}).get("set")) == name and (
                    one["state"] == "waiting" or one["place"] > since and self._is_at_it(one["session"])):
                return True
        return any(one["about"].get("designs") == name for one in self._all(
            "decision", "conversation = ? AND kind = ? AND state = 'answered' AND told IS NULL", conversation, decisions.QUESTION))

    def _is_at_it(self, session: str) -> bool:
        return self._db.execute("SELECT 1 FROM span WHERE kind = 'turn' AND session = ? AND how = 'going'", (session,)).fetchone() is not None

    def _lay_out(self, task: Row) -> None:
        for place, plan in enumerate(task["workflow"], 1):
            self._add_stage(task, plan, place)

    def _add_stage(self, task: Row, plan: Row, place: int, added_by: str | None = None) -> Row:
        return self._add(
            "stage", task=task["id"], version=task["version"], place=place, name=plan["name"], plan=plan,
            state=workflow.WAITING, why="", added_by=added_by, tried_from=0,
        )

    def _last_asked(self, work: workflow.Work, kind: str) -> str:
        return [one["id"] for one in work.decisions if one["kind"] == kind][-1]

    def _close_questions(self, task: str) -> None:
        """Those that are about something that's no longer so. The owner would approve what isn't there."""
        work = self._work(task)
        for one in work.decisions:
            if one["state"] == "open" and one["kind"] in decisions.ABOUT_WORK and (
                workflow.why_not_about(work, one["kind"]) or one["kind"] == decisions.WORK and workflow.why_not_this_design(work) or one["about"] != workflow.about(work, one["kind"])
            ):
                why = (one["kind"] == decisions.WORK and workflow.why_not_this_design(work) or "The work changed after this was asked."
                       ) if work.switch else workflow.OFF_HERE
                self._put("decision", one["id"], state="withdrawn", pending=None, why=why, withdrawn=_now())

    def _see(self, task: str, kind: str, sha: str, passed: bool, data: Row, attempt: str | None) -> Row:
        work = self._work(task)
        _refuse(workflow.why_not_evidence(work, kind, attempt, sha, data, passed))
        seen = self._add(
            "evidence", task=task, stage=(work.stage or work.stages[-1])["id"], attempt=attempt, kind=kind, sha=sha,
            passed=passed, data=data, made=_now(),
        )
        self._close_questions(task)
        return seen

    def _answer_of(self, attempt: str, kind: str, sha: str, data: Row) -> tuple[Row, bool]:
        """An agent's answer that ae could read, and whether it was there already. There's one."""
        for one in self._all("evidence", "attempt = ? AND kind = ? AND passed", attempt, kind):
            if (one["sha"], one["data"]) != (sha, json.loads(_json(data))):
                raise AeError("That agent has given another answer already.")
            return one, True
        return self._see(self._one("attempt", attempt)["task"], kind, sha, True, data, attempt), False

    def _went_on_in(self, conversation: str, session: str) -> None:
        """The AI tool's id for a worker's conversation. A reviewer that isn't new has failed at once."""
        id = self._one("conversation", conversation)["attempt"]
        attempt = self._one("attempt", id) if id else None
        if not attempt or attempt["state"] != workflow.GOING or session in attempt["sessions"]:
            return
        why = workflow.why_not_session(self._work(attempt["task"]), attempt, session)
        self._put("attempt", id, sessions=[*attempt["sessions"], session])
        if why:
            self.ended(id, workflow.FAILED, workflow.NOT_NEW, why)

    def _add_project(self, name: str, folders: list[str], **more: Any) -> Row:
        return self._add("project", name=name, folders=folders, made=_now(), **more)

    def _add_entry(
        self, conversation: str, kind: str, by: str, text: str, *,
        data: Row | None = None, state: str = "done", **more: Any,
    ) -> Row:
        return self._add(
            "entry", conversation=conversation, place=self._last_place(conversation) + 1, kind=kind, by=by,
            text=text, data=data or {}, state=state, made=_now(), **more,
        )

    def _last_place(self, conversation: str) -> int:
        return self._db.execute(
            "SELECT MAX(place) FROM entry WHERE conversation = ?", (conversation,)
        ).fetchone()[0] or 0

    def must_be_replaceable(
        self, conversation: str, id: str, options: Sequence[Mapping[str, str]], many: bool, why: str
    ) -> None:
        """Raises if `ask` would, for a question that would replace this decision."""
        with self._reading():
            self._can_be_replaced(id, self._one("conversation", conversation)["project"], options, many, why)

    def _can_be_replaced(
        self, id: str, project: str, options: Sequence[Mapping[str, str]], many: bool, why: str
    ) -> None:
        found = self._all("decision", "id = ? AND project = ?", id, project)
        if not found or found[0]["kind"] not in (decisions.QUESTION, decisions.SAID):
            raise AeError("There's no such decision to replace.")
        if decisions.standing(self._all("decision", "project = ?", project))[id] != decisions.COUNTS:
            raise AeError("That decision doesn't count now, so there's nothing to replace.")
        if len(options) < 2 or many:
            raise AeError("To replace a decision, give the owner the new choices, to take one of.")
        if not why.strip():
            raise AeError("Say why it should be replaced.")

    def _note(self, conversation: str, session: str, text: str, data: Row) -> None:
        self._add_entry(conversation, "note", "ae", text, data=data, session=session)

    def _going(self, session: str, event: str) -> Row | None:
        found = self._all("entry", "state = 'going' AND session = ? AND event = ?", session, event)
        return found[0] if found else None

    def _asks(self, conversation: str, session: str, id: str, event: Mapping[str, Any]) -> None:
        # An agent can leave any of it out. It waits for an answer all the same.
        unclear = "The agent asks something, but not what."
        text = _first(event.get("text"), event.get("what"), unclear)
        about = {"what": event.get("what") or "", "detail": event.get("detail") or ""}
        if event.get("helper") is not None:  # it's from one of the agent's helpers, and says what that one is for
            about["helper"] = event["helper"]
        if event.get("about") == "permission":
            options = YES_OR_NO
            about.update({name: event[name] for name in ("note", "where", "may_show") if event.get(name)})
            if event.get("plainly"):  # what ae says of it itself: see `ae.rules.plainly`
                about["plainly"] = event["plainly"]
            # `always` is from `ae.service.pythons` and never from the agent. Without it nobody looked at a Python in the project.
            always = event.get("always", commands.may_stand(text)) if about["what"] == "run" and event.get("usual", True) else ""
            if always:
                about["always"] = always
                more = {"id": decisions.ALWAYS, "label": f"Yes, and stop asking about {always} here"}
                options = (options[0], more, options[1])
            elif event.get("opens"):  # a folder, from `ae.service.leads` and never from the agent
                about["opens"] = event["opens"]
                more = {"id": decisions.OPENS, "label": "Yes, and from now on it may read in this folder without asking"}
                options = (options[0], more, options[1])
            made = self.ask(conversation, text, kind="permission", about=about, options=options,
                            session=session, ask=id)
            return self._worker_asks(conversation, made)
        for one in event.get("questions") or [{"question": text}]:
            options = [
                {
                    "id": str(number),
                    "label": _first(option.get("label"), f"Option {number}"),
                    "detail": option.get("detail") or "",
                }
                for number, option in enumerate(one.get("options") or (), 1)
            ]
            made = self.ask(conversation, _first(one.get("question"), unclear), about=about,
                            options=options, many=bool(one.get("many")), session=session, ask=id)
        self._worker_asks(conversation, made)  # once, however much it asks

    def _worker_asks(self, conversation: str, asked: Row) -> None:
        attempt = self._one("conversation", conversation)["attempt"]
        if attempt:
            self._is_news(self._one("task", self._one("attempt", attempt)["task"]), going.ASKS, asked["id"])

    def _nobody_waits(
        self, session: str, why: str, ask: str | None = None, when: str | None = None, helpers: bool = True
    ) -> None:
        for one in self._all("decision", "state = 'open' AND session = ?", session):
            if ask in (None, one["ask"]) and (helpers or "helper" not in one["about"]):
                self._put("decision", one["id"], state="withdrawn", pending=None, why=why, withdrawn=when)

    def _stopped(self, session: str, state: str, when: str | None = None, helpers: bool = True) -> None:
        """`when` is None if nobody knows. Without `helpers`, those that are still at work go on, and so do their
        questions: a session says of each helper itself when it's over."""
        for one in self._all("entry", "state = 'going' AND session = ?", session):
            if helpers or one["data"].get("what") != "helper":
                self._put("entry", one["id"], state=state, ended=when)
        self._nobody_waits(session, "The turn ended before you answered.", when=when, helpers=helpers)

    def _settle_what_was_going_on(self) -> None:
        """No session outlives the service. So what one was doing when it was killed has stopped."""
        with self._change():
            for session in self._all("session", "state != 'ended'"):
                self._stopped(session["id"], "cut off")
                self._put("session", session["id"], state="ended", why="ae stopped.", ended=_now())
                if session["state"] == "working":
                    self._note(session["conversation"], session["id"], "", {"how": "ae stopped"})
            for attempt in self._all("attempt", "state = 'going'"):
                self._put("attempt", attempt["id"], state=workflow.LOST, why="ae stopped.", ended=_now())
            for task in self._all("task", "turn IS NOT NULL"):
                self._put("task", task["id"], turn=None)  # what it waited for may be over
        self._time("UPDATE span SET how = 'lost' WHERE how = 'going'")


def _told(row: sqlite3.Row) -> Row:
    told = {
        name: json.loads(row[name]) if name in JSON and row[name] is not None else row[name]
        for name in row.keys()
    }
    for name in ("many", "passed"):
        if name in told:
            told[name] = bool(told[name])
    return told


def _used(event: Mapping[str, Any]) -> Row:
    """What a turn took, as far as the tool said. None of what isn't known, as that's not nothing."""
    counted = bool(event.get("tokens_in") or event.get("tokens_out"))
    kept = {name: event.get(name) for name in ("tokens_in", "tokens_cached", "tokens_out") if counted}
    return {**kept, **{name: event[name] for name in ("model", "effort", "limits") if event.get(name)}}


def _exactly(word: str) -> str:
    """For LIKE, where some characters stand for others."""
    return "".join(f"!{one}" if one in "!%_" else one for one in word)


def _first(*texts: str | None) -> str:
    """The first that says something."""
    return next(text for text in texts if text and text.strip())


def _text(text: str) -> str:
    """Without the halves of characters that an agent's output can have, which nothing can store."""
    return text.encode("utf-8", "replace").decode("utf-8")


def _json(value: Any) -> str:
    return _text(json.dumps(value, ensure_ascii=False))


def _now() -> str:
    """As all times are kept. They sort as text."""
    now = datetime.now(timezone.utc)
    return f"{now:%Y-%m-%dT%H:%M:%S}.{now.microsecond // 1000:03}Z"


def _ago(seconds: float) -> str:
    then = datetime.now(timezone.utc) - timedelta(seconds=seconds)
    return f"{then:%Y-%m-%dT%H:%M:%S}.{then.microsecond // 1000:03}Z"


def _same_but_who(one: Row, other: Row) -> bool:
    """Whether two questions are about the same work, whoever does it. The page has the same: `sameProposal`."""
    first, second = ({name: value for name, value in each["about"]["agreed"].items() if name not in ("network", "changed", workflow.AS_OF, workflow.DRAWN)}
                     for each in (one, other))
    return first == second and one["about"]["title"] == other["about"]["title"]


def _reviewed(flow: Row, step: Row | None) -> bool:
    """Whether this time's Plan review is done."""
    return bool(step and step["block"] == "review" and flow["plan"] and flow["plan"]["reviewed"] == step["changed"])


def _reviewed_plan(flow: Row) -> str:
    """The plan that was reviewed, for the lead, with what of it changes what was approved."""
    plan = flow["plan"] if flow["at"] == "review" else None
    if not plan or not plan["reviewed"]:
        return ""
    return "\n".join([planning.listed(plan["content"]),
                      *planning.changes_approved(plan["content"], plan["outcome_changed"], flow["approved"])])


def _approved(yes: Row) -> Row:
    """What the owner approved as it stands: the rough time of the plan that they pressed on, and its tickets."""
    made = yes["outcome"].get("made", {}).get("tickets", {})
    return {"hours": yes["about"].get("pressed_hours", yes["about"]["hours"]),
            "tickets": [{**one, "ticket": one.get("ticket") or made.get(one["id"])} for one in yes["about"]["tickets"]]}


def _asked_as(pin: Row) -> str:
    """The mark of the readings of a walkthrough's pin, as it's asked about now."""
    return f"{pin['id']}/{pin['asked']}"


def _walk_at(flow: Row, *blocks: str) -> None:
    if flow["kind"] != "walk" or flow["at"] not in blocks:
        raise AeError("The walkthrough isn't at that step.", "Look again, and press once more.")


def _refuse(why: str) -> None:
    if why:
        raise AeError(why)


def _refuse_if_over(work: workflow.Work) -> None:
    if work.task["state"] in (workflow.DONE, workflow.DROPPED):
        raise AeError("That work is over.")


def _must_describe(ticket: str, title: str, agreed: Row) -> None:
    if not ticket.strip():
        raise AeError("Say which ticket the work is for.")
    _must_have_a_title(title)
    _refuse(workflow.why_not_agreed(agreed))


def _must_have_a_title(title: str) -> None:
    if not title.strip() or not title.isprintable():
        raise AeError("A piece of work needs a title of one line.")


def _must_be_a_folder(folder: str) -> None:
    try:
        there = Path(folder).is_absolute() and Path(folder).is_dir()
    except (OSError, ValueError):
        there = False
    if not there:
        raise AeError(f"{folder!r} isn't a folder on this laptop.", "Give its whole path.")


def _must_fit(asked: Row, choices: list[str] | None, words: str) -> None:
    if choices is None:
        if decisions.needs_choice(asked):
            raise AeError("Take one of its choices.")  # words alone would leave ae to guess
        if not words.strip():
            raise AeError("There's no answer in that.")
        return
    ids = [option["id"] for option in asked["options"]]
    if len(set(choices)) < len(choices) or not set(choices) <= set(ids):
        raise AeError("That isn't one of the options.")
    if len(choices) != 1 and not asked["many"]:
        raise AeError("Choose one.")
    if asked["kind"] == decisions.SWITCH and words.strip():
        raise AeError("Take one of its choices, and tell the lead what should be different.")  # that's no yes to this
    if (asked["kind"], choices) == (decisions.MERGE, [decisions.FIRST]) and not words.strip():
        raise AeError("Write what you want first.")
