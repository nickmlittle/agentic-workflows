"""What a lead's own tools and commands could show of its project's files that usually hold secrets.

Which files those are is in `shut`, as for every other agent, and what a command does in `ae.rules.shows`. A lead has no
sandbox. So this is asked before each step, with the files as they are then. Its two answers are a reason not to do it,
which the lead is told, and what the owner has to know when they're asked.
"""

from __future__ import annotations

import glob
import os
import re
import unicodedata
from contextlib import suppress
from fnmatch import fnmatchcase
from functools import cached_property
from itertools import islice
from pathlib import Path
from typing import Iterable, NamedTuple, Sequence

from ae.errors import AeError
from ae.rules import secrets, shows
from ae.rules.plainly import GLOB, before_globs
from ae.service import shut
from ae.worktrees import _ask

MOST_NAMES = 4
MOST_GLOBBED = 5_000  # of what `*` stands for


class Held(NamedTuple):
    no: str = ""
    asks: str = ""


NOTHING = Held()
CANT_LOOK = Held(asks="ae couldn't look whether this shows a file that may hold a secret.")


def places(folders: Sequence[Path]) -> list[Path]:
    """Every shut file in these, by its own place."""
    return list(dict.fromkeys(one for folder in folders if folder.is_dir() for one in shut.every(folder)))


def at_start(folders: Sequence[Path]) -> list[Path]:
    """For a tool's own rules. If ae can't look into one of the folders, `command` and the others say so later."""
    found = []
    for folder in folders:
        with suppress(AeError, OSError, RuntimeError, ValueError):
            found += places([folder])
    return list(dict.fromkeys(found))


def every(folders: Sequence[Path]) -> list[str]:
    """What the owner and the lead call them. They're shut also if ae can't say which."""
    try:
        return _Files(folders).every()
    except (AeError, OSError, RuntimeError, ValueError):
        return []


def command(text: str, at: str, folders: Sequence[Path], powershell: bool = False) -> Held:
    try:
        files = _Files(folders)
        found = shows.command(text, at, files, powershell)
    except (AeError, OSError, RuntimeError, ValueError):
        return CANT_LOOK
    if not found.names:
        return NOTHING
    if found.plainly:
        return Held(no=_no(found.names))
    return Held(asks=_asks(found.names, found.sure))


def surely(text: str, at: str, folders: Sequence[Path], powershell: bool = False) -> str:
    """What a command would surely show, for one that's told no. Empty if there's nothing, or ae can't be sure."""
    found = shows.command(text, at, _Files(folders), powershell)
    names = found.names if found.plainly else [one for one in found.names if not _left_out(text, one)]
    return _some(names) if names and found.sure else ""


def _left_out(search: str, name: str) -> bool:
    """Whether a search through folders doesn't open this one: `rg` leaves out what begins with a dot, and `grep` all but what it includes."""
    last = name.rsplit("/", 1)[-1]
    if re.match(r"\s*(?:cd [^;&|]+(?:&&|;)\s*)?rg\b", search):
        return last.startswith(".") and not re.search(r"(?<!\S)(?:-\w*[u.]|--hidden|--no-ignore|--unrestricted|-g|--i?glob)", search)
    includes = re.findall(r"--include[= ][\"']?([^\s\"']+)", search)
    return bool(includes) and len(re.findall(r"\bgrep\b", search)) == 1 and not any(fnmatchcase(last, one) for one in includes)


def reading(path: str, at: str, folders: Sequence[Path]) -> Held:
    """With its own tool for that."""
    try:
        found = _Files(folders).named(at, path, plain=True)
    except (AeError, OSError, RuntimeError, ValueError):
        return CANT_LOOK
    return Held(no=_no(found)) if found else NOTHING


