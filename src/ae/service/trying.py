"""Tries a project's setup and checks once, right after the owner switched work on there.

It's done as for real work: in a worktree beside the project, on what's on main, held in the same way, and
by the same rule for what counts as passed. So whatever can't run in ae shows before an agent has worked for
nothing. What came of it is kept with the owner's yes, and nothing is built before it's there.
"""

from __future__ import annotations

import threading
import traceback
from contextlib import suppress
from pathlib import Path
from typing import Any, Callable

from ae import worktrees
from ae.errors import AeError
from ae.rules import decisions
from ae.service import checks, workers
from ae.service.known import with_folders
from ae.service.merging import Merging, _own, _read, _tip, why_not_passed
from ae.service.store import Store
from ae.service.times import timed
from ae.worktrees import Worktree, _git, _without_hooks

Row = dict[str, Any]

MARK = "ae-trying"  # in the worktree's own git folder, so that nobody else's is ever removed
KEPT = 4_000  # letters of what they said, from the end


class Trials:
    """One goes on at a time, over all projects. `over` hears of each that ended by itself."""

    def __init__(self, store: Store, merging: Merging, over: Callable[[Row], None]) -> None:
        self.store, self._merging, self._over = store, merging, over
        self._one, self._lock = threading.Lock(), threading.Lock()
        self._going: dict[str, tuple[threading.Thread, threading.Event]] = {}  # by the yes
        self._closed = False
        self._left = threading.Thread(target=self._clear_what_was_left, daemon=True)
        self._left.start()
        for project in store.state()["projects"]:  # those that ae was ended in, or before
            for yes in store.switched(project["id"]).values():
                self.begin(yes["id"])

    def begin(self, decision: str) -> None:
        """If it wasn't tried yet. It comes back at once."""
        yes = self.store.decision(decision)
        if decisions.tried(yes) != decisions.TRYING:
            return
        # Another yes for the same repo has taken the place of this one's.
        for other in list(self._going):
            if other != decision and self.store.decision(other)["project"] == yes["project"] and not self._counts(other):
                self._stop(other)
        stop = threading.Event()
        with self._lock:
            if self._closed or decision in self._going:
                return
            thread = threading.Thread(target=self._run, args=(decision, stop), daemon=True)
            self._going[decision] = thread, stop
            thread.start()

    def again(self, decision: str) -> None:
        """The owner wants it tried once more, such as after they put something right."""
        yes = self.store.decision(decision)
        if not self._counts(decision) or decisions.tried(yes) not in (decisions.FAILED, decisions.ANYWAY):
            raise AeError("There are no checks there that failed when ae tried them.")
        self.store.outcome(decision, "try", {"state": decisions.TRYING})
        self.begin(decision)

    def stop(self, project: str) -> None:
        """Nothing of it runs any more once this is done."""
        for decision in list(self._going):
            if self.store.decision(decision)["project"] == project:
                self._stop(decision)

    def closing(self) -> None:
        with self._lock:
            self._closed = True
            going = list(self._going.values())
        for _, stop in going:
            stop.set()

    def join(self) -> None:
        self._left.join()
        with self._lock:
            going = list(self._going.values())
        for thread, _ in going:
            thread.join()

    def _stop(self, decision: str) -> None:
        with self._lock:
            thread, stop = self._going.get(decision, (None, None))
        if thread and stop:
            stop.set()
            thread.join()

    def _clear_what_was_left(self) -> None:
        """By an ae that was killed in the middle of a try, also where nothing is tried any more."""
        with self._one, suppress(AeError, OSError):
            for project in with_folders(self.store.state()["projects"])[0]:
                for one in project["folders"]:
                    tree = _tree(Path(one["path"]))
                    if one["repository"] and self._is_aes(tree):
                        self._remove(tree)

    def _is_aes(self, tree: Worktree) -> bool:
        return tree.folder.exists() and worktrees._is_ours(tree) and bool(_read(_own(tree) / MARK))

    def _counts(self, decision: str) -> bool:
        on = self.store.switched(self.store.decision(decision)["project"])
        return decision in [one["id"] for one in on.values()]

    # In a thread of its own.

    def _run(self, decision: str, stop: threading.Event) -> None:
        how: Row | None = None
        try:
            while not self._one.acquire(timeout=0.2):  # so that whoever stops this one doesn't wait for the other
                if stop.is_set():
                    raise checks.Stopped
            try:
                how = self._try(self.store.decision(decision), stop)
            finally:
                self._one.release()
        except checks.Stopped:
            pass  # it says nothing about the project. If it still counts, the next start tries it
        except Exception as error:
            if not stop.is_set():
                if not isinstance(error, AeError):
                    traceback.print_exc()
                    error = AeError(f"Something went wrong in ae: {error}")
                how = _failed(f"{error} {error.next_step or ''}".strip())
        with self._lock:  # both at once, so that `again` never finds it going still
            try:
                if how and not stop.is_set():
                    self.store.outcome(decision, "try", how)
            except AeError:  # ae is stopping
                how = None
            finally:
                self._going.pop(decision, None)
        if how and not stop.is_set():
            with suppress(AeError):  # the same
                self._over(self.store.decision(decision))

    def _try(self, yes: Row, stop: threading.Event) -> Row:
        if stop.is_set():
            raise checks.Stopped
        about = yes["about"]
        like = {"id": None, "conversation": yes["conversation"], "agreed": about}
        main = self._merging._main(like)
        base = self._merging._base(like, main)
        sha = _tip(main, base.main_ref)
        seconds, said = 0.0, ""
        tree = self._make(main, sha)
        try:
            for step, command, network in (("setup", about["setup"], True), ("checks", about["checks"], about["network"])):
                if not command:
                    continue
                self.store.outcome(yes["id"], "try", {"state": decisions.TRYING, "step": step})
                with timed(self.store, step, "tried", project=yes["project"]) as took:
                    ran = checks.run(command, tree.folder, workers.cache_of(tree.folder), network=network, stop=stop)
                    took.how = "passed" if ran.passed else "failed"
                why = why_not_passed(ran, sha, *self._merging._there(tree))
                if why:
                    what = f"Getting a fresh copy ready with `{command}` didn't work. " if step == "setup" else ""
                    return {**_failed(f"{what}{why}"), "step": step, "said": ran.said[-KEPT:], "sha": sha}
                seconds, said = ran.seconds, ran.said
            return {"state": decisions.PASSED, "seconds": round(seconds, 1), "said": said[-KEPT:], "sha": sha,
                    "held": not checks.not_held()}
        finally:
            with suppress(AeError, OSError):  # what stays is removed the next time
                self._remove(tree)

    def _make(self, main: Path, sha: str) -> Worktree:
        """Beside the project, as the worktrees for real work are."""
        tree = _tree(main)
        if tree.folder.exists():
            if not self._is_aes(tree):
                raise AeError(f"{tree.folder} is there already, and ae didn't make it.", "Move it away, and try again.")
            self._remove(tree)
        # Forced, as git may still know of one there whose folder is gone. Pruning would also forget the owner's own.
        _git(main, *_without_hooks(main), "worktree", "add", "--force", "--quiet", "--detach", str(tree.folder), sha)
        (_own(tree) / MARK).write_text("ae made this to try the project's checks once.\n", encoding="utf-8")
        return tree

    def _remove(self, tree: Worktree) -> None:
        worktrees._wait_until_unused(tree.folder)
        worktrees._remove(tree, lambda line: None, "--force")


def _tree(main: Path) -> Worktree:
    return Worktree(main.name, "", main, main.with_name(f"{main.name}-trying-checks"))


def _failed(why: str) -> Row:
    return {"state": decisions.FAILED, "why": why}
