"""Gathers what Now shows. `ae.rules.now` says what's in the answer."""

from __future__ import annotations

from typing import Any

from ae.rules import now
from ae.service.store import Store


def answer(store: Store) -> dict[str, Any]:
    """`at` is when it's from, for `Store.was_here`, and `rev` is where `changes` goes on from."""
    records = store.records_of_now()
    return {"at": records["at"], "rev": records["rev"], **now.answer(records)}
