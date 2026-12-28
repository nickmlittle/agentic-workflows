"""Waiting for what other threads do, however slow the machine is.

A fixed limit fails on a slow machine though nothing is wrong. So this gives up only once nothing has moved for
`QUIET` seconds, and says how it stood. Moving is: a program was started, or what `moves` gives has changed.
A second in which this thread hardly got to run doesn't count for a whole one. What goes on and on without
getting there ends too, after `AT_MOST`.
"""

import os
import sys
import threading
import time
import traceback

QUIET, AT_MOST = 30, 300
A_LOOK = 0.2  # what one look counts for at most. On a quiet machine there are over a hundred each second
SAYS = float(os.environ.get("AE_STANDS", 0))  # to see how it stands meanwhile, each so many seconds. With `-n 0 -s`

_started = 0


def _count(event, args):
    global _started
    if event == "subprocess.Popen":
        _started += 1


sys.addaudithook(_count)


def until(true, moves=lambda: None, stood=lambda: "", what="that", quiet=None, at_most=None):
    """Gives what `true` gives, once that's something."""
    quiet, at_most = quiet or QUIET, at_most or AT_MOST
    began = before = time.monotonic()
    was, still, told = None, 0.0, began
    while True:
        found = true()
        if found:
            return found
        now, moved = time.monotonic(), (_started, moves())
        still = 0.0 if moved != was else still + min(now - before, A_LOOK)
        was, before = moved, now
        why = (f"nothing moved for {quiet} seconds" if still > quiet else
               f"it still moved after {at_most} seconds" if now - began > at_most else "")
        if why:
            raise AssertionError(f"{what} never came: {why}.\n{stood()}\n{threads()}")
        if SAYS and now - told > SAYS:
            told = now
            print(f"\n{now - began:.0f} s, still for {still:.0f}:\n{stood()}", flush=True)
        threading.Event().wait(0.005)


def comes(event):
    """For an `Event` that another thread sets."""
    return until(event.is_set)


def ends(thread):
    until(lambda: not thread.is_alive(), what=f"The end of {thread.name}")


def threads():
    """Where each one is, as that says what it waits for."""
    names = {one.ident: one.name for one in threading.enumerate()}
    said = []
    for ident, frame in sys._current_frames().items():
        if ident != threading.get_ident() and ident in names:
            where = [f"{one.filename.replace(chr(92), '/').rpartition('/')[2]}:{one.lineno} {one.name}"
                     for one in traceback.extract_stack(frame)]
            said.append(f"{names[ident]}: {' > '.join(where[-7:])}")
    return "\n".join(said)
