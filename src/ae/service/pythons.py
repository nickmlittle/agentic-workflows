"""Which Python a project's tests are run with, where a standing yes names it by its path.

One somewhere else stays what it is: an agent can't change files there. One in the folder that the agent works in, such
as `.venv`, can be made anew there. So the yes also names the Python that it's made from, and counts while it's that one.
What's installed in it can change all the same, as can the tests themselves. The question says so.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from ae import sessions
from ae.rules import commands
from ae.sessions import _is_in

INSIDE = (
    "This Python is in the folder that it works in, so what's installed there can be changed by whoever works in it. A yes for "
    "good counts only while that's made from the same Python.")


def made_from(folder: Path, python: str) -> str | None:
    """Empty if it isn't in this folder, and None if ae can't tell."""
    try:
        root, place = folder.resolve(), folder / python
        real = place.resolve(strict=True)
        if not any(_is_in(one, its) for one in (place, place.parent.resolve(), real) for its in (folder, root)):
            return ""
        if not _is_in(real, root):  # a link, as on a Mac
            return str(real) if str(real).isprintable() else None
        told = (place.parent.parent / "pyvenv.cfg").read_text(encoding="utf-8")
        homes = [said.strip() for name, _, said in (line.partition("=") for line in told.splitlines()) if name.strip().lower() == "home"]
        home = Path(homes[0]) if len(homes) == 1 and homes[0].isprintable() else None
        return str(home) if home and home.is_absolute() and home.is_dir() and not _is_in(home.resolve(), root) else None
    except (OSError, ValueError, RuntimeError):
        return None


def offered(asks: sessions.Asks, made_from: Callable[[str], str | None]) -> dict[str, Any]:
    """What the question gets from ae: which yes for good there can be, if any. `made_from` is as above, for its folder."""
    if asks.what != sessions.RUN or not asks.usual:
        return {}
    always = commands.may_stand(asks.text, made_from)
    return {"always": always, **({"note": " ".join(filter(None, (asks.note, INSIDE)))} if commands.MADE_FROM in always else {})}
