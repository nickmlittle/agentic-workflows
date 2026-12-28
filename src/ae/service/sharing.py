"""What pieces of work share while several go on, and who has it now.

A step takes these in one order, so that no two ever wait for each other: its own work, landing in a repo,
that repo's git, and then what's only in memory. Nobody runs the checks, or waits for them, while they have
one of a repo's.
"""

from __future__ import annotations

import threading
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Callable, Hashable, Iterator, Sequence

from ae.rules.going import MOST_TESTS
from ae.service.checks import LOOKS_EVERY, Stopped


class Locks:
    """One for each name, made once it's asked for. Whoever has one can take it again."""

    def __init__(self) -> None:
        self._all: dict[Hashable, threading.RLock] = {}
        self._new = threading.Lock()

    def __getitem__(self, name: Hashable) -> threading.RLock:
        with self._new:
            return self._all.setdefault(name, threading.RLock())

    @contextmanager
    def hold(self, name: Hashable, stop: threading.Event, wanted: bool | None = None) -> Iterator[None]:
        """Setting `stop` ends the wait. If it was set before, that's by the owner, who wants exactly this done,
        unless `wanted` says that they never do."""
        lock, wanted = self[name], stop.is_set() if wanted is None else wanted
        while not lock.acquire(timeout=LOOKS_EVERY):
            if stop.is_set() and not wanted:
                raise Stopped
        try:
            yield
        finally:
            lock.release()


@dataclass(eq=False)
class _Run:
    project: str
    title: str


class Tests:
    """Whose checks run now: one in each project, and `MOST_TESTS` over all. Whoever asked first goes first,
    unless only their own project is in the way."""

    __test__ = False  # its name is for people, not for pytest

    def __init__(self) -> None:
        self._changed = threading.Condition()
        self._going: list[_Run] = []
        self._queue: list[_Run] = []

    @contextmanager
    def turn(
        self, project: str, title: str, stop: threading.Event, waits: Callable[[Sequence[str]], None] = lambda others: None
    ) -> Iterator[None]:
        """`waits` gets the titles of those that it waits for, each time they change, and none once it goes."""
        mine, told = _Run(project, title), ()
        with self._changed:
            self._queue.append(mine)
        try:
            while True:
                with self._changed:
                    others = self._before(mine)
                    if others == told and others:
                        self._changed.wait(LOOKS_EVERY)
                        others = self._before(mine)
                    if stop.is_set():
                        raise Stopped
                    if not others:
                        self._queue.remove(mine)
                        self._going.append(mine)
                        break
                if others != told:
                    told = others
                    waits(told)
            if told:
                told = ()
                waits(())
            yield
        finally:
            with self._changed:
                for those in (self._queue, self._going):
                    if mine in those:
                        those.remove(mine)
                self._changed.notify_all()
            if told:
                waits(())

    def _before(self, mine: _Run) -> tuple[str, ...]:
        """Whose have to be over first."""
        going = list(self._going)
        for one in self._queue:
            same = [each for each in going if each.project == one.project]
            if one is mine:
                return tuple(each.title for each in same or (going if len(going) >= MOST_TESTS else ()))
            if not same and len(going) < MOST_TESTS:
                going.append(one)  # it's about to begin
        return ()
