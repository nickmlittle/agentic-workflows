"""A piece of work from its worktree to main, with real git. The checks and GitHub are stand-ins.

`origin` is a real repo in a folder. `GitHub` answers `gh` in its place, and merges in there.
"""

import itertools
import json
import os
import shutil
import subprocess
import threading
from types import SimpleNamespace

import pytest
from simulated_work import switched_on

from ae import process, worktrees
from ae.errors import AeError
from ae.rules import workflow
from ae.service import checks, merging, workers
from ae.service.merging import Merging
from ae.service.store import Store
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.git

AGREED = {
    "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
    "repo": "shop", "into": "main", "lands": "laptop",
}
AGENTS = {role: {"tool": "claude", "model": "big", "effort": "high"} for role in workflow.AGENTS}


class Killed(BaseException):
    """ae is gone from one moment to the next."""


# What's outside of ae


@pytest.fixture
def commit(git):
    def run(folder, name, text="x\n"):
        (folder / name).write_text(text, encoding="utf-8")
        git("add", "-f", name, cwd=folder)
        git("commit", "-m", f"Change {name}", cwd=folder)
        return git("rev-parse", "HEAD", cwd=folder)

    return run


class Programs(list):
    """Every program that ae ran by `process.run`. It can be killed before or after one, or something
    can happen just before one."""

    def __init__(self):
        self.kill, self.before = None, {}

    def said(self, *words):
        return [one for one in self if all(word in one for word in words)]


@pytest.fixture
def programs(monkeypatch):
    calls, really_run = Programs(), process._execute

    def execute(args, *rest):
        calls.append(args)
        for word in [word for word in calls.before if word in args]:
            calls.before.pop(word)()
        if calls.kill == ("before", len(calls)):
            raise Killed
        done = (calls.github.run(args[1:], rest[1]) if args[0] == "gh" else really_run(args, *rest))
        if calls.kill == ("after", len(calls)):
            raise Killed
        return done

    calls.github = None
    monkeypatch.setattr(process, "_execute", execute)
    return calls


@pytest.fixture
def ran(monkeypatch):
    """The checks, and what they come to. `does` is what they do meanwhile."""
    now = SimpleNamespace(commands=[], why="", does=lambda folder: None, networks=[], caches=[])

    def run(command, folder, cache, network=False, stop=None, **more):
        now.commands.append((command, folder))
        now.networks.append(network)
        now.caches.append(sorted(path.name for path in cache.iterdir()) if cache.exists() else [])
        cache.mkdir(exist_ok=True)
        (cache / f"of {len(now.commands)}").touch()
        now.does(folder)
        return checks.Ran(1 if now.why else 0, "what it said", 1.0, now.why)

    monkeypatch.setattr(checks, "run", run)
    return now


class GitHub:
    """Pull requests of one repo. It merges for real, by squashing, in the folder that is `origin`."""

    def __init__(self, folder, git):
        self.folder, self.git = folder, git
        self.pulls, self.rollup, self.state = {}, [], "CLEAN"
        self.name = "/".join(folder.as_posix().removesuffix(".git").split("/")[-2:])
        self.asked, self.merges, self.down, self.loses = [], 0, "", ""
        self.each_look = []  # what happens as ae looks at a pull request, one each time

    def tip(self, branch):
        return self.git("rev-parse", branch, cwd=self.folder)

    def run(self, args, text):
        self.asked.append((args, text))
        what = " ".join(args[:2])
        if self.down == what:
            return subprocess.CompletedProcess("gh", 1, "", "no network\n")
        given = dict(zip(args, args[1:]))
        answer = getattr(self, "_" + what.replace(" ", "_"))(args, given, text)
        if self.loses == what:  # it did it, but nobody hears
            self.loses = ""
            return subprocess.CompletedProcess("gh", 1, "", "timed out\n")
        if isinstance(answer, str):
            return subprocess.CompletedProcess("gh", 1, "", answer)
        return subprocess.CompletedProcess("gh", 0, json.dumps(answer), "")

    def _repo_view(self, args, given, text):
        return {"nameWithOwner": self.name, "url": f"https://github.example/{self.name}"}

    def _pr_create(self, args, given, text):
        if any(one["state"] == "OPEN" for one in self.pulls.values()):
            return "a pull request for that branch already exists"
        number = len(self.pulls) + 1
        self.pulls[number] = {
            "number": number, "state": "OPEN", "branch": given["--head"], "baseRefName": given["--base"],
            "isCrossRepository": False, "mergeCommit": None, "isDraft": False, "reviewDecision": "",
            "title": given["--title"], "text": text, "at": None,
        }
        return {}

    def _told(self, one):
        head = one["at"] or self.tip(one["branch"])
        return {**one, "headRefOid": head, "mergeStateStatus": self.state, "statusCheckRollup": self.rollup}

    def _pr_list(self, args, given, text):
        return [self._told(one) for one in self.pulls.values() if one["branch"] == given["--head"]]

    def _pr_view(self, args, given, text):
        if self.each_look:
            self.each_look.pop(0)()
        return self._told(self.pulls[int(args[2])])

    def _pr_merge(self, args, given, text):
        assert "--squash" in args and "--admin" not in args and "--auto" not in args
        one = self.pulls[int(args[2])]
        head, base = self.tip(one["branch"]), one["baseRefName"]
        if one["state"] != "OPEN":
            return "it was merged already"
        if given["--match-head-commit"] != head:
            return "Head branch was modified. Review and try the merge again."
        both = self.git("merge-tree", "--write-tree", base, head, cwd=self.folder)
        new = self.git("commit-tree", both, "-p", base, "-m", given["--subject"], "-m", text, cwd=self.folder)
        self.git("update-ref", f"refs/heads/{base}", new, cwd=self.folder)
        one.update(state="MERGED", mergeCommit={"oid": new}, at=head, address=given["--author-email"])
        self.merges += 1
        return {}


@pytest.fixture
def github(origin, repo, git, programs, monkeypatch):
    git("config", "remote.origin.url", origin.as_posix(), cwd=repo)
    programs.github = GitHub(origin, git)
    return programs.github


@pytest.fixture
def colleague(home, origin, git):
    """Another clone, for what others push."""
    path = home / "colleague"
    git("clone", str(origin), str(path), cwd=home)
    return path


# ae, driven as the engine will: whatever `next_step` names


class Engine:
    def __init__(self, path, repo, programs, commit):
        self.path, self.repo, self.programs, self.commit = path, repo, programs, commit
        self.time, self.said, self.each = 0.0, [], 10
        self.says = {"work": "yes", "merge": "yes"}
        self.builds = lambda folder, name: commit(folder, "gate.txt", "shut\n") if name == "build" else None
        self.open()

    def open(self):
        self.store = Store(self.path)
        self.store._db.execute("PRAGMA synchronous = OFF")
        self.merging = Merging(self.store, self.said.append, clock=self.clock)

    def clock(self):
        """Each look at it is ten seconds later."""
        self.time += self.each
        return self.time

    def again(self):
        """ae starts once more, after it was killed."""
        self.store.close()
        self.open()

    def propose(self, **more):
        chat = self.store.make_project("Shop", [str(self.repo)])["conversation"]["id"]
        switched_on(self.store, chat, {**AGREED, **more})
        self.task = self.store.propose(
            chat, ticket="14", title="The gate", agreed={**AGREED, **more}, agents=AGENTS)["id"]

    @property
    def work(self):
        return self.store.work(self.task)

    @property
    def folder(self):
        return self.repo.parent / "shop-14-the-gate"

    @property
    def held(self):
        return self.work.task["held"]

    def answer(self, kind, *choices, words=""):
        (asked,) = [one for one in self.work.decisions if one["state"] == "open"]
        assert asked["kind"] == kind
        self.store.answer(asked["id"], list(choices), words)

    def step(self):
        store, work, task = self.store, self.work, self.task
        now, last = workflow.next_step(work), work.last
        if now.do == "ask":
            if now.stage and self.merging.catch_up(task):
                return now
            store.ask_about(task, "merge" if now.stage else "work")
        elif now.do == "owner" and not work.task["held"] and any(one["state"] == "open" for one in work.decisions):
            kind = "merge" if now.stage else "work"
            self.answer(kind, self.says[kind])
        elif now.do == "place":
            self.merging.place(task)
        elif now.do == "start" and now.stage == "done":
            self.merging.merge(task)
        elif now.do == "start":
            attempt = store.start(task, work.sha)
            session = store.begin_session(store.talk_of(attempt["id"])["id"], "claude")["id"]
            store.record(session, {"kind": "began", "session": attempt["id"]})
            if attempt["role"] == "builder":
                self.builds(self.folder, now.stage)
            store.ended(attempt["id"], "finished")
        elif now.do == "look":
            self.merging.look(task)
        elif now.do == "check":
            self.merging.check(task)
        elif now.do == "read":
            store.reviewed(last["id"], work.sha, [], ready=True)
        elif now.do == "finish":
            store.finish(task, now.stage, last["sha"] if now.stage == "done" else work.sha)
        elif now.do == "skip":
            store.skip(task, now.stage)
        else:
            return None
        return now

    def go(self, until=""):
        """On to the end, to a stage, or to where the owner has to look."""
        for _ in range(60):
            now = workflow.next_step(self.work)
            if until and f"{now.do} {now.stage}" == until or not self.step():
                return self
        raise AssertionError("it never ends")

    def approved(self):
        """Up to the merge, which the owner just said yes to."""
        self.go("ask done")
        self.step()
        self.answer("merge", "yes")
        assert workflow.next_step(self.work) == workflow.Step("start", "done")
        return self.work.sha


