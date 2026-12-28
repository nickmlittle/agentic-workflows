"""The files in a project that are shut for agents and for what the checks run, each by its own place.

What a name means is in `ae.rules.secrets`. This looks at which of those files are there, and leaves out what git has
with exactly that content: an agent can read that from git, and builds need it, such as made-up keys for tests. ae
compares the content itself. So a name that was put in git without it opens nothing, whatever the index says.

It opens such files only for that, and gives nothing but their places.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Collection, Iterable

from ae import process
from ae.rules import secrets
from ae.worktrees import _ask, _git_folders

OWN = ".git"


def around(folder: Path) -> list[Path]:
    """In this worktree, and in the project's main folder, which an agent and the checks can read too."""
    folder = folder.resolve()
    main = _main_of(folder)
    return list(dict.fromkeys([*inside(folder, main), *(inside(main) if main and main != folder else ())]))


def inside(folder: Path, main: Path | None = None) -> list[Path]:
    """In this folder. What `main` ignores counts as ignored here too, as an agent can't change that."""
    folder = folder.resolve()
    named, nested = _named(folder)
    if not named:
        return []
    found: dict[Path, None] = {}
    committed = _committed(folder)
    for name in of(named, folder, main, nested):
        for path in _what_it_is(folder, folder / name):
            if not _is_committed(folder, path, committed):
                found[path] = None
    return list(found)


def of(names: Iterable[str], folder: Path, main: Path | None = None, nested: Collection[str] = ()) -> list[str]:
    """Those of these files in this folder that may hold a secret, by their names. git isn't asked about the `nested`."""
    names = list(names)
    unsure = [name for name in names if not secrets.may_hold(name) and name not in nested and secrets.may_hold(name, True)]
    ignored = _ignored(folder, unsure) | (_ignored(main, unsure) if main and main != folder else set())
    return [name for name in names if secrets.may_hold(name, name in ignored)]


def _main_of(folder: Path) -> Path | None:
    _, shared = _git_folders(folder) or (None, None)
    return shared.parent.resolve() if shared and shared.name == OWN else None


def _named(folder: Path) -> tuple[list[str], set[str]]:
    """Every file with such a name, and those of them in another repo in there, such as a submodule. git isn't asked
    about these, as that repo's own settings could have it run something."""
    named, nested, others = [], set(), []
    for at, folders, files in os.walk(folder):
        here = Path(at)
        inside = "" if here == folder else f"{here.relative_to(folder).as_posix()}/"
        if here != folder and (OWN in folders or OWN in files):
            others.append(here)
        links = [f"{one}/" for one in folders if os.path.islink(os.path.join(at, one))]  # as a folder, by its name
        folders[:] = [one for one in folders if one != OWN and one.lower() not in secrets.PACKAGES]
        for one in (*files, *links):
            name = f"{inside}{one}"
            if secrets.may_hold(name, ignored=True):
                named.append(name)
                if any(other in (here, *here.parents) for other in others):
                    nested.add(name)
    return named, nested


def _what_it_is(folder: Path, path: Path) -> Iterable[Path]:
    """The file, or for a link what that leads to: a sandbox goes by where a file really is."""
    if not path.is_symlink():
        return [path]
    real = path.resolve()
    if real in (folder, *folder.parents) or any(one.lower() in secrets.PACKAGES for one in real.parts):
        return []  # all that an agent works on, or something installed
    if folder in real.parents and real.is_dir():
        return [one for one in real.rglob("*") if one.is_file() and not one.is_symlink()]
    return [real]


def _committed(folder: Path) -> dict[str, str]:
    """The id of each file's content in the last commit. Nothing if there's no commit, or no git."""
    said = _ask(folder, "ls-tree", "-r", "-z", "HEAD")
    if said.returncode:
        return {}
    files = (line.split("\t", 1) for line in said.stdout.split("\0") if line)
    return {name: about.split()[2] for about, name in files}


def _is_committed(folder: Path, path: Path, committed: dict[str, str]) -> bool:
    known = committed.get(path.relative_to(folder).as_posix()) if folder in path.parents else None
    if not known:
        return False
    try:
        there = path.read_bytes()
    except OSError:
        return False
    # git may write other ends of lines than it keeps.
    return known in (_id(there, known), _id(there.replace(b"\r\n", b"\n"), known))


def _id(content: bytes, like: str) -> str:
    kind = hashlib.sha256 if len(like) == 64 else hashlib.sha1
    return kind(b"blob %d\0" % len(content) + content).hexdigest()


def _ignored(folder: Path, names: list[str]) -> set[str]:
    """Which of these git ignores there, also if it follows them. One that it can't tell of counts as ignored."""
    if not names:
        return set()
    said = process.run(["git", "-c", "core.fsmonitor=false", "check-ignore", "--no-index", "-z", "--stdin"], cwd=folder,
                       text="".join(f"{name}\0" for name in names))
    if said.returncode in (0, 1):
        return {name for name in said.stdout.split("\0") if name}
    return {names[0]} if len(names) == 1 else {one for name in names for one in _ignored(folder, [name])}
