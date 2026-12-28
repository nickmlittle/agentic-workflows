"""The folders outside a project that the owner opened for its lead: where things in them really are.

What may be read there is in `ae.rules.reading`. It's looked up anew for each question, as a link can change.
"""

from __future__ import annotations

import os
import re
import stat
from pathlib import Path
from typing import Iterable, Iterator, NamedTuple, Sequence

from ae import sessions, settings
from ae.rules import plainly, reading, worker

MOST = 5_000  # files and folders that ae goes through before a search
# Where a system keeps keys, besides what's in the home folder, and where a Mac has the whole disk by another name.
SYSTEMS = ("/etc", "/private/etc", "/Library/Keychains", "/System", "/.vol")
WORDS = re.compile(r"""'([^']*)'|"([^"]*)"|([^\s'";|&]+)""")  # of a command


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
        # As they're named, and wherever a link there leads. And by what the disk says, as one can have two names.
        mine = _on_disk(path)
        return (
            reading.may_open(path.parts, _parts(holds), _parts(apart))
            and not any(mine[0] in _on_disk(one) for one in (*holds, *apart))
            and not any(one.exists() and _on_disk(one)[0] in mine for one in apart))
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


def goes_over(text: str, at: str, folders: Sequence[str]) -> tuple[str, str]:
    """The open folder in which this command could show what stays shut there, and its name if the command has that.
    `at` is where it runs. Empty if ae doesn't see any."""
    for folder, place, names in _named(text, at, folders):
        if name := reading.shut(names):
            return folder, name
        if place.is_dir() and has_secrets(str(place)):
            return folder, ""
    return "", ""


def shut_there(text: str, at: str, folders: Sequence[str]) -> str:
    """The name of what's shut in an open folder, if a command or a path has one. Empty if not."""
    return next(filter(None, (reading.shut(names) for _, _, names in _named(text, at, folders))), "")


def _named(text: str, at: str, folders: Sequence[str]) -> Iterator[tuple[str, Path, tuple[str, ...]]]:
    """Each place in an open folder that's named there: that folder, the place, and the names on the way."""
    words = [text, *(next(filter(None, found.groups()), "") for found in WORDS.finditer(text))]
    for word in filter(None, words):
        try:
            place = Path(os.path.normpath(os.path.join(at, os.path.expanduser(plainly.before_globs(word)))))
            for one in dict.fromkeys((place, place.resolve())):  # by the name of a link, and where it leads
                for folder in folders:
                    if Path(folder) in (one, *one.parents):
                        yield folder, one, one.relative_to(folder).parts
        except (OSError, RuntimeError, ValueError):
            continue


def shut_name(text: str) -> str:
    """The secret file that a command or a path names. Empty if there's none."""
    for word in text.replace('"', " ").replace("'", " ").split():
        for name in word.replace("\\", "/").split("/"):
            if name and reading.kind([name]) == reading.SHUT:
                return name
    return ""


def _on_disk(path: Path) -> list[tuple[int, int]]:
    """What the disk knows this one by, and each folder above it."""
    found = []
    for one in (path, *path.parents):
        try:
            there = one.stat()
        except OSError:
            continue
        if there.st_ino:
            found.append((there.st_dev, there.st_ino))
    return found or [(0, 0)]


def _parts(paths: Iterable[Path]) -> list[tuple[str, ...]]:
    found = []
    for path in paths:
        found.append(path.parts)
        try:
            found.append(path.resolve().parts)
        except (OSError, RuntimeError):
            pass
    return found
