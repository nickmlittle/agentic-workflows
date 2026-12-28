"""The folders outside a project that the owner opened for its lead: where things in them really are.

What may be read there is in `ae.rules.reading`. It's looked up anew for each question, as a link can change.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import Iterable, NamedTuple, Sequence

from ae import sessions, settings
from ae.rules import reading, worker

# Where a system keeps keys, besides what's in the home folder.
MOST = 5_000  # files and folders that ae goes through before a search
SYSTEMS = ("/etc", "/private/etc", "/Library/Keychains")


class Answer(NamedTuple):
    how: str  # as `reading` has it
    place: str = ""  # with a yes to one place: where it really is
    name: str = ""  # with `SHUT`: what's shut


def may_open(folder: str, ours: Iterable[Path]) -> bool:
    """Whether ae offers this one, and still goes by a yes to it. `ours` are the project's own folders."""
    path, home = Path(folder), Path.home()
    try:
        if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_dir():
            return False
        holds = [home, *ours]
        apart = [settings.config_dir(), settings.data_dir(), *map(Path, SYSTEMS),
                 *(home / name for name in (*worker.SIGN_INS, *worker.REMEMBERS))]
        # As they're named, and wherever a link there leads.
        return reading.may_open(path.parts, _parts(holds), _parts(apart))
    except (OSError, RuntimeError, ValueError):
        return False


def may_read(asks: sessions.Asks, folders: Sequence[str], built_in: Sequence[str] = ()) -> Answer:
    """Whether all that it asks to read is in one of these. `built_in` are the worktrees that ae gave to builders.

    A builder could change a link there between this look and the reading. So what's in a worktree is only read by a
    tool that takes the real place from here, and never by a command, which looks for it by name once more.
    """
    if not folders or asks.about != sessions.PERMISSION or not asks.usual:
        return Answer(reading.ASK)
    if asks.what == sessions.READ:
        named = (asks.text,) if reading.is_whole(asks.text) else ()
    elif asks.what == sessions.SEARCH:
        named = reading.searched(asks.where)
        if named and named[0] != asks.where and os.path.lexists(asks.where):
            named = ()  # `*` is a letter in the name of a file here
    elif asks.what == sessions.RUN and not asks.where:
        named = reading.places(asks.text)
    else:
        named = ()
    lists = asks.what == sessions.SEARCH or asks.what == sessions.RUN and asks.text.split()[:1] == ["ls"]
    found = [_look(one, folders, lists) for one in named]
    shut = next((one for one in found if one.how == reading.SHUT), None)
    if shut:
        return shut
    if not found or any(one.how != reading.YES for one in found):
        return Answer(reading.ASK)
    alone = asks.what == sessions.READ or asks.what == sessions.SEARCH and named[0] == asks.where
    if not alone and any(_is_built_in(Path(path), built_in) for one in zip(named, found) for path in (one[0], one[1].place)):
        return Answer(reading.ASK)
    return Answer(reading.YES, found[0].place if alone else "")


def _is_built_in(path: Path, worktrees: Sequence[str]) -> bool:
    """Whether it's in a worktree, by ae's own records or by what git leaves there: a file, and not a folder."""
    known = {Path(one) for one in worktrees if one} | {Path(one).resolve() for one in worktrees if one}
    return any(one in known or (one / ".git").is_file() for one in (path, *path.parents))


def _look(named: str, folders: Sequence[str], lists: bool) -> Answer:
    path = Path(named)
    try:
        real = path.resolve(strict=True)
        folder = next((Path(one) for one in folders if Path(one) in (real, *real.parents)), None)
        if folder is None:
            return Answer(reading.ASK)
        below = real.relative_to(folder).parts
        # A link in there can have the name of a secret too.
        for names in (below, path.relative_to(folder).parts if folder in path.parents else (path.name,) if real != folder else ()):
            how = reading.kind(names)
            if how != reading.YES:
                return Answer(how, name=reading.shut(names))
        at = folder
        for name in below:  # as the disk has it. Another spelling, such as SECRET~1 on Windows, could hide what it is
            if name not in os.listdir(at):
                return Answer(reading.ASK)
            at /= name
        mode = real.stat().st_mode
        fine = stat.S_ISREG(mode) or lists and stat.S_ISDIR(mode)
        return Answer(reading.YES, str(real)) if fine else Answer(reading.ASK)
    except (OSError, RuntimeError, ValueError):
        return Answer(reading.ASK)


def has_secrets(folder: str) -> bool:
    """Whether something in there is to stay shut. Also if there's too much in it to be sure."""
    seen = 0

    def fails(error: OSError) -> None:
        raise error

    try:
        for _, folders, names in os.walk(folder, onerror=fails):  # it follows no links, and nor does a search
            seen += len(folders) + len(names)
            if seen > MOST or any(reading.kind([name]) != reading.YES for name in (*folders, *names)):
                return True
        return False
    except OSError:
        return True


def shut_name(text: str) -> str:
    """The secret file that a command or a path names. Empty if there's none."""
    for word in text.replace('"', " ").replace("'", " ").split():
        for name in word.replace("\\", "/").split("/"):
            if name and reading.kind([name]) == reading.SHUT:
                return name
    return ""


def _parts(paths: Iterable[Path]) -> list[tuple[str, ...]]:
    found = []
    for path in paths:
        found.append(path.parts)
        try:
            found.append(path.resolve().parts)
        except (OSError, RuntimeError):
            pass
    return found
