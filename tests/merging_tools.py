"""A piece of work from its worktree to main, with real git. The checks and GitHub are stand-ins, from outside.py."""

import pytest
from outside import colleague, commit, github, programs, ran  # noqa: F401
from simulated_work import switched_on

from ae.rules import workflow
from ae.service import checks, merging
from ae.service.merging import Merging
from ae.service.store import Store

AGREED = {
    "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
    "repo": "shop", "into": "main", "lands": "laptop",
}
AGENTS = {role: {"tool": "claude", "model": "big", "effort": "high"} for role in workflow.AGENTS}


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


def loose_file(folder, git):
    (folder / "forgotten.txt").write_text("x", encoding="utf-8")


def refs(git, place):
    return git("for-each-ref", "--format=%(refname) %(objectname)", cwd=place)


def check(name="Tests", status="COMPLETED", conclusion="SUCCESS", began="10:00", ended="10:05"):
    """As `gh` gives it: what hasn't happened yet was in the year 1."""
    at, done = (f"2026-01-01T{one}:00Z" if one else "0001-01-01T00:00:00Z" for one in (began, ended))
    return {"__typename": "CheckRun", "name": name, "workflowName": "Checks", "status": status,
            "conclusion": conclusion, "startedAt": at, "completedAt": done if status == "COMPLETED" else "0001-01-01T00:00:00Z"}


def push_new(colleague, commit, git, name="new.txt"):
    git("switch", "main", cwd=colleague)
    new = commit(colleague, name)
    git("push", cwd=colleague)
    return new


def switched_off(engine):
    engine.store.switch_off(engine.store.project_of(engine.work.task["conversation"])["id"])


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
