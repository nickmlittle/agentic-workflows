"""A slow machine fails no test that waits, and one that's stuck still does, and says where it stood."""

import subprocess
import sys
import threading
import types

import patience
import pytest


@pytest.fixture
def clock(monkeypatch):
    """It goes on by `each` seconds with every look."""
    clock = types.SimpleNamespace(now=0.0, each=0.1, looks=0)

    def monotonic():
        clock.now += clock.each
        clock.looks += 1
        return clock.now

    monkeypatch.setattr(patience, "time", types.SimpleNamespace(monotonic=monotonic))
    return clock


def test_what_takes_long_but_moves_gets_there(clock):
    assert patience.until(lambda: clock.now > 60 and "done", moves=lambda: clock.now // 2, quiet=3) == "done"


def test_when_nothing_moves_it_says_so_and_how_it_stood(clock):
    waits = threading.Event()
    stuck = threading.Thread(target=waits.wait, name="the gate", daemon=True)
    stuck.start()
    try:
        with pytest.raises(AssertionError, match="The gate never came: nothing moved for 3 seconds") as said:
            patience.until(lambda: False, stood=lambda: "It stood at the build.", what="The gate", quiet=3)
    finally:
        waits.set()
        stuck.join()
    assert "It stood at the build." in str(said.value) and "the gate: " in str(said.value)
    assert "threading.py" in str(said.value) and clock.now < 5


def test_what_moves_for_ever_ends_too(clock):
    with pytest.raises(AssertionError, match="it still moved after 20 seconds"):
        patience.until(lambda: False, moves=lambda: clock.now, quiet=3, at_most=20)


def test_a_machine_that_hardly_lets_it_look_gets_more_time(clock):
    """Ten seconds between two looks says that the machine is slow, and not that all stood still."""
    clock.each = 10
    with pytest.raises(AssertionError, match="nothing moved"):
        patience.until(lambda: False, quiet=3, at_most=1000)
    assert clock.looks > 3 / patience.A_LOOK


def test_a_program_that_starts_is_moving(clock):
    began = iter([2, 4, 6])
    at = [next(began)]

    def true():
        if at and clock.now > at[0]:
            subprocess.run([sys.executable, "-c", ""], check=True)
            at[:] = [one for one in [next(began, None)] if one]
        return clock.now > 8

    assert patience.until(true, quiet=3)


def test_the_end_of_a_thread_and_an_event_are_waited_for():
    done = threading.Event()
    thread = threading.Thread(target=done.set)
    thread.start()
    assert patience.comes(done)
    patience.ends(thread)
