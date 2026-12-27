"""ae is killed at any moment of a piece of work, and started again. Nothing is lost or done twice.

The work runs once. Whenever something is about to change, everything is copied: that's what a kill at
that moment leaves. That's before each save, each program, each start of an agent, and in the middle
of what an agent does. What was changed just before is in it, so it's after each of those too.
Then ae starts from each copy, and has to get to the same end.

`AE_EVERY_MOMENT=1` tries all of them. Otherwise it's a part, which is another one each day.
"""

import copy
import datetime
import os
import shutil
import sqlite3
import threading

import pytest
from simulated_work import BUILT, Bench
from test_service_merging import commit, github, programs, ran  # noqa: F401

from ae import process
from ae.rules import workflow
from ae.service import merging

pytestmark = pytest.mark.git

EVERY = 1 if os.environ.get("AE_EVERY_MOMENT") else 40
PARTS = 4 if EVERY == 1 else 2  # side by side


class Moments:
    """Copies all there is, each time that something is about to change."""

    def __init__(self, home, kept, mine):
        self.home, self.kept, self.mine = home, kept, mine
        self.names, self.taken, self.on, self.bench = [], [], False, None
        self.lock = threading.RLock()

    def __call__(self, what):
        if not self.on:
            return
        with self.bench.store._changed, self.lock:
            self.names.append(what)
            number = len(self.names)
            if self.mine(number):
                shutil.copytree(self.home, self.kept / str(number), symlinks=True)
                self.taken.append((number, what, self.bench.outside()))

    def back_to(self, number):
        shutil.rmtree(self.home)
        shutil.copytree(self.kept / str(number), self.home, symlinks=True)


class Killable(Bench):
    """With what else goes on around the work: the owner talks to a worker, and main moves on."""

    lands, github, moments = "laptop", None, None

    def outside(self):
        return copy.deepcopy((self.github.pulls, self.github.merges)) if self.github else None

    def begin(self, lands, github):  # noqa: F811
        self.lands, self.github = lands, github
        self.commits, self.told = [], []  # what the agents committed, and what they were told

    def builds(self, session, stage, **report):
        self.moments("an agent begins")
        folder = session.start.folder
        done = self.git("log", "--format=%s", "main..HEAD", cwd=folder)
        if stage not in done:  # as an agent would see for itself
            (folder / f"{'-'.join(stage.split())}.txt").write_text("shut\n")
            self.moments("an agent wrote a file")
            self.git("add", ".", cwd=folder)
            self.git("commit", "-m", stage, cwd=folder)
            self.moments("an agent committed")
        self.commits.append(self.git("rev-parse", "HEAD", cwd=folder))
        answers = [{"finding": str(number), "state": "fixed", "came": "Oiled it."}
                   for number, _ in enumerate(self.at_work.to_answer, 1)]
        self.reports(session, {**BUILT, "answers": answers})

    def reviews(self, session, stage):
        self.moments("a reviewer begins")
        super().reviews(session, stage)

    def goes_all_the_way(self):
        """The owner answers what's asked. Once, before they do, something new comes onto main."""
        for _ in range(30):
            self.goes_on()
            asked = self.open_questions()
            if not asked:
                break
            for one in asked:
                assert one["kind"] in ("work", "merge"), one["question"]  # ae knows how to go on by itself
                if one["kind"] == "merge":
                    self.main_moves_on()
                self.moments("the owner answers")
                self.answer(one["kind"], "yes")
        assert self.work.task["state"] == "done", workflow.next_step(self.work)

    def main_moves_on(self):
        if self.lands == "laptop" and not (self.repo / "new.txt").exists():
            self.commit(self.repo, "new.txt")
        elif self.lands == "github" and "new" not in self.git("log", "--format=%s", "main", cwd=self.github.folder):
            both = self.git("rev-parse", "main^{tree}", cwd=self.github.folder)
            new = self.git("commit-tree", both, "-p", "main", "-m", "new", cwd=self.github.folder)
            self.git("update-ref", "refs/heads/main", new, cwd=self.github.folder)

    def is_right(self):
        work, git = self.work, self.git
        at = self.github.folder if self.github else self.repo
        # Merged once, with all that the agents did.
        assert git("log", "--format=%s", "main", "--", "build.txt", cwd=at).count("\n") == 0
        assert {"build.txt", "fix.txt"} <= set(git("ls-tree", "--name-only", "main", cwd=at).split())
        if self.github:
            assert (len(self.github.pulls), self.github.merges) == (1, 1)
        # Each stage once, and both reviews by someone new.
        assert self.stages() == [("build", "done"), ("first review", "done"), ("fix", "done"),
                                 ("second review", "done"), ("final fixes", "skipped"), ("done", "done")]
        finished = [one for one in work.attempts if one["state"] == "finished" and one["role"] != "ae"]
        assert [one["role"] for one in finished] == ["builder", "reviewer", "builder", "reviewer"]
        first, second = [set(one["sessions"]) for one in finished if one["role"] == "reviewer"]
        built = {id for one in work.attempts if one["role"] == "builder" for id in one["sessions"]}
        assert first and second and not first & second and not (first | second) & built
        assert len([one for one in work.evidence if one["kind"] == "review" and one["passed"]]) == 2
        # Nobody was asked for more than what's needed, and nothing is left.
        kinds = [one["kind"] for one in work.decisions if one["state"] == "answered"]
        assert kinds[0] == "work" and set(kinds[1:]) == {"merge"} and len(kinds) <= 3
        assert not work.going and not self.open_questions() and not work.task["held"]
        assert self.ticket.status == "done" and work.task["tidied"] == "yes" and not self.folder.exists()
        left = [line.split()[-1] for line in git("branch", cwd=self.repo).splitlines() if "the-gate" in line]
        if left:
            # ae was killed after git made its worktree, and before ae could mark that as its own. So
            # it made another, and the first is still there, with nothing in it.
            assert (work.task["branch"], left) == ("1-the-gate-2", ["1-the-gate"])
            assert git("rev-parse", "1-the-gate", cwd=self.repo) == work.task["base"]