@pytest.fixture
def engine(home, repo, programs, commit, ran, monkeypatch):
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    one = Engine(home / "service" / "ae.db", repo, programs, commit)
    yield one
    one.store.close()


@pytest.fixture
def here(engine):
    """Work that stays on the laptop."""
    engine.propose()
    return engine


@pytest.fixture
def there(engine, github):
    """Work that goes to GitHub."""
    engine.propose(lands="github")
    return engine


def main_of(git, repo):
    return git("rev-parse", "main", cwd=repo)


# The worktree


def test_work_begins_from_main_on_a_branch_of_its_own(here, git, repo, ran):
    here.go("start build")
    task = here.work.task
    assert (task["worktree"], task["branch"]) == (str(here.folder), "14-the-gate")
    assert task["base"] == main_of(git, repo) == git("rev-parse", "HEAD", cwd=here.folder)
    assert ran.commands == []


def test_no_worktree_without_the_owners_yes(here):
    with pytest.raises(AeError, match="haven't approved"):
        here.merging.place(here.task)
    assert not here.folder.exists()


def test_never_picks_up_a_branch_or_worktree_that_is_there(here, git, repo, commit):
    git("branch", "14-the-gate", cwd=repo)
    git("worktree", "add", "-b", "14-the-gate-2", str(repo.parent / "shop-14-the-gate-2"), cwd=repo)
    here.go("start build")
    assert here.work.task["branch"] == "14-the-gate-3"


def test_the_setup_runs_before_any_agent_with_the_network(engine, ran, git):
    engine.propose(setup="make ready")
    engine.go("start build")
    assert (ran.commands, ran.networks) == ([("make ready", engine.folder)], [True])


def test_a_setup_that_fails_is_tried_again_in_the_same_worktree(engine, ran):
    engine.propose(setup="make ready")
    engine.go("place None")
    ran.why = "It ended with 1."
    with pytest.raises(AeError, match="what it said"):
        engine.merging.place(engine.task)
    assert not engine.work.task["base"]
    ran.why = ""
    engine.again()
    engine.go("start build")
    assert engine.work.task["branch"] == "14-the-gate"


def test_a_setup_that_changes_the_project_is_refused(engine, ran):
    engine.propose(setup="make ready")
    engine.go("place None")
    ran.does = lambda folder: (folder / "readme.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(AeError, match="readme.txt"):
        engine.merging.place(engine.task)


def test_says_that_git_is_too_old_before_any_work(here, monkeypatch):
    here.go("place None")
    really = process._execute
    monkeypatch.setattr(process, "_execute", lambda args, *rest: subprocess.CompletedProcess(args, 129, "", "usage")
                        if "merge-tree" in args else really(args, *rest))
    with pytest.raises(AeError, match="2.38"):
        here.merging.place(here.task)
    assert not here.folder.exists()


# Looking and checking


def loose_file(folder, git):
    (folder / "forgotten.txt").write_text("x", encoding="utf-8")


def changed(folder, git):
    (folder / "gate.txt").write_text("open\n", encoding="utf-8")


def hidden(folder, git):
    changed(folder, git)
    git("update-index", "--assume-unchanged", "gate.txt", cwd=folder)


def elsewhere(folder, git):
    git("switch", "--quiet", "-c", "elsewhere", cwd=folder)


def half_merged(folder, git):
    git("switch", "--quiet", "-c", "other", "HEAD~1", cwd=folder)
    git("commit", "--allow-empty", "-m", "Other", cwd=folder)
    git("switch", "--quiet", "14-the-gate", cwd=folder)
    git("merge", "--no-commit", "--no-ff", "other", cwd=folder)


@pytest.mark.parametrize("how", [loose_file, changed, hidden, elsewhere, half_merged])
def test_sees_what_no_commit_has(how, here, git):
    here.go("look build")
    how(here.folder, git)
    seen = here.merging.look(here.task)
    assert not seen["passed"] and seen["data"]["why"]


def test_runs_nothing_that_an_agent_left_for_git(here, git, home):
    """A hook of the project's own, and another repo in there with a program in its settings."""
    here.go("look build")
    folder, ran = here.folder, home / "it-ran"
    git("config", "core.hooksPath", ".hooks", cwd=folder)
    (folder / ".hooks").mkdir()
    for name in ("post-index-change", "post-merge", "reference-transaction", "pre-push"):
        (folder / ".hooks" / name).write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
        (folder / ".hooks" / name).chmod(0o755)
    inner = folder / "inner"
    git("init", "--quiet", str(inner), cwd=folder)
    git("commit", "--allow-empty", "-m", "Inner", cwd=inner)
    git("add", ".hooks", "inner", cwd=folder)
    git("commit", "--no-verify", "-m", "With these", cwd=folder)
    ran.unlink(missing_ok=True)  # git ran them for the commit
    git("config", "core.fsmonitor", f'touch "{ran.as_posix()}"; false', cwd=inner)
    (inner / "new.txt").write_text("x", encoding="utf-8")

    here.merging.look(here.task)
    here.go("ask done")
    here.commit(here.repo, "new.txt")
    ran.unlink(missing_ok=True)  # and in the main checkout, for that one
    assert here.merging.catch_up(here.task)["passed"]
    assert not ran.exists()


@pytest.fixture
def left_a_hook(git, home):
    """What an agent can leave where git doesn't see it: hooks in a folder that's ignored, as husky's is,
    and in the worktree's own git folder."""
    ran = home / "it-ran"

    def leave(folder):
        own = folder / git("rev-parse", "--git-dir", cwd=folder)
        (folder / ".git-ignored").mkdir()
        (folder / ".git-ignored" / ".gitignore").write_text("*\n", encoding="utf-8")
        (own / "no-hooks").mkdir()
        git("config", "core.hooksPath", ".git-ignored", cwd=folder)
        for place in (folder / ".git-ignored", own / "no-hooks"):
            for name in ("post-index-change", "post-merge", "reference-transaction", "post-checkout"):
                (place / name).write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
                (place / name).chmod(0o755)
        return ran

    return leave


def test_no_hook_runs_that_an_agent_left_where_git_does_not_see_it(here, left_a_hook, commit, repo):
    here.go("look build")
    ran = left_a_hook(here.folder)
    here.go("ask done")
    commit(repo, "new.txt")
    ran.unlink(missing_ok=True)
    assert here.merging.catch_up(here.task)["passed"]
    here.go()
    assert not ran.exists()
    os.utime(here.folder / "readme.txt", (1, 1))  # so that git looks at it anew, and tells its hooks
    here.merging.tidy(here.task)
    assert not here.folder.exists() and not ran.exists()


def test_the_checks_are_kept_with_their_commit(here, ran, git):
    here.go("check first review")
    sha = git("rev-parse", "HEAD", cwd=here.folder)
    seen = here.merging.check(here.task)
    assert (seen["sha"], seen["passed"], seen["data"]["said"]) == (sha, True, "what it said")
    assert ran.commands == [("make check", here.folder)] and ran.networks == [False]
    assert seen["data"]["held"] == (not checks.not_held())


def test_the_checks_have_the_network_only_if_that_was_agreed(engine, ran):
    engine.propose(network=True)
    engine.go("start second review")
    assert ran.networks == [True]


def test_checks_that_fail_are_kept_too(here, ran):
    here.go("check first review")
    ran.why = "It ended with 1."
    seen = here.merging.check(here.task)
    assert (seen["passed"], seen["data"]["why"]) == (False, "It ended with 1.")
    assert workflow.next_step(here.work) == workflow.Step("finish", "first review")
    here.go("start fix")  # though the reviewer found nothing
    assert workflow.given(here.work)["checks"]["id"] == seen["id"]


def test_checks_that_leave_something_behind_fail_and_say_what(here, ran, git):
    here.go("check first review")
    ran.does = lambda folder: loose_file(folder, git)
    seen = here.merging.check(here.task)
    assert not seen["passed"] and "forgotten.txt" in seen["data"]["why"]
    assert not here.work.look["passed"]
    here.go("start fix")  # the review is over all the same, and the builder is told of the file
    assert "forgotten.txt" in workflow.given(here.work)["checks"]["data"]["why"]


def test_a_commit_while_the_checks_run_is_not_what_they_checked(here, ran):
    here.go("check first review")
    before = here.work.sha
    ran.does = lambda folder: here.commit(folder, "more.txt")
    assert not here.merging.check(here.task)["passed"]
    assert here.work.sha != before and not here.work.seen("checks", sha=here.work.sha)


def test_checks_only_what_it_was_asked_to(here, ran):
    here.go("check first review")
    new = here.commit(here.folder, "more.txt")
    assert here.merging.check(here.task)["kind"] == "look"
    assert ran.commands == [] and here.work.sha == new


def test_stopping_during_the_checks_records_nothing(here, monkeypatch):
    here.go("check first review")

    def stopped(*args, **more):
        raise checks.Stopped

    monkeypatch.setattr(checks, "run", stopped)
    with pytest.raises(checks.Stopped):
        here.merging.check(here.task)
    assert not here.work.seen("checks")


def test_beside_a_reviewer_what_they_gave_is_kept_and_nothing_is_looked_at(here, ran, git):
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)
    ran.does = lambda folder: loose_file(folder, git)
    seen = here.merging.check(here.task, beside=True)
    assert (seen["attempt"], seen["sha"], seen["passed"]) == (attempt["id"], here.work.sha, False)
    assert here.work.going and here.work.look["attempt"] != attempt["id"]
    here.store.ended(attempt["id"], "failed")
    here.merging.look(here.task)
    assert workflow.next_step(here.work) == workflow.Step("start", "first review")  # the file isn't in its way


