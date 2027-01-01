"""A reviewer's own copy of the commit that it reads, while the project's checks run in the worktree. A developer who
reads for a step of a flow gets one of the project's main checkout the same way. The one who names a walkthrough's
screens gets a source-only copy: what git has, and nothing that leads to the main folder, which is shut for them.

What those leave behind, or change for a moment, never shows in here. What git ignores was installed or
made in the worktree, and is linked in, so that a single test can run. The project's own code is always
the copy's. A copy is only for reading, and nothing in it is ever needed again.
"""

from __future__ import annotations

import os
import re
import shutil
import stat
import tempfile
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from ae.errors import AeError
from ae.rules import secrets
from ae.sessions.program import WINDOWS
from ae.worktrees import COPY_FOR, _git, _without_hooks

PACKAGES = "node_modules"


@dataclass(frozen=True)
class Copy:
    folder: Path
    of: Path  # the worktree
    python_path: tuple[Path, ...] = ()  # or an installed project would be taken from the worktree
    tests_run: bool = True  # whether all that was installed is there


def make(main: Path, worktree: Path, sha: str, task: str, kind: str = "review", source_only: bool = False) -> Copy:
    """Each time in the same place, as Claude Code finds a conversation by its folder. `kind` is what it's for, in its name.

    A `source_only` one has git's files and objects of its own, and nothing that git ignores, such as the owner's data.
    Nor what git only keeps, such as a file that was staged and taken out again."""
    clear(worktree, task, kind)
    folder = next((place for place in _places(worktree, kind) if not os.path.lexists(place)), None)
    if folder is None:
        raise AeError(f"There's no place left for a copy to {kind} beside {worktree}.", "Look at what's in the way there.")
    with tempfile.TemporaryDirectory(prefix="ae-copy-") as template:
        Path(template, COPY_FOR).write_text(task, encoding="utf-8")  # so it's there from the start
        # `--shared` has git read the objects where they are. `--no-local` sends only what a branch or tag leads to,
        # where git would otherwise copy all that it has.
        objects = "--no-local" if source_only else "--shared"
        _git(main, "clone", "--quiet", objects, "--no-checkout", f"--template={template}", str(main), str(folder))
    _git(folder, *_without_hooks(folder), "checkout", "--quiet", "--detach", sha)
    if source_only:
        return Copy(folder, worktree, tests_run=False)
    linked, whole = _link_what_git_ignores(worktree, folder)
    return Copy(folder, worktree, tuple(_python_path(worktree.resolve(), folder, linked)), whole)


def changed(folder: Path, sha: str) -> str:
    """The files in a copy that are other than in that commit, by name. Empty if none is."""
    safe = (*_without_hooks(folder), "-c", "core.fsmonitor=false")
    said = _git(folder, "--no-optional-locks", *safe, "status", "--porcelain", "-z", "--untracked-files=all")
    names = [one[3:] for one in said.split("\0") if one[2:3] == " "]
    if not names and _git(folder, *safe, "rev-parse", "HEAD") != sha:
        return "its commit"
    return ", ".join(names[:5])


def clear(worktree: Path, task: str, kind: str = "review") -> None:
    """Remove what there is of this work. What can't be removed stays, and the next one gets another place."""
    for place in _places(worktree, kind):
        with suppress(OSError, ValueError):  # such as none there, or one that something still has open
            if not place.is_symlink() and (place / ".git" / COPY_FOR).read_text(encoding="utf-8") == task:
                _remove(place)


def _places(worktree: Path, kind: str = "review") -> list[Path]:
    """More than one, as the owner can have something there, or one couldn't be removed."""
    return [worktree.with_name(f"{worktree.name}-{kind}{more}") for more in ("", *(f"-{number}" for number in range(2, 10)))]


