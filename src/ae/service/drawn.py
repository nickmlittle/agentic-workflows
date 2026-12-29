"""What a designer makes, in its worktree: the folder for it, and what ae takes from there.

It writes a few files that ae names, and doesn't commit. ae looks at what's there once it's over, and commits exactly
that and nothing else. If anything more was changed, none of it is taken. So its commit never has to be trusted, and
`why_not_only` looks at it once more before the designs are shown. What it could write at all is in `ae.service.workers`.
"""

from __future__ import annotations

import os
import shutil
import stat
import tempfile
import unicodedata
from itertools import chain, count as counted
from pathlib import Path
from typing import Mapping, Sequence

from ae import process
from ae.errors import AeError
from ae.rules import designs as rules
from ae.service.designs import GIT, LOCAL, WITHIN, said
from ae.worktrees import _why, _without_hooks

DRAWINGS = "docs/drawings"  # where every project's designs are
NAMED = 10  # files, in what's said


def folder_for(main: Path, base: str, branch: str) -> str:
    """Where a designer's files go: a folder of `docs/drawings` that isn't in the commit it begins from. If the project
    writes `Docs`, so does this: on a Mac and Windows it's one folder."""
    def there(folder: str, *only: str) -> list[str]:
        found = said(main, "ls-tree", "-z", "--full-tree", "--name-only", *only, base, "--", *([f"{folder}/"] if folder else []))
        return [one.rpartition("/")[2] for one in found.split("\0") if one]

    place = ""
    for part in DRAWINGS.split("/"):
        its = [one for one in there(place, "-d") if one.casefold() == part]
        place = f"{place}/{part if part in its or not its else its[0]}".lstrip("/")
    taken = {one.casefold() for one in there(place)}
    name = unicodedata.normalize("NFC", branch)
    names = chain((name,), (f"{name}-{number}" for number in counted(2)))
    return next(f"{place}/{one}" for one in names if one.casefold() not in taken)


def make_room(tree: Path, folder: str, count: int, version: int = 1, base: str = "") -> list[Path]:
    """The files that a designer is to write, with the folder for them. Whatever else an earlier one left in there goes, as
    the next may have no way to delete it, and a link would open what it leads to. What's a design by its name stays.

    The earlier versions, in the commit `base`, are there as they were: if someone touched one, it's put right."""
    place = tree
    for part in folder.split("/"):
        there = next((one for one in os.listdir(place) if one.casefold() == part.casefold()), None)
        place = place / part
        if there is None:
            place.mkdir()
        elif there != part or place.is_symlink() or not place.is_dir():
            raise AeError(f"The project has {there} in {place.parent}, so there's no place for designs in {folder}.")
    names, before = rules.files(count, version), _before(tree, folder, version, base)
    touched = {name.rpartition("/")[2] for name in _status(tree)} if before else set()
    for one in sorted(place.iterdir()):
        about = one.lstat()
        if stat.S_ISDIR(about.st_mode):
            shutil.rmtree(one)
        elif one.name not in (*names, *before) or not _is_ordinary(about) or one.name in before and one.name in touched:
            one.unlink()
    for name in before:
        if not (place / name).exists():
            _put_back(tree, base, f"{folder}/{name}")
    return [place / name for name in names]


def commit(main: Path, tree: Path, branch: str, base: str, folder: str, count: int, version: int = 1) -> str:
    """Commit what a designer made, or say why that can't be taken. What's committed is exactly what was looked at here.

    Nothing else in its worktree may be other than it was: with anything more, none of it is taken. The designer doesn't
    commit itself, so whatever is committed there already is from an earlier call of this.
    """
    files = [f"{folder}/{name}" for name in rules.files(count, version)]
    pages, why = _made_there(tree, folder, rules.files(count, version), _before(tree, folder, version, base))
    head = said(tree, "rev-parse", "--verify", "--quiet", "HEAD").strip()
    why = why or (why_not_only(main, base, head, files) if head != base else "") or _changed_beside(tree, files)
    if why:
        return why
    off = _without_hooks(tree)
    with tempfile.TemporaryDirectory(prefix="ae-designs-") as own:
        index = {"GIT_INDEX_FILE": str(Path(own, "index"))}
        _git(tree, off, "read-tree", base, given=index)
        for file, page in zip(files, pages):
            blob = _git(tree, off, "hash-object", "-w", "--no-filters", "--stdin", text=page)
            _git(tree, off, "update-index", "--add", "--cacheinfo", f"100644,{blob},{file}", given=index)
        made = _git(tree, off, "write-tree", given=index)
    if made != _git(tree, off, "rev-parse", f"{head}^{{tree}}"):
        new = _git(tree, off, "commit-tree", made, "-p", head, "-m", f"Designs to try: {folder}")
        _git(tree, off, "update-ref", "-m", "ae: designs", f"refs/heads/{branch}", new, head)
    _git(tree, off, "read-tree", "HEAD")  # only what git has on record of the folder, no file in it
    return ""