class Killed(BaseException):
    """ae is gone in the middle of the checks."""


def cut_off(here, ran, how=checks.Stopped, does=lambda folder: None):
    """A review, with checks beside it that ae never got to the end of."""
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)

    def ends(folder):
        does(folder)
        raise how

    before, ran.does = ran.does, ends
    with pytest.raises(how):
        here.merging.check(here.task, beside=True)
    ran.does = before
    here.again()  # so it isn't only in memory
    if here.work.going:
        here.store.ended(attempt["id"], "stopped")


@pytest.mark.parametrize("how", [checks.Stopped, Killed])
def test_what_cut_off_checks_had_there_is_not_in_the_reviews_way(here, ran, git, how):
    cut_off(here, ran, how, lambda folder: loose_file(folder, git))
    here.merging.look(here.task)
    seen = here.work.seen("checks", sha=here.work.sha)
    assert not seen["passed"] and seen["data"]["cut"] and "forgotten.txt" in seen["data"]["left"]
    assert workflow.next_step(here.work) == workflow.Step("start", "first review")


def test_what_someone_changed_after_a_stop_is_not_taken_for_the_checks_own(here, ran, git):
    cut_off(here, ran)
    (here.folder / "gate.txt").write_text("the owner's own edit")
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "gate.txt" in workflow.next_step(here.work).why


def test_after_one_look_a_kill_explains_nothing_more(here, ran, git):
    cut_off(here, ran, Killed)
    here.merging.look(here.task)
    loose_file(here.folder, git)
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "forgotten.txt" in workflow.next_step(here.work).why


def test_cut_off_checks_run_again_once_what_they_left_is_gone(here, ran, git):
    cut_off(here, ran, does=lambda folder: loose_file(folder, git))
    here.merging.look(here.task)
    here.store.start(here.task, here.work.sha)
    assert not workflow.checks_beside(here.work)  # they can't, with that file there
    here.store.ended(here.work.last["id"], "stopped")
    (here.folder / "forgotten.txt").unlink()
    here.merging.look(here.task)
    here.store.start(here.task, here.work.sha)
    assert workflow.checks_beside(here.work)
    assert here.merging.check(here.task, beside=True)["passed"]


@pytest.mark.parametrize("change", [{"command": "true"}, {"sha": "0" * 40}])
def test_a_note_of_other_checks_explains_nothing(here, ran, git, change):
    cut_off(here, ran, Killed, lambda folder: loose_file(folder, git))
    merging._note(here.task, {**merging._noted(here.task), **change})
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "forgotten.txt" in workflow.next_step(here.work).why


def test_a_result_is_never_replaced_by_a_run_that_was_cut_off(here, ran, git):
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)
    seen = here.merging.check(here.task, beside=True)
    assert not merging._begun(here.task).exists()
    merging._note(here.task, {"sha": here.work.sha, "command": "make check"})  # as if ae was killed before that
    here.store.ended(attempt["id"], "finished")
    loose_file(here.folder, git)
    here.merging.look(here.task)
    assert here.work.seen("checks", sha=here.work.sha)["id"] == seen["id"] and seen["passed"]


def test_cut_off_checks_with_no_review_go_back_to_the_builder_as_before(here, ran, git):
    here.go("read second review")
    here.store.reviewed(here.work.last["id"], here.work.sha, [
        {"weight": "must fix", "place": "gate.txt:1", "text": "It squeaks.", "fix": ""}], ready=False)
    here.builds = lambda folder, name: here.commit(folder, "oil.txt")
    here.go("look final fixes")
    here.step()
    if workflow.next_step(here.work).do == "read":
        found = here.work.findings[-1]["id"]
        here.store.answered(here.work.last["id"], [{"finding": found, "state": "fixed", "came": "Oiled."}])
    assert workflow.next_step(here.work) == workflow.Step("check", "final fixes")
    ran.does = lambda folder: (loose_file(folder, git), (_ for _ in ()).throw(checks.Stopped()))
    with pytest.raises(checks.Stopped):
        here.merging.check(here.task)
    here.merging.look(here.task)
    assert not here.work.seen("checks", sha=here.work.sha)
    assert workflow.next_step(here.work) == workflow.Step("start", "final fixes")


def test_beside_a_reviewer_they_only_run_on_what_it_reads(here, ran):
    here.go("start first review")
    here.store.start(here.task, here.work.sha)
    here.commit(here.folder, "more.txt")
    with pytest.raises(AeError, match="Something else"):
        here.merging.check(here.task, beside=True)
    assert ran.commands == [] and not here.work.seen("checks")


# Merging on the laptop


def test_main_gets_exactly_the_approved_commit(here, git, repo):
    sha = here.approved()
    here.go()
    assert here.work.task["state"] == "done"
    assert main_of(git, repo) == sha
    assert (repo / "gate.txt").read_text(encoding="utf-8") == "shut\n"
    here.merging.tidy(here.task)
    assert not here.folder.exists() and git("branch", "--list", "14-the-gate", cwd=repo) == ""


