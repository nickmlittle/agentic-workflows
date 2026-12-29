"""From which folder a worker's command is judged that no sandbox holds: where it begins, or where a `cd` in front of it goes.
That's only ever the agent's own folder or one in it."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import NamedTuple

from ae.rules import commands, reading
from ae.sessions.program import WINDOWS


class Stand(NamedTuple):
    command: str  # without the `cd`, and empty if there's nothing after it
    at: Path
    root: Path  # the agent's own folder

    def is_ours(self) -> bool:
        """Whether git uses the project's own repo there. Another one's settings can make it run something, and an agent could
        have written those."""
        return not any((one / ".git").exists() or (one / "HEAD").exists() and (one / "objects").exists()
                       for one in (self.at, *self.at.parents) if self.root in one.parents)


def stand(command: str, begins: str, folder: Path, powershell: bool = False) -> Stand | None:
    """None if it's somewhere else than in this folder, or if ae can't tell. `begins` is where its shell is by now. If the tool
    doesn't say, a command is judged from the folder itself, and its `cd` stays in it, which goes nowhere by itself."""
    root = folder.resolve()
    if not begins:
        return Stand(command, root, root)
    at = _inside(Path(begins), root)
    found = commands.goes_into(command, powershell)
    if at and found:
        word, command = found
        at = _goes(at, word, root, powershell)
    return Stand(command, at, root) if at else None


def at_top(command: str, begins: str, folder: Path) -> str:
    """What runs in the folder itself, without a `cd` to it. Empty if it runs elsewhere, also in a folder in it: a standing yes
    isn't for there."""
    found = stand(command, begins, folder)
    return found.command if found and found.at == found.root else ""


def _goes(at: Path, word: str, root: Path, powershell: bool) -> Path | None:
    if WINDOWS:
        if not powershell and (drive := re.fullmatch(r"/([A-Za-z])(/.*)?", word)):  # as Git Bash calls it
            word = f"{drive[1]}:{drive[2] or '/'}"
        if not reading.is_alike_on_windows(word):
            return None
    there = _inside(at / word, root)
    # A shell goes by the name: after a link, `..` is where the link is.
    return there if there and there == _inside(Path(os.path.normpath(at / word)), root) else None


def _inside(path: Path, root: Path) -> Path | None:
    """The folder that this really is, wherever a link leads, if it's there and in `root`."""
    try:
        real = None if str(path).startswith(("//", "\\\\")) else path.resolve()
        return real if real and (real == root or root in real.parents) and real.is_dir() else None
    except (OSError, RuntimeError, ValueError):
        return None
