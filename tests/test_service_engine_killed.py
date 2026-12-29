"""ae is killed at any moment of a piece of work, and started again. Nothing is lost or done twice.

The work runs once. Whenever something is about to change, everything is copied: that's what a kill at
that moment leaves. That's before each save, each program, each start of an agent, and in the middle
of what an agent does. What was changed just before is in it, so it's after each of those too.
Then ae starts from each copy, and has to get to the same end.

Once more with three pieces of work, two in one project. There an agent only does something while ae itself
does nothing, so that a copy is never made halfway through what another one does.

`AE_EVERY_MOMENT=1` tries all of them, and of three at once a good part. Otherwise it's a few, which are others
each day.
"""

import copy
import datetime
import os
import re
import shutil
import stat
import sqlite3
import threading
from pathlib import Path

import pytest
from simulated_work import BUILT, FINE, PAGE, Bench, Several, drew
from outside import commit, github, programs, ran  # noqa: F401

from ae import process, sessions
from ae.rules import designs, workflow
from ae.service import designs as designs_shown
from ae.service import merging, times

pytestmark = pytest.mark.git

EVERY = 1 if os.environ.get("AE_EVERY_MOMENT") else 40
PARTS = 4 if EVERY == 1 else 2  # side by side
EVERY_OF_THREE = 12 if EVERY == 1 else 240


def _also_read_only(remove, path, _):
    """git's objects are, and Windows doesn't delete those."""
    os.chmod(path, stat.S_IWRITE)
    remove(path)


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
                # sqlite makes `-shm` anew when it's killed. On Windows it can't be read while it's in use.
                shutil.copytree(self.home, self.kept / str(number), symlinks=True, ignore=shutil.ignore_patterns("*-shm"))
                self.taken.append((number, what, self.bench.outside()))

    def back_to(self, number):
        shutil.rmtree(self.home, onerror=_also_read_only)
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
        if self.lands != "github" and not (self.repo / "new.txt").exists():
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
        self.was_asked(kinds)
        assert not work.going and not self.open_questions() and not work.task["held"]
        assert self.ticket.status == "done" and work.task["tidied"] == "yes" and not self.folder.exists()
        left = [line.split()[-1] for line in git("branch", cwd=self.repo).splitlines() if "the-gate" in line]
        if left:
            # ae was killed after git made its worktree, and before ae could mark that as its own. So
            # it made another, and the first is still there, with nothing in it.
            assert (work.task["branch"], left) == ("1-the-gate-2", ["1-the-gate"])
            assert git("rev-parse", "1-the-gate", cwd=self.repo) == work.task["base"]

    def was_asked(self, kinds):
        assert kinds[0] == "work" and set(kinds[1:]) == {"merge"} and len(kinds) <= 3


class Ripping(Killable):
    """The owner lets her rip. They only say yes to the work, and main moves on during the last review."""

    def goes_all_the_way(self):
        (project,) = [one["id"] for one in self.store.state()["projects"]]
        if not self.store.ripping(project):
            self.store.let_rip(project, True)
        for _ in range(3):
            self.goes_on()
            for one in self.open_questions():
                assert one["kind"] == "work", one["question"]
                self.moments("the owner answers")
                self.answer("work", "yes")
        assert self.work.task["state"] == "done", workflow.next_step(self.work)

    def reviews(self, session, stage):
        if stage == "second review":
            with self.store._changed, self.moments.lock:  # the checks run meanwhile, and a copy of half a commit is no kill
                self.main_moves_on()
        super().reviews(session, stage)

    def was_asked(self, kinds):
        assert kinds == ["work"] and workflow.merged_by_itself(self.work)
        assert self.work.seen("checks", sha=self.work.stages[-1]["sha"])["passed"]