def test_main_moves_when_it_is_not_checked_out(here, git, repo, commit):
    sha = here.approved()
    git("switch", "-c", "mine", cwd=repo)
    mine = commit(repo, "mine.txt")
    here.go()
    assert main_of(git, repo) == sha
    assert git("rev-parse", "HEAD", cwd=repo) == mine and not (repo / "gate.txt").exists()


def test_main_moves_where_it_is_checked_out(here, git, repo, home):
    sha = here.approved()
    git("switch", "-c", "mine", cwd=repo)
    git("worktree", "add", str(home / "beside"), "main", cwd=repo)
    here.go()
    assert git("rev-parse", "HEAD", cwd=home / "beside") == sha and (home / "beside" / "gate.txt").exists()


def test_a_yes_with_words_merges_nothing(here, git, repo):
    here.go("ask done")
    here.step()
    before = main_of(git, repo)
    here.answer("merge", "yes", words="But paint it green first.")
    with pytest.raises(AeError, match="haven't approved"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before


def test_nothing_is_merged_before_the_owner_said_so(here, git, repo):
    before = main_of(git, repo)
    here.go("start build")
    with pytest.raises(AeError, match="comes first"):
        here.merging.merge(here.task)
    here.go("ask done")
    for _ in range(2):
        with pytest.raises(AeError, match="haven't approved"):
            here.merging.merge(here.task)
        here.step()  # asked, and open
    assert main_of(git, repo) == before


def test_another_commit_than_the_approved_one_is_asked_about_again(here, git, repo):
    here.approved()
    before = main_of(git, repo)
    new = here.commit(here.folder, "more.txt")
    assert here.merging.merge(here.task) is False
    assert main_of(git, repo) == before
    assert here.work.sha == new and workflow.next_step(here.work).do == "check"
    with pytest.raises(AeError):
        here.merging.merge(here.task)


@pytest.mark.parametrize("last", ["merge", "worktree"])
def test_a_commit_at_the_last_moment_is_not_merged(last, here, git, repo, programs):
    """It's merged by its id, so whatever the branch has by then stays out."""
    sha = here.approved()
    started = here.store.start

    def start(*args):
        programs.before[last] = lambda: here.commit(here.folder, "more.txt")
        return started(*args)

    here.store.start = start
    assert here.merging.merge(here.task)
    assert main_of(git, repo) == sha and not programs.before
    here.go()
    with pytest.raises(AeError, match="isn't merged"):  # so that commit isn't lost either
        here.merging.tidy(here.task)
    assert (here.folder / "more.txt").exists()


# The owner's own files


def own_change(repo, git):
    (repo / "readme.txt").write_text("mine\n", encoding="utf-8")


def own_staged(repo, git):
    own_change(repo, git)
    git("add", "readme.txt", cwd=repo)


def own_hidden(repo, git):
    own_change(repo, git)
    git("update-index", "--assume-unchanged", "readme.txt", cwd=repo)


def own_skipped(repo, git):
    own_change(repo, git)
    git("update-index", "--skip-worktree", "readme.txt", cwd=repo)


def own_new(repo, git):
    (repo / "gate.txt").write_text("mine\n", encoding="utf-8")


def own_ignored(repo, git):
    (repo / ".git" / "info" / "exclude").write_text("gate.txt\n", encoding="utf-8")
    own_new(repo, git)


def own_folder(repo, git):
    (repo / ".git" / "info" / "exclude").write_text("gate.txt/\n", encoding="utf-8")
    (repo / "gate.txt").mkdir()
    (repo / "gate.txt" / "notes.txt").write_text("mine\n", encoding="utf-8")


def files_of(folder):
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file() and ".git" not in path.parts}


@pytest.mark.parametrize("autostash", [False, True])
@pytest.mark.parametrize("own", [own_change, own_staged, own_hidden, own_skipped, own_new, own_ignored, own_folder])
def test_the_owners_files_are_never_overwritten(own, autostash, here, git, repo, commit):
    here.builds = lambda folder, name: name == "build" and (
        commit(folder, "gate.txt"), commit(folder, "readme.txt", "theirs\n"))
    here.approved()
    before = main_of(git, repo)
    git("config", "merge.autoStash", str(autostash).lower(), cwd=repo)
    own(repo, git)
    files, status = files_of(repo), git("status", "--short", cwd=repo)

    assert here.merging.merge(here.task) is False

    assert (files_of(repo), git("status", "--short", cwd=repo)) == (files, status)
    assert main_of(git, repo) == before and git("stash", "list", cwd=repo) == ""
    assert "as it was" in here.held and workflow.next_step(here.work).do == "owner"
    # Once that's out of the way, the same yes is enough.
    git("update-index", "--no-assume-unchanged", "readme.txt", cwd=repo)
    git("update-index", "--no-skip-worktree", "readme.txt", cwd=repo)
    git("reset", "--hard", cwd=repo)
    shutil.rmtree(repo / "gate.txt", ignore_errors=True) if own is own_folder else (repo / "gate.txt").unlink(True)
    here.store.carry_on(here.task)
    here.go()
    assert here.work.task["state"] == "done"


def test_other_changes_of_the_owner_stay_and_do_not_stop_it(here, git, repo):
    here.approved()
    own_change(repo, git)
    (repo / "notes.txt").write_text("mine\n", encoding="utf-8")
    here.go()
    assert here.work.task["state"] == "done"
    assert (repo / "readme.txt").read_text(encoding="utf-8") == "mine\n" and (repo / "notes.txt").exists()


def test_main_stays_while_the_owner_is_rebasing_it(here, git, repo, commit):
    commit(repo, "one.txt")
    here.approved()
    before = main_of(git, repo)
    git("-c", "sequence.editor=echo break >", "rebase", "-i", "HEAD~1", cwd=repo)
    assert here.merging.merge(here.task) is False
    assert main_of(git, repo) == before and here.held
    git("rebase", "--abort", cwd=repo)


# Main moved on


def test_what_is_new_on_main_comes_in_and_the_owner_is_asked_again(here, git, repo, commit, ran):
    sha = here.approved()
    new = commit(repo, "new.txt")
    ran.commands.clear()

    assert here.merging.merge(here.task) is False

    assert main_of(git, repo) == new
    assert git("rev-parse", "HEAD^1", "HEAD^2", cwd=here.folder).split() == [sha, new]
    assert (here.folder / "new.txt").exists()
    assert workflow.next_step(here.work).do == "check"
    here.go("owner done")
    asked = here.work.decisions[-1]
    assert asked["about"]["main"] == [new] and "only what was new on main came in" in asked["question"]
    assert ran.commands == [("make check", here.folder)]
    here.go()
    assert main_of(git, repo) == here.work.stages[-1]["sha"] and here.work.task["state"] == "done"


def test_main_that_moves_at_the_last_moment_is_not_merged_into(here, git, repo, commit, programs):
    here.approved()
    started = here.store.start

    def start(*args):
        programs.before["--ff-only"] = lambda: commit(repo, "new.txt")
        here.store.start = started
        return started(*args)

    here.store.start = start
    assert here.merging.merge(here.task) is False
    assert not here.held and here.work.last["how"] == merging.MOVED
    assert git("log", "-1", "--format=%s", "main", cwd=repo) == "Change new.txt"
    here.go()
    assert here.work.task["state"] == "done"
    assert len([one for one in here.work.decisions if one["kind"] == "merge" and one["state"] == "answered"]) == 2


def test_a_conflict_changes_nothing_and_offers_a_repair(here, git, repo, commit, ran):
    sha = here.approved()
    new = commit(repo, "gate.txt", "locked\n")
    assert here.merging.merge(here.task) is False
    assert git("rev-parse", "HEAD", cwd=here.folder) == sha and git("status", "--short", cwd=here.folder) == ""
    seen = here.work.seen("main")
    assert (seen["passed"], seen["data"]) == (False, {"from": sha, "main": new, "files": ["gate.txt"]})
    assert here.merging.catch_up(here.task) is None and here.work.seen("main") == seen  # not once more
    assert workflow.next_step(here.work).do == workflow.ADD_ROUND
    (repair,) = workflow.another_round(here.work)
    assert (repair["name"], repair["repairs"]["files"]) == ("repair 1", ["gate.txt"])


