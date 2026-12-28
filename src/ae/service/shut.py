"""The files in a project that are shut for agents and for what the checks run, each by its own place.

What a name means is in `ae.rules.secrets`. This looks at which of those files are there, and leaves out those whose
content git has in the last commit: an agent can read that from git, and builds need it, such as made-up keys for tests.
ae compares the content itself. So a name that was put in git without it opens nothing, whatever the index says.

It opens such files only for that, and gives nothing but their places.
"""

from __future__ import annotations

import hashlib
import os
from itertools import islice
from pathlib import Path
from typing import Iterable, Iterator

from ae import process
from ae.errors import AeError
from ae.rules import secrets
from ae.worktrees import _ask, _git_folders

OWN = ".git"
MANY = 100  # in one folder for secrets. Then the folder is shut, and not each file
MOST = 2_000  # places. A sandbox takes only so much
BEHIND_A_LINK = 20_000  # files that ae looks at in a folder outside, as a link can lead to a whole disk


def around(folder: Path) -> list[Path]:
    """In this worktree, and in the project's main folder, which an agent and the checks can read too."""
    folder = folder.resolve()
    main = _main_of(folder)
    found = list(dict.fromkeys([*inside(folder, main), *(inside(main) if main and main != folder else ())]))
    if len(found) > MOST:
        raise AeError(f"{len(found):,} files in {folder} and its main folder may hold a secret, by their names. That's more "
                      "than a sandbox can shut, so nothing runs there.",
                      "Commit those that hold none, or put them together in a folder called `secrets`.")
    return found


def inside(folder: Path, main: Path | None = None) -> list[Path]:
    """In this folder. What `main` ignores counts as ignored here too, as an agent can't change that."""
    folder = folder.resolve()
    named, outside = _named(folder)
    if not named and not outside:
        return []
    committed = _committed(folder)
    shut: dict[Path, None] = {}
    for name in of(named, folder, main):
        for path in _what_it_is(folder, folder / name):
            if not _is_committed(path, committed):
                shut[path] = None
    _whole_folders(folder, named, shut)
    shut.update(dict.fromkeys(path for path in outside if not _is_committed(path, committed)))
    return list(shut)


def of(names: Iterable[str], folder: Path, main: Path | None = None, packages: bool = False) -> list[str]:
    """Those of these files in this folder that may hold a secret, by their names. What git can't tell of, such as code
    in a submodule, counts as ignored: a `.git` that an agent put there would look the same."""
    names = list(names)
    unsure = {name: secrets.source_of(name) for name in names if not secrets.may_hold(name, packages=packages)
              and secrets.may_hold(name, True, packages)}
    asked = list(dict.fromkeys(unsure.values()))
    ignored = _ignored(folder, asked) | (_ignored(main, asked) if main and main != folder else set())
    return [name for name in names if secrets.may_hold(name, unsure.get(name) in ignored, packages)]


def _main_of(folder: Path) -> Path | None:
    _, shared = _git_folders(folder) or (None, None)
    return shared.parent.resolve() if shared and shared.name == OWN else None


def _named(folder: Path) -> tuple[list[str], list[Path]]:
    """Every file in there with such a name, and those that a link with another name leads to."""
    named, outside = [], []
    for inside, name, is_folder in _walk(folder):
        if secrets.may_hold(f"{inside}{name}", ignored=True):
            named.append(f"{inside}{name}")
            continue
        path = folder / inside / name
        if not path.is_symlink():
            continue
        real = path.resolve()
        if real == folder or folder in real.parents or real in folder.parents or secrets.is_installed(real.parts):
            continue  # it's looked at where it is, or holds all that an agent works on, or is something installed
        if not is_folder:
            outside += [real] * secrets.may_hold(f"{real.parent.name}/{real.name}")
        else:
            there = (f"{at}{each}" for at, each, _ in islice(_walk(real), BEHIND_A_LINK))
            outside += [(real / one).resolve() for one in there if secrets.may_hold(f"{real.name}/{one}")]
    return named, [one for one in outside if one != folder and one not in folder.parents and folder not in one.parents]


def _walk(folder: Path) -> Iterator[tuple[str, str, bool]]:
    """Each file: the folder it's in, its name, and whether it's a link to a folder. That one's name ends in `/`."""
    for at, folders, files in os.walk(folder):
        inside = "" if at == str(folder) else f"{Path(at).relative_to(folder).as_posix()}/"
        links = [one for one in folders if os.path.islink(os.path.join(at, one))]
        folders[:] = [one for one in folders if one != OWN and one.lower() not in secrets.PACKAGES]
        yield from ((inside, f"{one}/", True) for one in links)
        yield from ((inside, one, False) for one in files)


def _what_it_is(folder: Path, path: Path) -> Iterable[Path]:
    """The file, or for a link what that leads to: a sandbox goes by where a file really is."""
    if not path.is_symlink():
        return [path]
    real = path.resolve()
    if real in (folder, *folder.parents) or secrets.is_installed(real.parts):
        return []  # all that an agent works on, or something installed
    if folder in real.parents and real.is_dir():
        return [one for one in real.rglob("*") if one.is_file() and not one.is_symlink()]
    return [real]


def _whole_folders(folder: Path, named: Iterable[str], shut: dict[Path, None]) -> None:
    """In place of very many files in a folder for secrets, that folder, if all of them are shut."""
    each: dict[str, list[Path]] = {}
    for name in named:
        parts = name.split("/")
        top = next((at for at in range(1, len(parts)) if secrets.usual("/".join([*parts[:at], ""]))), 0)
        if top and ".env" not in parts[:top]:  # which can be a Python environment
            each.setdefault("/".join(parts[:top]), []).append(folder / name)
    for name, files in each.items():
        if len(files) > MANY and all(file in shut for file in files):
            for file in files:
                del shut[file]
            shut[folder / name] = None


def _committed(folder: Path) -> set[str]:
    """The ids of all content in the last commit. Nothing if there's no commit, or no git."""
    said = _ask(folder, "ls-tree", "-r", "-z", "HEAD")
    return set() if said.returncode else {line.split("\t", 1)[0].split()[2] for line in said.stdout.split("\0") if line}


def _is_committed(path: Path, committed: set[str]) -> bool:
    """Also in a file of another name, as a build copies some."""
    if not committed:
        return False
    try:
        there = path.read_bytes()
    except OSError:
        return False
    like = next(iter(committed))
    # git may write other ends of lines than it keeps.
    return bool({_id(there, like), _id(there.replace(b"\r\n", b"\n"), like)} & committed)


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