def searching(pattern: str, where: str, at: str, folders: Sequence[Path], known: Iterable[Path] | None = None) -> Held:
    """With its own tool for that. That leaves out what its rules have: what's `known`, which it was given when it began,
    and the usual `.env` files wherever they come. With None its rules don't count."""
    try:
        files = _Files(folders, known)
        found = [*files.named(at, where or ".", plain=True), *files.below(at, where or ".")]
    except (AeError, OSError, RuntimeError, ValueError):
        return CANT_LOOK
    return Held(asks=_asks(list(dict.fromkeys(found)), True)) if found else NOTHING


def _no(found: Sequence[str]) -> str:
    one = len(found) == 1
    return (f"ae keeps {_some(found)} shut, as {'its name says that it' if one else 'their names say that they'} may hold a secret. "
            "Nothing was read, and a yes from the owner wouldn't change that. Tell the owner so in plain words if you need it. "
            "Don't look for another way.")


def _asks(found: Sequence[str], sure: bool) -> str:
    begins = "This could show" if sure else "ae can't tell whether this shows"
    why = "By its name it may hold a secret" if len(found) == 1 else "By their names they may hold secrets"
    return f"{begins} what's in {_some(found)}. {why}, and what the lead reads goes to the company of its AI tool."


def _some(found: Sequence[str]) -> str:
    shown = [f"“{one}”" for one in found[:MOST_NAMES]]
    more = len(found) - len(shown)
    if more:
        return f"{', '.join(shown)} and {more:,} more"
    return " and ".join(filter(None, [", ".join(shown[:-1]), shown[-1]]))


def _name(folders: Sequence[Path], path: Path) -> str:
    """Someone else can have named it, so nothing in it looks like more than a name."""
    inside = next((path.relative_to(one) for one in map(_real, folders) if one in path.parents), path)
    name = "".join(letter if letter.isprintable() and letter not in "`“”" else "?" for letter in inside.as_posix())
    return name if len(name) <= 120 else f"…{name[-120:]}"


def _real(folder: Path) -> Path:
    return folder.resolve()


Id = tuple[int, int]  # of a file, whatever it's called there: by a link, in other capitals or by a second name