class Eventful(Killable):
    """With all that can come up on the way. Codex is signed out for one review, and the owner has the
    other tool do it. At the merge they want something else first. Main clashes with that, so it's
    repaired. And someone leaves a file in the folder."""

    clashes = "build.txt"

    def open(self):
        super().open()
        merge = self.works.merging.merge

        def leaves_a_file(task):
            done = merge(task)
            if self.work.last and self.work.last["role"] == "ae" and self.folder.exists():
                (self.folder / "notes.txt").write_text("mine\n")
            return done

        self.works.merging.merge = leaves_a_file

    def reviews(self, session, stage):
        if stage == "first review" and self.at_work.going["tool"] == "codex":
            return session.ends(sessions.SIGNED_OUT, "Codex isn't signed in.")
        super().reviews(session, stage)

    def builds(self, session, stage, **report):
        folder = session.start.folder
        if stage.startswith("repair"):
            self.moments("a repair begins")
            process.run(["git", "merge", "--abort"], cwd=folder)  # if it was cut off in the middle
            if process.run(["git", "merge-base", "--is-ancestor", "main", "HEAD"], cwd=folder).returncode:
                self.git("merge", "-X", "ours", "-m", "Bring in main", "main", cwd=folder)
        super().builds(session, stage, **report)

    def goes_all_the_way(self):
        for _ in range(40):
            self.goes_on()
            asked = self.open_questions()
            if not asked:
                break
            for one in asked:
                self.moments("the owner answers")
                self.answers(one)
        assert self.work.task["state"] == "done", workflow.next_step(self.work)

    def answers(self, one):
        kind, ids = one["kind"], [each["id"] for each in one["options"]]
        if kind == "held":
            assert one["about"]["stage"] == "first review", one["question"]
            self.answer(kind, "use claude")
        elif kind == "merge" and not one["about"]["firsts"]:
            self.answer(kind, "first", words="Paint it green.")
        elif kind == "merge":
            if self.git("log", "--format=%s", "main", cwd=self.repo).count("\n") < 1:
                self.commit(self.repo, self.clashes, "theirs\n")
            self.answer(kind, next(id for id in ("yes", "unreviewed") if id in ids))
        else:
            self.answer(kind, {"work": "yes", "folder": "delete"}[kind])

    def is_right(self):
        work, git = self.work, self.git
        assert self.stages() == [
            ("build", "done"), ("first review", "done"), ("fix", "done"), ("second review", "done"),
            ("final fixes", "skipped"), ("changes 1", "done"), ("repair 1", "done"), ("done", "done")]
        finished = [(one["role"], one["tool"]) for one in work.attempts
                    if one["state"] == "finished" and one["role"] != "ae"]
        assert finished == [("builder", "claude"), ("reviewer", "claude"), ("builder", "claude"), ("reviewer", "codex"),
                            ("builder", "claude"), ("builder", "claude")]
        reviewed = [set(one["sessions"]) for one in work.attempts if one["role"] == "reviewer" and one["state"] == "finished"]
        built = {id for one in work.attempts if one["role"] == "builder" for id in one["sessions"]}
        assert all(reviewed) and not reviewed[0] & reviewed[1] and not set.union(*reviewed) & built
        assert git("show", "main:build.txt", cwd=self.repo) == "shut"
        assert {"build.txt", "fix.txt", "changes-1.txt", "repair-1.txt"} <= set(
            git("ls-tree", "--name-only", "main", cwd=self.repo).split())
        merged = [one["about"]["sha"] for one in work.decisions if one["kind"] == "merge" and one["choices"] == ["unreviewed"]]
        assert merged[-1] == work.stages[-1]["sha"]
        git("merge-base", "--is-ancestor", merged[-1], "main", cwd=self.repo)
        assert "notes.txt" not in git("ls-tree", "--name-only", "main", cwd=self.repo)
        assert not work.going and not self.open_questions() and not work.task["held"]
        assert self.ticket.status == "done" and work.task["tidied"] == "yes" and not self.folder.exists()


class Drawing(Killable):
    """A designer that makes three designs to try. The owner is asked nothing."""

    def draws(self, session, **report):
        self.moments("a designer begins")
        agreed = self.at_work.task["agreed"]
        for file in designs.files(agreed["count"]):
            (session.start.folder / agreed["folder"] / file).write_text(f"{PAGE}<p>{file}</p>\n", encoding="utf-8")
            self.moments("a designer wrote a file")
        self.reports(session, drew(agreed["count"]))
        self.moments("a designer reported")

    def goes_all_the_way(self):
        self.goes_on()
        assert not self.open_questions() and self.work.task["state"] == "done", workflow.next_step(self.work)

    def times_are_right(self):
        rows = times.read(self.path)
        assert {"work", "stage", "try", "session", "turn", "worktree", "tidy"} <= {one["kind"] for one in rows}
        assert not [one for one in rows if one["how"] == "going"]

    def is_right(self):
        work, git, (made,) = self.work, self.git, self.sets
        assert (made["name"], made["version"], [one["key"] for one in made["designs"]]) == ("The gate", 1, ["A", "B", "C"])
        shown = [one for one in self.store.conversation(self.chat)["entries"] if one["design_set"]]
        assert [one["design_set"] for one in shown] == [made["id"]]
        files = [one["file"] for one in made["designs"]]
        assert git("diff", "--name-only", work.task["base"], made["sha"], cwd=self.repo).split() == files
        for one in made["designs"]:
            assert one["file"].rpartition("/")[2].encode() in designs_shown.read(self.store, made["id"], one["key"])
        assert git("rev-parse", work.task["branch"], cwd=self.repo) == made["sha"]
        assert git("log", "--format=%s", "main", cwd=self.repo).count("\n") == 0  # nothing went into main
        assert not work.going and not work.task["held"] and not work.decisions and self.stages() == [("design", "done")]
        assert work.task["tidied"] == "yes" and not self.folder.exists()
        assert [one["what"] for one in self.store.news(self.chat)] == ["designs"]


