"""What changed between two commits, for the page to show. It only reads.

An agent wrote what's in there, so it's text and nothing else. git runs none of the project's own
programs for it.
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any, Sequence

from ae import process
from ae.errors import AeError
from ae.worktrees import _ask, _git, _git_folders, _without_hooks

LONGEST = 100_000  # letters of one file's changes
MOST = 300  # files
BIGGEST = 2_000_000  # bytes of a file that isn't committed
HOW = {"A": "added", "D": "deleted", "R": "renamed", "M": "changed", "T": "changed", "C": "added"}
PLAIN = (
    "--no-ext-diff", "--no-textconv", "--no-color", "--no-relative", "--find-renames", "--submodule=short",
    "--src-prefix=a/", "--dst-prefix=b/", "-O/dev/null", "--end-of-options",
)


def between(main: Path, since: str, to: str) -> dict[str, Any]:
    """Each file, with its changes. What only came in from `since`'s side isn't in it."""
    _must_be_there(main, since, to)
    return _told(since, to, _diff(main, [f"{since}...{to}"]))


def apart(main: Path, since: str, to: str, newest: str) -> dict[str, Any]:
    """What this work changed itself between two of its commits, without what came in from main.

    So the second is compared with what the first would be with that same main. Where the two clash
    there's no such thing, so there it's compared with the first as it was.
    """
    _must_be_there(main, since, to)
    came = _git(main, "merge-base", newest, to)
    done = _ask(main, "merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", since, came)
    if done.returncode not in (0, 1):
        raise AeError("ae can't tell what this work changed and what came from main.")
    with_it, *clashed = [one for one in done.stdout.split("\0") if one]
    files = [one for one in _diff(main, [with_it, to]) if one["path"] not in clashed and one["before"] not in clashed]
    if clashed:
        files += _diff(main, [since, to], clashed)
    return _told(since, to, sorted(files, key=lambda one: one["path"]))


def so_far(main: Path, folder: Path, since: str) -> dict[str, Any]:
    """What's in a worktree now, also what isn't committed. Someone may be writing there, so nothing is
    touched, and it's only for showing: `to` is empty, as this is no commit."""
    _must_be_there(main, since)
    for _ in range(3):
        head = _git(folder, "rev-parse", "HEAD")
        # By its settings another repo in there could have git run something, so it doesn't look into those.
        safe = ("--no-optional-locks", *_without_hooks(folder), "-c", "core.fsmonitor=false")
        said = _git(folder, *safe, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames",
                    "--ignore-submodules=dirty")
        names = [one[3:] for one in said.split("\0") if one and not one.endswith("/")]
        found = _with_loose(folder, since, head, names[:MOST])
        if found is not None:
            told = _told(since, "", found)
            return {**told, "more": told["more"] + max(0, len(names) - MOST)}
    raise AeError("The files keep changing, so ae can't show them right now.", "Try again in a moment.")


def all_so_far(main: Path, folder: Path, newest: str) -> dict[str, Any]:
    """Everything the work in this worktree has changed, committed or not, without what came in from main."""
    return so_far(main, folder, _git(folder, "merge-base", newest, "HEAD"))


def _with_loose(folder: Path, since: str, head: str, names: Sequence[str]) -> list[dict[str, Any]] | None:
    """git puts these files into a place of its own, away from the repo. None if one changed meanwhile."""
    _, shared = _git_folders(folder) or (None, None)
    if shared is None:
        raise AeError(f"{folder} isn't a worktree any more.")
    big = [name for name in names if _size(folder / name) > BIGGEST]
    with tempfile.TemporaryDirectory(prefix="ae-changed-", ignore_cleanup_errors=True) as place:
        _git(folder, "init", "--quiet", "--bare", "--template=", place)
        info = Path(place, "objects", "info")
        info.mkdir(parents=True, exist_ok=True)
        # As bytes: with Windows' ends of lines, git would look for a folder that isn't there.
        (info / "alternates").write_bytes(f"{(shared / 'objects').as_posix()}\n".encode())
        own = (f"--git-dir={place}", f"--work-tree={folder}", "-c", "core.bare=false", "-c", "core.hooksPath=/dev/null",
               "-c", "core.fsmonitor=false")
        _git(folder, *own, "read-tree", head)
        put = process.run(
            ["git", *own, "update-index", "--add", "--remove", "--replace", "-z", "--stdin"], cwd=folder,
            text="".join(f"{name}\0" for name in names if name not in big))
        if put.returncode:
            return None
        files = _diff(folder, [since, _git(folder, *own, "write-tree")], own=own)
    return [one for one in files if one["path"] not in big] + [
        {"path": name, "how": "changed", "before": "", "added": None, "removed": None, "binary": True, "text": "",
         "cut": False} for name in big]


def _size(file: Path) -> int:
    try:
        return file.lstat().st_size
    except OSError:
        return 0


def _must_be_there(main: Path, *commits: str) -> None:
    for one in commits:
        if _ask(main, "cat-file", "-e", f"{one}^{{commit}}").returncode:
            raise AeError(f"Commit {one[:12]} isn't in {main.name} any more, so ae can't show what changed.")


def _told(since: str, to: str, files: list[dict[str, Any]]) -> dict[str, Any]:
    return {"since": since, "to": to, "files": files[:MOST], "more": max(0, len(files) - MOST)}


def _diff(
    folder: Path, span: Sequence[str], paths: Sequence[str] = (), own: Sequence[str] = ()
) -> list[dict[str, Any]]:
    only = [*span, "--", *(f":(top,literal){one}" for one in paths)]
    files = _files(_git(folder, *own, "diff", "--raw", "--no-abbrev", "-z", *PLAIN, *only).split("\0"))
    counts = _counts(_git(folder, *own, "diff", "--numstat", "-z", *PLAIN, *only).split("\0"))
    texts = _texts(_git(folder, *own, "diff", "--patch", *PLAIN, *only))
    whole = iter(texts)
    # git writes one that became a link, or was one, as two: the old one gone, and the new one there.
    texts = ["\n".join(filter(None, (next(whole, "") for _ in range(2 if one.pop("letter") == "T" else 1)))) for one in files]
    for one, (added, removed), text in zip(files, counts, texts):
        one.update(added=added, removed=removed, binary=added is None, text=text[:LONGEST], cut=len(text) > LONGEST)
    return files


def _files(told: list[str]) -> list[dict[str, Any]]:
    """`:modes and ids HOW`, then the path. A renamed one has its old path first."""
    found, told = [], [one for one in told if one]
    while told:
        how = told.pop(0).split()[-1][0]
        before = told.pop(0) if how in "RC" else ""
        found.append({"path": told.pop(0) if how in "RC" else before or told.pop(0), "how": HOW.get(how, "changed"),
                      "before": before if how == "R" else "", "letter": how})
    return found


def _counts(told: list[str]) -> list[tuple[int | None, int | None]]:
    """`added, removed, path`, or no path and then both of a renamed one. `-` is for what isn't text."""
    found, told = [], [one for one in told if one]
    while told:
        added, removed, path = told.pop(0).split("\t", 2)
        if not path:
            del told[:2]
        found.append((None, None) if added == "-" else (int(added), int(removed)))
    return found


def _texts(patch: str) -> list[str]:
    """Each file's part, without what's said about it before the changes. A line of a file never begins
    with `diff`, as there's a sign before it."""
    parts = f"\n{patch}".split("\ndiff --git ")[1:]
    return [part[part.index("\n@@") + 1:] if "\n@@" in part else "" for part in parts]
