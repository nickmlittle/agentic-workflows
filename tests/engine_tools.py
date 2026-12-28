"""One piece of work that the engine takes from the yes to main, in tests."""

import threading

import pytest
from outside import commit, programs, ran  # noqa: F401
from simulated_work import Bench

from ae.service import checks


@pytest.fixture
def bench(home, repo, commit, programs, ran):  # noqa: F811
    bench = Bench(home / "service" / "ae.db", repo, commit)
    yield bench
    bench.close()


@pytest.fixture
def approved(bench):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    return bench


def left_over(bench):
    """Merged, but someone left files in its folder just as that was going on."""
    merge = bench.works.merging.merge

    def leaves(task):
        done = merge(task)
        (bench.folder / "notes.txt").write_text("mine\n")
        return done

    bench.works.merging.merge = leaves
    bench.goes_on()
    bench.answer("merge", "yes")
    bench.goes_on()
    assert bench.work.task["state"] == "done"
    return bench.question("folder")


def needs_the_network(bench):
    """A builder that says so."""
    bench.tools.does = lambda session, text: bench.builds(
        session, "build", finished=False, left=["It needs the network for the paint."])
    bench.goes_on()


def works_on(bench):
    """An agent that doesn't end by itself."""
    bench.tools.does = lambda session, text: bench.asked.append((session, text))
    return bench.begins()


def talk(bench):
    return bench.store.talk_of(bench.work.last["id"])["id"]


def says(bench, session, words):
    """The owner says something to the agent that's at work, and it hears it."""
    talk = bench.store.talk_of(bench.work.going["id"])["id"]
    bench.store.say(talk, words, "")
    bench.works.said(talk)
    bench.until(lambda: words in session.got)
    session._said("more", "I will.")
    bench.until(lambda: not bench.store.waiting(talk))


class Slow:
    """Checks that go on until they're let go, or ended as ae ends them."""

    def __init__(self, ran, bench):  # noqa: F811
        self.bench, self.began, self.go, self.ended = bench, threading.Event(), threading.Event(), []
        self.why = ""

        def run(command, folder, cache, stop=None, **more):
            ran.commands.append((command, folder))
            self.began.set()
            while not self.go.wait(0.005):
                if stop.is_set():
                    self.ended.append(command)
                    raise checks.Stopped
            return checks.Ran(1 if self.why else 0, "what it said", 1.0, self.why)

        self.run = run


@pytest.fixture
def slow(approved, ran, monkeypatch):  # noqa: F811
    slow = Slow(ran, approved)
    monkeypatch.setattr(checks, "run", slow.run)
    yield slow
    slow.go.set()


def reviewing(bench, slow):
    """A reviewer that's in the middle of it, with the checks running beside it."""
    quick = bench.does

    def does(session, text):
        if bench.at_work.going["role"] == "builder":
            return quick(session, text)
        session._said("bit", "I'm on it.")

    bench.tools.does = does
    bench.works.go_on()
    bench.until(lambda: not bench.agent)  # the builder
    reviewer = bench.begins()
    bench.until(lambda: slow.began.is_set() and bench.store.has_worked(bench.work.last["id"]))
    bench.tools.does = quick
    return reviewer


def checks_of(bench):
    return [(one["sha"], one["passed"]) for one in bench.work.evidence if one["kind"] == "checks"]
