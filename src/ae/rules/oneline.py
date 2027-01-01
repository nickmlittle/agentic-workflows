"""Fixes started from one line of the owner's: held for a moment, and then started unless they stop it.

The lead says in one line what it's starting, and the parts. Nothing is pressed. What waits in this moment is a
"held start": `held` until it's due, `starting` while ae makes it, then `started`, or `dropped` with why.
"""

from __future__ import annotations

import re
from typing import Any, Mapping

from ae.errors import AeError

Row = Mapping[str, Any]

HOLD = 10  # seconds before it starts by itself
LATE = 60  # seconds after which one that ae was off for doesn't start by surprise
MOST = 8  # parts in one line
HELD, STARTING, STARTED, DROPPED = "held", "starting", "started", "dropped"
# Why one was dropped.
YOU, MORE, STOPPED, WAS_LATE, REPLACED = "you", "more", "stopped", "late", "replaced"


def says_no(words: str) -> bool:
    """Whether a message of theirs reads as "don't", as the signed-off drawing takes it."""
    return bool(re.match(r"\s*(no\b|stop|don't|do not|wait|cancel)", words, re.IGNORECASE))


def parts(given: Any) -> list[dict[str, Any]]:
    """The parts as the lead gave them, checked. Each is a fix or a small change, or changes a screen."""
    found = []
    for one in given if isinstance(given, list) else ():
        if not isinstance(one, Mapping):
            raise AeError("Each part has a `title`, and `what` it is.")
        title, what = " ".join(str(one.get("title") or "").split()), str(one.get("what") or "").strip()
        if not title or not what:
            raise AeError("Each part has a `title`, and `what` it is.")
        screen = bool(one.get("screen"))
        right = [" ".join(str(line).split()) for line in one.get("right") or () if str(line).strip()]
        if not screen and not right:
            raise AeError(f"Say how they'd see that “{title}” is right, in `right`.")
        found.append({"title": title, "what": what, "right": right, "screen": screen, "out": False})
    if not found:
        raise AeError("Give what's to be started, in `parts`.")
    if len(found) > MOST:
        raise AeError(f"That's more than {MOST} at once. Start what comes first, and the rest after.")
    return found


def text(part: Row) -> str:
    """What its ticket says."""
    right = "".join(f"\n- {line}" for line in part["right"])
    return f"{part['what']}\n\nRight when:{right}" if right else part["what"]
