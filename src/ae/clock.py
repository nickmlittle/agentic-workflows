"""The clock that puts events from different programs in order."""

import sys
import time

if sys.platform == "win32":
    import ctypes

    def _counter(read) -> int:
        value = ctypes.c_int64()
        read(ctypes.byref(value))
        return value.value

    _A_SECOND = _counter(ctypes.windll.kernel32.QueryPerformanceFrequency)


def tick() -> int:
    """Nanoseconds that only go up, the same for every program on the laptop.

    Changing the laptop's time doesn't affect it. Python's own clocks won't do before
    3.10: `time.monotonic` on a Mac and `time.perf_counter` on Windows start afresh in
    each program, and `time.monotonic` on Windows moves in steps of 16 milliseconds, in
    which events can overtake each other.
    """
    if sys.platform == "win32":
        count = _counter(ctypes.windll.kernel32.QueryPerformanceCounter)
        return count * 1_000_000_000 // _A_SECOND
    return time.clock_gettime_ns(time.CLOCK_MONOTONIC)