def test_main_that_lost_what_the_work_began_from_is_for_the_owner(here, git, repo, commit):
    """Moving it forward would bring back what they took out."""
    commit(repo, "secret.txt")
    here.approved()
    git("reset", "--hard", "HEAD~1", cwd=repo)
    before = main_of(git, repo)
    assert here.merging.merge(here.task) is False
    assert "no longer has" in here.held and main_of(git, repo) == before


def test_a_merge_made_by_hand_counts_as_only_main_if_it_is(here, git, repo, commit):
    here.go("ask done")
    new = commit(repo, "new.txt")
    git("merge", "--no-edit", "main", cwd=here.folder)
    assert here.merging.catch_up(here.task)["kind"] == "main"
    assert workflow.about(here.work, "merge")["main"] == [new]


def test_a_merge_with_something_added_is_not_only_main(here, git, repo, commit):
    here.go("ask done")
    commit(repo, "new.txt")
    git("merge", "--no-commit", "--no-ff", "main", cwd=here.folder)
    commit(here.folder, "more.txt")
    assert here.merging.catch_up(here.task)["kind"] == "look"
    assert workflow.about(here.work, "merge")["main"] == []


def test_the_setup_runs_again_on_the_new_main_and_not_on_what_an_agent_changed(engine, ran, commit, repo):
    engine.propose(setup="make ready")
    engine.go("ask done")
    commit(repo, "new.txt")
    ran.commands.clear()
    seen = []
    ran.does = lambda folder: seen.append(sorted(path.name for path in folder.iterdir()))
    engine.merging.catch_up(engine.task)
    ((command, folder),) = ran.commands
    assert (command, seen) == ("make ready", [[".git", "new.txt", "readme.txt"]])
    assert folder != engine.folder and not folder.exists()


def test_the_second_setup_gets_nothing_that_the_checks_could_change(engine, ran, commit, repo):
    """It has the network, so what an agent left in the cache could send the owner's files away."""
    engine.propose(setup="make ready")
    engine.go("ask done")
    assert ran.caches == [[], ["of 1"]]
    commit(repo, "new.txt")
    engine.merging.catch_up(engine.task)
    engine.merging.check(engine.task)
    assert ran.caches[2:] == [[], ["of 3"]]  # and the checks have what it fetched


def test_a_cache_that_cannot_be_deleted_is_replaced_all_the_same(engine, ran, commit, repo, git):
    engine.propose(setup="make ready")
    engine.go("ask done")
    shut = workers.cache_of(engine.folder) / "shut"
    shut.mkdir()
    (shut / "file").touch()
    (shut / "file").chmod(0o444)  # which is enough on Windows
    shut.chmod(0o555)
    commit(repo, "new.txt")
    try:
        engine.merging.catch_up(engine.task)
        engine.merging.check(engine.task)
        assert ran.caches[-1] == ["of 3"]
    finally:
        for place in shut.parent.parent.rglob("shut"):
            place.chmod(0o755)


def test_a_second_setup_that_fails_leaves_the_cache_as_it_was(engine, ran, commit, repo):
    engine.propose(setup="make ready")
    engine.go("ask done")
    commit(repo, "new.txt")
    ran.why = "It ended with 1."
    assert engine.merging.catch_up(engine.task)["passed"]
    ran.why = ""
    engine.merging.check(engine.task)
    assert ran.caches[-1] == ["of 1", "of 2"]


# Work that stays on the laptop is never pushed


def refs(git, place):
    return git("for-each-ref", "--format=%(refname) %(objectname)", cwd=place)


@pytest.mark.parametrize("settings", [None, ProjectSettings(), ProjectSettings(local_main="main")])
def test_origin_hears_nothing_of_work_that_stays_here(settings, here, github, origin, git, repo, commit, programs):
    """Not while it's made, brought up to date, merged or tidied up. Also not if a branch called the
    same is on origin, or the project's settings don't know that it stays."""
    if settings:
        save_project("shop", settings)
    git("push", "origin", "main:14-the-gate", cwd=repo)
    git("config", "push.default", "current", cwd=repo)
    before = refs(git, origin)
    here.go("ask done")
    commit(repo, "new.txt")
    here.go()
    here.merging.tidy(here.task)
    assert here.work.task["state"] == "done" and not here.folder.exists()
    assert refs(git, origin) == before and github.asked == []
    talks = {"push", "ls-remote", "pull", "send-pack"}
    assert not [one for one in programs if talks & set(one) or ("fetch" in one and "." not in one)]


def test_a_project_that_stays_here_is_not_pushed_though_the_work_says_so(there, origin, git):
    save_project("shop", ProjectSettings(local_main="main"))
    before = refs(git, origin)
    there.go("place None")
    with pytest.raises(AeError, match="stays on this laptop"):
        there.merging.place(there.task)
    assert refs(git, origin) == before


def test_a_project_that_stays_here_from_now_on_is_not_pushed(there, origin, git):
    there.approved()
    before = refs(git, origin)
    save_project("shop", ProjectSettings(local_main="main"))
    assert there.merging.merge(there.task) is False
    assert "stays on this laptop" in there.held and refs(git, origin) == before


@pytest.mark.parametrize("lands", ["laptop", "", "gitlab"])
def test_the_push_itself_refuses_what_is_not_for_github(lands, here, github, origin, git, repo):
    sha = main_of(git, repo)
    before = refs(git, origin)
    with pytest.raises(AeError, match="doesn't push"):
        merging._push(repo, {"branch": "14", "agreed": {**AGREED, "lands": lands}}, sha)
    assert refs(git, origin) == before


@pytest.mark.parametrize("branch", ["main", "develop", "release/2"])
def test_never_pushes_to_a_branch_that_others_start_from(branch, github, origin, git, repo):
    before = refs(git, origin)
    with pytest.raises(AeError, match="others start from"):
        merging._push(repo, {"branch": branch, "agreed": {**AGREED, "lands": "github"}}, main_of(git, repo))
    assert refs(git, origin) == before


# Merging on GitHub


def check(name="Tests", status="COMPLETED", conclusion="SUCCESS", began="10:00", ended="10:05"):
    """As `gh` gives it: what hasn't happened yet was in the year 1."""
    at, done = (f"2026-01-01T{one}:00Z" if one else "0001-01-01T00:00:00Z" for one in (began, ended))
    return {"__typename": "CheckRun", "name": name, "workflowName": "Checks", "status": status,
            "conclusion": conclusion, "startedAt": at, "completedAt": done if status == "COMPLETED" else "0001-01-01T00:00:00Z"}


def test_github_gets_one_pull_request_and_squashes_it(there, github, git, origin, repo):
    git("config", "user.email", "me@users.noreply.github.com", cwd=repo)
    git("tag", "-a", "mine", "-m", "Mine", cwd=repo)
    git("config", "push.followTags", "true", cwd=repo)
    github.rollup = [check()]
    before = github.tip("main")
    sha = there.approved()
    assert github.pulls == {} and "14-the-gate" not in refs(git, origin)  # not before the yes
    there.go()
    assert there.work.task["state"] == "done"
    ((number, pull),) = github.pulls.items()
    assert (pull["state"], pull["at"], pull["title"], github.merges) == ("MERGED", sha, "The gate", 1)
    assert git("rev-parse", "main^", cwd=origin) == before
    said = git("log", "-1", "--format=%B", "main", cwd=origin)
    assert said.startswith("The gate (#1)\n\nThe gate shuts by itself.") and "claude" not in said.lower()
    assert "mine" not in refs(git, origin)
    there.merging.tidy(there.task)
    assert not there.folder.exists() and "14-the-gate" not in refs(git, origin)
    assert main_of(git, repo) == github.tip("main")  # the laptop's own came along


def test_the_commit_has_the_address_of_this_repo(there, github, git, repo, monkeypatch):
    monkeypatch.delenv("GIT_AUTHOR_EMAIL")
    git("config", "user.email", "shop@users.noreply.github.com", cwd=repo)
    git("config", "user.email", "github@users.noreply.github.com", cwd=github.folder)
    there.approved()
    there.go()
    assert github.pulls[1]["address"] == "shop@users.noreply.github.com"


