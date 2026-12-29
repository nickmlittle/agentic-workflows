"""The sets of designs that the owner tries on the page.

`take` is the one way in. It's for what runs in the service itself: no request of the page and no tool of a lead leads
to it. ae keeps a version as a commit and the files in it, and `read` gives what that commit has, never what's in a
folder now. A design is code that an agent wrote: how it's shut in is in `ae.service.shut_in`.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping, Sequence

from ae import process
from ae.errors import AeError
from ae.rules import designs as rules
from ae.service import shut
from ae.service.known import with_folders
from ae.service.store import Store

Row = dict[str, Any]

# Whatever is set up in the repo: a replaced object would change what an older version shows.
GIT = ("git", "--no-replace-objects", "--literal-pathspecs")
# A clone can leave out files, and git then asks a server for one as soon as it's read. Here it says that it's missing.
LOCAL = {"GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "none"}  # an older git only knows the second
WITHIN = 20.0  # seconds
FILES = ("100644", "100755")  # and no link, as that leads to something else


def take(
    store: Store, conversation: str, *, name: str, version: int, folder: Path | str, commit: str,
    designs: Sequence[Mapping[str, Any]], pick: str = "", says: str = "", task: str | None = None,
) -> Row:
    """Keep a version of a set, and put it in the talk with the lead. Refuses one that isn't right.

    `folder` is a checkout of one of the project's repos, also a worktree, and `commit` the whole id of a commit there.
    Each design has `key`, `name`, `line`, `good`, `bad`, `look` (a list) and `file`, its path in the repo. The first
    version is 1, and the one after it the next number. The same version with the same in it can be given again.

    A file that's missing or not fit to show is no reason to refuse the others: `problem` says it for that one.
    """
    _refuse(rules.why_not(name, version, commit, designs, pick, says))
    main = shut.main_of(Path(folder))
    if not main or not any(_same(main, one) for one in _folders(store, conversation)):
        raise AeError(f"{folder} isn't a checkout of one of this project's repos.")
    if not _has(main, commit):
        raise AeError(f"Commit {commit[:7]} isn't in {main.name}.", "Commit the designs first.")
    return store.keep_designs(
        conversation, name.strip(), version, repo=str(main), sha=commit, designs=[rules.as_kept(one) for one in designs],
        pick=pick, says=says.strip(), task=task,
    )


def read(store: Store, id: str, key: str) -> bytes:
    """One design, exactly as its commit has it. Refuses if that isn't there any more or can't be shown."""
    found = store.designs(id)
    file = next((one["file"] for one in found["designs"] if one["key"] == key), None)
    if file is None:
        raise AeError("There's no such design.")
    sha = found["sha"]
    places = [Path(found["repo"]), *_folders(store, found["conversation"])]  # the project may have been moved since
    main = next((one for one in places if _has(one, sha)), None)
    if main is None:
        raise AeError(f"Its commit, {sha[:7]}, isn't there any more.")
    return content(main, sha, file)


def content(main: Path, sha: str, file: str) -> bytes:
    """A page in a commit, exactly as it is there. Refuses what isn't an ordinary file or can't be a design."""
    listed = [line.partition("\t") for line in said(main, "ls-tree", "-z", "--full-tree", sha, "--", file).split("\0")]
    about = next((about.split() for about, _, path in listed if path == file), None)
    if about is None:
        raise AeError(f"Its file isn't in commit {sha[:7]}.")
    how, _, blob = about
    if how not in FILES:
        raise AeError("Its file isn't an ordinary one, so ae doesn't open it.")
    kind, _, size = said(main, "cat-file", "--batch-check=%(objecttype) %(objectsize)", text=f"{blob}\n").strip().partition(" ")
    if kind != "blob" or not size.isdigit():  # git would follow a tag to a file of any size
        raise AeError(f"git can't read its file in commit {sha[:7]}.")
    code, page = (0, b"") if int(size) > rules.BIGGEST else process.exactly([*GIT, "cat-file", "blob", blob], main, WITHIN, LOCAL)
    if code:
        raise AeError(f"git can't read its file in commit {sha[:7]}.")
    _refuse(rules.why_not_shown(int(size), page))
    return page


def problem(store: Store, id: str, key: str) -> str:
    """Why ae can't show this design, or nothing."""
    try:
        read(store, id, key)
    except AeError as error:
        return str(error)
    return ""


def _folders(store: Store, conversation: str) -> list[Path]:
    project = store.project_of(conversation)
    return [Path(one["path"]) for one in with_folders([project])[0][0]["folders"] if one["repository"]]


def _same(one: Path, other: Path) -> bool:
    try:
        return os.path.samefile(one, other)
    except OSError:
        return False


def _has(main: Path, commit: str) -> bool:
    """Whether that's the whole id of a commit there. A branch can have a name that looks like one, and moves: git then
    gives another id than the one it was asked for."""
    return main.is_dir() and said(main, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}").strip() == commit


def said(main: Path, *args: str, text: str | None = None) -> str:
    """Nothing if git couldn't. Why is in a language of its own."""
    done = process.run([*GIT, *args], cwd=main, text=text, timeout=WITHIN, given=LOCAL)
    return "" if done.returncode else done.stdout


def _refuse(why: str) -> None:
    if why:
        raise AeError(why)
