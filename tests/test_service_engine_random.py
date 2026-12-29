"""Anything in any order: what the owner does, how agents end, and ae being killed. In the end only
what the owner approved is on main, once, with two reviews by someone new.

Half of them are with one piece of work, and half with three, of which two are in one project. ae goes on
step by step, and each piece of work has a chance of its own, so that a seed always gives much the same.

`AE_SEEDS=200` tries that many. Otherwise it's a few, which are others each day. `AE_SEED=739978017` tries
just that one again.
"""

import datetime
import shutil
import os
import random

import pytest
from simulated_work import BUILT, FINE, MUST, Several, switched_on
from outside import commit, github, programs, ran  # noqa: F401

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import workflow

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("asks_first")]

SEEDS = int(os.environ.get("AE_SEEDS", "4"))
PARTS = 8 if SEEDS > 16 else 4  # side by side
STEPS = 25


class One:
    """What a piece of work came to that isn't in ae's records."""

    def __init__(self, seed, repo, file):
        self.random, self.repo, self.file = random.Random(seed), repo, file
        self.count, self.idle = 0, None


class Any(Several):
    def begin(self, seed, git, ran, others=()):  # noqa: F811
        self.random, self.git, self.ran = random.Random(seed), git, ran
        self.calm, self.said, self.log, self.ones = False, [], [], {}
        for title, repo in (("Gate", self.repo), *others):
            task = self.wants(f"{title} {seed}", repo, self.random.choice(["", "gate", "gate, docs"]))
            self.ones[task] = One(f"{seed} {title}", repo, f"{title.lower()}.txt")
        self.most = 3
        if others:
            self.most = self.random.choice([1, 2, 3])
            self.log.append(f"{self.most} at once")
            settings.save_settings(settings.Settings(agents_at_once=self.most))

    @property
    def one(self):
        return self.ones[self.task]

    def does(self, session, text):
        """An agent's turn, which goes well or not. It may also just go on."""
        self.task = self.about(session)
        one = self.one
        how = "well" if self.calm else one.random.choice(["well"] * 5 + [
            "limit", "failed", "signed out", "crashes", "waits", "waits", "asks", "nothing", "unfinished", "dirty"])
        self.log.append(f"  agent of {one.file}: {how}")
        one.idle = session if how in ("waits", "asks") else None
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
        self.one.count += 1
        if stage.startswith("repair"):
            self.git("merge", "-X", "ours", "--no-edit", "main", cwd=folder)
        self.commit(folder, self.one.file, f"shut {self.one.count}\n")
        self.reports(session, {**BUILT, "answers": [
            {"finding": str(number), "state": "fixed", "came": "Oiled."}
            for number, _ in enumerate(self.at_work.to_answer, 1)]})

    def reviews(self, session, stage):
        found = [] if self.calm else self.one.random.choice([[], [MUST]])
        self.reports(session, {**FINE, "findings": found})

    def goes_on_a_bit(self):
        """As `goes_on`, but it doesn't wait for an agent that waits itself."""
        for _ in range(100):
            self.works.go_on()
            lanes = self.works._all_lanes()
            for lane in lanes:
                if lane.beside:
                    lane.beside.join()
                agent = lane.agent
                if agent:
                    self.until(lambda: agent._worker.wait(0.005) or self.waits(lane.task))
            self.no_more_than_allowed(lanes)
            with self.works._new:
                if not self.works._woken:
                    return
                self.works._woken.clear()
        raise AssertionError("it never ends")

    def no_more_than_allowed(self, lanes):
        """That go on. One may still be there that waits for the owner."""
        busy = [self.store.work(lane.task).task["project"] for lane in lanes if lane.agent and not lane.agent.asks()]
        assert len(busy) <= self.most, busy

    def waits(self, task):
        """Whether an agent is in the middle of something, for as long as nobody does anything."""
        idle = self.ones[task].idle
        return bool(idle) and not idle._over.is_set()

    def something(self):
        self.task = self.random.choice([task for task in self.each if self.store.work(task).task["state"] != "done"])
        talk = self.store.talk_of(self.work.last["id"])["id"] if self.work.last and self.work.last["role"] != "ae" else ""
        does = {
            "answer": self.answers, "answers": self.answers, "hold": lambda: self.works.hold(self.task),
            "carry on": lambda: self.works.carry_on(self.task), "killed": self.killed, "again": self.again,
            "say": lambda: self.says_more(talk), "later": self.later,
            "change": lambda: self.works.change(self.task, agreed={
                **self.work.task["agreed"], "what": f"The gate, {self.random.random()}"}),
            "main": lambda: self.commit(self.one.repo, "new.txt", f"{self.random.random()}"),
            "clash": lambda: self.commit(self.one.repo, self.one.file, f"{self.random.random()}\n"),
            "checks": lambda: setattr(self.ran, "why", self.random.choice(["", "It ended with 1."])),
        }
        its = self.store.project_of(self.work.task["conversation"])["id"]
        if self.store.switched(its):
            does["off"] = lambda: self.works.switch_off(its)
        else:
            does["on"] = self.on
        name = self.random.choice([*does, "answers", "answers", "answers", *(["on"] * 6 if "on" in does else [])])
        self.log.append(f"{self.one.file}: {name}")
        try:
            does[name]()
        except AeError as error:
            self.log.append(f"  refused: {error}")

    def on(self):
        """The owner switches work on in the project of this one. If it's on, nothing changes."""
        switched_on(self.store, self.work.task["conversation"], self.work.task["agreed"])
        self.works.wake()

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
        for task in self.each:
            self.task = task
            self.on()
            if self.work.task["state"] != "done" and (self.waits(task) or self.works._lane(task).agent):
                self.works.hold(task)
            if self.work.task["base"]:
                # Only the owner can, if the stage that left it was skipped.
                (self.folder / "loose.txt").unlink(missing_ok=True)
        for _ in range(60):
            self.goes_on()
            left = [task for task in self.each if self.store.work(task).task["state"] != "done"]
            if not left:
                return
            asked = {one["task"] for one in self.open_questions()}
            for task in left:
                if task not in asked:
                    self.works.carry_on(task)
            self.goes_on()
            for one in self.open_questions():
                ids = [each["id"] for each in one["options"]]
                chose = next(id for id in ("yes", "again", "unreviewed", "round", "delete") if id in ids)
                self.log.append(f"  {one['kind']}: {chose}")
                self.works.answered(self.store.answer(one["id"], [chose], ""))
        raise AssertionError(f"they never get there: {[workflow.next_step(self.store.work(task)) for task in left]}")

    def is_over(self):
        return all(self.store.work(task).task["state"] == "done" for task in self.each)

    def all_are_right(self):
        for task in self.each:
            self.task = task
            self.is_right()
        heard = [text for one in self.tools.opened for text in one.got]
        heard += [one["question"] for task in self.each for one in self.store.work(task).decisions]  # or they're told
        # Or they wanted something before a merge and then skipped just that. The next question to merge says so.
        for work in map(self.store.work, self.each):
            skipped = {one["added_by"] for one in work.stages if one["state"] == "skipped" and one["skipped_by"]}
            heard += [one["words"] for one in work.decisions if one["id"] in skipped]
        assert not [words for words in self.said if words not in "\n".join(heard)]
        assert not self.open_questions()
        assert not [one for one in self.store.tasks() if one["turn"]]

    def is_right(self):
        work, git = self.work, self.git
        merges = [one for one in work.decisions if one["kind"] == "merge" and one["state"] == "answered"
                  and one["choices"][0] in ("yes", "unreviewed")]
        sha = work.stages[-1]["sha"]
        assert merges[-1]["about"]["sha"] == sha  # exactly what was approved
        git("merge-base", "--is-ancestor", sha, "main", cwd=self.one.repo)
        assert git("show", f"main:{self.one.file}", cwd=self.one.repo) == f"shut {self.one.count}"
        assert "loose.txt" not in git("ls-tree", "--name-only", "main", cwd=self.one.repo)
        finished = [one for one in work.attempts if one["state"] == "finished"]
        built = {id for one in work.attempts if one["role"] == "builder" for id in one["sessions"]}
        reviewers = [set(one["sessions"]) for one in finished if one["role"] == "reviewer"]
        skipped = [one for one in work.stages if one["state"] == "skipped" and one["skipped_by"]]
        now = [one for one in work.stages if "review" in one["name"] and one["state"] == "done"]
        assert len(now) + len([one for one in skipped if "review" in one["name"]]) >= 2
        assert not set.union(set(), *reviewers) & built
        assert sum(map(len, reviewers)) == len(set.union(set(), *reviewers))
        assert self.ticket.status == "done" and not self.folder.exists()
        assert not self.store._db.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.slow
