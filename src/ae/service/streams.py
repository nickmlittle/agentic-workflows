"""Brings what ae knows of a project's streams in line with its tickets. `ae.rules.streams` says what a stream is."""

from __future__ import annotations

import threading
import traceback
from contextlib import contextmanager
from dataclasses import asdict
from typing import Callable, Iterator

from ae import tickets
from ae.errors import AeError
from ae.rules import streams
from ae.service.store import Store

_one_at_a_time = threading.Lock()  # or what was read first could be saved last


def look(store: Store, project: str, tracker: tickets.Store, stopping: Callable[[], bool] = lambda: False, wanted: str = "") -> str:
    """Why it couldn't, or nothing. It never raises, as the next look catches up. It can take some seconds, so have it done
    in the background: see `Lead.look`. Once ae is `stopping` it asks nothing more. GitHub can take a moment to show an epic that was made just now.
    `wanted` is an epic that a plan or work is about to be made for: see `Store.know_streams`."""
    try:
        with _one_at_a_time:
            if stopping():  # it may have waited for its turn
                return "ae is stopping."
            store.know_streams(project, _said(store, project, tracker, stopping), wanted)
        return ""
    except AeError as error:
        return f"{error} {error.next_step}".strip()
    except Exception as error:
        traceback.print_exc()
        return f"Something went wrong in ae: {error}"


@contextmanager
def reading(store: Store, project: str, tracker: tickets.Store) -> Iterator[list[dict]]:
    """What the tickets say now, for one who saves it together with something else, or not at all. Nothing is saved here."""
    with _one_at_a_time:
        yield _said(store, project, tracker)


def _said(store: Store, project: str, tracker: tickets.Store, stopping: Callable[[], bool] = lambda: False) -> list[dict]:
    """The epics, as `Store.know_streams` takes them."""
    epics = [asdict(one) for one in tracker.epics()]
    there = {one["id"] for one in epics}
    missing = [one["epic"] for one in store.streams(project) if one["epic"] not in there and one["state"] not in streams.OVER]
    became = [_what_became_of(tracker, epic) for epic in missing if not stopping()]
    return [*epics, *filter(None, became)]


def _what_became_of(tracker: tickets.Store, epic: str) -> dict | None:
    """One that isn't among the epics any more. None if nobody can say, or if it only isn't shown yet."""
    try:
        now = asdict(tracker.glance(epic))
    except AeError:
        return None
    if now["type"] != streams.EPIC:
        return {**now, "status": streams.DROPPED, "tickets": []}  # it's a ticket like any other now
    return {**now, "tickets": None} if now["status"] in streams.OVER else None