def why_not_only(main: Path, base: str, sha: str, files: Sequence[str]) -> str:
    """Why these commits aren't just these files, each new and an ordinary one."""
    found = {}
    lines = said(main, "diff-tree", "-r", "-z", "--raw", "--no-renames", "--no-ext-diff", base, sha).split("\0")
    for about, name in zip(lines[::2], lines[1::2]):
        found[name] = about.split()
    more = [name for name in found if name not in files]
    if more:
        return f"There's more in its commit than the designs: {_listed(more)}."
    missing = [name for name in files if name not in found]
    if missing:
        return f"Its commit doesn't have {_listed(missing)}."
    odd = [name for name, about in found.items() if about[1] != "100644" or about[4] != "A"]
    return f"This isn't a new, ordinary file: {_listed(odd)}." if odd else ""


def _before(tree: Path, folder: str, version: int, base: str) -> list[str]:
    """The files of the versions before this one, by their names."""
    if version == 1:
        return []
    listed = said(tree, "ls-tree", "-z", "--full-tree", "--name-only", base, "--", f"{folder}/").split("\0")
    return [one.rpartition("/")[2] for one in listed if one]


def _put_back(tree: Path, base: str, file: str) -> None:
    code, page = process.exactly([*GIT, "cat-file", "blob", f"{base}:{file}"], tree, WITHIN, LOCAL)
    if code:
        raise AeError(f"git can't read {file} in commit {base[:7]}, so nothing can come after it.")
    with open(tree / file, "xb") as new:  # never into something that's there
        new.write(page)


def _made_there(tree: Path, folder: str, names: Sequence[str], before: Sequence[str]) -> tuple[list[str], str]:
    """The pages in its folder, and why they can't be taken. No link is followed, also not one that comes meanwhile. The
    versions `before` it may be there. Whether they're what they were, `_changed_beside` tells."""
    place = tree / folder
    if any(one.is_symlink() for one in (place, *place.parents) if tree in one.parents):
        return [], f"{folder} is a link now, so nothing in it is taken."
    try:
        there = sorted(os.listdir(place))
    except OSError:
        there = []
    more, missing = [one for one in there if one not in (*names, *before)], [one for one in names if one not in there]
    if more:
        return [], f"There's more in {folder} than the designs that were asked for: {_listed(more)}. Nothing else may be in there."
    if missing:
        return [], f"{_listed(missing)} {'is' if len(missing) == 1 else 'are'} missing in {folder}."
    pages = []
    for name in names:
        page, why = _page(place / name)
        if why:
            return [], f"{name}: {why}"
        pages.append(page)
    return pages, ""


def _page(file: Path) -> tuple[str, str]:
    try:
        with open(os.open(file, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)), "rb") as opened:
            if not _is_ordinary(os.fstat(opened.fileno())) or file.is_symlink():
                return "", "It isn't an ordinary file, so ae doesn't take it."
            page = opened.read(rules.BIGGEST + 1)
    except OSError:
        return "", "It isn't an ordinary file that ae can read, so it isn't taken."
    why = rules.why_not_shown(len(page), page)
    return ("" if why else page.decode("utf-8")), why


def _is_ordinary(about: os.stat_result) -> bool:
    """A file with one name. With another somewhere else, writing to this one would change that."""
    return stat.S_ISREG(about.st_mode) and about.st_nlink == 1


def _changed_beside(tree: Path, files: Sequence[str]) -> str:
    """What's different in its worktree besides these files."""
    more = [name for name in _status(tree) if name not in files]
    return f"It changed more than its designs: {_listed(more)}. Only the files that were asked for can be taken." if more else ""


def _status(tree: Path) -> list[str]:
    """What's other in its worktree than in its commit."""
    listed = _git(tree, (*_without_hooks(tree), "-c", "core.fsmonitor=false"), "--no-optional-locks", "status", "--porcelain", "-z",
                  "--untracked-files=all", "--no-renames", "--ignore-submodules=dirty")
    return [part[3:] for part in listed.split("\0") if part]


def _listed(names: Sequence[str]) -> str:
    shown = [name if name.isprintable() else ascii(name) for name in names[:NAMED]]
    return ", ".join(shown) + (f" and {len(names) - NAMED} more" if len(names) > NAMED else "")


def _git(tree: Path, how: Sequence[str], *args: str, text: str | None = None, given: Mapping[str, str] = {}) -> str:
    done = process.run(["git", "--no-replace-objects", "--literal-pathspecs", *how, *args], cwd=tree, text=text, timeout=WITHIN, given=given)
    if done.returncode:
        raise AeError(f"git couldn't keep the designs in {tree}. {_why(done)}")
    return done.stdout if "-z" in args else done.stdout.strip()
