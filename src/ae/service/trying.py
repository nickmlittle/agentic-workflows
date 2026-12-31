"""Tries a project's setup and checks once, right after the owner switched work on there.

It's done as for real work: in a worktree beside the project, on what's on main, held in the same way, and
by the same rule for what counts as passed. So whatever can't run in ae shows before an agent has worked for
nothing. What came of it is kept with the owner's yes, and nothing is built before it's there.
"""

from __future__ import annotations

import os
import shutil
import threading
import traceback
from contextlib import nullcontext, suppress
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

from ae import worktrees
from ae.errors import AeError
from ae.rules import decisions
from ae.service import checks, seeing, workers
from ae.service.known import with_folders
from ae.service.merging import Merging, _read, _tip, why_not_passed
from ae.service.store import Store
from ae.service.times import timed
from ae.worktrees import Worktree, _git, _without_hooks

Row = dict[str, Any]

# Why it's locked, as git keeps it. git writes that before anything else of the worktree, so also where ae
# is killed half-way it shows whose it is, and nobody else's is ever removed.
MARK = "ae is trying the checks here, and removes this afterwards"
STOPS_WITHIN = 10  # seconds. A fetch can take longer, and once that's over nothing is run any more.
KEPT = 4_000  # letters of what they said, from the end


def _wanted(yes: Row) -> bool:
    """Whether something of this yes is still to be tried: its checks, or a picture of its app."""
    return decisions.TRYING in (decisions.tried(yes), decisions.seeing(yes))