class _Files:
    """As `shows.Files`. It opens none of them."""

    def __init__(self, folders: Sequence[Path], known: Iterable[Path] | None = None) -> None:
        has = set(known or ())
        self._folders = folders
        self._shut = [one for one in places(folders) if one not in has and (known is None or not _is_env(one.name))]
        # One that's shut by its name alone, as git has it with that content.
        self._by_name = [] if known is not None else [
            one for folder in folders if folder.is_dir() for one in shut.by_name(folder) if one not in self._shut]
        self._tops: dict[str, str] = {}

    @cached_property
    def _ids(self) -> dict[Id, str]:
        return {id: self._name(one) for one in (*self._by_name, *self._shut) if (id := _id(one))}

    @cached_property
    def _in(self) -> dict[Id, list[str]]:
        """Each folder with a shut one somewhere in it."""
        folders: dict[Path, list[str]] = {}
        for one in self._shut + self._by_name:
            for folder in one.parents:
                folders.setdefault(folder, []).append(self._name(one))
        found: dict[Id, list[str]] = {}
        for folder, inside in folders.items():
            if id := _id(folder):
                found.setdefault(id, []).extend(inside)
        return found

    def _name(self, path: Path) -> str:
        return _name(self._folders, path)

    def every(self) -> list[str]:
        return [self._name(one) for one in (*self._shut, *self._by_name)]

    def named(self, at: str, word: str, plain: bool = False) -> list[str]:
        found = []
        if not plain and GLOB.search(word):
            found += [one for path in self._globbed(at, word) for one in self._is(path)]
            return list(dict.fromkeys([*found, *self._like(at, word)]))
        return self._is(_at(at, word))

    def below(self, at: str, word: str) -> list[str]:
        paths = self._globbed(at, word) if GLOB.search(word) else [_at(at, word)]
        found = [one for path in paths if (id := _id(path)) for one in self._in.get(id, ())]
        # A folder that's shut as a whole, or one in it.
        return list(dict.fromkeys([*found, *(one for path in paths if path.is_dir() for one in self._is(path))]))

    def is_there(self, at: str, word: str) -> bool:
        return _id(_at(at, word)) is not None

    def is_folder(self, at: str, word: str) -> bool:
        return _at(at, word).is_dir()

    def followed(self, at: str) -> list[str]:
        """Not those whose content was committed, as git shows nothing else of them."""
        if not self._shut or not self.has_git(at):
            return []
        folder = Path(self._tops[at])
        said = _ask(folder, "ls-files", "-z")
        if said.returncode:
            return self.every()
        found = []
        for one in said.stdout.split("\0"):
            # Only for one with such a name, as a project can have very many files.
            if one and not self._last_names.isdisjoint(_plain(one).split("/")):
                path = folder / one
                # It may be in a folder that's shut as a whole.
                found += [self._ids[id] for place in (path, *path.parents) if (id := _id(place)) in self._changed][:1]
        return list(dict.fromkeys(found))

    def has_git(self, at: str) -> bool:
        if at not in self._tops:
            top = _ask(Path(at), "rev-parse", "--show-toplevel")
            self._tops[at] = "" if top.returncode else top.stdout.rstrip("\r\n")
        return bool(self._tops[at])

    def is_content(self, at: str, word: str) -> bool:
        return _ask(Path(at), "cat-file", "-t", word).stdout.strip() == "blob"

    def goes_to(self, at: str, word: str) -> str:
        if word.startswith("-") or not word:
            return ""
        there = _at(at, word)
        named = Path(os.path.normpath(there))  # a shell goes back to where a link is
        return str(there) if there.is_dir() and _id(there) == _id(named) else ""

    @cached_property
    def _changed(self) -> set[Id]:
        return {id for one in self._shut if (id := _id(one))}

    @cached_property
    def _last_names(self) -> set[str]:
        return {_plain(one.name) for one in self._shut}

    def _is(self, path: Path) -> list[str]:
        id = _id(path)
        if id is None:
            return []
        if id in self._ids:
            return [self._ids[id]]
        # In a folder that's shut as a whole.
        whole = [self._ids[its] for folder in path.resolve().parents if (its := _id(folder)) and its in self._ids]
        return whole[:1]

    def _globbed(self, at: str, word: str) -> list[Path]:
        home, rest = (str(Path.home()), word[2:]) if word.startswith("~/") else (at, word)
        found = list(islice(glob.iglob(os.path.join(glob.escape(home), rest)), MOST_GLOBBED + 1))
        if len(found) > MOST_GLOBBED:
            raise AeError("That's more than ae looks through.")
        return [Path(one) for one in found]

    def _like(self, at: str, word: str) -> list[str]:
        """By the names alone. A shell can be told that `*` also stands for what begins with a dot, or for other capitals."""
        start = before_globs(word)
        wanted = [*_parts(_at(at, start).resolve()), *map(_plain, word[len(start) if start != "." or word[:1] == "." else 0:].split("/"))]
        wanted = [one for one in wanted if one and one != "."]
        return [self._name(one) for one in (*self._shut, *self._by_name) if len(parts := _parts(one)) == len(wanted)
                and parts[:1] == wanted[:1] and all(map(fnmatchcase, parts[1:], wanted[1:]))]


def _at(at: str, word: str) -> Path:
    """`..` stays in it, as after a link that leads to where the link does."""
    return Path(at, os.path.expanduser(word))


def _id(path: Path) -> Id | None:
    try:
        found = os.stat(path)
    except (OSError, ValueError):
        return None
    return found.st_dev, found.st_ino


def _is_env(name: str) -> bool:
    return any(fnmatchcase(name.lower(), one) for one in secrets.ENV_FILES)


def _plain(name: str) -> str:
    return unicodedata.normalize("NFC", name).casefold()


def _parts(path: Path) -> list[str]:
    return [_plain(one) for one in path.parts]