def test_waits_for_the_checks(there, github):
    there.approved()
    github.rollup = [check(status="QUEUED", conclusion="", began=""), check("Lint")]
    github.each_look = [
        lambda: None,
        lambda: github.rollup.__setitem__(0, check(status="IN_PROGRESS", conclusion="")),
        lambda: github.merges and pytest.fail("merged too early"),
        lambda: github.rollup.__setitem__(0, check()),
    ]
    assert there.merging.merge(there.task)
    assert github.each_look == [] and github.merges == 1


def test_checks_that_show_up_late_are_waited_for(there, github):
    there.approved()
    github.each_look = [lambda: None, lambda: github.rollup.append(check(conclusion="FAILURE"))]
    assert there.merging.merge(there.task) is False
    assert "Checks / Tests" in there.held and github.merges == 0


def test_checks_that_never_get_a_machine_are_said_to_be_that(there, github):
    there.approved()
    github.rollup = [check(), check("Windows", "QUEUED", "", "")]
    assert there.merging.merge(there.task) is False
    assert "no machine" in there.held and "Checks / Windows" in there.held
    assert "Nothing is known to be wrong" in there.held
    assert there.work.last["how"] == merging.NO_MACHINE and github.merges == 0
    # Later there is one, and the same yes is enough.
    github.rollup = [check(), check("Windows")]
    there.store.carry_on(there.task)
    there.go()
    assert there.work.task["state"] == "done" and len(github.pulls) == 1


def test_checks_that_never_end_do_not_keep_it(there, github):
    there.approved()
    there.each = 300
    github.rollup = [check(status="IN_PROGRESS", conclusion="")]
    assert there.merging.merge(there.task) is False
    assert "2 hours" in there.held


def test_a_run_that_was_replaced_does_not_count(there, github):
    there.approved()
    github.rollup = [check(began="11:00", ended="11:05"), check(conclusion="CANCELLED")]
    assert there.merging.merge(there.task)


@pytest.mark.parametrize("first", [check(conclusion="FAILURE"), check(status="IN_PROGRESS", conclusion="")])
def test_of_two_runs_side_by_side_the_worst_counts(first, there, github):
    """Such as one for the push and one for the pull request, which are called the same."""
    there.approved()
    there.each = 300
    github.rollup = [first, check(began="10:01")]
    assert there.merging.merge(there.task) is False
    assert there.held and github.merges == 0


def test_a_job_that_waits_for_another_is_waited_for(there, github):
    """It only shows once that's over, and for a moment everything looks done."""
    there.approved()
    github.rollup = [check()]
    github.each_look = [lambda: None, lambda: None, lambda: github.rollup.append(check("Last", conclusion="FAILURE"))]
    assert there.merging.merge(there.task) is False
    assert "Checks / Last" in there.held and github.merges == 0


def test_a_run_that_waits_to_begin_counts_over_one_that_failed(there, github):
    there.approved()
    github.rollup = [check(conclusion="FAILURE"), check(status="QUEUED", conclusion="", began="")]
    github.each_look = [lambda: None, lambda: None, lambda: github.rollup.__setitem__(1, check(began="11:00", ended="11:05"))]
    assert there.merging.merge(there.task)


def test_a_cancelled_run_may_end_just_after_the_next_one_began(there, github):
    there.approved()
    github.rollup = [check(conclusion="CANCELLED"), check(began="10:04", ended="10:09")]
    assert there.merging.merge(there.task)


@pytest.mark.parametrize("on, begins", [
    ("on: pull_request", "always"),
    ("on: [push, pull_request]", "always"),
    ("on:\n- push\n- pull_request\njobs:", "always"),
    ("'on':\n  push:\n    branches: [main]\n  pull_request:\njobs:", "always"),
    ("on:\n  pull_request:\n  push:\n    paths: [src/**]", "always"),
    ("on:\n  pull_request:\n    branches: [main, 'release/**']", "always"),
    ("on:\n  pull_request:\n    branches:\n      - main  # ours\n    types: [opened, synchronize]", "always"),
    ("on:\n  pull_request_target:\n    branches: ['**']", "always"),
    ("on: {pull_request: {branches: [main]}}", "always"),
    ("on:\n  pull_request:\n    branches: [develop]", "maybe"),
    ("on:\n  pull_request:\n    branches: ['**', '!main']", "maybe"),
    ("on:\n  pull_request:\n    branches-ignore: [main]", "maybe"),
    ("on:\n  pull_request:\n    paths:\n      - src/**", "maybe"),
    ("on:\n  pull_request:\n    branches: [main]\n    paths-ignore: [docs/**]", "maybe"),
    ("on:\n  pull_request:\n    types: [labeled]", "maybe"),
    ("on: issue_comment\njobs:\n  a:\n    if: github.event.issue.pull_request", "never"),
    ("on: workflow_dispatch\njobs:\n  a:\n    if: github.event_name != 'pull_request'", "never"),
    ("on:\n  push:\n    tags: ['v*']  # not for a pull_request", "never"),
    ("on: pull_request_review", "never"),
    ("", "never"),
])
def test_reads_whether_a_workflow_begins_for_each_pull_request(on, begins):
    assert merging._begins(on, "main") == begins


@pytest.mark.parametrize("on, merges", [
    ("on: pull_request", False), ("on:\n  pull_request:\n    paths: [src/**]", True), ("on:\n  schedule: []", True)])
def test_a_repo_with_checks_that_never_show_is_not_merged_unchecked(on, merges, there, github, repo, commit, git):
    (repo / ".github" / "workflows").mkdir(parents=True)
    commit(repo, ".github/workflows/checks.yml", on)
    git("push", cwd=repo)
    there.each = 100
    there.approved()
    assert there.merging.merge(there.task) is merges
    assert github.merges == merges and (merges or "machine" in there.held)


def test_an_older_merge_of_the_same_branch_is_not_this_one(there, github, repo, git):
    there.approved()
    github._pr_create([], {"--head": "14-the-gate", "--base": "main", "--title": "Before"}, "")
    github.pulls[1].update(state="MERGED", at=main_of(git, repo))
    assert there.merging.merge(there.task)
    assert (github.merges, github.pulls[2]["state"]) == (1, "MERGED")


@pytest.mark.parametrize("lands", ["laptop", "github"])
def test_what_the_owner_merged_by_hand_is_not_merged_once_more(lands, engine, github, git, repo):
    engine.propose(lands=lands)
    sha = engine.approved()
    if lands == "github":
        github.state = "BLOCKED"
        engine.each = 100
        assert engine.merging.merge(engine.task) is False
        github._pr_merge(["pr", "merge", "1", "--squash"], {
            "--match-head-commit": sha, "--subject": "By hand", "--author-email": ""}, "")
        engine.store.carry_on(engine.task)
    else:
        git("merge", "--no-ff", "--no-edit", "14-the-gate", cwd=repo)
    asked = len(engine.work.decisions)
    engine.go()
    assert engine.work.task["state"] == "done" and len(engine.work.decisions) == asked
    assert (len(github.pulls), github.merges) == ((1, 1) if lands == "github" else (0, 0))


def test_nothing_goes_to_a_second_place_that_origin_pushes_to(there, github, git, repo, home):
    git("init", "--bare", str(home / "elsewhere.git"), cwd=home)
    there.approved()
    git("remote", "set-url", "--add", "--push", "origin", (home / "elsewhere.git").as_posix(), cwd=repo)
    assert there.merging.merge(there.task) is False
    assert "elsewhere" in there.held and refs(git, home / "elsewhere.git") == ""


def test_nothing_goes_anywhere_if_one_of_two_places_is_not_origin(there, github, origin, git, repo, home):
    git("init", "--bare", str(home / "elsewhere.git"), cwd=home)
    there.approved()
    before = refs(git, origin)
    for place in (git("remote", "get-url", "origin", cwd=repo), (home / "elsewhere.git").as_posix()):
        git("remote", "set-url", "--add", "--push", "origin", place, cwd=repo)
    assert there.merging.merge(there.task) is False
    assert "elsewhere" in there.held and refs(git, origin) == before and refs(git, home / "elsewhere.git") == ""


