"""The clock that puts events from different programs in order."""

import sys
import time


def tick() -> int:
    """Nanoseconds that only go up, the same for every program on the laptop.

    Changing the laptop's time doesn't affect it. `time.monotonic` won't do before
    Python 3.10: on a Mac it starts afresh in each program, and on Windows it moves in
    steps of 16 milliseconds, in which events can overtake each other.
    """
    if sys.platform == "win32":
        return time.perf_counter_ns()
    return time.clock_gettime_ns(time.CLOCK_MONOTONIC)
