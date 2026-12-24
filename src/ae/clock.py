"""The clock that puts events from different programs in order."""

import time


def tick() -> int:
    """Nanoseconds that only go up, the same for every program on the laptop.

    Changing the laptop's time doesn't affect it. Before Python 3.10, a Mac's
    `time.monotonic` starts afresh in each program, so it won't do.
    """
    if hasattr(time, "CLOCK_MONOTONIC"):
        return time.clock_gettime_ns(time.CLOCK_MONOTONIC)
    return time.monotonic_ns()
