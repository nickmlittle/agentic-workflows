"""Everything that reads or changes the database.

Each change is saved whole or not at all, before anyone hears of it. It gets the next `rev`, so
that a page can ask for what changed since the last one it had.

Any thread may use it, one at a time.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping, Sequence

from ae.errors import AeError
from ae.rules import commands, decisions
from ae.service import schema

Row = dict[str, Any]

# What's told of each. The rest is only for the database.
TOLD = {
    "project": ("id", "name", "folders", "settings", "made", "rev"),
    "conversation": ("id", "project", "title", "made", "seen", "rev"),
    "session": (
        "id", "conversation", "tool", "tool_id", "state", "why", "began", "ended", "rev",
    ),
    "entry": (
        "id", "conversation", "place", "session", "kind", "by", "text", "data", "state",
        "decision", "made", "rev",
    ),
    "decision": (
        "id", "project", "conversation", "session", "ask", "kind", "question", "about", "options",
        "many", "pick", "pick_why", "state", "why", "choices", "words", "asked", "answered",
        "told", "replaces", "replaces_why", "outcome", "rev",
    ),
}
LISTS = {
    "projects": "project",
    "conversations": "conversation",
    "sessions": "session",
    "entries": "entry",
    "decisions": "decision",
}
JSON = {"folders", "data", "about", "options", "pick", "choices", "outcome"}

YES_OR_NO = ({"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"})
LONGEST_NAME = 100
LONGEST_ONCE = 100
MOST = 500  # entries at once
TAKEN_BACK = "taken back"


class Store:
    def __init__(self, path: Path) -> None:
        self._changed = threading.Condition(threading.RLock())
        self._closed = False
        self._touched = False
        self._db = schema.connect(path)
        try:
            self._rev = self._db.execute("SELECT rev FROM clock").fetchone()[0]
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

        `settings` is what the terminal ae calls it, if that can have it too.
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
                return self._add_project(name, folders, once=once or None, settings=settings or None)
            if (before["name"], before["folders"]) != (name, folders):
                raise AeError("Another project was made with that id.", "Try again.")
            conversation = self._all("conversation", "project = ?", before["id"])[0]
            return {"project": before, "conversation": conversation}

    def project_of(self, conversation: str) -> Row:
        with self._reading():
            return self._one("project", self._one("conversation", conversation)["project"])

    def know(self, names: Iterable[str]) -> None:
        """Projects that ae has settings for. Those it doesn't have yet are added."""
        with self._change():
            known = {one["settings"] for one in self._all("project", "settings IS NOT NULL")}
            for name in names:
                if name not in known:
                    self._add_project(name, [], settings=name)

    def say(self, conversation: str, text: str, once: str) -> Row:
        """The owner's message. It waits until a session has it: see `given`.

        It never answers a decision, whatever it says.
        """
        if not text.strip():
            raise AeError("There's nothing in that message.")
        with self._change():
            self._one("conversation", conversation)
            before = self._said_once("entry", once)
            if before is None:
                return self._add_entry(
                    conversation, "message", "owner", text, state="waiting", once=once or None
                )
            if (before["conversation"], before["text"]) != (conversation, _text(text)):
                raise AeError("Another message was sent with that id.", "Send it again.")
            return before

    def conversation_of(self, entry: str) -> str:
        with self._reading():
            return self._one("entry", entry)["conversation"]

    def waiting(self, conversation: str) -> list[Row]:
        """The owner's messages that no session has yet, in order."""
        with self._reading():
            return self._all(
                "entry", "state = 'waiting' AND conversation = ?", conversation, order="place"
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

    def give_back(self, entries: Iterable[str], answers: Iterable[str] = ()) -> None:
        """No session did anything with these messages and answers after all, so they wait again."""
        with self._change():
            for entry in entries:
                if self._one("entry", entry)["state"] == "done":
                    self._put("entry", entry, state="waiting", session=None)
            for answer in answers:
                self._put("decision", answer, told=None)

    def take_back(self, entry: str) -> Row:
        """The owner doesn't want to send it any more."""
        with self._change():
            found = self._one("entry", entry)
            if found["data"].get("how") == TAKEN_BACK:
                return found  # sent again
            if found["state"] != "waiting":
                raise AeError("The lead has that message already.")
            return self._put("entry", entry, state="cut off", data={"how": TAKEN_BACK})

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
        found = self._all(
            "entry", "conversation = ? AND kind = 'note' AND session IS NULL", conversation,
            order="place DESC LIMIT 1",
        )
        return found[0] if found and not found[0]["data"].get("over") else None

    # Sessions.

    def begin_session(self, conversation: str, tool: str, briefing: str = "") -> Row:
        """A new agent. If there was one before, the conversation says that this one took over."""
        with self._change():
            earlier = self._all("session", "conversation = ?", conversation)
            self._one("conversation", conversation)
            made = self._add(
                "session", conversation=conversation, tool=tool, state="starting", why="",
                briefing=briefing, began=_now(),
            )
            if earlier:
                self._note(conversation, made["id"], "", {"how": "fresh", "told": briefing})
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
        kind, id = event.get("kind"), str(event.get("id") or "")
        with self._change():
            conversation = self._one("session", session)["conversation"]
            going = self._going(session, id) if id else None
            if kind == "began":
                self._put("session", session, tool_id=event["session"])
                if self._one("session", session)["state"] == "starting":  # not in a turn
                    self._put("session", session, state="ready")
            elif kind == "turn_began":
                self._put("session", session, state="working")
            elif kind in ("saying", "said"):
                text, state = _text(event["text"]), "going" if kind == "saying" else "done"
                if going is None:
                    self._add_entry(
                        conversation, "message", "lead", text,
                        state=state, session=session, event=id,
                    )
                else:
                    text = going["text"] + text if kind == "saying" else text
                    self._put("entry", going["id"], text=text, state=state)
            elif kind == "doing":
                self._add_entry(
                    conversation, "activity", "lead", event.get("about") or "",
                    data={"what": event.get("what") or "other"},
                    state="going", session=session, event=id,
                )
            elif kind == "did" and going:
                data = {**going["data"], "output": event.get("output") or ""}
                state = "done" if event.get("worked") else "failed"
                self._put("entry", going["id"], data=data, state=state)
            elif kind == "asks":
                self._asks(conversation, session, id, event)
            elif kind == "settled":
                dropped = event.get("how") == "dropped"
                for one in [] if dropped else self._all(
                    "decision", "state = 'answered' AND session = ? AND ask = ?", session, id
                ):
                    self.told(one["id"])
                self._nobody_waits(session, "The turn ended before you answered." if dropped
                                   else "It was settled without your answer.", id)
            elif kind == "turn_ended":
                how = event.get("how") or "failed"
                last = self._all("entry", "session = ?", session, order="place DESC LIMIT 1")
                cut = bool(last) and last[0]["by"] == "lead" and last[0]["kind"] in ("message", "activity")
                self._stopped(session, "done" if how == "finished" else "cut off")
                self._put("session", session, state="ready")
                if how in ("limit", "signed out"):  # it lasts, and is over when a session says so
                    self.trouble(conversation, how, event.get("why") or "", event.get("until") or "", cut)
                elif how != "finished":
                    self._note(conversation, session, event.get("why") or "",
                               {"how": how, "until": event.get("until") or ""})
            elif kind == "ended":
                why = event.get("why") or ""
                self._stopped(session, "cut off")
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
    ) -> Row:
        """A question for the owner. It never changes: to ask something else, ask anew.

        With a `session`, that one is held up by it, so it's withdrawn if the session goes on
        or ends. `ask` is the session's own id for what it asked.

        `replaces` is a decision that counts now, and would no longer if the owner chooses
        anything but to keep it.
        """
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
                project=project, replaces=replaces, replaces_why=replaces_why,
                conversation=conversation, session=session, ask=ask, kind=kind,
                question=question, about=about or {}, options=[
                    {"id": o["id"], "label": o["label"], "detail": o.get("detail") or ""}
                    for o in options
                ],
                many=many, pick=list(pick), pick_why=pick_why, state="open", why="",
                words="", asked=_now(),
            )
            self._add_entry(
                conversation, "question", "lead", "", session=session, decision=made["id"]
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
            _must_fit(asked, choices, words)
            answered = self._put(
                "decision", decision, state="answered", choices=choices, words=words,
                answered=_now(),
            )
            if decisions.replaces(answered):
                for other in self._all("decision", "state = 'open' AND replaces = ?", asked["replaces"]):
                    self.withdraw(other["id"], "What it would replace has been replaced.")
            return answered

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
            return self._put("decision", decision, outcome={**before["outcome"], part: how})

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

    def untold(self, conversation: str) -> list[Row]:
        """The answers that no agent has yet, in order. One stays here until `told`."""
        with self._reading():
            return self._all(
                "decision", "state = 'answered' AND told IS NULL AND conversation = ?",
                conversation, order="answered, rowid",
            )

    def told(self, decision: str) -> Row:
        """An agent has the answer. If its session settles the question, that's noted by itself."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] != "answered" or asked["told"]:
                return asked
            return self._put("decision", decision, told=_now())

    def withdraw(self, decision: str, why: str) -> Row:
        """Nobody needs the answer any more. One that was given stays."""
        with self._change():
            asked = self._one("decision", decision)
            if asked["state"] != "open":
                return asked
            return self._put("decision", decision, state="withdrawn", why=why)

    # For a page.

    def state(self) -> dict[str, Any]:
        """All but what was said, and only the open decisions."""
        with self._reading():
            return {
                "rev": self._rev,
                "projects": self._all("project"),
                "conversations": self._all("conversation"),
                "sessions": self._all("session"),
                "decisions": self._all("decision", "state = 'open'"),
            }

    def conversation(self, id: str, before: int | None = None, most: int = 100) -> dict[str, Any]:
        """Its last entries, or the last ones before a place, and the decisions among them.

        There's no `rev` to go on from, as other things may have changed too: that's `state`'s.
        """
        most = max(1, min(most, MOST))
        with self._reading():
            self._one("conversation", id)
            found = self._all(
                "entry", "conversation = ? AND place < ?", id,
                2**62 if before is None else before, order=f"place DESC LIMIT {most + 1}",
            )
            entries = found[:most][::-1]
            return {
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

        If nothing did, it waits up to `wait` seconds for something.
        """
        end = time.monotonic() + wait
        with self._changed:
            if after > self._rev:
                raise AeError("That's from another start of ae.", "Load the page again.")
            while not self._closed and self._rev == after and time.monotonic() < end:
                self._changed.wait(end - time.monotonic())
            if self._closed or self._rev == after:
                return {"rev": after, **{name: [] for name in LISTS}}
            return {
                "rev": self._rev,
                **{name: self._all(table, "rev > ?", after) for name, table in LISTS.items()},
            }

    # Inside a change.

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

    def _add_project(self, name: str, folders: list[str], **more: Any) -> Row:
        now = _now()
        project = self._add("project", name=name, folders=folders, made=now, **more)
        conversation = self._add("conversation", project=project["id"], title="", made=now)
        return {"project": project, "conversation": conversation}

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
        if event.get("about") == "permission":
            options = YES_OR_NO
            always = commands.may_stand(text) if about["what"] == "run" and event.get("usual", True) else ""
            if always:
                about["always"] = always
                more = {"id": decisions.ALWAYS, "label": f"Yes, and stop asking about {always} here"}
                options = (options[0], more, options[1])
            self.ask(conversation, text, kind="permission", about=about, options=options,
                     session=session, ask=id)
            return
        for one in event.get("questions") or [{"question": text}]:
            options = [
                {
                    "id": str(number),
                    "label": _first(option.get("label"), f"Option {number}"),
                    "detail": option.get("detail") or "",
                }
                for number, option in enumerate(one.get("options") or (), 1)
            ]
            self.ask(conversation, _first(one.get("question"), unclear), about=about,
                     options=options, many=bool(one.get("many")), session=session, ask=id)

    def _nobody_waits(self, session: str, why: str, ask: str | None = None) -> None:
        for one in self._all("decision", "state = 'open' AND session = ?", session):
            if ask in (None, one["ask"]):
                self._put("decision", one["id"], state="withdrawn", why=why)

    def _stopped(self, session: str, state: str) -> None:
        for one in self._all("entry", "state = 'going' AND session = ?", session):
            self._put("entry", one["id"], state=state)
        self._nobody_waits(session, "The turn ended before you answered.")

    def _settle_what_was_going_on(self) -> None:
        """No session outlives the service. So what one was doing when it was killed has stopped."""
        with self._change():
            for session in self._all("session", "state != 'ended'"):
                self._stopped(session["id"], "cut off")
                self._put("session", session["id"], state="ended", why="ae stopped.", ended=_now())
                if session["state"] == "working":
                    self._note(session["conversation"], session["id"], "", {"how": "ae stopped"})


def _told(row: sqlite3.Row) -> Row:
    told = {
        name: json.loads(row[name]) if name in JSON and row[name] is not None else row[name]
        for name in row.keys()
    }
    if "many" in told:
        told["many"] = bool(told["many"])
    return told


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
    now = datetime.now(timezone.utc)
    return f"{now:%Y-%m-%dT%H:%M:%S}.{now.microsecond // 1000:03}Z"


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
