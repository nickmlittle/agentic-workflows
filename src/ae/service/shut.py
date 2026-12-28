"""The files in a project that are shut for agents and for what the checks run, each by its own place.

What a name means is in `ae.rules.secrets`. This looks at which of those files are there, and leaves out those whose
content git has in the last commit: an agent can read that from git, and builds need it, such as made-up keys for tests.
ae compares the content itself. So a name that was put in git without it opens nothing, whatever the index says.

It opens such files only for that, and gives nothing but their places.
"""

from __future__ import annotations

import hashlib
import os
import stat
from fnmatch import fnmatchcase
from itertools import islice
from pathlib import Path
from typing import Iterable, Iterator

from ae import process
from ae.errors import AeError
from ae.rules import secrets
from ae.worktrees import _ask, _git_folders

OWN = ".git"
ANYTHING = "ae-asks-about-this"  # no file: whether git would ignore any in that folder
PUT_THERE = (*secrets.BUILT, *secrets.VENDORED)
MANY = 100  # in one folder for secrets. Then the folder is shut, and not each file
# As tried with Codex 0.180.0 on a Mac, which takes the least: over 650 places with short names, and 400 with long ones.
MOST = 500  # places
LETTERS = 150_000  # of all places together
LARGE = 10_000_000  # bytes. Of a larger file ae only looks for exactly the same content
BEHIND_A_LINK = 20_000  # files that ae looks at in a folder outside, as a link can lead to a whole disk


def every(folder: Path) -> list[Path]:
    """In this worktree, and in the project's main folder, which an agent and the checks can read too."""
    folder = folder.resolve()
    main = main_of(folder)
    return list(dict.fromkeys([*inside(folder, main), *(inside(main) if main and main != folder else ())]))


def around(folder: Path) -> list[Path]:
    """The same, for a sandbox, which only takes so many."""
    found = every(folder)
    if len(found) > MOST or sum(len(str(one)) for one in found) > LETTERS:
        raise AeError(f"{len(found):,} files in {folder} and its main folder may hold a secret, by their names. That's more "
                      "than a sandbox can shut, so nothing runs there.",
                      "Commit those that hold none, or keep the others outside of the project.")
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


def by_name(folder: Path) -> list[Path]:
    """The `.env` files in there that are shut by their names alone, also if git has them."""
    folder = folder.resolve()
    return [folder / inside / name for inside, name, _ in _walk(folder)
            if any(fnmatchcase(name.lower(), one) for one in secrets.ENV_FILES)]


def of(names: Iterable[str], folder: Path, main: Path | None = None, packages: bool = False) -> list[str]:
    """Those of these files in this folder that may hold a secret, by their names. What git can't tell of, such as code
    in a submodule, counts as ignored: a `.git` that an agent put there would look the same."""
    names = list(names)
    unsure = {name: secrets.source_of(name) for name in names if not secrets.may_hold(name, packages=packages)
              and secrets.may_hold(name, True, packages)}
    asked = list(dict.fromkeys(unsure.values()))
    ignored = _ignored(folder, asked) | (_ignored(main, asked) if main and main != folder else set())
    made = {} if packages else _made(names, folder)
    found = {name for name in names if secrets.may_hold(name, unsure.get(name) in ignored, packages, made.get(name, ""))}
    # A build of the owner's own can have put a copy of a shut file there, with the real thing in it.
    shut = {_last(name) for name in found}
    return [name for name in names if name in found or name in made and _last(name) in shut
            and _last(made[name]) in secrets.BUILT]


def _made(names: Iterable[str], folder: Path) -> dict[str, str]:
    """Those in a folder for what was built or installed that git ignores as a whole, with that folder. What git can't tell
    of doesn't count, and no link, as that can lead to anything.

    In a folder that git ignores itself, no rule can let anything through again. If it's only what's in there that is
    ignored, as with `vendor/*`, that has to be so for the folder in it too: `!vendor/ours/` is the project's own."""
    can = {name: found for name in names if (found := secrets.made_in(name)) and not (folder / name).is_symlink()}
    nexts = {(name, one): f"{one}/{name[len(one) + 1:].split('/')[0]}" for name, found in can.items() for one in found
             if "/" in name[len(one) + 1:]}
    asked = dict.fromkeys(each for found in can.values() for one in found for each in (one, f"{one}/{ANYTHING}"))
    ignored = _ignored(folder, [*asked, *dict.fromkeys(nexts.values())], unsure=False)

    def whole(name: str, one: str) -> bool:
        return one in ignored or f"{one}/{ANYTHING}" in ignored and nexts.get((name, one)) in ignored

    first = {name: next((one for one in found if whole(name, one)), "") for name, found in can.items()}
    return {name: one for name, one in first.items() if one}


def _last(name: str) -> str:
    return name.rpartition("/")[2].lower()


def main_of(folder: Path) -> Path | None:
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
            outside += [real] * secrets.may_hold(f"{_called(real.parent, folder)}{real.name}")
        else:
            # Such as `vendor` in a reviewer's copy, which is a link to the worktree's.
            called = _called(real, folder)
            looked = (f"{at}{each}" for at, each, _ in islice(_walk(real), BEHIND_A_LINK))
            there = [one for one in looked if secrets.may_hold(f"{called}{one}")]
            made = _made([f"{real.name}/{one}" for one in there], real.parent) if real.name.lower() in PUT_THERE else {}
            outside += [(real / one).resolve() for one in there
                        if secrets.may_hold(f"{called}{one}", made=made.get(f"{real.name}/{one}", ""))]
    return named, [one for one in outside if one != folder and one not in folder.parents and folder not in one.parents]


def _called(outside: Path, folder: Path) -> str:
    """Its name, as that counts for what's in it. But what a worktree of the project itself is called says nothing."""
    own = secrets.usual(f"{outside.name}/") and (outside / OWN).exists() and main_of(folder)
    return "" if own and main_of(outside) == own else f"{outside.name}/"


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
    kind = hashlib.sha256 if len(next(iter(committed))) == 64 else hashlib.sha1
    try:
        # A pipe would have ae wait for whoever writes to it, which may be nobody. So it's never waited for, nor read.
        with open(os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)), "rb") as file:
            there = os.fstat(file.fileno())
            if not stat.S_ISREG(there.st_mode):
                return False
            if there.st_size > LARGE:
                same = kind(b"blob %d\0" % there.st_size)
                while some := file.read(1_000_000):
                    same.update(some)
                return same.hexdigest() in committed
            content = file.read(LARGE + 1)
    except OSError:
        return False
    # git may write other ends of lines than it keeps.
    return any(kind(b"blob %d\0" % len(one) + one).hexdigest() in committed
               for one in (content, content.replace(b"\r\n", b"\n")))


def _ignored(folder: Path, names: list[str], unsure: bool = True) -> set[str]:
    """Which of these git ignores there, also if it follows them. `unsure` is for one that it can't tell of."""
    if not names:
        return set()
    said = process.run(["git", "-c", "core.fsmonitor=false", "check-ignore", "--no-index", "-z", "--stdin"], cwd=folder,
                       text="".join(f"{name}\0" for name in names))
    if said.returncode in (0, 1):
        return {name for name in said.stdout.split("\0") if name}
    if len(names) == 1:
        return set(names) if unsure else set()
    return {one for name in names for one in _ignored(folder, [name], unsure)}
