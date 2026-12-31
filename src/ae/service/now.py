"""Gathers what Now shows. `ae.rules.now` says what's in the answer."""

from __future__ import annotations

from typing import Any

from ae.rules import now
from ae.service import app_of
from ae.service.store import Store


def answer(store: Store) -> dict[str, Any]:
    """`at` is when it's from, for `Store.was_here`, and `rev` is where `changes` goes on from."""
    records = store.records_of_now()
    # The projects that are on and have no app, by a yes or in their settings: there's nothing to look at in them.
    on = {yes["project"] for yes in records["switches"]}
    screens = {one["id"] for one in records["projects"] if app_of.app(store, one)[0].page_command}
    return {"at": records["at"], "rev": records["rev"], **now.answer(records), "noscreen": sorted(on - screens)}
