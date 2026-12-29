"""Running other programs, the same way on every system."""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from ae.errors import AeError

QUICK = 10.0  # seconds, for what should answer at once, such as --version


class NoAnswer(AeError):
    """A program was stopped because it took too long."""


def run(
    args: Sequence[str],
    cwd: Path | None = None,
    text: str | None = None,
    timeout: float | None = None,
    without: Sequence[str] = (),
    given: Mapping[str, str] = {},
) -> subprocess.CompletedProcess[str]:
    """Run a program to its end and give back its exit code and what it said.

    It reads `text`, or nothing, and is cut off from the terminal, where git and ssh
    would otherwise stop to ask for a password. After `timeout` seconds it's stopped,
    and `NoAnswer` raised. `without` names variables of ours to keep from it, and `given`
    has some of its own.
    """
    more = {"given": given} if given else {}
    return _execute(list(args), cwd, text, timeout, without, **more)


def exactly(args: Sequence[str], cwd: Path, timeout: float, given: Mapping[str, str] = {}) -> tuple[int, bytes]:
    """Its exit code, and what it said byte for byte."""
    code, output, _ = _to_its_end(list(args), cwd, None, timeout, given=given)
    return code, output


def _execute(
    args: list[str],
    cwd: Path | None,
    text: str | None,
    timeout: float | None = None,
    without: Sequence[str] = (),
    given: Mapping[str, str] = {},
) -> subprocess.CompletedProcess[str]:
    code, output, errors = _to_its_end(args, cwd, text, timeout, without, given)
    return subprocess.CompletedProcess(args, code, _decode(output), _decode(errors))


def _to_its_end(
    args: list[str],
    cwd: Path | None,
    text: str | None,
    timeout: float | None = None,
    without: Sequence[str] = (),
    given: Mapping[str, str] = {},
) -> tuple[int, bytes, bytes]:
    # Windows finds `code.cmd` and the like only when given the whole path.
    program = shutil.which(args[0])
    if program is None:
        raise AeError(f"{args[0]} isn't installed, or isn't on the PATH.")
    if sys.platform == "win32":
        cut_off = {"creationflags": subprocess.CREATE_NO_WINDOW}
    else:
        cut_off = {"start_new_session": True}
    env = {name: value for name, value in os.environ.items() if name not in without}
    with subprocess.Popen(
        [program, *args[1:]],
        cwd=cwd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**env, **given, "GIT_TERMINAL_PROMPT": "0"},
        **cut_off,
    ) as program_run:
        try:
            output, errors = program_run.communicate((text or "").encode("utf-8"), timeout)
        except subprocess.TimeoutExpired as error:
            _stop(program_run)
            raise NoAnswer(f"{args[0]} didn't answer within {timeout:g} seconds.") from error
        except KeyboardInterrupt:
            # Cut off, it didn't get the Ctrl-C. Pass it on, and let it tidy up.
            if sys.platform != "win32":
                with contextlib.suppress(OSError):  # it may have just ended
                    os.killpg(program_run.pid, signal.SIGINT)
            program_run.communicate()
            raise
    return program_run.returncode, output, errors


def _stop(program_run: subprocess.Popen) -> None:
    """With whatever it started, which would otherwise hold on to its output."""
    if sys.platform == "win32":
        stop = ["taskkill", "/T", "/F", "/PID", str(program_run.pid)]
        # A company policy may block it. Then at least the program itself is stopped.
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            subprocess.run(
                stop, capture_output=True, timeout=5, creationflags=subprocess.CREATE_NO_WINDOW
            )
    else:
        with contextlib.suppress(OSError):  # it may have just ended
            os.killpg(program_run.pid, signal.SIGKILL)
    program_run.kill()


def _decode(output: bytes) -> str:
    return output.decode("utf-8", errors="replace").replace("\r\n", "\n")


if sys.platform == "win32":
    import ctypes

    def is_running(pid: int) -> bool:
        return bool(began(pid))

    def began(pid: int) -> str:
        """Empty if it isn't running."""
        kernel = ctypes.WinDLL("kernel32")
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        kernel.GetProcessTimes.argtypes = (ctypes.c_void_p, *[ctypes.c_void_p] * 4)
        kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
        handle = kernel.OpenProcess(0x101000, False, pid)  # to wait for it, and to ask when
        if not handle:
            return ""
        try:
            if kernel.WaitForSingleObject(handle, 0) != 0x102:  # it has ended
                return ""
            times = [ctypes.c_uint64() for _ in range(4)]
            if not kernel.GetProcessTimes(handle, *map(ctypes.byref, times)):
                return ""
            return str(times[0].value)
        finally:
            kernel.CloseHandle(handle)

else:

    def is_running(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass  # it's there, but not ours
        return True

    def began(pid: int) -> str:
        """Empty if it isn't running, or in a sandbox, where macOS doesn't let `ps` run."""
        # The same wherever the laptop is, and in whatever language.
        ask = ["env", "TZ=UTC0", "LC_ALL=C", "ps", "-o", "lstart=", "-p", str(pid)]
        return "-".join(run(ask, timeout=QUICK).stdout.split())