class FromDesign(Killable):
    """It's built from a design. Every agent has exactly that one beside it, also once ae is there again."""

    def begin(self, lands, github):  # noqa: F811
        super().begin(lands, github)
        self.wants_designs(3, title="Latches")
        self.goes_on()
        for one in self.store.news(self.chat):
            self.store.heard_news(one["id"])
        self.takes("B", name="Latches", title="The gate")

    def does(self, session, text):
        if self.at_work.going["role"] == "designer":
            return super().does(session, text)
        beside = Path(re.search(r"The design that this is built from is in `(.+?)`\.", text)[1])
        assert beside.read_bytes() == designs_shown.read(self.store, self.sets[0]["id"], "B") and b"v1b.html" in beside.read_bytes()
        assert "B of version 1 of “Latches”" in text or text.startswith("You were stopped in the middle")  # that one has it from before
        super().does(session, text)


class Three(Several, Killable):
    """Two in one project and one in another. The owner says yes to all that's asked, at once."""

    def begin(self, lands, github):  # noqa: F811
        super().begin(lands, github)
        self.other = self.repo.with_name("pond")
        shutil.copytree(self.repo, self.other)
        if github:
            self.git("remote", "remove", "origin", cwd=self.other)

    def propose(self, lands):
        self.wants("The gate", self.repo, "gate", lands=lands)
        self.wants("The shed", self.repo, "shed", lands=lands)
        self.wants("The pond", self.other, "gate")

    def open(self):
        super().open()
        self.there, self.may = set(), set()  # agents that wait at the gate, and those that may go on
        something = self.works._something

        def one_at_a_time(lane):
            more = something(lane)
            for each in self.works._all_lanes():
                beside, agent = each.beside, each.agent
                if beside:
                    beside.join()
                if agent:
                    self.until(lambda: each.agent is not agent or agent.attempt in self.there)
            return more

        self.works._something = one_at_a_time

    def goes_on(self):
        for _ in range(200):
            self.works.go_on()
            lane = next((one for one in self.works._all_lanes() if one.agent), None)
            if lane:
                self.may.add(lane.agent.attempt)
                self.until(lambda: lane.agent is None)
            else:
                with self.works._new:
                    if not self.works._woken:
                        return
                    self.works._woken.clear()
        raise AssertionError("it never ends")

    def does(self, session, text):
        self.task = self.about(session)
        attempt = self.work.going["id"]
        self.there.add(attempt)
        while attempt not in self.may:
            if session._stopping:
                return
            threading.Event().wait(0.002)
        super().does(session, text)

    def reviews(self, session, stage):
        self.moments("a reviewer begins")
        self.reports(session, FINE)

    def builds(self, session, stage, **report):
        self.moments("an agent begins")
        folder, name = session.start.folder, f"{self.work.task['ticket']}-{'-'.join(stage.split())}.txt"
        if not self.git("log", "--format=%s", "main..HEAD", "--", name, cwd=folder):  # as an agent would see for itself
            (folder / name).write_text("shut\n")
            self.moments("an agent wrote a file")
            self.commit(folder, name, "shut\n")
            self.moments("an agent committed")
        self.reports(session, BUILT)

    def goes_all_the_way(self):
        for _ in range(30):
            self.goes_on()
            asked = self.open_questions()
            if not asked:
                break
            for one in asked:
                assert one["kind"] in ("work", "merge"), one["question"]
                if one["kind"] == "merge":
                    self.main_moves_on()
                self.moments("the owner answers")
                self.works.answered(self.store.answer(one["id"], ["yes"]))
        for task in self.each:
            self.task = task
            assert self.work.task["state"] == "done", workflow.next_step(self.work)

    def is_right(self):
        for task, repo in self.each.items():
            self.task = task
            work = self.work
            at = self.github.folder if self.github and repo == self.repo else repo
            # Once, and with two reviews by someone new.
            name = f"{work.task['ticket']}-build.txt"
            assert self.git("log", "--format=%s", "main", "--", name, cwd=at).count("\n") == 0
            assert name in self.git("ls-tree", "--name-only", "main", cwd=at).split()
            finished = [one for one in work.attempts if one["state"] == "finished" and one["role"] != "ae"]
            assert [one["role"] for one in finished] == ["builder", "reviewer", "reviewer"]
            first, second = [set(one["sessions"]) for one in finished[1:]]
            built = {id for one in work.attempts if one["role"] == "builder" for id in one["sessions"]}
            assert first and second and not first & second and not (first | second) & built
            kinds = [one["kind"] for one in work.decisions if one["state"] == "answered"]
            assert kinds[0] == "work" and set(kinds[1:]) == {"merge"} and len(kinds) <= 4, kinds
            assert not work.going and not work.task["held"] and not work.task["turn"]
            assert self.ticket.status == "done" and work.task["tidied"] == "yes" and not self.folder.exists()
        assert not self.open_questions()
        if self.github:
            assert (len(self.github.pulls), self.github.merges) == (2, 2)


