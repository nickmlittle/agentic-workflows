"""Starts what was held for a moment, and takes the owner's presses on it. `ae.rules.oneline` says what it is.

ae keeps the time itself, so it starts also with no page open.
"""

from __future__ import annotations

import threading
import traceback
from types import SimpleNamespace
from typing import Any, Callable, Mapping

from ae import sessions, tickets
from ae.errors import AeError, MadeInPart
from ae.rules import oneline
from ae.service.desk import Desk, tickets_of
from ae.service.store import Store

Row = Mapping[str, Any]

STOPPED_HALFWAY = "ae stopped while it was starting this, so look at Now for what began."


class OneLine:
    def __init__(self, store: Store, tool: Callable[[str], sessions.SessionTool], clock: Callable[[], float]) -> None:
        self._store, self._tool, self._clock = store, tool, clock
        self._lock = threading.Lock()  # so that one can't be started twice
        self._settle()

    def _settle(self) -> None:
        """What was left from before ae started."""
        for one in self._store.held_starts():
            if one["state"] == oneline.STARTING:
                parts = [part if part["out"] or "task" in part else {**part, "problem": STOPPED_HALFWAY} for part in one["parts"]]
                self._store.change_held(one["id"], (oneline.STARTING,), state=oneline.STARTED, parts=parts)
            elif one["state"] == oneline.HELD and one["at"] < self._clock() - oneline.LATE:
                self._store.change_held(one["id"], (oneline.HELD,), state=oneline.DROPPED, why=oneline.WAS_LATE)

    def at(self) -> float:
        """When one that's held now is due."""
        return self._clock() + oneline.HOLD

    def waits(self) -> list[float]:
        """In how many seconds each one that's held is due."""
        return [one["at"] - self._clock() for one in self._store.held_starts() if one["state"] == oneline.HELD]

    def due(self) -> bool:
        return any(wait <= 0 for wait in self.waits())

    def look(self) -> bool:
        """Start what's due. Whether anything was."""
        with self._lock:
            due = [one for one in self._store.held_starts() if one["state"] == oneline.HELD and one["at"] <= self._clock()]
            for one in due:
                try:
                    self._start(one["id"])
                except Exception:  # such as a full disk. It tries again when something happens
                    traceback.print_exc()
            return bool(due)

    # The owner's presses.

    def dont_start(self, held: str) -> None:
        with self._lock:
            self._store.change_held(held, (oneline.HELD,), state=oneline.DROPPED, why=oneline.YOU)

    def start_now(self, held: str) -> None:
        """Also after "Don't start", or after ae was off: "Start it after all"."""
        with self._lock:
            one = self._store.held_start(held)
            if one["state"] == oneline.DROPPED and one["why"] not in (oneline.YOU, oneline.STOPPED, oneline.WAS_LATE):
                raise AeError("That's over already.")
            self._store.change_held(held, (oneline.HELD, oneline.DROPPED), state=oneline.HELD, why="", at=self._clock())

    def leave_out(self, held: str, part: int, out: bool) -> None:
        """Leave one out, or put it back. The ten seconds begin again. With all of them out, nothing starts."""
        with self._lock:
            parts = [dict(one) for one in self._store.held_start(held)["parts"]]
            if not 0 <= part < len(parts):
                raise AeError("There's no such part.")
            parts[part]["out"] = out
            if all(one["out"] for one in parts):
                parts = [{**one, "out": False} for one in parts]  # so that "Start it after all" has all of them
                self._store.change_held(held, (oneline.HELD,), state=oneline.DROPPED, why=oneline.YOU, parts=parts)
            else:
                self._store.change_held(held, (oneline.HELD,), parts=parts, at=self._clock() + oneline.HOLD)

    def typing(self, held: str) -> None:
        """They're writing, so it waits. The page says so again every few seconds while they are."""
        with self._lock:
            one = self._store.held_start(held)
            if one["state"] == oneline.HELD:
                self._store.change_held(held, (oneline.HELD,), at=max(one["at"], self._clock() + oneline.HOLD))

    # Starting it.

    def _start(self, held: str) -> None:
        one = self._store.change_held(held, (oneline.HELD,), state=oneline.STARTING)
        project = self._store.project_of(one["conversation"])
        desk = Desk(self._store, project, one["conversation"], works=SimpleNamespace(tool=self._tool))
        parts = [dict(part) for part in one["parts"]]
        # The fixes first: a designer that's begun would make the owner's line be about its designs.
        for part in sorted(parts, key=lambda part: part["screen"]):
            if part["out"]:
                continue
            try:
                ticket = tickets_of(project).new(tickets.Draft(
                    part["title"], text=oneline.text(part), type="feature" if part["screen"] else "bug", status="ready")).id
            except MadeInPart as error:
                part["ticket"], part["problem"] = error.made, str(error)
                continue
            except Exception as error:  # whatever it is, the others still start, and this one says why not
                part["problem"] = _why(error)
                continue
            part["ticket"] = ticket
            try:
                if part["screen"]:
                    desk.fix_design(part["title"], part["what"], one["repo"], ticket=ticket, pressed=True)
                    part["task"] = next(each["id"] for each in reversed(self._store.tasks(project["id"]))
                                        if each["ticket"] == ticket)
                else:
                    part["task"] = desk.start_fix(ticket, part, one["repo"], held=one)
            except Exception as error:
                part["problem"] = _why(error)
        self._store.change_held(held, (oneline.STARTING,), state=oneline.STARTED, parts=parts)


def _why(error: Exception) -> str:
    return f"{error} {getattr(error, 'next_step', '') or ''}".strip()