class Trials:
    """One goes on at a time, over all projects. `over` hears of each that ended by itself. Without `runs`, none
    begins."""

    def __init__(self, store: Store, merging: Merging, over: Callable[[Row], None], runs: bool = True) -> None:
        self.store, self._merging, self._over, self._runs = store, merging, over, runs
        self.see = seeing.see  # tests put a stand-in here
        self._one, self._lock = threading.Lock(), threading.Lock()
        self._going: dict[str, tuple[threading.Thread, threading.Event]] = {}  # by the yes
        self._closed = False
        self._again: set[str] = set()  # asked for while its thread was still finishing
        self._left = threading.Thread(target=self._clear_what_was_left, daemon=True)
        if runs:
            self._left.start()
        self.go_on()  # those that ae was ended in, or before

    def go_on(self) -> None:
        """Begins those that wait to be tried: at the start, and once a hold on all work ends."""
        for project in self.store.state()["projects"]:
            for yes in self.store.switched(project["id"]).values():
                self.begin(yes["id"])

    def begin(self, decision: str) -> None:
        """If it wasn't tried yet. It comes back at once. While all work is held none begins."""
        yes = self.store.decision(decision)
        if not _wanted(yes) or not self._runs:
            return
        # Another yes for the same repo has taken the place of this one's.
        for other in list(self._going):
            if other != decision and self.store.decision(other)["project"] == yes["project"] and not self._counts(other):
                self._stop(other)
        stop = threading.Event()
        with self._lock:
            if self._closed or decision in self._going or self.store.all_stopped():
                return
            thread = threading.Thread(target=self._run, args=(decision, stop), daemon=True)
            self._going[decision] = thread, stop
            thread.start()

    def planning(self, project: str, conversation: str) -> None:
        """The check as planning starts in this chat: each app that a yes set up is pictured again."""
        if not self._runs or self.store.all_stopped():  # or it'd wait for a picture that nobody takes
            return
        for yes in self.store.switched(project).values():
            with self._lock:
                busy = yes["id"] in self._going  # it's being tried, so it was just looked at
            if busy or not yes["about"].get("page_command") or decisions.seeing(yes) == decisions.TRYING:
                continue
            since = datetime.now(timezone.utc).isoformat()
            self.store.outcome(yes["id"], "see", {"state": decisions.TRYING, "planning": conversation, "since": since})
            self.begin(yes["id"])

    def again(self, decision: str) -> None:
        """The owner wants it tried once more, such as after they put something right. Only what didn't pass is."""
        yes = self.store.decision(decision)
        checks_failed = decisions.tried(yes) in (decisions.FAILED, decisions.ANYWAY)
        app_failed = decisions.seeing(yes) in (decisions.FAILED, decisions.CANT)
        if not self._counts(decision) or not (checks_failed or app_failed):
            raise AeError("There are no checks there that failed when ae tried them.")
        if checks_failed:
            self.store.outcome(decision, "try", {"state": decisions.TRYING})
        if app_failed:
            self.store.outcome(decision, "see", {"state": decisions.TRYING, **_planned(yes)})
        with self._lock:
            if decision in self._going:
                self._again.add(decision)  # it begins once that one has let go
        self.begin(decision)

    def tell_to_stop(self, project: str) -> None:
        """Once it's off there. It comes back at once, and none of its commands begins after this."""
        with self._lock:
            going = dict(self._going)
        for decision in self._over_in(project, going):
            going[decision][1].set()

    def stop(self, project: str) -> None:
        """None of its commands runs any more once this is done."""
        for decision in self._over_in(project, list(self._going)):
            self._stop(decision)

    def _over_in(self, project: str, going: Iterable[str]) -> list[str]:
        """Not one that counts: they can have switched it on again while the rest was still being stopped."""
        return [one for one in going if self.store.decision(one)["project"] == project and not self._counts(one)]

    def running(self) -> bool:
        """Whether a project's checks are being tried."""
        with self._lock:
            return bool(self._going)

    def closing(self) -> None:
        with self._lock:
            self._closed = True
            going = list(self._going.values())
        for _, stop in going:
            stop.set()

    def join(self) -> None:
        if self._runs:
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
            thread.join(STOPS_WITHIN)

    def _clear_what_was_left(self) -> None:
        """By an ae that was killed in the middle of a try, also where nothing is tried any more."""
        with self._one, suppress(AeError, OSError):
            for project in with_folders(self.store.state()["projects"])[0]:
                for one in project["folders"]:
                    if one["repository"]:
                        with suppress(AeError, OSError):
                            with self._merging._git_of(Path(one["path"])):
                                self._clear(_tree(Path(one["path"])))

    def _counts(self, decision: str) -> bool:
        on = self.store.switched(self.store.decision(decision)["project"])
        return decision in [one["id"] for one in on.values()]

    # In a thread of its own.

    def _run(self, decision: str, stop: threading.Event) -> None:
        how: Row | None = None
        done = False
        try:
            while not self._one.acquire(timeout=0.2):  # so that whoever stops this one doesn't wait for the other
                if stop.is_set():
                    raise checks.Stopped
            try:
                if self._deferred(decision):
                    return
                yes = self.store.decision(decision)
                if decisions.seeing(yes) == decisions.TRYING:
                    self._see(yes, stop)
                    done = True
                if decisions.tried(yes) == decisions.TRYING:
                    how = self._try(yes, stop)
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
                how, done = None, False
            finally:
                self._going.pop(decision, None)
                again = decision in self._again
                self._again.discard(decision)
        if again and not stop.is_set():
            with suppress(AeError):  # ae is stopping
                self.begin(decision)
        if (how or done) and not stop.is_set():
            with suppress(AeError):  # the same
                self._over(self.store.decision(decision))

    def _see(self, yes: Row, stop: threading.Event) -> None:
        """A picture of the app, as the owner said yes to starting it, from the project's main folder."""
        if stop.is_set() or not self._counts(yes["id"]):
            raise checks.Stopped
        about, merging = yes["about"], self._merging.for_one(lambda line: None, stop)
        planned = _planned(yes)

        def step(at: str) -> None:
            if stop.is_set():
                raise checks.Stopped
            self.store.outcome(yes["id"], "see", {"state": decisions.TRYING, "step": at, **planned})

        try:
            main = merging._main({"id": None, "conversation": yes["conversation"], "agreed": about})
            with timed(self.store, "see", "tried", project=yes["project"]):
                came = self.see(yes["id"], about, main, step, stop)
        except checks.Stopped:
            raise
        except Exception as error:
            traceback.print_exc()
            came = {"state": decisions.FAILED, "kind": "other", "why": f"Something went wrong in ae: {error}"}
        if stop.is_set():
            raise checks.Stopped
        self.store.outcome(yes["id"], "see", {**came, **planned})

    def _deferred(self, decision: str) -> bool:
        """Whether all work was held while it waited for its turn. Then it's left, still to be tried."""
        with self._lock:  # both at once, so that `go_on` never finds it going still
            held = self.store.all_stopped()
            if held:
                self._going.pop(decision, None)
            return held

    def _try(self, yes: Row, stop: threading.Event) -> Row:
        # Asked here, once `stop` knows of it: whoever switches it off does that first, and then stops what goes on.
        if stop.is_set() or not self._counts(yes["id"]):
            raise checks.Stopped
        about, merging = yes["about"], self._merging.for_one(lambda line: None, stop)
        like = {"id": None, "conversation": yes["conversation"], "agreed": about}
        main = merging._main(like)
        base = merging._base(like, main)
        sha = _tip(main, base.main_ref)
        seconds, said = 0.0, ""
        if stop.is_set():
            raise checks.Stopped
        with merging._git_of(main):
            tree = self._make(main, sha)
        try:
            for step, command, network in (("setup", about["setup"], True), ("checks", about["checks"], True)):
                if not command:
                    continue
                if stop.is_set():
                    raise checks.Stopped
                turn = merging._tests.turn(yes["project"], f"the try in {main.name}", stop) if step == "checks" else nullcontext()
                self.store.outcome(yes["id"], "try", {"state": decisions.TRYING, "step": step})
                with turn, timed(self.store, step, "tried", project=yes["project"]) as took:
                    ran = checks.run(command, tree.folder, workers.cache_of(tree.folder), network=network, stop=stop)
                    took.how = "passed" if ran.passed else "failed"
                why = why_not_passed(ran, sha, *merging._there(tree))
                if why:
                    what = f"Getting a fresh copy ready with `{command}` didn't work. " if step == "setup" else ""
                    return {**_failed(f"{what}{why}"), "step": step, "said": ran.said[-KEPT:], "sha": sha}
                seconds, said = ran.seconds, ran.said
            return {"state": decisions.PASSED, "seconds": round(seconds, 1), "said": said[-KEPT:], "sha": sha,
                    "held": not checks.not_held()}
        finally:
            with suppress(AeError, OSError):  # what stays is removed the next time
                with self._merging._git_of(main):  # also if this try was stopped, so it waits for that all the same
                    self._remove(tree)

    def _make(self, main: Path, sha: str) -> Worktree:
        """Beside the project, as the worktrees for real work are."""
        tree = _tree(main)
        self._clear(tree)
        if tree.folder.exists():
            raise AeError(f"{tree.folder} is there already, and ae didn't make it.", "Move it away, and try again.")
        # Forced, as git may still know of one there whose folder is gone. Pruning would also forget the owner's own.
        _git(main, *_without_hooks(main), "worktree", "add", "--force", "--quiet", "--detach", "--lock", "--reason", MARK,
             str(tree.folder), sha)
        return tree

    def _clear(self, tree: Worktree) -> None:
        """What an ae that was killed left there, however far git had come with it."""
        own = _left(tree)
        if not own:
            return
        filled = tree.folder.exists() and any(tree.folder.iterdir())
        if filled:
            worktrees._wait_until_unused(tree.folder)
        with suppress(AeError, OSError):
            self._remove(tree)
        # git doesn't remove what it hadn't finished.
        if own.exists():
            shutil.rmtree(own)
        if filled and tree.folder.exists():
            shutil.rmtree(tree.folder)
        elif tree.folder.exists():
            tree.folder.rmdir()  # so if someone has put something in it since, it stays

    def _remove(self, tree: Worktree) -> None:
        worktrees._wait_until_unused(tree.folder)
        worktrees._remove(tree, lambda line: None, "--force", "--force")  # twice, as it's locked