@pytest.mark.parametrize("part", range(PARTS))
def test_whatever_happens_only_what_was_approved_is_merged_once(part, tmp_path, home, repo, commit, programs, ran, git,  # noqa: F811
                                                                 monkeypatch):
    first = datetime.date.today().toordinal() * 1000
    seeds = [int(os.environ["AE_SEED"])] if "AE_SEED" in os.environ else range(first, first + SEEDS)
    for seed in seeds[part::PARTS]:
        repos = [tmp_path / str(seed) / name for name in ("shop", "pond")]  # or what one leaves is there for the next
        for own in repos:
            shutil.copytree(repo, own, symlinks=True)
        bench = Any(home / "service" / f"{seed}.db", repos[0], commit)
        together = seed // 2 % 2
        try:
            bench.begin(seed, git, ran, [("Shed", repos[0]), ("Pond", repos[1])] if together else [])
            for _ in range(STEPS * 2 if together else STEPS):
                bench.goes_on_a_bit()
                if bench.is_over():
                    break
                bench.something()
            else:
                bench.ends_well()
            bench.goes_on()
            bench.all_are_right()
            bench.times_are_right()
        except Exception as error:
            raise AssertionError(f"seed {seed}{', together' * together}:\n" + "\n".join(bench.log[-60:])) from error
        finally:
            bench.close()
        ran.why = ""


def test_the_stand_ins_know_how_a_tool_ends():
    assert (sessions.LIMIT, sessions.FAILED, sessions.SIGNED_OUT) == ("limit", "failed", "signed out")
