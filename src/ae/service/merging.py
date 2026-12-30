"""Where a piece of work is done and how it lands: its worktree, its checks, and the merge.

`ae.rules.workflow` says what comes next. Each call here does one such step, and records what ae saw
in the same go. After ae was killed it's asked again, so each first looks at how things are.

An agent was in the worktree, and may have changed what git runs there. So ae runs no hooks in it.

Several pieces of work go on at once, also in one repo. So whatever touches what they share, such as the
repo's branches and its main checkout, has that repo's git to itself: see `sharing`.
"""

from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import tempfile
import threading
import time
from contextlib import AbstractContextManager, suppress
from copy import copy as the_same
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Callable, Mapping, NoReturn, Sequence

from ae import process, worktrees
from ae.errors import AeError
from ae.rules import designs as designs_rules
from ae.rules import workflow
from ae.service import checks, copies, designs, drawn, looking, shut, workers
from ae.service.known import with_folders
from ae.service.sharing import Locks, Tests
from ae.service.store import Store
from ae.service.times import timed
from ae.settings import data_dir, load_project
from ae.worktrees import Base, Worktree, _ask, _contains, _git, _git_folders, _why, _without_hooks

Row = Mapping[str, Any]
LAPTOP, GITHUB = workflow.LANDS

SHOWN = 12  # pictures that a merge question can show, the newest
MARK = "ae-task"  # in the worktree's own git folder: which piece of work it was made for
LONGEST_NAME = 40
NAMED = 20  # files, in what's kept
MOST_LEFT = 100  # files that the owner can be asked about, by name

# Seconds, for GitHub.
ASKS_EVERY = 15.0
MISSES = 5  # answers in a row that don't come, such as when the network is gone for a moment
SHOWS_WITHIN = 60.0  # a new pull request's checks, or a commit that was just pushed
STEADY_FOR = 30.0  # a job that waits for another only shows once that's over
SETTLES_WITHIN = 5 * 60.0
MACHINE_WITHIN = 20 * 60.0
LONGEST = 2 * 60 * 60.0
PUSHES_WITHIN = 10 * 60.0  # the owner's own hook may check something first
FETCHES_WITHIN = 5 * 60.0

# In a workflow file: where it says what begins it, and one of those with what narrows it down.
ON = re.compile(r"""^["']?on["']?\s*:""")
PULL_REQUEST = re.compile(r"""(?<![\w-])pull_request(_target)?(?![\w-])["']?\s*:?""")
KEY = re.compile(r"([\w-]+)\s*:((?:(?![\w-]+\s*:).)*)", re.DOTALL)

FINE = ("SUCCESS", "NEUTRAL", "SKIPPED")
# How a merge ended that didn't go wrong
MOVED, NO_MACHINE, NEEDS_REVIEW = "main moved on", "no machine", "needs a review"
LOOK_AT_MAIN = "look at main"  # how its times are kept

UNFINISHED = {
    "MERGE_HEAD": "a merge", "rebase-merge": "a rebase", "rebase-apply": "a rebase",
    "CHERRY_PICK_HEAD": "a cherry-pick", "REVERT_HEAD": "a revert",
}


class Moved(AeError):
    """Main isn't where it was when the owner said yes. Nothing was merged."""

    def __init__(self, into: str) -> None:
        super().__init__(f"There's something new on {into}, so nothing was merged.")


class NoMachine(AeError):
    """GitHub's checks wait for a machine that doesn't come."""


class NeedsReview(AeError):
    """The project's own rules want somebody else to review it first. Nothing went wrong, so ae waits for that."""

    def __init__(self, number: int) -> None:
        super().__init__(f"It waits for someone to review pull request {number} on GitHub.")


@dataclass(frozen=True)
class MainNow:
    broken: str = ""  # why nothing may merge by itself
    red: tuple[str, ...] = ()  # what failed there without that, as it never runs for a pull request


def why_not_passed(ran: checks.Ran, sha: str, after: str, left: str) -> str:
    """Why a run of the checks doesn't count as passed, or nothing. They began on `sha`, and found `after` and
    what's `left` behind there at the end."""
    why = [ran.why]
    if after != sha:
        why.append("Something was committed while they ran, so nobody knows what they checked.")
    elif left:
        why.append(f"The checks changed the project, or left files that git doesn't ignore. {left}")
    return " ".join(filter(None, why))


def _begun(task: str) -> Path:
    """That its checks began, and for which commit. In ae's own folder, where no agent can write."""
    return data_dir() / "service" / "checks" / task


def _note(task: str, note: Mapping[str, str]) -> None:
    _begun(task).parent.mkdir(parents=True, exist_ok=True)
    _begun(task).write_text(json.dumps(note), encoding="utf-8")


