"""Keeps the tests out of the owner's real ae folders, also what a test left at work in a thread.

It starts when `conftest.py` imports this. Python doesn't tell of everything: a test that itself
names a real folder could still ask whether it exists, or give it to another program.
"""

import os
import sys
import threading
import traceback
from time import monotonic, sleep  # by name, as a test may have stopped the clock in `time`

import pytest

WAITS = 10  # seconds, for a test's threads to end
# What Python tells of before it does it, for whatever takes a path.
WATCHED = ("open", "os.", "shutil.", "tempfile.")
# These take along what's in a folder.
WHOLE = ("os.rename", "shutil.move", "shutil.rmtree")

_real = set()  # the folders
_now = ""  # the test that's running
_caught = []  # said once more when a test ends, as a thread or ae may have swallowed it
_really_start = threading.Thread.start


@pytest.fixture(scope="session", autouse=True)
def nobodys_home(tmp_path_factory):
    """What's there between tests, and for a thread that outlives its test."""
    home = str(tmp_path_factory.mktemp("nobodys-home"))
    os.environ.update(HOME=home, USERPROFILE=home)
    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR"):
        os.environ.pop(name, None)
    _guard()  # nobody has any business there either
    # The owner's own aren't put back: nothing in this process may use them.


@pytest.fixture(autouse=True)
def own_threads(request, nobodys_home, monkeypatch):
    """A test is over once its threads are. Until then its settings and stand-ins stay.

    That's what `monkeypatch` is for here: it's undone after this.
    """
    global _now
    test = _now = request.node.nodeid
    yield
    until = monotonic() + WAITS
    while _at_work(test) and monotonic() < until:
        sleep(0.005)
    problems = [f"{test} ended with a thread still at work:\n{where}" for where in _at_work(test)]
    problems += _caught
    _caught.clear()
    if problems:
        pytest.fail("\n".join(problems), pytrace=False)


def _at_work(test):
    """Where each of its threads is."""
    frames = sys._current_frames()
    return [
        "".join(traceback.format_stack(frames[one.ident])) if one.ident in frames else one.name
        for one in threading.enumerate()
        if getattr(one, "of_test", None) == test
    ]


def _start(thread):
    """Notes whose it is. One that a thread starts is of the same test."""
    thread.of_test = _whose()
    _really_start(thread)


def _whose():
    return getattr(threading.current_thread(), "of_test", _now) or "Something outside a test"


def _guard():
    """The ae folders as the settings are now."""
    chosen = [os.environ.get(name) for name in ("AE_CONFIG_DIR", "AE_DATA_DIR")]
    for folder in (*filter(None, chosen), "~/.config/ae", "~/.local/share/ae"):
        path = os.path.abspath(os.path.expanduser(folder))
        _real.update(os.path.normcase(one) for one in (path, os.path.realpath(path)))


def _look_at(event, args):
    if not event.startswith(WATCHED):
        return
    for path in args:
        if isinstance(path, (str, bytes, os.PathLike)) and _is_real(path, event in WHOLE):
            said = f"{_whose()} would have used {os.fsdecode(path)}, outside its own home ({event})"
            _caught.append(said)
            # Not an `Exception`, which ae may take for something it can carry on after.
            raise pytest.fail.Exception(said, pytrace=False)


def _is_real(path, or_holds_one):
    try:
        path = os.path.normcase(os.path.abspath(os.fsdecode(path)))
    except (OSError, ValueError):  # the folder it's in has gone, or it's no path
        return False
    return any(
        path == folder or path.startswith(folder + os.sep)
        or or_holds_one and folder.startswith(path + os.sep)
        for folder in _real
    )


threading.Thread.start = _start
sys.addaudithook(_look_at)
_guard()
