""""Start it" on the Backlog: whether a ticket can be started, before the lead is asked: see `Store.ask_start`."""

from __future__ import annotations

from typing import Any

from ae.errors import AeError
from ae.service.desk import tickets_of
from ae.service.store import Store


def ask(store: Store, project: str, ticket: str, once: str) -> dict[str, Any]:
    found = next((one for one in store.state()["projects"] if one["id"] == project), None)
    if found is None:
        raise AeError("There's no such project.")
    tracker = tickets_of(found)
    one = tracker.show(ticket)
    if one.type == "epic":
        raise AeError("That's a whole stream, not one ticket.")
    if one.status in ("done", "dropped"):
        raise AeError(f"That ticket is {one.status}.")
    if one.status == "needs decision":
        raise AeError("It needs a decision before it can be built.")
    waits = [other for other in (tracker.show(id) for id in one.blocked_by) if other.status not in ("done", "dropped")]
    if waits:
        named = " and ".join(f"{other.id} “{other.title}”" for other in waits)
        raise AeError(f"It waits for {named}, which {'isn' if len(waits) == 1 else 'aren'}'t done.")
    return store.ask_start(project, one.id, one.title, once)