def _remove(place: Path) -> None:
    """Its links go, and never what they lead to. The mark goes last, so that ae still knows half of one."""
    own = place / ".git"
    for path in (*(one for one in place.iterdir() if one != own), *(one for one in own.iterdir() if one.name != COPY_FOR), place):
        if path.is_dir() and not _is_link(path):
            shutil.rmtree(path, onerror=_also_read_only)
        else:
            try:
                path.unlink()
            except PermissionError:  # Windows keeps what's only to be read
                _also_read_only(os.unlink, str(path), None)


def _also_read_only(remove: Callable[[str], None], path: str, _: Any) -> None:
    if remove not in (os.unlink, os.rmdir):  # it couldn't even look in there
        raise PermissionError(path)
    if not _is_link(Path(path)):  # or it would change what that leads to
        os.chmod(path, stat.S_IRWXU)
    remove(path)


def _is_link(path: Path) -> bool:
    """Also Windows' own kind for a folder, which Python doesn't take for one."""
    return path.is_symlink() or getattr(path.lstat(), "st_reparse_tag", 0) == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)


def _link_what_git_ignores(worktree: Path, folder: Path) -> tuple[list[str], bool]:
    """The names, and whether it was all of them."""
    listed = _git(worktree, "--no-optional-locks", *_without_hooks(worktree), "-c", "core.fsmonitor=false", "ls-files",
                  "--others", "--ignored", "--exclude-standard", "--directory", "-z")
    linked, whole = [], True
    for name in filter(None, (one.rstrip("/") for one in listed.split("\0"))):
        last = name.rpartition("/")[2]
        # What's in a folder is shut by its own place in the worktree, where the link leads.
        if "\n" in name or last == "__pycache__" or secrets.may_hold(f"{name}/", ignored=True):
            continue
        try:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            _link(worktree / name, folder / name) if last != PACKAGES else _link_packages(worktree, folder, name)
            linked.append(name)
        except (OSError, RuntimeError):  # such as a link that leads to itself
            whole = False
    # A link to a folder isn't one to git, so a line that ends with / doesn't make it overlook that.
    ignored = "".join("/" + re.sub(r"([\\*?[ ])", r"\\\1", name) + "\n" for name in linked)
    (folder / ".git" / "info").mkdir(exist_ok=True)
    (folder / ".git" / "info" / "exclude").write_text(ignored, encoding="utf-8")
    return linked, whole


def _link_packages(worktree: Path, folder: Path, name: str) -> None:
    """One by one, as a workspace has links to its own packages in there. Those have to be the copy's."""
    top = worktree.resolve()
    for one in sorted((worktree / name).iterdir()):
        scoped = one.name.startswith("@") and one.is_dir() and not _is_link(one)
        for package in sorted(one.iterdir()) if scoped else (one,):
            real = package.resolve()
            own = real.relative_to(top) if top in real.parents else None
            place = folder / package.relative_to(worktree)
            place.parent.mkdir(parents=True, exist_ok=True)
            _link(folder / own if own and PACKAGES not in own.parts else package, place)


def _link(there: Path, place: Path) -> None:
    if not WINDOWS:
        place.symlink_to(there, target_is_directory=there.is_dir())
    elif there.is_dir():  # any other link to a folder needs more rights there
        import _winapi

        _winapi.CreateJunction(str(there), str(place))
    elif there.is_symlink():  # ae doesn't open what that leads to: the reviewer could then read it here
        raise OSError(f"{there} is a link")
    else:  # not a hard link, as that would be the worktree's own file
        shutil.copy2(there, place)


def _python_path(top: Path, folder: Path, linked: list[str]) -> list[Path]:
    """Where an environment finds the project itself: what leads into the worktree, but in the copy."""
    found = []
    for name in linked:
        place = folder / name
        if not (place / "pyvenv.cfg").is_file():
            continue
        for file in (*place.glob("lib/python*/site-packages/*.pth"), *place.glob("Lib/site-packages/*.pth")):
            for line in file.read_text(encoding="utf-8", errors="replace").splitlines():
                path = Path(line.strip())
                if path.is_absolute() and "\0" not in line and (path.resolve() == top or top in path.resolve().parents):
                    found.append(folder / path.resolve().relative_to(top))
    return list(dict.fromkeys(found))