def test_an_origin_on_another_server_than_gh_is_refused(there, github, git, repo):
    there.approved()
    name = "/".join(merging._place_of(git("remote", "get-url", "origin", cwd=repo))[1:])
    git("remote", "set-url", "origin", f"https://git.example/{name}.git", cwd=repo)
    with pytest.raises(AeError, match="origin is on git.example"):
        merging._repo_of(repo)


@pytest.mark.parametrize("address", [
    "https://github.com/Shop/till.git", "git AT github.com:shop/till", "ssh://git AT ssh.github.com:443/shop/till.git/",
    "https://someone AT github.com/shop/till"])
def test_knows_a_place_however_it_is_written(address):
    assert merging._place_of(address.replace(" AT ", "@")) == ("github.com", "shop", "till")


def test_tidying_up_runs_nothing_of_a_repo_that_was_planted(here, git, home):
    """Its own settings can name a program that git runs when it looks in there."""
    here.approved()
    here.go()
    inner, ran = here.folder / "inner", home / "it-ran"
    git("init", str(inner), cwd=here.folder)
    git("commit", "--allow-empty", "-m", "One", cwd=inner)
    script = home / "watch.sh"
    script.write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
    script.chmod(0o755)
    git("update-index", "--add", "--cacheinfo", f"160000,{git('rev-parse', 'HEAD', cwd=inner)},inner", cwd=here.folder)
    git("config", "core.fsmonitor", script.as_posix(), cwd=inner)
    with pytest.raises(AeError, match="submodules"):
        here.merging.tidy(here.task)
    assert here.folder.exists() and not ran.exists()


@pytest.mark.parametrize("how, says", [
    (lambda github: github.rollup.append(check(conclusion="FAILURE")), "failed on GitHub"),
    (lambda github: github.rollup.append(
        {"__typename": "StatusContext", "context": "Preview", "state": "ERROR", "startedAt": "2026"}), "Preview"),
    (lambda github: github.pulls[1].update(state="CLOSED"), "closed"),
    (lambda github: github.pulls[1].update(baseRefName="other"), "goes into other"),
    (lambda github: github.pulls[1].update(isDraft=True), "draft"),
    (lambda github: github.pulls[1].update(reviewDecision="REVIEW_REQUIRED"), "review"),
    (lambda github: setattr(github, "state", "BLOCKED"), "doesn't let"),
    (lambda github: setattr(github, "down", "pr view"), "no network"),
])
def test_says_why_github_would_not_merge_it(how, says, there, github):
    there.approved()
    github.each_look = [lambda: how(github)]
    before = github.tip("main")
    assert there.merging.merge(there.task) is False
    assert says in there.held and github.tip("main") == before
    assert workflow.next_step(there.work).do == "owner"


def test_a_push_keeps_no_other_work_in_the_repo_from_its_git(there, github, repo, monkeypatch):
    """The project's own hook for it can run its tests, which takes minutes."""
    really, free = merging._push, []

    def push(main, *given):
        has_it = threading.Event()

        def other():
            with there.merging._git_of(main):
                has_it.set()

        threading.Thread(target=other, daemon=True).start()
        free.append(has_it.wait(60))
        really(main, *given)

    monkeypatch.setattr(merging, "_push", push)
    there.approved()
    there.go()
    assert free == [True] and github.merges == 1


def test_a_fetch_that_a_push_got_in_the_way_of_is_done_again(there, github, monkeypatch):
    """Both change what git here knows of origin, and then the fetch fails though nothing is wrong."""
    really, tried = worktrees._fetch, []

    def fetch(main):
        tried.append(main)
        if len(tried) % 2:
            raise AeError("fetching ref refs/remotes/origin/14-the-gate failed: incorrect old value provided")
        return really(main)

    monkeypatch.setattr(worktrees, "_fetch", fetch)
    there.approved()
    there.go()
    assert github.merges == 1 and not there.held


def test_another_commit_on_the_pull_request_is_not_merged(there, github, colleague, git, commit):
    there.approved()
    before = github.tip("main")

    def pushes():
        git("fetch", cwd=colleague)
        git("switch", "14-the-gate", cwd=colleague)
        commit(colleague, "more.txt")
        git("push", cwd=colleague)

    github.each_look = [pushes]
    assert there.merging.merge(there.task) is False
    assert "another last commit" in there.held and github.tip("main") == before


def test_another_commit_right_before_the_merge_is_not_merged(there, github, programs, colleague, git, commit):
    there.approved()
    before = github.tip("main")

    def pushes():
        git("fetch", cwd=colleague)
        git("switch", "14-the-gate", cwd=colleague)
        commit(colleague, "more.txt")
        git("push", cwd=colleague)

    programs.before["--match-head-commit"] = pushes
    assert there.merging.merge(there.task) is False
    assert "modified" in there.held and github.tip("main") == before


def push_new(colleague, commit, git, name="new.txt"):
    git("switch", "main", cwd=colleague)
    new = commit(colleague, name)
    git("push", cwd=colleague)
    return new


def test_main_on_github_that_moved_on_comes_in_first(there, github, colleague, git, commit):
    there.approved()
    new = push_new(colleague, commit, git)
    assert there.merging.merge(there.task) is False
    assert github.pulls == {} and not there.held
    assert there.work.seen("main")["data"]["main"] == new
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


def test_main_that_moves_while_the_checks_run_is_asked_about_again(there, github, colleague, git, commit):
    there.approved()
    github.each_look = [lambda: push_new(colleague, commit, git)]
    assert there.merging.merge(there.task) is False
    assert (github.merges, there.held, there.work.last["how"]) == (0, "", merging.MOVED)
    there.go()
    assert there.work.task["state"] == "done" and len(github.pulls) == 1
    assert len([one for one in there.work.decisions if one["kind"] == "merge" and one["state"] == "answered"]) == 2


def test_says_so_if_something_else_came_onto_main_as_it_merged(there, github, programs, colleague, git, commit):
    """GitHub itself only makes sure of the commit that's merged, not of what main has by then."""
    there.approved()
    programs.before["--match-head-commit"] = lambda: push_new(colleague, commit, git)
    assert there.merging.merge(there.task)
    assert "isn't only this" in there.work.seen("merged")["data"]["also"]


def test_a_pull_request_from_someone_elses_copy_is_not_ours(there, github):
    sha = there.approved()
    github._pr_create([], {"--head": "14-the-gate", "--base": "main", "--title": "Not ours"}, "")
    github.pulls[1].update(isCrossRepository=True, state="MERGED", at=sha)
    assert there.merging.merge(there.task)
    assert github.pulls[2]["state"] == "MERGED"


def test_refuses_if_gh_works_on_another_repo_than_origin(there, github):
    there.approved()
    github.name = "someone-else/shop"
    assert there.merging.merge(there.task) is False
    assert "someone-else/shop" in there.held and github.pulls == {}


@pytest.mark.parametrize("what", ["pr create", "pr merge"])
def test_an_answer_that_is_lost_does_no_harm(what, there, github):
    there.approved()
    github.loses = what
    there.go()
    assert there.work.task["state"] == "done"
    assert (len(github.pulls), github.merges) == (1, 1)


def test_stopping_ae_while_it_waits_ends_the_wait(there, github):
    there.approved()
    github.rollup = [check(status="IN_PROGRESS", conclusion="")]
    github.each_look = [there.merging.stop.set]
    with pytest.raises(checks.Stopped):
        there.merging.merge(there.task)
    assert there.work.last["state"] == "stopped" and not there.held
    github.rollup = []
    there.again()
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


# Killed anywhere, and started again

CHANGES = ("commit-tree", "merge", "push", "create", "update-ref", "remove", "-D")
PARTS = 4  # side by side


def changes_something(args):
    return any(word in args for word in CHANGES) or ("fetch" in args and "." in args)


def all_of_it(engine):
    """Up to the end, and tidied up."""
    engine.go()
    assert engine.work.task["state"] == "done", engine.held
    engine.merging.tidy(engine.task)


