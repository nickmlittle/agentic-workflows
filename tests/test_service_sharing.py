"""What pieces of work share: one has it, and the others wait, for as long as nobody stops them."""

import threading

import patience
import pytest

from ae.service.checks import Stopped
from ae.service.sharing import Locks, Tests


class Runs:
    """Checks that go on until a test ends them, each in a thread of its own."""

    def __init__(self):
        self.tests, self.each = Tests(), {}

    def begin(self, name, project):
        one = self.each[name] = Run(self.tests, name, project)
        one.settled()
        return one

    def going(self):
        return {name for name, one in self.each.items() if one.goes.is_set() and not one.over.is_set()}


class Run:
    def __init__(self, tests, name, project):
        self.tests, self.name, self.project = tests, name, project
        self.told, self.stopped = [], False
        self.stop, self.goes, self.over, self.new = (threading.Event() for _ in range(4))
        self.thread = threading.Thread(target=self.run)
        self.thread.start()

    def run(self):
        try:
            with self.tests.turn(self.project, self.name, self.stop, self.waits):
                self.goes.set()
                self.new.set()
                assert patience.comes(self.over)
        except Stopped:
            self.stopped = True

    def waits(self, others):
        self.told.append(others)
        self.new.set()

    def settled(self):
        """Until it goes, or says for whom it waits."""
        assert patience.comes(self.new)
        self.new.clear()

    def end(self):
        self.over.set()
        patience.ends(self.thread)
        assert not self.thread.is_alive()


@pytest.fixture
def runs():
    runs = Runs()
    yield runs
    for one in runs.each.values():
        one.stop.set()
        one.end()


def test_one_project_has_one_run_at_a_time_and_another_may_have_its_own(runs):
    gate, shed, pond = runs.begin("gate", "shop"), runs.begin("shed", "shop"), runs.begin("pond", "garden")
    assert runs.going() == {"gate", "pond"} and shed.told == [("gate",)]
    gate.end()
    assert patience.comes(shed.goes) and shed.told == [("gate",), ()] and not pond.told


def test_two_at_most_over_all_and_who_asked_first_goes_first(runs):
    first, second, third, fourth = (runs.begin(name, name) for name in "abcd")
    assert runs.going() == {"a", "b"} and third.told == [("a", "b")]
    second.end()
    assert patience.comes(third.goes)
    fourth.new.wait(60)
    assert runs.going() == {"a", "c"} and fourth.told[-1] == ("a", "c")


def test_one_whose_own_project_is_in_the_way_holds_up_nobody_else(runs):
    runs.begin("gate", "shop")
    runs.begin("shed", "shop")
    assert runs.begin("pond", "garden").goes.is_set()


def test_a_wait_that_is_stopped_leaves_no_trace(runs):
    gate, shed, wall = runs.begin("gate", "shop"), runs.begin("shed", "shop"), runs.begin("wall", "shop")
    shed.stop.set()
    patience.ends(shed.thread)
    assert shed.stopped and shed.told == [("gate",), ()] and not shed.goes.is_set()
    gate.end()
    assert patience.comes(wall.goes)


def test_a_lock_is_each_ones_own_and_can_be_taken_again():
    locks, stop = Locks(), threading.Event()
    with locks.hold("shop", stop), locks.hold("shop", stop), locks["garden"]:
        assert locks["shop"] is locks["shop"] is not locks["garden"]


class Stop(threading.Event):
    """It tells when somebody began to look at it."""

    def __init__(self):
        super().__init__()
        self.looked = threading.Event()

    def is_set(self):
        now = super().is_set()
        self.looked.set()
        return now


@pytest.mark.parametrize("wanted", [False, True])
def test_waiting_for_a_lock_ends_when_it_is_stopped_unless_the_owner_wants_just_this(wanted):
    locks, stop, ended = Locks(), Stop(), []

    def takes():
        try:
            with locks.hold("git", stop):
                ended.append("had it")
        except Stopped:
            ended.append("stopped")

    thread = threading.Thread(target=takes)
    with locks["git"]:
        if wanted:
            stop.set()
        thread.start()
        assert patience.comes(stop.looked)
        stop.set()
        thread.join(0.5 if wanted else 60)
        assert ended == ([] if wanted else ["stopped"])
    patience.ends(thread)
    assert ended == (["had it"] if wanted else ["stopped"])