@pytest.fixture
def killable(home, repo, commit, programs, ran, git, tmp_path, monkeypatch, lands):  # noqa: F811
    moments = Moments(home, tmp_path / "kept", lambda number: False)
    Killable.moments, Killable.git = moments, staticmethod(git)
    connect, execute = sqlite3.connect, process._execute

    class Watched(sqlite3.Connection):
        def execute(self, statement, *args):
            if statement == "COMMIT":
                moments("a save")
            return super().execute(statement, *args)

    monkeypatch.setattr(sqlite3, "connect", lambda *args, **more: connect(*args, **{"factory": Watched, **more}))

    def executed(args, *rest, **more):
        moments(" ".join(args[:4]))
        return execute(args, *rest, **more)

    monkeypatch.setattr(process, "_execute", executed)
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    really = ran.does
    ran.does = lambda folder: (moments("the checks"), really(folder))
    kind = Drawing if lands == "designs" else FromDesign if lands == "from a design" else Ripping if lands.startswith("ripping") else Eventful if lands == "eventful" else Three if lands.startswith("three") else Killable
    bench = moments.bench = kind(home / "service" / "ae.db", repo, commit)
    for tool in bench.tools.each.values():
        def _open(start, session, opens=tool._open):
            moments("an agent starts")
            return opens(start, session)
        tool._open = _open
    yield bench
    bench.close()


def tried(killable, github, number_of, part, begins=lambda: None, at_least=200):  # noqa: F811
    """From each of these moments it has to get to the same end."""
    today = datetime.date.today().toordinal()
    moments = killable.moments
    moments.mine = lambda number: (number + today) % number_of == 0 and number // number_of % PARTS == part
    moments.on = True
    begins()
    killable.goes_all_the_way()
    moments.on = False
    killable.is_right()
    killable.times_are_right()
    assert len(moments.names) > at_least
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
            killable.times_are_right()
        except Exception as error:  # so that one run tells all of them
            if EVERY > 1:
                raise AssertionError(f"killed before moment {number}, {what}") from error
            wrong.append(f"{number} {what}: {type(error).__name__} {error}"[:600])
    assert not wrong, f"{len(wrong)} of {len(moments.taken)}:\n" + "\n".join(wrong)


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["laptop", "github", "eventful", "ripping", "ripping on github"])
def test_killed_at_any_moment_it_goes_all_the_way(lands, part, killable, github, request):  # noqa: F811
    killable.begin("github" if "github" in lands else lands, github if "github" in lands else None)
    tried(killable, github, EVERY, part,
          lambda: killable.propose(lands="github" if "github" in lands else "laptop"))


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["designs"])
def test_killed_at_any_moment_a_designers_work_is_there_once(lands, part, killable, github):  # noqa: F811
    """There's less in it, so more of it is tried each day."""
    killable.begin(lands, None)
    tried(killable, github, min(EVERY, 8), part, lambda: killable.wants_designs(3), at_least=40)


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["from a design"])
def test_killed_at_any_moment_exactly_the_chosen_design_is_built(lands, part, killable, github):  # noqa: F811
    killable.begin(lands, None)
    tried(killable, github, EVERY, part)


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["three", "three on github"])
def test_killed_at_any_moment_all_three_go_all_the_way(lands, part, killable, github):  # noqa: F811
    killable.begin(lands, github if "github" in lands else None)
    killable.propose("github" if "github" in lands else "laptop")
    tried(killable, github, EVERY_OF_THREE, part)
