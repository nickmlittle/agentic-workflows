"""Which files are a prototype, and whether it's still in play or belongs in the archive.

A prototype from before is a folder in one of `PLACES`, as those who design are told to make it: `v1.html`, `v2.html` and
so on, or `v1a.html` and `v1b.html` for two to choose from. The folder's name begins with its ticket's number.
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Mapping, Sequence

Row = dict[str, Any]

PLACES = ("docs/drawings", "drawings")  # in the repo
PLAY, ARCHIVE = "play", "archive"
CLOSED = ("done", "dropped")
KEYS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VERSION = re.compile(r"v([1-9][0-9]{0,3})([a-z]?)\.html")
INDEX, RIGHT = "index.html", "right.html"  # the page that switches between them, and what was built beside what was agreed
IS = {"idea": "is an idea", "needs decision": "needs a decision", "later": "is for later", "": "is open"}


def id_of(conversation: str, name: str) -> str:
    """What one that ae keeps is called on the list. All its versions are one."""
    return f"kept:{conversation}:{name}"


def versions(names: Iterable[str]) -> dict[int, list[str]]:
    """The files of each version, out of all that are right in the folder. Without any with such a name, its pages are the
    first version. A folder that has only what was built is no prototype."""
    names = sorted(names)
    found: dict[int, list[str]] = {}
    for name in names:
        if its := VERSION.fullmatch(name):
            found.setdefault(int(its[1]), []).append(name)
    if found:
        return dict(sorted(found.items()))
    pages = [name for name in names if name.lower().endswith(".html") and name != RIGHT]
    pages = [name for name in pages if name != INDEX] or pages
    return {1: pages} if pages else {}


def lettered(names: Sequence[str]) -> list[tuple[str, str]]:
    """The designs of one version, each with its letter: its own, if all have one."""
    own = [its[2].upper() if (its := VERSION.fullmatch(name)) else "" for name in names]
    return list(zip(own if all(own) else KEYS, names))


def ticket_of(path: str) -> str:
    """The number that a folder for drawings begins with, for that folder or a file in it."""
    found = re.search(r"(?:^|/)drawings/([1-9][0-9]{0,8})(?:-[^/]*)?(?:/|$)", path)
    return found[1] if found else ""


def stands(folder: str, files: Iterable[str], ticket: Mapping[str, Any] | None, others: Iterable[Mapping[str, Any]]) -> Row:
    """Whether it's in the archive by itself, and why. `others` are all tickets that are open.

    What was agreed on is often built by a ticket of its own, once the prototype's is done. That one names the version.
    """
    if ticket and ticket["status"] not in CLOSED:
        return {"archived": False, "why": f"Ticket {ticket['id']} {_is(ticket['status'])}"}
    files = "|".join(re.escape(one) for one in files)
    named = re.compile(rf"(?<![\w-])drawings/{re.escape(folder)}/(?:{files})(?![\w-])") if folder and files else None
    builds = [one["id"] for one in others if named and any(named.search(text) for text in (one["text"], *one["comments"]))]
    if builds:
        own = f"Ticket {ticket['id']} {_is(ticket['status'])}, still" if ticket else "Still"
        return {"archived": False, "why": f"{own} to be built by ticket{'s' if len(builds) > 1 else ''} {_and(builds)}"}
    if ticket:
        return {"archived": True, "why": f"Ticket {ticket['id']} {_is(ticket['status'])}"}
    return {"archived": False, "why": "No ticket says whether it's built"}


def called(folder: str) -> str:
    """A name out of the folder's, for one whose own page gives none."""
    words = " ".join(re.sub(r"^[0-9]+-", "", folder).split("-")).strip() or folder
    return words[:1].upper() + words[1:]


def moved(by_itself: bool, by_hand: str | None) -> tuple[bool, bool]:
    """Whether it's in the archive, with what the owner did. And whether that can be forgotten, as it would be there
    without it: from then on its ticket counts again."""
    if by_hand is None:
        return by_itself, False
    return by_hand == ARCHIVE, (by_hand == ARCHIVE) == by_itself


def _is(status: str) -> str:
    return IS.get(status, f"is {status}")


def _and(names: Sequence[str]) -> str:
    return f"{', '.join(names[:-1])} and {names[-1]}" if len(names) > 1 else names[0]