@pytest.fixture
def killable(home, repo, commit, programs, ran, git, tmp_path, monkeypatch):  # noqa: F811
    moments = Moments(home, tmp_path / "kept", lambda number: False)
    Killable.moments, Killable.git = moments, staticmethod(git)
    connect, execute = sqlite3.connect, process._execute

    class Watched(sqlite3.Connection):
        def execute(self, statement, *args):
            if statement == "COMMIT":
                moments("a save")
            return super().execute(statement, *args)

    monkeypatch.setattr(sqlite3, "connect", lambda *args, **more: connect(*args, **{"factory": Watched, **more}))

    def executed(args, *rest):
        moments(" ".join(args[:4]))
        return execute(args, *rest)

    monkeypatch.setattr(process, "_execute", executed)
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    really = ran.does
    ran.does = lambda folder: (moments("the checks"), really(folder))
    bench = moments.bench = Killable(home / "service" / "ae.db", repo, commit)
    for tool in bench.tools.each.values():
        def _open(start, session, opens=tool._open):
            moments("an agent starts")
            return opens(start, session)
        tool._open = _open
    yield bench
    bench.close()


@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["laptop", "github"])
def test_killed_at_any_moment_it_goes_all_the_way(lands, part, killable, github, request):  # noqa: F811
    today = datetime.date.today().toordinal()
    moments = killable.moments
    moments.mine = lambda number: (number + today) % EVERY == 0 and number // EVERY % PARTS == part
    killable.begin(lands, github if lands == "github" else None)
    moments.on = True
    killable.propose(lands=lands)
    killable.goes_all_the_way()
    moments.on = False
    killable.is_right()
    assert len(moments.names) > 200
    wrong = []
    for number, what, outside in moments.taken:
        killable.close()
        moments.back_to(number)
        if outside:
            github.pulls, github.merges = outside
        killable.commits = []
        killable.open()
        try:
            if not killable.store.state()["tasks"]:
                continue  # it was never proposed
            killable.goes_all_the_way()
            killable.is_right()
        except Exception as error:  # so that one run tells all of them
            if EVERY > 1:
                raise AssertionError(f"killed before moment {number}, {what}") from error
            wrong.append(f"{number} {what}: {type(error).__name__} {error}"[:600])
    assert not wrong, f"{len(wrong)} of {len(moments.taken)}:\n" + "\n".join(wrong)