def _noted(task: str) -> dict[str, str]:
    try:
        return dict(json.loads(_begun(task).read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):  # none, or ae was killed as it wrote it
        return {}


class Merging:
    """`tell` gets a line about what's going on. Set `stop` to have it end soon, wherever it is."""

    def __init__(
        self,
        store: Store,
        tell: Callable[[str], None] = lambda line: None,
        stop: threading.Event | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.store, self.tell, self.stop = store, tell, stop or threading.Event()
        self._clock = clock
        # With `waits` set, it hears for whose checks a piece of work waits, by their titles, and of none once it doesn't.
        self.waits: Callable[[str, Sequence[str]], None] = lambda task, others: None
        self._locks, self._tests = Locks(), Tests()
        # Of each merge that waits for GitHub: how many checks passed, and how many there are. Only while it waits.
        self.github: dict[str, tuple[int, int]] = {}

    def for_one(self, tell: Callable[[str], None], stop: threading.Event) -> Merging:
        """The same one, for a piece of work that's told of and stopped by itself. They share all else."""
        its = the_same(self)
        its.tell, its.stop = tell, stop
        return its

    def _git_of(self, main: Path) -> AbstractContextManager[None]:
        """Nobody else changes this repo's branches, worktrees or main checkout meanwhile. Not for long: never
        while a project's own commands run."""
        return self._locks.hold(("git", main.resolve()), self.stop)

    def _landing_in(self, task: Row) -> AbstractContextManager[None]:
        """Nothing else is merged there meanwhile. `Works` sees to that by itself. This is for what it can't know,
        such as two projects with the same folder."""
        try:
            place = self._main(task).resolve()
        except AeError:  # then nothing is merged there either
            place = task["id"]
        return self._locks.hold(("landing", place), self.stop, wanted=False)  # it can take as long as GitHub's checks

    # What each step does.

    def place(self, task: str) -> Row:
        """Make its branch and worktree from what's on main now, and get it ready.

        The setup runs before any agent was there, so on what's on main. If it fails nothing is
        recorded, and the same worktree is used the next time.

        Work that's there already, on a branch that ae takes up, comes in after that: exactly the commit that was approved, and
        with the commits that it has. Nothing is changed on the branch itself, or in a worktree that it has.
        """
        with self._locks[task]:
            work = self.store.work(task)
            if work.task["base"]:
                return work.task
            _refuse(workflow.why_not_place(work))
            main, setup, design = self._main(work.task), _setup(work.task), workflow.is_design(work.task)
            if not design:
                _git_can_merge(main)
            worktrees._must_know_who(main)
            before = self.store.version_before(task) if design else None
            base = _from_designs(main, before, work.task) if before else self._base(work.task, main)
            taken = "" if design else work.task["agreed"].get(workflow.BRANCH, {}).get("sha", "")
            left = _where_it_left(main, base, work.task["agreed"][workflow.BRANCH]) if taken else ""
            with self._git_of(main), timed(self.store, "worktree", task=task):
                tree = self._made_for(task, main)
                if taken and (not tree or self._there(tree)[0] != taken):
                    _must_be_as_approved(main, work)
                tree = tree or self._make(work.task, main, replace(base, main_ref=left) if taken else base)
            sha, _ = self._there(tree)
            # An earlier try can have stopped at an older commit of that branch, or where it left main then.
            if sha != before["sha"] if before else not _contains(main, taken or base.main_ref, sha):
                raise AeError(f"Someone has worked in {tree.folder} already, so ae can't begin there.",
                              "If nobody has, stop this work and have the lead propose it again.")
            if setup and (not taken or _contains(main, base.main_ref, sha)):  # never with what's on that branch, as the setup has the network
                self.tell("Getting the worktree ready.")
                self._set_up(task, setup, tree.folder, workers.cache_of(tree.folder))
                after, loose = self._there(tree)
                if after != sha or loose:
                    raise AeError(f"The setup changed the project itself. {loose or 'It committed something.'}",
                                  "Choose one that only installs what's needed.")
            if taken:
                _move_forward(tree.folder, taken, _without_hooks(tree.folder))
                sha, loose = self._there(tree)
                if sha != taken or loose:
                    raise AeError(f"{tree.folder} isn't as it is in commit {taken[:12]}. {loose}".strip())
                begun = replace(work, task={**work.task, "base": left})
                return self.store.placed(task, str(tree.folder), tree.name, left, there={"sha": sha, "secrets": _may_hold_secrets(begun, tree, sha)})
            folder = "" if not design else before["designs"][0]["file"].rpartition("/")[0] if before else drawn.folder_for(main, sha, tree.name)
            return self.store.placed(task, str(tree.folder), tree.name, sha, folder)

    def room(self, task: str) -> list[Path]:
        """The files that a designer writes, with the folder for them, just before it begins."""
        with self._locks[task]:
            work = self.store.work(task)
            agreed = work.task["agreed"]
            return drawn.make_room(self._tree(work).folder, agreed["folder"], agreed["count"], designs_rules.version_of(agreed), work.task["base"])

    def take(self, task: str) -> Row:
        """Take what a designer made, as ae committed it, into the talk. If it can't be, the records say why."""
        with self._locks[task]:
            work = self.store.work(task)
            tree, last, agreed, sha = self._tree(work), work.last, work.task["agreed"], work.sha or ""
            _refuse(workflow.why_not_evidence(work, workflow.ANSWERS, last and last["id"], sha, {}))
            report, version = last["said"], designs_rules.version_of(agreed)
            try:
                files = [f"{agreed['folder']}/{name}" for name in designs_rules.files(agreed["count"], version)]
                _refuse(drawn.why_not_only(tree.main, work.task["base"], sha, files))
                made = designs.take(
                    self.store, work.task["conversation"], name=work.task["title"], version=version, folder=tree.folder, commit=sha,
                    designs=designs_rules.of_report(report["designs"], agreed["folder"], version),
                    pick=report["pick"] if agreed["count"] > 1 else "", says=report["why"], task=task,
                )
            except AeError as error:
                return self.store.saw(task, workflow.ANSWERS, sha, False, {"why": str(error)}, last["id"])
            return self.store.took_designs(last["id"], made["id"])

    def look(self, task: str) -> Row:
        """Look at what's there, or for the last stage whether it's merged."""
        with self._locks[task]:
            work = self.store.work(task)
            if work.last and work.last["role"] == workflow.AE:
                return self._look_for_merge(work)
            return self._look_at_designs(work) if workflow.is_design(work.task) else self._look(work)

    def look_for_secrets(self, task: str) -> bool:
        """For work that ae last looked at before it did that. Whether it had to."""
        with self._locks[task]:
            work = self.store.work(task)
            seen = work.seen(workflow.LOOK)
            if seen and "secrets" in seen["data"]:
                return False
            self._look(work)
            return True

    def copy(self, task: str) -> copies.Copy | None:
        """A folder for the reviewer of the commit that's there. The checks run in the worktree meanwhile,
        so without any it can read there."""
        with self._locks[task]:
            work = self.store.work(task)
            if not work.task["agreed"]["checks"]:
                return None
            tree = self._tree(work)
            with self._git_of(tree.main), timed(self.store, "copy", task=task):
                return copies.make(tree.main, tree.folder, work.sha, task)

    def put_away(self, task: str) -> None:
        """Nobody reads in the copy any more. If it can't go now, it does later."""
        folder = self.store.work(task).task["worktree"]
        if folder:
            copies.clear(Path(folder), task)

    def check(
        self, task: str, stop: threading.Event | None = None, tell: Callable[[str], None] | None = None, beside: bool = False,
    ) -> Row:
        """Run the agreed checks, on the commit that's there and nothing else.

        It gives what was recorded: a look instead, if something else is there by now. `beside` is for
        while a reviewer is at work: what's there is looked at once that's over. It waits for its turn first.
        """
        stop, tell = stop or self.stop, tell or self.tell
        with self._locks[task]:
            its = self.store.work(task).task
            if not its["agreed"]["checks"].strip():
                raise AeError("This project has no command that checks it.")
            with self._tests.turn(its["project"], its["title"], stop, lambda others: self.waits(task, others)):
                if self.store.all_stopped():
                    raise checks.Stopped  # all work was held while this waited for its turn
                return self._check(task, stop, tell, beside)

    def _check(self, task: str, stop: threading.Event, tell: Callable[[str], None], beside: bool) -> Row:
        work = self.store.work(task)
        command = work.task["agreed"]["checks"]
        tree, last = self._tree(work), _last(work)
        sha, loose = self._there(tree)
        if sha != work.sha or loose:
            if beside:
                raise AeError("Something else is in the worktree by now, so the checks didn't run.")
            return self._look(work)
        told = {"command": command}
        _refuse(workflow.why_not_evidence(work, workflow.CHECKS, last, sha, told))
        tell(f"Running the checks: {command}")
        note = {"sha": sha, "command": command}
        _note(task, note)  # so what's loose there can be told apart afterwards, also if ae is killed
        try:
            with timed(self.store, "checks", task=task) as took:
                ran = checks.run(
                    command, tree.folder, workers.cache_of(tree.folder), network=True,
                    stop=stop,
                )
                took.how = "passed" if ran.passed else "failed"
        except checks.Stopped:
            with suppress(AeError, OSError):  # only this is theirs, and not what someone changes later
                _note(task, {**note, "left": self._there(tree)[1]})
            raise
        after, left = self._there(tree)
        why = why_not_passed(ran, sha, after, left)
        seen = self.store.saw(task, workflow.CHECKS, sha, not why, {
            **told, "code": ran.code, "said": ran.said, "seconds": round(ran.seconds, 1), "why": why,
            "held": not checks.not_held(), "left": left if after == sha else "",
            **({"tests": list(ran.tests)} if ran.tests and not why else {}),
        }, last)
        _begun(task).unlink(missing_ok=True)
        if (after != sha or left) and not beside:
            self._look(self.store.work(task))
        return seen

    def catch_up(self, task: str) -> Row | None:
        """If main moved on, bring that in. For once the work is ready, so before the owner is asked.

        It gives what was recorded, or None if there's nothing new. With a conflict the work stays as
        it is. Either way the owner has to be asked, as it's another commit or can't be merged.
        """
        with self._locks[task]:
            work = self.store.work(task)
            return self._catch_up(work, self._base(work.task, self._main(work.task)))

    def how_main_is(self, task: str) -> MainNow:
        """Whether main is broken, by its own checks on GitHub. For work that merges by itself.

        On the laptop nothing else checks main. There the agreed checks passed on what main becomes.
        """
        work = self.store.work(task)
        main = self._main(work.task)
        if _stays_here(work.task):
            return MainNow()
        return self._look_at_main(task, _repo_of(main), main, self._base(work.task, main))

    def _look_at_main(self, task: str, repo: str, main: Path, base: Base) -> MainNow:
        with timed(self.store, LOOK_AT_MAIN, task=task) as took:
            now = _how_main_is(repo, main, base)
            took.how = "failed" if now.broken else took.how
            return now

    def merge(self, task: str, red: Sequence[str] = ()) -> bool:
        """Merge the commit that the owner approved, or that merges by itself. Whether main has it now. `red` is what's
        to be told of main then.

        If not, the records say why: main moved on, so they have to be asked again, or something is
        in the way, and then the work is held. It raises only if this can't be merged yet, or if ae
        was told to stop.
        """
        with self._locks[task], self._landing_in(self.store.work(task).task):
            work = self.store.work(task)
            sha = work.sha or ""
            _refuse(workflow.why_not_start(work, sha))
            if work.stage["plan"]["role"] != workflow.AE:
                raise AeError(f"It isn't ready to be merged: the {work.stage['name']} comes first.")
            try:
                main = self._main(work.task)
                base = self._base(work.task, main)
                # Someone may have merged it by hand meanwhile.
                there = self._where_merged(work.task, main, base, sha)
                if there is None and self._catch_up(work, base):
                    return False
            except checks.Stopped:
                raise
            except AeError as error:
                self._hold(task, error)
                return False
            # If someone merged it by hand, it didn't go by itself.
            by_itself = there is None and workflow.goes_by_itself(work)
            attempt = self.store.start(task, sha, **({"ours": {"red": list(red)}} if by_itself else {}))["id"]
            in_the_way = None
            if there is None:
                in_the_way = self._try_to_land(attempt, self.store.work(task), main, base, sha)
            else:
                self.store.ended(attempt, workflow.FINISHED)
            try:
                merged = bool(self.look(task)["passed"])
            except AeError as error:  # such as without a network. It has to look again then
                self._hold(task, in_the_way or error)
                return False
            if not merged and in_the_way:
                self._hold(task, in_the_way)
            return merged

    def tidy(self, task: str) -> None:
        """Remove the worktree and the branch of work that's merged. Refuse if anything could be lost."""
        with self._locks[task]:
            work = self.store.work(task)
            if work.task["state"] != workflow.DONE:
                raise AeError("That work isn't merged yet, so its worktree stays.")
            main, tree = self._main(work.task), self._tree(work, there=False)
            if workflow.is_design(work.task):
                return self._tidy_designs(work, tree)
            base = self._base(work.task, main)
            with self._git_of(main):
                if tree.folder.exists():
                    # First, as git looks into another repo in there by that one's own settings.
                    worktrees._nothing_git_overlooks(tree.folder)
                    worktrees.finish(tree, self.tell, _nobody_to_ask, lambda: None, base)
                    return
                self._delete_what_is_left(work, tree, base)

    def _tidy_designs(self, work: workflow.Work, tree: Worktree) -> None:
        """The folder goes, and the branch stays: it's what keeps the designs."""
        with self._git_of(tree.main):
            if not tree.folder.exists():
                return
            worktrees._must_be_ours(tree)
            worktrees._nothing_git_overlooks(tree.folder)
            if worktrees._nothing_left_over(tree) != (tree.name, work.stages[-1]["sha"]):
                raise AeError(f"Something else is in {tree.folder} by now, so it stays.")
            worktrees._wait_until_unused(tree.folder)
            worktrees._remove(tree, self.tell)

    def _delete_what_is_left(self, work: workflow.Work, tree: Worktree, base: Base) -> None:
        """Its branch, if ae was stopped after the folder went."""
        tip = _tip(tree.main, f"refs/heads/{tree.name}")
        if tip and tip == work.stages[-1]["sha"]:
            worktrees._delete_branch(tree.main, tree.name, tip, base.branches.get(tree.name), self.tell)

    def leftover(self, task: str) -> list[dict[str, Any]]:
        """The files that keep a merged worktree from being removed, each with a mark that differs once
        it's written to. Empty if there are none, too many to name, or something else is in the way."""
        with self._locks[task]:
            work = self.store.work(task)
            tree = self._tree(work, there=False)
            return self._leftover(work, tree) if tree.folder.exists() else []

    def _leftover(self, work: workflow.Work, tree: Worktree) -> list[dict[str, Any]]:
        worktrees._must_be_ours(tree)
        worktrees._nothing_git_overlooks(tree.folder)
        now = worktrees._state(tree, worktrees.Around(None))
        if now.stays or now.branch != tree.name or now.tip != work.stages[-1]["sha"]:
            return []
        files = [{"name": one.name, "how": one.how, "mark": [*one.mark, *one.main_mark]} for one in (*now.files, *now.env)]
        return files if len(files) <= MOST_LEFT else []

    def delete(self, task: str, files: list[Row]) -> bool:
        """Remove a merged worktree with exactly these files in it, as the owner chose. If it's not what
        they were told, nothing goes, and it says so."""
        with self._locks[task]:
            work = self.store.work(task)
            if work.task["state"] != workflow.DONE:
                raise AeError("That work isn't merged yet, so its worktree stays.")
            tree = self._tree(work, there=False)
            base = self._base(work.task, tree.main)
            with self._git_of(tree.main):
                return self._delete(work, tree, base, files)

    def _delete(self, work: workflow.Work, tree: Worktree, base: Base, files: list[Row]) -> bool:
        tip = work.stages[-1]["sha"]
        if not tree.folder.exists():
            self._delete_what_is_left(work, tree, base)
            return True
        if not files or self._leftover(work, tree) != files:
            return False
        worktrees._must_be_merged(tree, tree.name, tip, base, _nobody_to_ask)
        worktrees._wait_until_unused(tree.folder)
        if self._leftover(work, tree) != files:  # an agent can still write as it ends
            return False
        worktrees._remove(tree, self.tell, "--force")
        worktrees._delete_branch(tree.main, tree.name, tip, base.branches.get(tree.name), self.tell)
        return True

    # Where it is.

    def _main(self, task: Row) -> Path:
        """The checkout that this work belongs to: one of the project's folders, by its path or name."""
        project = self.store.project_of(task["conversation"])
        wanted = task["agreed"]["repo"]
        folders = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"]]
        found = [one for one in folders if wanted in (str(one), one.name)]
        if len(found) != 1:
            raise AeError(f"ae can't tell which folder {wanted} is.", "Give the whole path of one of the project's folders.")
        if not worktrees._is_main_checkout(found[0]):
            raise AeError(f"{found[0]} isn't the main checkout of a git repo.")
        return found[0]

    def _base(self, task: Row, main: Path) -> Base:
        """What it's merged into, as that is now. Work that stays on the laptop never asks origin."""
        into = task["agreed"]["into"]
        if _stays_here(task):
            if into not in worktrees._branches(main):
                raise AeError(f"{main.name} has no branch called {into}.")
            return Base(into, f"refs/heads/{into}", {}, local=True)
        settings = load_project(main.name)
        if settings and settings.local_main:
            raise AeError(f"The settings of {main.name} say that its work stays on this laptop, so ae won't push it.",
                          "Change that in `ae setup`, or agree that this work stays here too.")
        with self._git_of(main), timed(self.store, "fetch", task=task["id"]):
            try:
                base = worktrees._fetch(main)
            except AeError:  # another work's push can have changed what's known of origin at the same moment
                base = worktrees._fetch(main)
        if into not in base.branches:
            raise AeError(f"origin has no branch called {into}.")
        return replace(base, main=into, main_ref=worktrees._on_origin(into))

    def _made_for(self, task: str, main: Path) -> Worktree | None:
        """The one ae made for this before it was stopped."""
        for line in _git(main, "worktree", "list", "--porcelain").splitlines():
            folder = Path(line[len("worktree "):])
            if not line.startswith("worktree ") or not folder.is_dir():
                continue
            own, shared = _git_folders(folder) or (None, None)
            if own and own != shared and _read(own / MARK) == task:
                return Worktree(main.name, worktrees._branch(folder), main, folder)
        return None

    def _make(self, task: Row, main: Path, base: Base) -> Worktree:
        # Its commit and not its name, as that could move meanwhile.
        base = replace(base, main_ref=_tip(main, base.main_ref))
        tree = worktrees.add(main, _name(task), base, self.tell)
        (_own(tree) / MARK).write_text(task["id"], encoding="utf-8")
        return tree

    def _tree(self, work: workflow.Work, there: bool = True) -> Worktree:
        if not work.task["base"]:
            raise AeError("It has no worktree yet.")
        main, folder = self._main(work.task), Path(work.task["worktree"])
        tree = Worktree(main.name, work.task["branch"], main, folder, work.task["agreed"]["into"])
        if there:
            worktrees._must_be_ours(tree)
        return tree

    def _set_up(self, task: str, command: str, folder: Path, cache: Path) -> None:
        with timed(self.store, "setup", task=task) as took:
            ran = checks.run(command, folder, cache, network=True, stop=self.stop)
            took.how = took.how if ran.passed else "failed"
        if not ran.passed:
            raise AeError(f"`{command}` didn't work. {ran.why}\n{_end_of(ran.said)}".strip())

    # Looking.

    def _look(self, work: workflow.Work) -> Row:
        task = work.task["id"]
        sha, why = self._there(self._tree(work))
        note = _noted(task)
        # If ae was killed nobody can say what's theirs, so it's what the first look finds.
        if why and note.get("left", why) == why:
            self._cut_off(work, sha, why, note)
        secret = _may_hold_secrets(work, self._tree(work), sha)
        gone = "" if why else _what_it_lost(self._main(work.task), work.task["agreed"].get(workflow.BRANCH), sha)
        # The pictures that ae took for this work, and what stands for the files as they are now, so that an older one
        # is told apart.
        every = looking.records(data_dir(), task)
        taken = every[-SHOWN:]
        screens: dict[str, Any] = {"screens": taken} if taken else {}
        if taken:
            named = self.store.project_of(work.task["conversation"])["settings"]
            here = load_project(named) if named else None
            files = looking.declared(here.page_files) if here else []
            readable = sha if not (why or gone) else ""
            if readable:
                screens["tree"] = looking.mark_of_commit(self._tree(work).folder, sha, files)
            # Whether what an agent saw and says could have the owner's own data in it.
            screens["screens_private"] = looking.beyond(self._tree(work).folder, readable or "", files, every)
        seen = self.store.saw(task, workflow.LOOK, sha, not (why or gone), {
            "why": why or gone, "secrets": secret, **({"rewritten": True} if gone else {}), **screens}, _last(work))
        _begun(task).unlink(missing_ok=True)
        return seen

    def _look_at_designs(self, work: workflow.Work) -> Row:
        """What a designer left. Once it says that it's done, ae commits its files, if that's all there is."""
        tree, agreed, last = self._tree(work), work.task["agreed"], work.last
        with self._git_of(tree.main):
            _, branch, sha = worktrees._where_it_is(tree)
            if branch != tree.name:
                why = f"Its folder is on {f'the branch {branch}' if branch else 'no branch'}, and not on {tree.name}."
            elif last and last["state"] == workflow.FINISHED:
                why = drawn.commit(tree.main, tree.folder, tree.name, work.task["base"], agreed["folder"], agreed["count"],
                                   designs_rules.version_of(agreed))
                _, _, sha = worktrees._where_it_is(tree)
            else:
                why = self._there(tree)[1]
        return self.store.saw(work.task["id"], workflow.LOOK, sha, not why, {"why": why, "secrets": []}, _last(work))

    def _cut_off(self, work: workflow.Work, sha: str, left: str, note: Mapping[str, str]) -> None:
        """Checks that ran beside a review, or right after it, and never got to their end. What they had there
        at that moment can't hold up the review, so it goes to whoever builds next."""
        task, command, last = work.task["id"], work.task["agreed"]["checks"], _last(work)
        told = {"command": command, "code": None, "said": "", "seconds": 0.0, "held": not checks.not_held(), "left": left,
                "why": f"ae was stopped in the middle of them. {left}", "cut": True}
        ran = work.seen(workflow.CHECKS, sha=sha)
        if (
            (note.get("sha"), note.get("command")) == (sha, command) and work.stage["plan"]["role"] == workflow.REVIEWER
            and not (ran and ran["data"].get("command") == command and not ran["data"].get("cut"))
            and not workflow.why_not_evidence(work, workflow.CHECKS, last, sha, told)
        ):
            self.store.saw(task, workflow.CHECKS, sha, False, told, last)

    def _there(self, tree: Worktree) -> tuple[str, str]:
        """The commit that's in the worktree, and why that isn't all of it."""
        for _ in range(3):
            own, branch, sha = worktrees._where_it_is(tree)
            why = _what_is_loose(tree, own, branch)
            if worktrees._where_it_is(tree) == (own, branch, sha):
                return sha, why
        raise AeError(f"{tree.folder} keeps changing.", "Something is still at work there.")

    def _look_for_merge(self, work: workflow.Work) -> Row:
        sha, main = work.last["sha"], self._main(work.task)
        told = self._where_merged(work.task, main, self._base(work.task, main), sha)
        # What was clicked, seen and not checked stays with the merge, also where nobody was asked before it.
        if told is not None and (looked_at := workflow.on_screen(work)):
            told = {**told, "looked": looked_at}
        return self.store.saw(work.task["id"], workflow.MERGED, sha, told is not None, told or {}, work.last["id"])

    def _where_merged(self, task: Row, main: Path, base: Base, sha: str) -> dict[str, Any] | None:
        """What's known of how this commit got onto main, or None if it isn't there."""
        if _contains(main, base.main_ref, sha):
            return {}
        pulls = [] if base.local else _pulls(_repo_of(main), task, main)
        pull = next((one for one in pulls if _is_it_merged(one, sha)), None)
        if not pull:
            return None
        told: dict[str, Any] = {"pull": pull["number"], "commit": (pull["mergeCommit"] or {}).get("oid") or ""}
        # Main can still move in the moment that GitHub takes to merge.
        if told["commit"] and _tree_of(main, told["commit"]) != _tree_of(main, sha):
            told["also"] = f"Something else came onto {base.main} before it, so it isn't only this."
        return told

    # Main moved on.

    def _catch_up(self, work: workflow.Work, base: Base) -> Row | None:
        tree, task, last = self._tree(work), work.task["id"], _last(work)
        main = tree.main
        sha, loose = self._there(tree)
        if sha != work.sha or loose:
            # ae may have been killed right after it brought main in.
            came = None if loose else _only_main_came(main, work.sha or "", sha, base.main_ref)
            if came and not workflow.why_not_evidence(work, workflow.MAIN, last, sha, _from(work.sha, came)):
                return self.store.saw(task, workflow.MAIN, sha, True, _from(work.sha, came), last)
            return self._look(work)
        now = _tip(main, base.main_ref)
        before = work.seen(workflow.MAIN)
        for known in (work.task["base"], *([before["data"]["main"]] if before and before["passed"] else [])):
            if not _contains(main, now, known):
                raise AeError(f"{base.main} no longer has the commit {known[:12]}, which this work began from. "
                              "Merging it would bring that back.", "Look at what happened to it first.")
        if _contains(main, sha, now):
            return None
        _refuse(workflow.why_not_evidence(work, workflow.MAIN, last, sha, _from(sha, now)))
        if before and not before["passed"] and (before["sha"], before["data"]["main"]) == (sha, now):
            return None  # it's known, and the owner can be asked
        self.tell(f"There's something new on {base.main}, so that's brought in first.")
        with timed(self.store, "main", task=task) as took:
            both, conflicts = _put_together(main, sha, now)
            if conflicts:
                took.how = "conflict"
                return self.store.saw(task, workflow.MAIN, sha, False, {**_from(sha, now), "files": conflicts}, last)
            self._get_what_is_new(work, tree, now)
            new = _git(main, "commit-tree", both, "-p", sha, "-p", now, "-m", f"Bring in {base.main}")
            _move_forward(tree.folder, new, _without_hooks(tree.folder))
        return self.store.saw(task, workflow.MAIN, new, True, _from(sha, now), last)

    def _get_what_is_new(self, work: workflow.Work, tree: Worktree, now: str) -> None:
        """Main may need something new. So the setup runs again, in a copy of main and with a new cache:
        never with what an agent could change, as it has the network. If it fails, the checks will tell."""
        setup = _setup(work.task)
        if not setup:
            return
        place = Path(tempfile.mkdtemp(prefix="ae-main-"))
        try:
            copy = place / tree.main.name
            with self._git_of(tree.main):
                _git(tree.main, "clone", "--quiet", "--shared", "--no-checkout", str(tree.main), str(copy))
            _git(copy, "checkout", "--quiet", "--detach", now)
            self._set_up(work.task["id"], setup, copy, place / "cache")
            cache = workers.cache_of(tree.folder)
            # Moved away before it's deleted, as something in there may refuse that.
            old = Path(tempfile.mkdtemp(prefix="old-", dir=cache.parent))
            if os.path.lexists(cache):
                cache.rename(old / "cache")
            shutil.move(str(place / "cache"), str(cache))
            shutil.rmtree(old, ignore_errors=True)
        except checks.Stopped:
            raise
        except (AeError, OSError) as error:
            self.tell(f"What's new on main couldn't be got ready. {error}")
        finally:
            shutil.rmtree(place, ignore_errors=True)

    # The merge.

    def _try_to_land(self, attempt: str, work: workflow.Work, main: Path, base: Base, sha: str) -> AeError | None:
        """What's in the way, if it's for the owner. How it ended is recorded."""
        try:
            if base.local:
                with self._git_of(main), timed(self.store, "merge", task=work.task["id"]):
                    self._must_be_on(work.task["id"])
                    _move_main(main, base.main, sha)
            else:
                self._land_on_github(work, main, base, sha)
        except Moved as error:
            self.store.ended(attempt, workflow.STOPPED, MOVED, str(error))
        except checks.Stopped as error:
            self.store.ended(attempt, workflow.STOPPED, why=str(error))
            raise
        except NoMachine as error:
            self.store.ended(attempt, workflow.STOPPED, NO_MACHINE, str(error))
            return error
        except NeedsReview as error:
            self.store.ended(attempt, workflow.STOPPED, NEEDS_REVIEW, str(error))
        except AeError as error:
            self.store.ended(attempt, workflow.FAILED, why=str(error))
            return error
        except Exception as error:
            self.store.ended(attempt, workflow.FAILED, why=f"Something went wrong in ae: {error}")
            self._hold(work.task["id"], AeError(f"Something went wrong in ae: {error}"))
            raise
        else:
            self.store.ended(attempt, workflow.FINISHED)
        return None

    def _must_be_on(self, task: str) -> None:
        """Right before what can't be taken back, as the owner can have stopped it or switched work off since it began, or
        what made it fine to merge by itself can have changed."""
        if self.stop.is_set():
            raise checks.Stopped
        work = self.store.work(task)
        why = workflow.why_not_here(work) or (work.task["held"] or workflow.why_not_by_itself(work) if _by_itself(work) else "")
        if why:
            raise checks.Stopped(why)

    def _hold(self, task: str, error: AeError) -> None:
        """So that it isn't tried over and over. The owner lets it go on."""
        self.store.hold(task, f"{error} {error.next_step or ''}".strip())

    def _land_on_github(self, work: workflow.Work, main: Path, base: Base, sha: str) -> None:
        task, repo = work.task, _repo_of(main)
        pulls = _pulls(repo, task, main)
        if any(_is_it_merged(one, sha) for one in pulls):
            return
        self._must_be_on(task["id"])
        # Without this repo's git, as the project's own hook for a push can take minutes. It's one commit that's there
        # already, to a branch that's only this work's.
        with timed(self.store, "push", task=task["id"]):
            _push(main, task, sha)
        pull = next((one for one in pulls if one["state"] == "OPEN"), None)
        if not pull:
            self._must_be_on(task["id"])
            with timed(self.store, "pull request", task=task["id"]):
                pull = self._open(repo, task, main)
        with timed(self.store, "github", task=task["id"]):
            self._wait_for_checks(task["id"], repo, pull["number"], base.main, sha, main)
        # The wait can be long. GitHub itself only makes sure of the commit that's merged.
        now = self._base(task, main)
        if not _contains(main, sha, now.main_ref):
            raise Moved(base.main)
        address, about = _address(main), _about(self.store.work(task["id"]))
        if _by_itself(self.store.work(task["id"])):
            try:
                why = self._look_at_main(task["id"], repo, main, now).broken
            except AeError as error:
                why = f"ae can't tell whether {base.main} is broken. {error}"
            if why:
                raise checks.Stopped(why)  # it looks once more, and asks the owner if it's still so
        self.tell(f"Merging pull request {pull['number']}.")
        self._must_be_on(task["id"])  # with nothing in between that takes time
        with timed(self.store, "merge", task=task["id"]):
            done = _gh(main, "pr", "merge", str(pull["number"]), "--repo", repo, "--squash", "--match-head-commit", sha,
                       "--author-email", address, "--subject", f"{task['title']} (#{pull['number']})",
                       "--body-file", "-", text=about)
            self._wait_until_merged(repo, pull["number"], main, _why(done) if done.returncode else "")

    def _open(self, repo: str, task: Row, main: Path) -> Row:
        done = _gh(main, "pr", "create", "--repo", repo, "--head", task["branch"], "--base", task["agreed"]["into"],
                   "--title", task["title"], "--body-file", "-", text=_about(self.store.work(task["id"])))
        until = self._clock() + SHOWS_WITHIN
        while True:
            # Asked for, whatever `gh` said: it may have been opened all the same.
            found = next((one for one in _pulls(repo, task, main) if one["state"] == "OPEN"), None)
            if found:
                return found
            if done.returncode or self._clock() > until:
                raise AeError(f"The pull request couldn't be opened. {_why(done)}")
            self._pause()

    def _wait_for_checks(self, task: str, repo: str, number: int, into: str, sha: str, main: Path) -> None:
        """Until GitHub would merge it. It never waits without an end."""
        try:
            self._wait_until_ready(task, repo, number, into, sha, main)
        finally:
            self.github.pop(task, None)

    def _wait_until_ready(self, task: str, repo: str, number: int, into: str, sha: str, main: Path) -> None:
        self.tell(f"Waiting for GitHub's checks of pull request {number}.")
        shows_within, must_show = _checks_to_expect(main, sha, into)
        began = changed = self._clock()
        before, misses = None, 0
        while True:
            try:
                pull = _view(repo, number, main)
                misses = 0
            except AeError:
                misses += 1
                if misses >= MISSES:
                    raise
                self._pause()
                continue
            now = self._clock()
            runs = _last_runs(pull["statusCheckRollup"] or []) if pull["headRefOid"] == sha else {}
            self.github[task] = list(runs.values()).count("fine"), len(runs)
            if pull != before:
                before, changed = pull, now
            if _may_merge(pull, number, into, sha, now - began, now - changed):
                if pull["statusCheckRollup"] or pull["state"] == "MERGED":
                    return
                if now - began >= shows_within:
                    if not must_show:
                        return
                    raise NoMachine(f"GitHub hasn't begun any check in {shows_within / 60:g} minutes, and this repo has "
                                    "some for each pull request. It may have no machine for them.",
                                    "Try again later. If Actions is switched off there, merge it by hand.")
            if now - began > LONGEST:
                raise AeError(f"GitHub's checks still weren't done after {LONGEST / 3600:g} hours.",
                              f"Look at pull request {number}.")
            self._pause()

    def _wait_until_merged(self, repo: str, number: int, main: Path, why: str) -> None:
        until = self._clock() + (0 if why else SETTLES_WITHIN)
        while True:
            if _view(repo, number, main)["state"] == "MERGED":
                return
            if self._clock() >= until:
                raise AeError(f"GitHub hasn't merged pull request {number}. {why}".strip())
            self._pause()

    def _pause(self) -> None:
        if self.stop.wait(ASKS_EVERY):
            raise checks.Stopped


# What was agreed.


def _stays_here(task: Row) -> bool:
    """Anything but GitHub does, so a word that isn't known never pushes."""
    return task["agreed"]["lands"] != GITHUB


def _setup(task: Row) -> str:
    setup = task["agreed"].get("setup") or ""
    if not isinstance(setup, str):
        raise AeError("The setup should be one command, or empty.")
    return setup.strip()


def _name(task: Row) -> str:
    """Its branch, such as 14-the-gate. With designs it's 14-the-gate-design. Without a ticket their name comes after "design",
    as a number at the front would be taken for one."""
    design = workflow.is_design(task)
    words = re.findall(r"[^\W_]+", f"{task['ticket'] or 'design'} {task['title']}".lower())
    name = words[0] if words else "work"
    for word in words[1:]:
        if len(name) + len(word) >= LONGEST_NAME:
            break
        name += f"-{word}"
    version = designs_rules.version_of(task["agreed"]) if design else 1
    return name[:LONGEST_NAME] + ("-design" if design and task["ticket"] else "") + (f"-v{version}" if version > 1 else "")


def _about(work: workflow.Work) -> str:
    """The text of the pull request and of its commit: what the owner agreed to, and where ae looked at it on a screen,
    what was clicked, seen and not checked."""
    agreed = work.task["agreed"]
    said = [agreed["what"].strip(), "", "It's right when:", *(f"- {one}" for one in agreed["right"])]
    if screens := workflow.on_screen(work, public=True):
        said += ["", "Looked at on a screen:", *screens]
    return "\n".join(said)


# git, in the worktree and in the main checkout.


def _last(work: workflow.Work) -> str | None:
    return work.last["id"] if work.last else None


def _own(tree: Worktree) -> Path:
    """Where git keeps this worktree's own things. No commit has them, and they go when it goes."""
    return worktrees._where_it_is(tree)[0]


def _read(file: Path) -> str:
    try:
        return file.read_text(encoding="utf-8")
    except OSError:
        return ""


def _from_designs(main: Path, before: Row, task: Row) -> Base:
    """Where a new version begins: at the commit of the one before it, so that all of them are in there. Not at main, as
    then the designs would have to be brought together with it."""
    if _tip(main, before["sha"]) != before["sha"]:
        raise AeError(f"Commit {before['sha'][:7]}, with version {before['version']} of these designs, isn't there any more.",
                      "It was on a branch of its own. If that can't be brought back, new designs need another name.")
    return Base(task["agreed"]["into"], before["sha"], {}, local=True)


# A branch that was there already, with work that ae takes up.


def _tip_of(main: Path, name: str) -> str:
    """The last commit of the branch with exactly this name, on this laptop or as `origin/...`. Empty if there's none."""
    listed = _git(main, "for-each-ref", "--format=%(objectname) %(refname)", "refs/heads", "refs/remotes")
    there = {ref: sha for sha, _, ref in (line.partition(" ") for line in listed.splitlines())}
    return there.get(f"refs/heads/{name}") or there.get(f"refs/remotes/{name}") or ""


def branch_to_take(main: Path, name: str, into: str, lands: str) -> dict[str, Any]:
    """The branch as it is now, for the owner to approve: with its last commit, and how many it has that aren't in what it
    goes into. That's as this laptop knows it, so origin isn't asked."""
    sha = _tip_of(main, name)
    if not sha:
        raise AeError(f"{main.name} has no branch called {name}.",
                      "Look with `git branch -a`. One that's only on GitHub begins with `origin/`.")
    onto = worktrees._on_origin(into) if lands == GITHUB else f"refs/heads/{into}"
    if not _tip(main, onto):
        raise AeError(f"{main.name} has no branch called {into} to compare {name} with.")
    count = int(_git(main, "rev-list", "--count", sha, "--not", onto))
    if not count:
        raise AeError(f"All that's on {name} is on {into} already, so there's nothing to take up.")
    return {"name": name, "sha": sha, "commits": count}


def how_far_behind(main: Path, its: Row, into: str, lands: str) -> int:
    """How many commits of what it goes into aren't on that branch. The setup and the checks run without them until the end."""
    onto = worktrees._on_origin(into) if lands == GITHUB else f"refs/heads/{into}"
    return int(_git(main, "rev-list", "--count", onto, "--not", its["sha"]))


def _where_it_left(main: Path, base: Base, its: Row) -> str:
    """The last commit that it has from main. All after that is the work, so that's what is reviewed."""
    if _tip(main, its["sha"]) != its["sha"]:
        raise AeError(f"Commit {its['sha'][:12]}, of the branch {its['name']}, isn't there any more.")
    left = _ask(main, "merge-base", base.main_ref, its["sha"]).stdout.strip()
    if not left:
        raise AeError(f"The branch {its['name']} has nothing in common with {base.main}, so it can't be merged into that.")
    if left == its["sha"]:
        raise AeError(f"All that's on {its['name']} is on {base.main} by now, so there's nothing left to take up.")
    return left


def _must_be_as_approved(main: Path, work: workflow.Work) -> None:
    its = work.task["agreed"][workflow.BRANCH]
    now = _tip_of(main, its["name"])
    newer = int(_git(main, "rev-list", "--count", now, "--not", its["sha"])) if now and _contains(main, now, its["sha"]) else 0
    why = workflow.why_not_take(work, now, newer)
    if why:
        raise AeError(why, "To have it as it is now, tell the lead.")


def _what_it_lost(main: Path, its: Row | None, sha: str) -> str:
    """That work which was taken up doesn't have those commits any more, such as after a rebase. The owner approved those."""
    if not its or _contains(main, sha, its["sha"]):
        return ""
    return (f"The commits of the branch {its['name']} aren't all there any more as they were: {its['sha']} is gone. Put them back, and add what's "
            "new as commits after them.")


def _tip(main: Path, ref: str) -> str:
    """Its last commit, or empty if there's no such branch."""
    return _ask(main, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").stdout.strip()


def _tree_of(main: Path, commit: str) -> str:
    return _ask(main, "rev-parse", "--verify", "--quiet", f"{commit}^{{tree}}").stdout.strip()


def _git_can_merge(main: Path) -> None:
    if _ask(main, "merge-tree", "--write-tree", "HEAD", "HEAD").returncode:
        raise AeError("ae needs git 2.38 or newer to merge.", "Update git: https://git-scm.com")


def _what_is_loose(tree: Worktree, own: Path, branch: str) -> str:
    """Why its commit isn't all that's there, or empty."""
    if branch != tree.name:
        return f"It's on {f'the branch {branch}' if branch else 'no branch'}, and not on {tree.name}."
    going = next((what for name, what in UNFINISHED.items() if (own / name).exists()), "")
    if going:
        return f"{going[0].upper()}{going[1:]} isn't finished there."
    # By its settings another repo in there could have git run something, so it doesn't look into those.
    safe = (*_without_hooks(tree.folder), "-c", "core.fsmonitor=false")
    said = _git(tree.folder, "--no-optional-locks", *safe, "status", "--porcelain", "-z", "--untracked-files=all",
                "--no-renames", "--ignore-submodules=dirty")
    names = [part[3:] for part in said.split("\0") if part]
    if names:
        return f"Not committed: {_listed(names)}."
    marked = [line.split(" ", 1) for line in _git(tree.folder, "ls-files", "-v", "-z").split("\0") if line]
    hidden = [name for tag, name in marked if (tag.islower() or tag == "S") and (tree.folder / name).exists()]
    return f"git was told to overlook changes to {_listed(hidden)}." if hidden else ""


def _may_hold_secrets(work: workflow.Work, tree: Worktree, sha: str) -> list[Row]:
    """The files in any commit of this work that may hold a secret, by their names: also one that was deleted again,
    as it's still in what's pushed or merged. What came from main is already there."""
    mains = [work.task["base"], *(one["data"]["main"] for one in work.evidence if one["kind"] == workflow.MAIN)]
    commits = _git(tree.main, "rev-list", "--ignore-missing", sha, "--not", *mains)
    said = process.run(
        ["git", "diff-tree", "--stdin", "--root", "-r", "-c", "--name-only", "--no-renames", "--no-commit-id", "--diff-filter=d", "-z"],
        cwd=tree.main, text=f"{commits}\n")
    if said.returncode:
        raise AeError(f"git can't tell which files are in this work. {_why(said)}")
    names = shut.of(dict.fromkeys(one for one in said.stdout.split("\0") if one), tree.folder, tree.main,
                    packages=True)  # nobody commits those as a rule
    there = set(_git(tree.main, "ls-tree", "-r", "-z", "--name-only", sha).split("\0")) if names else ()
    return [{"name": name, "gone": name not in there} for name in names]


def _listed(names: Sequence[str]) -> str:
    more = f" and {len(names) - NAMED} more" if len(names) > NAMED else ""
    return ", ".join(names[:NAMED]) + more


def _from(sha: str | None, main: str) -> dict[str, Any]:
    return {"from": sha, "main": main}


def _put_together(main: Path, one: str, other: str) -> tuple[str, list[str]]:
    """What a merge of these two would have in it, and the files in conflict. No file is touched."""
    done = _ask(main, "merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", one, other)
    tree, *files = [part for part in done.stdout.split("\0") if part] or [""]
    if done.returncode == 0 and tree:
        return tree, []
    if done.returncode == 1 and files:
        return "", files
    raise AeError(f"git can't put this work and what's on main together. {_why(done)}")


def _only_main_came(main: Path, before: str, sha: str, main_ref: str) -> str:
    """The commit of main that this one brought in, if that's all it did to the one before."""
    parents = _git(main, "rev-list", "--parents", "--max-count=1", sha).split()[1:]
    if len(parents) != 2 or parents[0] != before or not _contains(main, main_ref, parents[1]):
        return ""
    both, _ = _put_together(main, *parents)
    return parents[1] if both == _tree_of(main, sha) else ""


def _move_forward(folder: Path, sha: str, first: Sequence[str] = ()) -> None:
    """A checkout, to a later commit. git refuses if a file that isn't committed is in the way."""
    # Without the second git replaces ignored files without a word, and with the owner's own setting
    # for the first it would move their changes about.
    done = _ask(folder, *first, "merge", "--quiet", "--ff-only", "--no-autostash", "--no-overwrite-ignore", sha)
    if done.returncode:
        raise AeError(f"git wouldn't change {folder}, so everything there is as it was. {_why(done)}")


def _move_main(main: Path, into: str, sha: str) -> None:
    """The laptop's own main, forward to this commit. Nothing leaves the laptop."""
    ref = f"refs/heads/{into}"
    where = None
    for line in _git(main, "worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            where = Path(line[len("worktree "):])
        elif line == f"branch {ref}":
            break
    else:
        where = None
    if where and not where.is_dir():
        raise AeError(f"git still has {into} checked out in {where}, and that folder is gone.",
                      f"If it was moved, put it back. If not, run `git worktree prune` in {main}.")
    try:
        if where:
            _move_forward(where, sha)
        else:
            # Only forward, and not if a checkout is in the middle of something with it.
            _git(main, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules", ".",
                 f"{sha}:{ref}")
    except AeError as error:
        if not _contains(main, sha, ref):
            raise Moved(into) from error
        raise


# GitHub, through the owner's `gh`.


def _push(main: Path, task: Row, sha: str) -> None:
    """This one commit to this work's own branch, and nothing else. The only push there is here."""
    if _stays_here(task):
        raise AeError("This work stays on the laptop, so ae doesn't push it.")
    branch = task["branch"]
    if branch == task["agreed"]["into"] or worktrees.SHARED.fullmatch(branch):
        raise AeError(f"{branch} is a branch that others start from, so ae doesn't push to it.")
    done = _ask(main, "push", "--quiet", "--no-follow-tags", "--no-recurse-submodules", "origin",
                f"{sha}:refs/heads/{branch}", timeout=PUSHES_WITHIN)
    if done.returncode:
        raise AeError(f"{branch} couldn't be pushed. {_why(done)}")


def _gh(main: Path, *args: str, text: str | None = None) -> Any:
    return process.run(["gh", *args], cwd=main, text=text, timeout=FETCHES_WITHIN)


def _told(main: Path, *args: str) -> Any:
    done = _gh(main, *args)
    if done.returncode:
        raise AeError(f"GitHub can't be asked. {_why(done)}")
    try:
        return json.loads(done.stdout)
    except ValueError as error:
        raise AeError("gh gave an answer ae doesn't understand.") from error


def _repo_of(main: Path) -> str:
    """The repo that `gh` works on there. With more than one remote, that may not be where ae pushes."""
    repo = _told(main, "repo", "view", "--json", "nameWithOwner,url")
    fetches, *_ = _git(main, "remote", "get-url", "origin").splitlines()
    # A remote can have another place to push to, or more than one.
    for pushes in _git(main, "remote", "get-url", "--push", "--all", "origin").splitlines():
        if _place_of(pushes) != _place_of(fetches):
            raise AeError(f"origin is {'/'.join(_place_of(fetches))}, but a push goes to {'/'.join(_place_of(pushes))} "
                          "too or instead.", f"In {main}, look at `git remote -v`.")
    name = "/".join(_place_of(fetches)[1:])
    if repo["nameWithOwner"].casefold() != name:
        raise AeError(f"gh works on {repo['nameWithOwner']} there, but origin is {name}.",
                      f"In {main}, run `gh repo set-default {name}`.")
    # What has no dot in it is a folder, or a name from the owner's own ssh settings.
    server, ours = _place_of(fetches)[0], _place_of(repo["url"])[0]
    if server != ours and re.fullmatch(r"[\w-]+(\.[\w-]+)+", server):
        raise AeError(f"gh works on {ours} there, but origin is on {server}.", f"In {main}, look at `git remote -v`.")
    return repo["url"]


def _place_of(address: str) -> tuple[str, ...]:
    """Where a remote is, however it's written: the server, the owner and the repo. No sign-in in it."""
    plain = re.sub(r"^\w+://", "", address.strip().replace("\\", "/")).rpartition("@")[2]
    parts = [part for part in re.split(r"[/:]", re.sub(r"(\.git)?/*$", "", plain)) if part]
    server = "/".join(part for part in parts[:-2] if not part.isdigit())  # without a port
    server = re.sub(r"^ssh\.(?=github\.com$)", "", server, flags=re.IGNORECASE)  # its other door
    return tuple(part.casefold() for part in (server, *parts[-2:]))


def _checks_to_expect(main: Path, sha: str, into: str) -> tuple[float, bool]:
    """How long the first check may take to show, and whether there has to be one."""
    names = _git(main, "ls-tree", "-r", "-z", "--name-only", sha, "--", ".github/workflows").split("\0")
    begin = {_begins(_ask(main, "show", f"{sha}:{name}").stdout, into) for name in names if name}
    if "always" in begin:
        return MACHINE_WITHIN, True
    return (SETTLES_WITHIN if "maybe" in begin else SHOWS_WITHIN), False


def _begins(workflow_file: str, into: str) -> str:
    """Whether this one begins for each pull request into that branch: always, maybe or never.

    Only what's under `on:` counts. One for some files or branches may rightly not begin.
    """
    lines = [re.sub(r"(^|\s)#.*", "", line).rstrip() for line in workflow_file.splitlines()]
    lines = list(filter(None, lines))
    first = next((number for number, line in enumerate(lines) if ON.match(line)), None)
    if first is None:
        return "never"
    rest = itertools.takewhile(lambda line: line[0] in " \t-", lines[first + 1:])
    on = [ON.sub("   ", lines[first]), *rest]
    for number, line in enumerate(on):
        found = PULL_REQUEST.search(line)
        if not found:
            continue
        depth = _indent(line)
        under = itertools.takewhile(lambda one: _indent(one) > depth, on[number + 1:] if number else ())
        for key, values in KEY.findall("\n".join([line[found.end():], *under])):
            words = set(re.findall(r"[^\s,\[\]{}'\"-][^\s,\[\]{}'\"]*", values))
            if key == "branches" and words & {into, "**"} and not any(word.startswith("!") for word in words):
                continue
            if key == "types" and "opened" in words:
                continue
            return "maybe"
        return "always"
    return "never"


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _address(main: Path) -> str:
    """The one that the owner's commits in this repo have."""
    return _git(main, "var", "GIT_AUTHOR_IDENT").rpartition("<")[2].partition(">")[0]


def _pulls(repo: str, task: Row, main: Path) -> list[Row]:
    """This branch's pull requests into the agreed one. Not those from someone else's copy of the repo."""
    found = _told(main, "pr", "list", "--repo", repo, "--head", task["branch"], "--base", task["agreed"]["into"],
                  "--state", "all", "--limit", "100", "--json", "number,state,headRefOid,isCrossRepository,mergeCommit")
    return [one for one in found if not one["isCrossRepository"]]


# The last commits of main, each with its checks and the workflow that each is from.
OF_MAIN = """\
query($owner: String!, $name: String!, $ref: String!) { repository(owner: $owner, name: $name) { ref(qualifiedName: $ref) {
  target { ... on Commit { history(first: 50) { nodes { statusCheckRollup { contexts(first: 100) { pageInfo { hasNextPage } nodes {
    __typename
    ... on CheckRun { name status conclusion startedAt completedAt checkSuite { workflowRun { workflow { name resourcePath } } } }
    ... on StatusContext { context state }
  } } } } } } } } } }"""
GIVEN_UP = ("CANCELLED", "STALE")  # nobody knows what it would have come to


def _how_main_is(repo: str, main: Path, base: Base) -> MainNow:
    """By the last that each workflow there came to: one can run for some commits only, so another that's green says nothing of it.

    Only what also runs for pull requests can say that main is broken. If ae can't tell that of one, it counts. One that
    counts and has no result yet, not from an earlier commit either, leaves it open how main is.
    """
    unsure = f"ae can't tell whether {base.main} is broken."
    server, owner, name = _place_of(repo)
    told = _told(main, "api", "graphql", "--hostname", server, "-f", f"query={OF_MAIN}", "-f", f"owner={owner}", "-f", f"name={name}",
                 "-f", f"ref=refs/heads/{base.main}")
    try:
        commits = [one["statusCheckRollup"] for one in told["data"]["repository"]["ref"]["target"]["history"]["nodes"]]
        came_to, other, counts, known, seen = {}, {}, {}, set(), {}
        for rollup in filter(None, commits):
            if rollup["contexts"]["pageInfo"]["hasNextPage"]:
                return MainNow(f"{unsure} It has more checks on GitHub than ae can look through.")
            files, over = {}, {}  # by their file first: two workflows can have the same names
            for one in map(_flat, rollup["contexts"]["nodes"]):
                files.setdefault(one["file"], []).append(one)
            for file, check, how in [(file, *each) for file, runs in files.items() for each in _last_runs(runs).items()]:
                its = [one for one in files[file] if (one.get("context") or _name_of(one)) == check]
                of = file or check
                if of in known:
                    continue
                if of not in counts:
                    counts[of] = not file or _runs_for_pulls(main, base, file)
                if how == "failed" and all(one.get("conclusion") in (*FINE, *GIVEN_UP) for one in its):
                    how = "waiting"
                if how in ("fine", "failed"):
                    (came_to if counts[of] else other).setdefault((of, check), how)
                seen[(of, check)] = True
                over.setdefault(of, []).append(how in ("fine", "failed"))
            known |= {one for one, ended in over.items() if all(ended)}
    except (KeyError, TypeError) as error:
        raise AeError("GitHub gave an answer about main that ae doesn't understand.") from error
    failed = list(dict.fromkeys(check for (_, check), how in came_to.items() if how == "failed"))
    open_yet = list(dict.fromkeys(one[1] for one in seen if counts[one[0]] and one[0] not in known and one not in came_to))
    broken = f"{base.main} is broken: {_listed(failed)} failed there on GitHub." if failed else (
        f"{unsure} These have no result there yet: {_listed(open_yet)}." if open_yet else "")
    return MainNow(broken, tuple(dict.fromkeys(check for (_, check), how in other.items() if how == "failed")))


def _flat(one: Row) -> Row:
    """As `gh pr view` has it, with the file of its workflow."""
    flow = ((one.get("checkSuite") or {}).get("workflowRun") or {}).get("workflow") or {}
    return {**one, "workflowName": flow.get("name"), "file": (flow.get("resourcePath") or "").rpartition("/")[2]}


def _runs_for_pulls(main: Path, base: Base, file: str) -> bool:
    """Also if ae can't tell."""
    said = _ask(main, "show", f"{base.main_ref}:.github/workflows/{file}")
    known = not said.returncode and any(ON.match(line) for line in said.stdout.splitlines())
    return not known or _begins(said.stdout, base.main) != "never"


def _by_itself(work: workflow.Work) -> bool:
    """Whether the merge that's going on isn't by a yes of the owner's."""
    return bool(work.going and work.going["role"] == workflow.AE and work.going["said"].get("by_itself"))


def _is_it_merged(pull: Row, sha: str) -> bool:
    return pull["state"] == "MERGED" and pull["headRefOid"] == sha


def _view(repo: str, number: int, main: Path) -> Row:
    return _told(main, "pr", "view", str(number), "--repo", repo, "--json",
                 "state,headRefOid,baseRefName,isDraft,mergeStateStatus,reviewDecision,statusCheckRollup")


def _may_merge(pull: Row, number: int, into: str, sha: str, waited: float, steady: float) -> bool:
    """Whether GitHub is done with it. Raises if it won't get any further by itself.

    `waited` is since ae began to look, and `steady` since anything last changed.
    """
    if pull["state"] == "MERGED":
        return pull["headRefOid"] == sha or _never("It was merged on GitHub, but as another commit.")
    if pull["state"] != "OPEN":
        _never("The pull request was closed on GitHub.")
    if pull["baseRefName"] != into:
        _never(f"The pull request goes into {pull['baseRefName']} now, and not into {into}.")
    if pull["headRefOid"] != sha:
        if waited > SHOWS_WITHIN:
            _never("The pull request has another last commit than the one you approved.")
        return False
    if pull["isDraft"]:
        _never("The pull request is a draft on GitHub.")
    runs = _last_runs(pull["statusCheckRollup"] or [])
    failed = [name for name, how in runs.items() if how == "failed"]
    if failed:
        _never(f"These checks failed on GitHub: {_listed(failed)}.")
    waiting = [name for name, how in runs.items() if how == "waiting"]
    if waiting or "going" in runs.values():
        if "going" not in runs.values() and steady > MACHINE_WITHIN:
            raise NoMachine(
                f"GitHub has had no machine for {MACHINE_WITHIN / 60:g} minutes for: {_listed(waiting)}. "
                "Nothing is known to be wrong with the work.", "Try again later.")
        return False
    if pull["reviewDecision"] == "CHANGES_REQUESTED":
        _never("Someone who reviewed the pull request on GitHub asked for changes.")
    if pull["reviewDecision"] == "REVIEW_REQUIRED":
        raise NeedsReview(number)
    if pull["mergeStateStatus"] in ("BEHIND", "DIRTY"):
        raise Moved(into)
    if pull["mergeStateStatus"] not in ("CLEAN", "UNSTABLE", "HAS_HOOKS"):
        if steady > SETTLES_WITHIN:
            _never("GitHub doesn't let the pull request be merged, though no check failed. "
                   "One that it needs may never have begun.")
        return False
    return steady >= STEADY_FOR


def _never(why: str) -> NoReturn:
    raise AeError(why)


def _last_runs(rollup: Sequence[Row]) -> dict[str, str]:
    """Each check by its name, and how it is: fine, failed, going or waiting for a machine.

    Two runs can have the same name, such as for the push and for the pull request. Then the worst
    counts, unless one was over before the other began: that one was replaced.
    """
    found: dict[str, str] = {}
    for one in rollup:
        if one.get("__typename") == "StatusContext":  # from another service, and only its last
            name, state = one["context"], one["state"]
            how = "fine" if state in FINE else "going" if state in ("PENDING", "EXPECTED") else "failed"
        else:
            name = _name_of(one)
            if any(_name_of(other) == name and _comes_after(other, one) for other in rollup):
                continue
            if one["status"] == "COMPLETED":
                how = "fine" if one["conclusion"] in FINE else "failed"
            else:
                how = "going" if one["status"] == "IN_PROGRESS" else "waiting"
        found[name] = max(found.get(name, how), how, key=("fine", "waiting", "going", "failed").index)
    return found


def _name_of(run: Row) -> str:
    return " / ".join(filter(None, (run.get("workflowName"), run.get("name"))))


def _comes_after(run: Row, before: Row) -> bool:
    """`gh` gives the year 1 for what hasn't happened. One that hasn't begun comes after what's over."""
    if before.get("status") != "COMPLETED" or run is before:
        return False
    # One that's cancelled can still take a moment to end after the next began.
    over = before.get("startedAt" if before.get("conclusion") == "CANCELLED" else "completedAt") or ""
    began = run.get("startedAt") or ""
    return began < "0002" or began > over


def _nobody_to_ask(question: str, answer: str) -> None:
    raise AeError(question)


def _end_of(said: str) -> str:
    return "\n".join(said.strip().splitlines()[-10:])


def _refuse(why: str) -> None:
    if why:
        raise AeError(why)
