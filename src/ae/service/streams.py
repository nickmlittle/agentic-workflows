"""Brings what ae knows of a project's streams in line with its tickets. `ae.rules.streams` says what a stream is."""

from __future__ import annotations

import traceback
from dataclasses import asdict

from ae import tickets
from ae.errors import AeError
from ae.service.store import Store


def look(store: Store, project: str, tracker: tickets.Store) -> str:
    """Why it couldn't, or nothing. It never raises and never waits long, as whatever asks for it goes on without: the next
    look catches up. GitHub can take a moment to show an epic that was made just now, so that can take another look too."""
    try:
        store.know_streams(project, [asdict(one) for one in tracker.epics()])
        return ""
    except AeError as error:
        return f"{error} {error.next_step}".strip()
    except Exception as error:
        traceback.print_exc()
        return f"Something went wrong in ae: {error}"
