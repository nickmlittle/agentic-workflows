"""The worktrees of a project, for the page: which there are, which can go, and clearing those that the owner ticked.

Whether one is merged, and how it's removed, is up to `ae.worktrees`, as for Tidy up in the terminal. The page can do less
than that: only what's on main already, or has nothing in it, can be cleared here. So nothing that's only in a worktree is
ever lost. The page names one by a word that stands for how it was when it was shown. If it isn't like that any more at
the moment of clearing, it stays.
"""

from __future__ import annotations

import os
import secrets
import stat
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

from ae import worktrees
from ae.commands import worktrees as tidying
from ae.errors import AeError
from ae.rules import workflow
from ae.service import merging
from ae.service.checks import Stopped
from ae.service.known import with_folders
from ae.service.store import Store
from ae.status import UNKNOWN

Row = dict[str, Any]

MEASURES_WITHIN = 8  # seconds, for all of them. One that isn't done then is at least that big.
AT_ONCE = 4


class Clearing:
    def __init__(self, store: Store, runner: Any) -> None:
        self._store, self._runner = store, runner
        self._lock = threading.Lock()  # one after the other, such as for a second press
        self._shown: dict[str, dict[str, tuple[tidying.Listed, str]]] = {}  # by the project and the word, and why it can't go

    def of(self, project: str) -> Row:
        """Each of them, those that can go first. And what couldn't be looked at, with why."""
        found: list[tidying.Listed] = []
        problems: list[Row] = []

        def hear(news: worktrees.News) -> None:
            if news.found:
                found.append(tidying.Listed(news.found, tidying._doing_in(news.found)))
            if news.problem:
                problems.append(dict(zip(("name", "why"), news.problem)))

        worktrees.look_everywhere(hear, self._mains(project), _is_safe_to_look_at)
        until = time.monotonic() + MEASURES_WITHIN
        with ThreadPoolExecutor(AT_ONCE) as pool:
            sizes = list(pool.map(lambda one: _size(one.found.tree.folder, until), found))
        shown, rows, homes = {}, [], self._homes()
        for one, (size, whole) in zip(found, sizes):
            try:
                why = self._why_not(one, homes)
            except (AeError, OSError) as error:  # such as one that went meanwhile
                problems.append({"name": one.found.tree.folder.name, "why": str(error)})
                continue
            word = secrets.token_urlsafe(16)
            shown[word] = one, why
            rows.append({
                "id": word, "name": one.found.tree.folder.name, "branch": one.found.state.branch, "changed": one.found.state.changed,
                "size": size, "whole": whole, "kind": one.found.kind, "pull": one.found.pull.number if one.found.pull else None, "why": why,
                "ticked": not why and one.found.kind == worktrees.MERGED,  # one with nothing in it may be about to be used
                "branch_goes": one.found.branch_goes, "origin_goes": one.found.origin_goes,
                "origin_stays": bool(one.found.on_origin) and not one.found.origin_goes, "agents": len(one.agents),
            })
        self._shown[project] = shown
        rows.sort(key=lambda one: (bool(one["why"]), not one["ticked"], one["changed"]))
        return {"worktrees": rows, "problems": problems}

    def clear(self, project: str, ids: list[str]) -> Row:
        """Clear these. Each is looked at again first, and stays if anything about it is different."""
        with self._lock:
            shown = self._shown.get(project, {})
            if any(id not in shown for id in ids):
                raise AeError("This list is an older one, so nothing was cleared.", "Look at the new one.")
            gone, stuck, notes = [], [], []
            for id in dict.fromkeys(ids):
                one, why = shown.pop(id)  # it was looked at for this once
                name = one.found.tree.folder.name
                try:
                    done = self._clear(one, why)
                except (AeError, OSError, Stopped) as error:
                    why = f"{error} {getattr(error, 'next_step', '') or ''}".strip()
                    stuck.append({"name": name, "why": why or "ae is stopping."})
                    continue
                gone += [{"name": name, "branch": went} for _, went in done.gone]
                stuck += [{"name": name, "why": why} for _, why in done.stuck]
                notes += done.notes
            return {"gone": gone, "stuck": stuck, "notes": notes}

    def _clear(self, one: tidying.Listed, was: str) -> tidying.Deleted:
        """`was` is why it couldn't go when it was shown. Then it doesn't go now either: they saw that it stays."""
        with self._runner.alone_in(one.found.tree.main):
            _is_safe_to_look_at(one.found.tree)
            # Also for `delete`: with an agent at work in what it's given, it takes the owner to know of that, and forces it.
            one = replace(one, agents=tidying._doing_in(one.found))
            why = self._why_not(one, self._homes()) or was
            if why:
                raise AeError(why)
            return tidying.delete([one], lambda line: None)

    def _mains(self, project: str) -> list[Path]:
        """The main checkouts of its repos, as Tidy up finds them. By another path, such as past a link, the project's settings
        and what they say of its branches wouldn't be found."""
        (about,), problem = with_folders([self._store.project(project)])
        if problem:
            raise AeError(problem)
        folders = [Path(one["path"]) for one in about["folders"] if one["repository"]]
        return [main for main in (worktrees._repos_here()[0] if folders else ()) if any(_same(main, folder) for folder in folders)]

    def _homes(self) -> list[Path]:
        """Each project's own folders, and where they really are. One can be a worktree of another's repo, or in one."""
        paths = [one["path"] for project in with_folders(self._store.state()["projects"])[0] for one in project["folders"]]
        return [Path(path) for one in paths for path in dict.fromkeys((one, os.path.realpath(one)))]

    def _why_not(self, one: tidying.Listed, homes: list[Path]) -> str:
        """Why it can't be cleared here. Empty if it can."""
        found, state = one.found, one.found.state
        ticket = self._works_in(found.tree)
        if ticket is not None:
            return f"ae isn't done with it: it's for ticket {ticket}." if ticket else "ae isn't done with it."
        if any(_same(place, found.tree.folder) for home in homes for place in (home, *home.parents)):
            return "It's the folder of a project in ae, or has one in it."
        if one.at_work:
            return "An agent is at work there."
        if any(doing == UNKNOWN for _, doing, _ in one.agents):
            return "An agent is open there, and ae can't tell what it's doing."
        if state.stays:
            return state.stays
        if state.files:
            return f"It has {_many(len(state.files), 'file')} that nobody committed."
        if state.env:
            names = ", ".join(file.name for file in state.env)
            return f"{names}: not the same in the project's main folder, or not there."
        if state.loose:
            return f"It has {_many(state.loose, 'commit')} that no branch keeps."
        if found.kind == worktrees.OPEN:
            return f"Its pull request, #{found.pull.number}, is open."
        if found.kind == worktrees.UNSURE:
            return f"ae can't tell whether it's merged. {found.pulls}"
        if found.kind not in (worktrees.MERGED, worktrees.EMPTY):
            own = found.since or found.commits
            return f"It isn't merged: {_many(own, 'commit')} of it {'is' if own == 1 else 'are'} not on main."
        return ""

    def _works_in(self, tree: worktrees.Worktree) -> str | None:
        """The ticket of ae's own work there that isn't over. None if there's none. While ae gets a worktree ready, only the
        mark in it says whose it is."""
        mark = merging._read(merging._own(tree) / merging.MARK)
        for task in self._store.tasks():
            over = task["state"] == workflow.DROPPED or task["state"] == workflow.DONE and task["tidied"] in workflow.TIDIED
            if not over and (task["id"] == mark or task["worktree"] and _same(Path(task["worktree"]), tree.folder)):
                return task["ticket"]
        return None


def _is_safe_to_look_at(tree: worktrees.Worktree) -> None:
    """Refuse one that's another repo's, or has another in it: git would look into that by that one's own settings, and those
    can have it run something."""
    worktrees._must_be_ours(tree)
    worktrees._nothing_git_overlooks(tree.folder)


def _many(number: int, what: str) -> str:
    return f"{number} {what}{'' if number == 1 else 's'}"


def _same(one: Path, other: Path) -> bool:
    try:
        return os.path.samefile(one, other)
    except OSError:
        return False


def _size(folder: Path, until: float) -> tuple[int, bool]:
    """In bytes, and whether that's all of it. What a link leads to isn't in it."""
    size, left = 0, [str(folder)]
    while left:
        if time.monotonic() > until:
            return size, False
        try:
            with os.scandir(left.pop()) as inside:
                for one in inside:
                    seen = one.stat(follow_symlinks=False)
                    if stat.S_ISDIR(seen.st_mode):
                        left.append(one.path)
                    else:
                        size += seen.st_size
        except OSError:  # it went meanwhile, or ae may not look in there
            continue
    return size, True