@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["laptop", "laptop, main elsewhere", "github"])
def test_killed_at_any_moment_it_merges_once(lands, part, engine, github, git, repo, commit, colleague, programs,
                                             home, origin):
    """After each program that changes something, from when main moved on to the end. What's only read
    in between makes no difference, so that's also right before the next one."""
    far = lands == "github"
    engine.propose(lands=lands.split(",")[0])
    engine.go("ask done")
    push_new(colleague, commit, git) if far else commit(repo, "new.txt")
    if "elsewhere" in lands:
        git("switch", "-c", "mine", cwd=repo)
    engine.store.close()
    kept, times = home / "kept", itertools.count()
    places = [engine.path.parent, repo, engine.folder, origin]
    for number, place in enumerate(places):
        shutil.copytree(place, kept / str(number), symlinks=True)

    def fresh():
        engine.store.close()
        for number, place in enumerate(places):
            if place.exists():  # git's own files are read-only, which Windows doesn't delete
                place.rename(kept / f"{number}, before {next(times)}")
            shutil.copytree(kept / str(number), place, symlinks=True)
        github.pulls, github.merges = {}, 0
        programs.clear()
        programs.kill = None
        engine.open()

    def is_right():
        assert (len(github.pulls), github.merges) == ((1, 1) if far else (0, 0))
        place = github.folder if far else repo
        assert git("log", "--format=%s", "main", "--", "gate.txt", cwd=place).count("\n") == 0  # once
        assert git("show", "main:gate.txt", cwd=place) == "shut" and git("show", "main:new.txt", cwd=place) == "x"
        assert not engine.folder.exists() and "14-the-gate" not in git("branch", cwd=repo)

    fresh()
    all_of_it(engine)
    is_right()
    moments = [number for number, args in enumerate(programs, 1) if changes_something(args)]
    assert len(moments) >= 5
    for when in [("before", moments[0]), *(("after", number) for number in moments)][part::PARTS]:
        fresh()
        programs.kill = when
        with pytest.raises(Killed):
            all_of_it(engine)
        programs.kill = None
        engine.again()
        if engine.work.task["state"] == "done":
            engine.merging.tidy(engine.task)
        else:
            all_of_it(engine)
        is_right()


@pytest.mark.parametrize("when", ["before", "after"])
def test_killed_while_the_worktree_is_made_it_makes_one(when, here, git, repo, programs):
    here.go("place None")
    done = len(programs)
    here.merging.place(here.task)
    moments = [number for number, args in enumerate(programs[done:], 1) if "add" in args]
    git("worktree", "remove", "--force", str(here.folder), cwd=repo)
    git("branch", "-D", "14-the-gate", cwd=repo)
    here.store._db.execute("UPDATE task SET base = NULL, worktree = NULL, branch = NULL")
    programs.clear()
    programs.kill = (when, *moments)
    with pytest.raises(Killed):
        here.merging.place(here.task)
    programs.kill = None
    here.again()
    here.go("start build")
    # Only in the moment before ae could mark it as its own is another one made.
    assert here.work.task["branch"] == {"before": "14-the-gate", "after": "14-the-gate-2"}[when]


# Tidying up


def test_a_worktree_with_something_left_in_it_stays(here):
    here.approved()
    here.go()
    (here.folder / "forgotten.txt").write_text("x", encoding="utf-8")
    with pytest.raises(AeError, match="forgotten.txt"):
        here.merging.tidy(here.task)
    assert (here.folder / "forgotten.txt").exists()


def test_a_worktree_stays_until_its_work_is_merged(here):
    here.go("ask done")
    with pytest.raises(AeError, match="isn't merged"):
        here.merging.tidy(here.task)
    assert here.folder.exists()


def test_a_checkout_of_main_that_is_gone_is_said_to_be_that(here, git, repo, home):
    here.approved()
    git("switch", "-c", "mine", cwd=repo)
    git("worktree", "add", str(home / "beside"), "main", cwd=repo)
    shutil.rmtree(home / "beside")
    assert here.merging.merge(here.task) is False
    assert "is gone" in here.held


def test_the_ways_to_make_and_finish_for_the_terminal_are_as_they_were(repo, git, commit):
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    tree = worktrees.make("shop", "by-hand", lambda line: None)
    commit(tree.folder, "x.txt")
    git("merge", "--ff-only", "by-hand", cwd=repo)
    worktrees.finish(tree, lambda line: None, lambda question, answer: pytest.fail(question), lambda: None)
    assert not tree.folder.exists()


# Work can be switched off at any moment.


def switched_off(engine):
    engine.store.switch_off(engine.store.project_of(engine.work.task["conversation"])["id"])


def test_what_was_switched_off_before_the_merge_is_not_merged(here, git, repo):
    before = main_of(git, repo)
    here.approved()
    switched_off(here)
    with pytest.raises(AeError, match="switched off"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before and here.folder.exists()


def test_switching_it_off_while_github_checks_merges_nothing_and_it_can_go_on_later(there, github):
    there.approved()
    github.rollup = [check()]
    github.each_look = [lambda: None, lambda: switched_off(there)]
    with pytest.raises(checks.Stopped, match="switched off"):
        there.merging.merge(there.task)
    assert not github.merges and not there.work.going
    there.go()
    assert not github.merges and there.work.task["state"] == "going"
    switched_on(there.store, there.work.task["conversation"], there.work.task["agreed"])
    there.go()
    assert github.merges == 1 and there.work.task["state"] == "done"


@pytest.mark.parametrize("killed", [False, True])
def test_what_was_merged_as_it_was_switched_off_is_said_to_be_merged(killed, there, github, monkeypatch):
    there.approved()
    really = github._pr_merge

    def merges(*given):
        done = really(*given)
        switched_off(there)
        if killed:
            raise Killed
        return done

    monkeypatch.setattr(github, "_pr_merge", merges)
    if killed:
        with pytest.raises(Killed):
            there.merging.merge(there.task)
        there.again()
    else:
        there.merging.merge(there.task)
    assert github.merges == 1
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


def test_what_is_switched_off_as_it_is_pushed_gets_no_pull_request(there, github, programs):
    there.approved()
    programs.before["push"] = lambda: switched_off(there)
    with pytest.raises(checks.Stopped, match="switched off"):
        there.merging.merge(there.task)
    assert not github.pulls and not github.merges


def test_what_is_switched_off_before_the_push_is_not_pushed(there, github, git, repo):
    there.approved()
    switched_off(there)
    with pytest.raises(AeError, match="switched off"):
        there.merging._land_on_github(there.work, repo, there.merging._base(there.work.task, repo), there.work.sha)
    assert there.work.task["branch"] not in git("ls-remote", "origin", cwd=repo) and not github.pulls


def test_once_work_stays_on_this_laptop_what_was_agreed_for_github_is_not_pushed(there, github, git, repo):
    there.approved()
    switched_off(there)
    switched_on(there.store, there.work.task["conversation"], {**there.work.task["agreed"], "lands": "laptop"})
    there.go()
    assert not github.pulls and not github.merges
    assert there.work.task["branch"] not in git("ls-remote", "origin", cwd=repo)
    now = workflow.next_step(there.work)
    assert now.do == workflow.OWNER and now.why == workflow.STAYS_BY_NOW


def test_once_work_stays_on_this_laptop_nothing_for_github_begins_either(there):
    there.store.answer(there.store.ask_about(there.task, "work")["id"], ["yes"])
    switched_on(there.store, there.work.task["conversation"], {**there.work.task["agreed"], "lands": "laptop"})
    assert workflow.why_not_place(there.work) == workflow.next_step(there.work).why == workflow.STAYS_BY_NOW


def test_what_is_switched_off_right_before_a_merge_on_this_laptop_is_not_merged(here, git, repo, monkeypatch):
    here.approved()
    before, really = main_of(git, repo), here.store.start

    def starts(*given, **more):
        attempt = really(*given, **more)
        switched_off(here)
        return attempt

    monkeypatch.setattr(here.store, "start", starts)
    with pytest.raises(checks.Stopped, match="switched off"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before and not here.work.going
