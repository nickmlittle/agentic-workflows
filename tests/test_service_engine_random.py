"""Anything in any order: what the owner does, how agents end, and ae being killed. In the end only
what the owner approved is on main, once, with two reviews by someone new.

`AE_SEEDS=200` tries that many. Otherwise it's a few, which are others each day.
"""

import datetime
import shutil
import os
import random

import pytest
from simulated_work import BUILT, FINE, MUST, Bench
from test_service_merging import commit, github, programs, ran  # noqa: F401

from ae import sessions
from ae.errors import AeError
from ae.rules import workflow

pytestmark = pytest.mark.git

SEEDS = int(os.environ.get("AE_SEEDS", "4"))
PARTS = 4  # side by side
STEPS = 25


class Any(Bench):
    def begin(self, seed, git, ran):  # noqa: F811
        self.random, self.git, self.ran = random.Random(seed), git, ran
        self.calm, self.said, self.log, self.count, self.idle = False, [], [], 0, None

    def does(self, session, text):
        """An agent's turn, which goes well or not. It may also just go on."""
        how = "well" if self.calm else self.random.choice(["well"] * 5 + [
            "limit", "failed", "signed out", "crashes", "waits", "waits", "asks", "nothing", "unfinished", "dirty"])
        self.log.append(f"  agent: {how}")
        self.idle = session if how in ("waits", "asks") else None
        if how == "well":
            return super().does(session, text)
        if how in ("limit", "failed", "signed out"):
            session.ends(how, "So it is.", self.now + 100 if how == "limit" else 0)
        elif how == "crashes":
            session.crashes()
        elif how == "asks":
            session.asks("make test")
        elif how == "nothing":
            session.says("Hm.")
        elif how == "waits":
            session._said("bit", "I'm on it.")
        elif self.at_work.going["role"] == "builder":
            if how == "dirty":
                (session.start.folder / "loose.txt").write_text("x")
            self.reports(session, {**BUILT, "finished": how == "dirty", "left": ["The hinge."]})
        else:
            session.says("Hm.")

    def builds(self, session, stage, **report):
        folder = session.start.folder
        (folder / "loose.txt").unlink(missing_ok=True)
        self.count += 1
        if stage.startswith("repair"):
            self.git("merge", "-X", "ours", "--no-edit", "main", cwd=folder)
        self.commit(folder, "gate.txt", f"shut {self.count}\n")
        self.reports(session, {**BUILT, "answers": [
            {"finding": str(number), "state": "fixed", "came": "Oiled."}
            for number, _ in enumerate(self.at_work.to_answer, 1)]})

    def reviews(self, session, stage):
        found = [] if self.calm else self.random.choice([[], [MUST]])
        self.reports(session, {**FINE, "findings": found})

    def goes_on_a_bit(self):
        """As `goes_on`, but it doesn't wait for an agent that waits itself."""
        for _ in range(60):
            self.works.go_on()
            agent, beside = self.works._agent, self.works._beside
            if beside:
                beside.join()
            if agent:
                self.until(lambda: agent._worker.wait(0.005) or self.waits())
                if not agent._worker.outcome:
                    return
            with self.works._new:
                if not self.works._agent and not self.works._woken:
                    return
                self.works._woken = False
        raise AssertionError(f"it never ends: {workflow.next_step(self.work)}")

    def waits(self):
        """Whether an agent is in the middle of something, for as long as nobody does anything."""
        return bool(self.idle) and not self.idle._over.is_set()

    def something(self):
        talk = self.store.talk_of(self.work.last["id"])["id"] if self.work.last and self.work.last["role"] != "ae" else ""
        does = {
            "answer": self.answers, "answers": self.answers, "hold": lambda: self.works.hold(self.task),
            "carry on": lambda: self.works.carry_on(self.task), "killed": self.killed, "again": self.again,
            "say": lambda: self.says_more(talk), "later": self.later,
            "change": lambda: self.works.change(self.task, agreed={
                **self.work.task["agreed"], "what": f"The gate, {self.random.random()}"}),
            "main": lambda: self.commit(self.repo, "new.txt", f"{self.random.random()}"),
            "clash": lambda: self.commit(self.repo, "gate.txt", f"{self.random.random()}\n"),
            "checks": lambda: setattr(self.ran, "why", self.random.choice(["", "It ended with 1."])),
        }
        name = self.random.choice([*does, "answers", "answers", "answers"])
        self.log.append(name)
        try:
            does[name]()
        except AeError as error:
            self.log.append(f"  refused: {error}")

    def later(self):
        self.now += 200

    def says_more(self, talk):
        if talk:
            words = f"words {self.random.random()}"
            self.store.say(talk, words, "")
            self.said.append(words)
            self.works.said(talk)

    def answers(self):
        for one in self.open_questions():
            choices = [each["id"] for each in one["options"] if each["id"] != "drop" and (
                one["kind"] != "work" or each["id"] != "no")]
            if one["kind"] == "question":
                self.works.answered(self.store.answer(one["id"], None, "Green"))
            else:
                chose = self.random.choice(choices)
                self.log.append(f"  {one['kind']}: {chose}")
                words = f"words {self.random.random()}" if chose == "first" else ""
                self.said += [words] if words else []
                self.works.answered(self.store.answer(one["id"], [chose], words))

    def ends_well(self):
        """From here on all goes well, and the owner says yes to it all."""
        self.calm, self.ran.why = True, ""
        self.now += 1000
        self.log.append("calm")
        if self.waits() or self.works._agent:
            self.works.hold(self.task)
        if self.work.task["base"]:
            # Only the owner can, if the stage that left it was skipped.
            (self.folder / "loose.txt").unlink(missing_ok=True)
        for _ in range(60):
            self.goes_on()
            if self.work.task["state"] == "done":
                return
            if not self.open_questions():
                self.works.carry_on(self.task)
                self.goes_on()
            for one in self.open_questions():
                ids = [each["id"] for each in one["options"]]
                chose = next(id for id in ("yes", "again", "unreviewed", "round") if id in ids)
                self.log.append(f"  {one['kind']}: {chose}")
                self.works.answered(self.store.answer(one["id"], [chose], ""))
        raise AssertionError(f"it never gets there: {workflow.next_step(self.work)}")

    def is_right(self):
        work, git = self.work, self.git
        merges = [one for one in work.decisions if one["kind"] == "merge" and one["state"] == "answered"
                  and one["choices"][0] in ("yes", "unreviewed")]
        sha = work.stages[-1]["sha"]
        assert merges[-1]["about"]["sha"] == sha  # exactly what was approved
        git("merge-base", "--is-ancestor", sha, "main", cwd=self.repo)
        assert git("show", "main:gate.txt", cwd=self.repo) == f"shut {self.count}"
        assert "loose.txt" not in git("ls-tree", "--name-only", "main", cwd=self.repo)
        finished = [one for one in work.attempts if one["state"] == "finished"]
        built = {id for one in work.attempts if one["role"] == "builder" for id in one["sessions"]}
        reviewers = [set(one["sessions"]) for one in finished if one["role"] == "reviewer"]
        skipped = [one for one in work.stages if one["state"] == "skipped" and one["skipped_by"]]
        now = [one for one in work.stages if "review" in one["name"] and one["state"] == "done"]
        assert len(now) + len([one for one in skipped if "review" in one["name"]]) >= 2
        assert not set.union(set(), *reviewers) & built
        assert sum(map(len, reviewers)) == len(set.union(set(), *reviewers))
        heard = "\n".join(text for one in self.tools.opened for text in one.got)
        heard += "\n".join(one["question"] for one in work.decisions if one["kind"] in ("merge", "work"))  # or they're told
        assert not [words for words in self.said if words not in heard]
        assert not self.open_questions() and self.ticket.status == "done" and not self.folder.exists()
        assert not self.store._db.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
def test_whatever_happens_only_what_was_approved_is_merged_once(part, tmp_path, home, repo, commit, programs, ran, git,  # noqa: F811
                                                                 monkeypatch):
    first = datetime.date.today().toordinal() * 1000
    for seed in range(first, first + SEEDS)[part::PARTS]:
        own = tmp_path / str(seed) / repo.name  # or what one leaves on main is there for the next
        shutil.copytree(repo, own, symlinks=True)
        bench = Any(home / "service" / f"{seed}.db", own, commit)
        bench.begin(seed, git, ran)
        try:
            bench.propose(f"Gate {seed}")
            for _ in range(STEPS):
                bench.goes_on_a_bit()
                if bench.work.task["state"] == "done":
                    break
                bench.something()
            else:
                bench.ends_well()
            if bench.work.task["state"] == "done":
                bench.goes_on()
                bench.is_right()
                bench.times_are_right()
        except Exception as error:
            raise AssertionError(f"seed {seed}:\n" + "\n".join(bench.log[-40:])) from error
        finally:
            bench.close()
        ran.why = ""


def test_the_stand_ins_know_how_a_tool_ends():
    assert (sessions.LIMIT, sessions.FAILED, sessions.SIGNED_OUT) == ("limit", "failed", "signed out")