def _planned(yes: Row) -> Row:
    """What says that a picture was taken as planning started, in which chat and since when."""
    see = yes["outcome"].get("see") or {}
    return {name: see[name] for name in ("planning", "since") if name in see}


def _tree(main: Path) -> Worktree:
    return Worktree(main.name, "", main, main.with_name(f"{main.name}-trying-checks"))


def _left(tree: Worktree) -> Path | None:
    """What git keeps of the one that ae made there. None if there's none, or if someone else's folder is there now."""
    found = worktrees._git_folders(tree.main)
    for own in (found[1] / "worktrees").glob("*") if found else ():
        at = _read(own / "gitdir").strip()  # empty if git hadn't come that far
        if _read(own / "locked").strip() != MARK or at and not _same(own / at, tree.folder / ".git"):
            continue
        if not tree.folder.exists() or tree.folder.is_dir() and not any(tree.folder.iterdir()):
            return own
        says = _read(tree.folder / ".git").removeprefix("gitdir:").strip()
        return own if says and _same(tree.folder / says, own) else None
    return None


def _same(one: Path, other: Path) -> bool:
    return os.path.normcase(os.path.realpath(one)) == os.path.normcase(os.path.realpath(other))


def _failed(why: str) -> Row:
    at = datetime.now(timezone.utc).isoformat()  # so the page can tell one try from the next
    return {"state": decisions.FAILED, "why": why, "at": at}
