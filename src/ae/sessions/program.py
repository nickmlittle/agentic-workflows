"""The program of an AI tool: finding it, what it may know of us, and ending all it started."""

from __future__ import annotations

import atexit
import collections
import contextlib
import errno
import os
import re
import signal
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Callable, Mapping, Sequence

from ae.errors import AeError

WINDOWS = sys.platform == "win32"

# Set by an agent or a terminal that started us. An agent of ours isn't theirs.
NOT_OURS = ("CLAUDECODE", "CLAUDE_CODE_", "CLAUDE_PID", "CLAUDE_EFFORT", "CODEX_", "CMUX_", "AE_")
# These begin the same, and are the owner's own: which account and network it uses, and where
# things are. They're passed on as they are, and never read.
KEPT = frozenset((
    "AE_CONFIG_DIR", "AE_DATA_DIR",  # or `ae` would use other settings in there than out here
    "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
    "CLAUDE_CODE_SKIP_BEDROCK_AUTH", "CLAUDE_CODE_SKIP_VERTEX_AUTH", "CLAUDE_CODE_SKIP_FOUNDRY_AUTH",
    "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_API_KEY_HELPER_TTL_MS",
    "CLAUDE_CODE_CERT_STORE", "CLAUDE_CODE_CLIENT_CERT", "CLAUDE_CODE_CLIENT_KEY",
    "CLAUDE_CODE_CLIENT_KEY_PASSPHRASE", "CLAUDE_CODE_GIT_BASH_PATH", "CLAUDE_CODE_SHELL",
    "CODEX_HOME", "CODEX_SQLITE_HOME", "CODEX_API_KEY", "CODEX_CA_CERTIFICATE",
))
# Where a terminal puts its own `claude` before the real one, to be told what that does.
STAND_INS = re.compile(r"[/\\](cmux-cli-shims([/\\].*)?|cmux-tui[/\\]builds[/\\][^/\\]+[/\\]shims)[/\\]?$")

MARK = "AE_SESSION"  # how to recognise what a session started
OF_AE = re.compile(rf"\b{MARK}=(\d+)-[0-9a-f]{{32}}\b")
ENDS_WITHIN = 5  # seconds, for the tool to end by itself
THE_REST_WITHIN = 2
LOOKS_EVERY = 0.05
HELD = 0x4  # Windows: it starts, and waits until it's let go
# Python 3.10 frees its memory as it ends, and a thread that has just let go of Python's lock still
# reads some of that: also one that was joined. If Windows paused it right there, ae would crash.
READS_LATE = WINDOWS and sys.version_info < (3, 11)
LEAVE_WITHIN = 1


class NotTaken(AeError):
    """The program does nothing with this line, now or later: nobody reads its input any more.

    Any other error isn't sure. Part of a line may be in there, and once its input is closed, both tools
    also take one that only misses its end.
    """


def find(name: str) -> Path | None:
    """The real one. Never one in the current folder, where Windows would look first."""
    endings = (".exe", ".cmd", ".bat") if WINDOWS else ("",)
    for folder in _path().split(os.pathsep):
        for ending in endings:
            path = Path(folder, f"{name}{ending}")
            if path.is_absolute() and path.is_file() and os.access(path, os.X_OK):
                return path
    return None


def environment(name: str, mark: str) -> dict[str, str]:
    """AE_AGENT is how `ae` refuses an agent what only the owner decides."""
    ours = {k: v for k, v in os.environ.items() if k in KEPT or not k.startswith(NOT_OURS)}
    return {**ours, "PATH": _path(), "AE_AGENT": name, MARK: mark}


def _path() -> str:
    folders = os.environ.get("PATH", "").split(os.pathsep)
    return os.pathsep.join(folder for folder in folders if not STAND_INS.search(folder))


class Program:
    """One that's running. Lines go in, and `heard` gets the lines that come out.

    `ended` is called once, after everything it started has gone too, with its exit code. Both
    are called in threads of this program.

    One that isn't `spoken_to` has nothing to read, and `heard` gets its complaints too. On Windows
    `command` can be one text, for `cmd`, which has rules of its own for quotes.
    """

    def __init__(
        self,
        command: Sequence[str] | str,
        folder: Path,
        name: str,
        heard: Callable[[str], None],
        ended: Callable[[int], None],
        env: Mapping[str, str] | None = None,
        spoken_to: bool = True,
    ) -> None:
        self.complaints: collections.deque[str] = collections.deque(maxlen=20)
        self._mark = f"{os.getpid()}-{uuid.uuid4().hex}"
        self._heard, self._ended = heard, ended
        self._write_lock, self._stop_lock = threading.Lock(), threading.Lock()
        self._gone = threading.Event()
        self._known: set[int] = set()  # what it had started just before it was ended
        flags = {"creationflags": subprocess.CREATE_NO_WINDOW | HELD} if WINDOWS else {"start_new_session": True}
        try:
            self._process = subprocess.Popen(
                command if isinstance(command, str) else list(command), cwd=folder,
                env={**environment(name, self._mark), **(env or {})}, stdout=subprocess.PIPE,
                stdin=subprocess.PIPE if spoken_to else subprocess.DEVNULL,
                stderr=subprocess.PIPE if spoken_to else subprocess.STDOUT, **flags,
            )
            self._family = Family(self._process, self._mark)
        except OSError as error:
            program = command if isinstance(command, str) else command[0]
            raise AeError(f"This laptop wouldn't run {program}: {error}") from error
        streams = [(self._process.stdout, heard), (self._process.stderr, self.complaints.append)]
        self._readers = [
            threading.Thread(target=self._read, args=(stream, tell), daemon=True)
            for stream, tell in streams if stream
        ]
        threads = (*self._readers, threading.Thread(target=self._wait, daemon=True))
        for thread in threads:
            thread.start()
        _leaving.extend(threads)
        _running.add(self)

    def write(self, line: str) -> None:
        """`NotTaken` if it's sure that the program doesn't get it."""
        try:
            with self._write_lock:
                self._process.stdin.write(line.encode("utf-8") + b"\n")
                self._process.stdin.flush()
        except (OSError, ValueError) as error:  # ValueError if it was closed before this line
            # Windows also says EINVAL for a pipe that nobody reads.
            nobody = isinstance(error, ValueError) or error.errno == errno.EPIPE or (
                WINDOWS and error.errno == errno.EINVAL)
            raise (NotTaken if nobody else AeError)("The AI tool isn't running any more.") from error

    def has_gone(self) -> bool:
        """It has ended, perhaps a moment before `ended` is called."""
        return self._process.poll() is not None

    def watch(self, on: bool) -> None:
        """While it runs commands, which may leave something behind."""
        self._family.watch(on)

    def stop(self) -> None:
        """Returns once everything has gone, or can't be ended."""
        _note_threads()
        with self._stop_lock:
            if not self._gone.is_set():
                self._known |= self._family.members()  # while they can still be told by their parent
                self._ask_to_end()
                try:
                    self._process.wait(ENDS_WITHIN)
                except subprocess.TimeoutExpired:
                    self._process.kill()
        self._gone.wait(ENDS_WITHIN + 2 * THE_REST_WITHIN)

    def _ask_to_end(self) -> None:
        # Closing its input isn't enough by itself: Claude Code then waits for what it left running.
        if WINDOWS:  # which can't ask
            if self._close_input():
                with contextlib.suppress(subprocess.TimeoutExpired):
                    self._process.wait(THE_REST_WITHIN)
            self._family.end(set())
        else:
            self._process.terminate()

    def _close_input(self) -> bool:
        """Not in the middle of a line, as closing it passes on what was written so far. So it can't be
        closed while the program leaves a long line unread, and that only ends with the program."""
        if not self._write_lock.acquire(timeout=THE_REST_WITHIN):
            return False
        try:
            with contextlib.suppress(OSError, ValueError):
                if self._process.stdin:
                    self._process.stdin.close()
        finally:
            self._write_lock.release()
        return True

    def _read(self, stream, tell: Callable[[str], None]) -> None:
        with contextlib.suppress(OSError, ValueError), stream:
            for line in stream:
                tell(line.decode("utf-8", errors="replace").rstrip("\r\n"))

    def _wait(self) -> None:
        code = self._process.wait()
        # First what it left behind, as that can hold on to its output.
        self._family.end(self._known)
        for reader in self._readers:
            reader.join(THE_REST_WITHIN)
        self._close_input()
        _running.discard(self)
        self._gone.set()
        self._ended(code)


_running: set[Program] = set()
_leaving: collections.deque[threading.Thread] = collections.deque(maxlen=500)  # what `_ae_ends` waits for


def _note_threads() -> None:
    """Before they're told to end, as Python forgets them a moment too soon."""
    _leaving.extend(thread for thread in threading.enumerate() if thread is not threading.main_thread())


def stop_all() -> None:
    _note_threads()
    threads = [threading.Thread(target=one.stop) for one in list(_running)]
    for thread in threads:
        with contextlib.suppress(RuntimeError):  # too late for a thread
            thread.start()
            continue
        thread.run()
    for thread in threads:
        with contextlib.suppress(RuntimeError):
            thread.join()


@atexit.register
def _ae_ends() -> None:
    """Agents don't outlive the program that listens to them."""
    stop_all()
    if READS_LATE:
        # First those that have ended for Python, and of these the last ones. The number of one that's
        # long gone can be another thread's by now, and waiting for that would leave no time for the rest.
        _until_gone(sorted(dict.fromkeys(reversed(_leaving)), key=lambda thread: thread.is_alive()))


def call(command: Sequence[str], env: Mapping[str, str] | None = None) -> int:
    """Run it in our own terminal until it's done. On Windows, whatever it starts doesn't outlive us either: if that
    isn't sure, it's an `OSError` and nothing has run."""
    if not WINDOWS:
        return subprocess.call(list(command), env=env)
    process = subprocess.Popen(list(command), env=env, creationflags=HELD)
    family = Family(process, "", surely=True)
    try:
        return process.wait()
    finally:
        family.end(set())


def end_leftovers() -> None:
    """End what an agent left running when its own ae was killed. On Windows that has ended by itself.

    It's found by the mark in its environment, which has the number of the ae that started it. macOS
    doesn't show that for its own programs, such as `tail`, so those are missed unless they share a
    group with one that's found.
    """
    if WINDOWS:
        return
    rows, ours = _everything(), {os.getpid(), os.getppid(), 0, 1}
    marked = {pid: int(found[1]) for pid, *_, line in rows if (found := OF_AE.search(line))}
    left = {pid for pid, ae in marked.items() if not _is_there(ae)}
    groups = {group for pid, _, group, _, _ in rows if pid in left} - {os.getpgrp()}
    left |= {pid for pid, _, group, _, _ in rows if group in groups and pid not in marked}
    for pid in left - ours:
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGKILL)


if WINDOWS:
    import ctypes
    from ctypes import wintypes

    class Family:
        """A job: Windows keeps what a program starts in it, and ends all of it together.

        It also does when ae itself is ended, as nothing else keeps the job open. If Windows refuses the job, the
        program goes on without one, unless it has to be kept together `surely`.
        """

        def __init__(self, process: subprocess.Popen, mark: str, surely: bool = False) -> None:
            self._process = process
            self._kernel = kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.CreateJobObjectW.restype = wintypes.HANDLE
            kernel.CreateJobObjectW.argtypes = (ctypes.c_void_p, wintypes.LPCWSTR)
            kernel.SetInformationJobObject.argtypes = (
                wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD
            )
            kernel.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
            kernel.TerminateJobObject.argtypes = (wintypes.HANDLE, wintypes.UINT)
            kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
            self._lock = threading.Lock()
            self._job = kernel.CreateJobObjectW(None, None)
            handle = wintypes.HANDLE(int(process._handle))
            if not self._is_kept(handle):
                self._close()  # `end` goes by the parents then
                if surely:
                    process.kill()  # it's still waiting, so it did nothing yet
                    process.wait()
                    raise OSError("Windows wouldn't make sure that it ends together with this program.")
            # It has waited until now, or what it starts first could be outside the job.
            resume = ctypes.WinDLL("ntdll").NtResumeProcess
            resume.argtypes = (wintypes.HANDLE,)
            if resume(handle):
                process.kill()
                raise OSError("Windows didn't let it go on.")

        def _is_kept(self, handle: wintypes.HANDLE) -> bool:
            limits = _Limits()
            limits.basic.flags = 0x2000  # end everything in it when it's closed
            return bool(
                self._job
                and self._kernel.SetInformationJobObject(self._job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
                and self._kernel.AssignProcessToJobObject(self._job, handle)
            )

        def watch(self, on: bool) -> None:
            """Windows does that itself."""

        def members(self) -> set[int]:
            return set()

        def end(self, known: set[int]) -> None:
            with self._lock:
                if self._job:
                    self._kernel.TerminateJobObject(self._job, 1)
                    self._close()
                    return
            if self._process.poll() is None:
                stop = ["taskkill", "/T", "/F", "/PID", str(self._process.pid)]
                with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                    subprocess.run(
                        stop, capture_output=True, timeout=ENDS_WITHIN,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )

        def _close(self) -> None:
            if self._job:
                self._kernel.CloseHandle(self._job)
            self._job = None

    def _until_gone(threads: Sequence[threading.Thread]) -> None:
        """Until Windows has ended them, which is after Python has. One that goes on isn't waited for long."""
        kernel = ctypes.WinDLL("kernel32")
        kernel.OpenThread.restype = wintypes.HANDLE
        kernel.OpenThread.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        kernel.GetProcessIdOfThread.argtypes = kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        until = time.monotonic() + LEAVE_WITHIN
        for thread in threads:
            # To wait for it, and to ask whose it is: once it's gone, another program can get its number.
            handle = kernel.OpenThread(0x100800, False, thread.native_id or 0)
            if not handle:
                continue
            if kernel.GetProcessIdOfThread(handle) == os.getpid():
                kernel.WaitForSingleObject(handle, max(0, int(1000 * (until - time.monotonic()))))
            kernel.CloseHandle(handle)

    class _Basic(ctypes.Structure):
        _fields_ = [
            ("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64), ("flags", wintypes.DWORD),
            ("smallest", ctypes.c_size_t), ("largest", ctypes.c_size_t), ("processes", wintypes.DWORD),
            ("affinity", ctypes.c_size_t), ("priority", wintypes.DWORD), ("scheduling", wintypes.DWORD),
        ]

    class _Limits(ctypes.Structure):
        _fields_ = [
            ("basic", _Basic), ("io", ctypes.c_uint64 * 6), ("process_memory", ctypes.c_size_t),
            ("job_memory", ctypes.c_size_t), ("process_peak", ctypes.c_size_t), ("job_peak", ctypes.c_size_t),
        ]

else:

    class Family:
        """What a program started. On a Mac nothing keeps that together, so there are three ways
        to tell: by its parent, by its group, and by a mark in its environment.

        Claude Code gives each command a group of its own. A program that a command left behind
        is still in that, but has lost its parent. macOS doesn't show the environment of its own
        programs, such as `tail`. So while commands run, `watch` notes their groups.
        """

        def __init__(self, process: subprocess.Popen, mark: str) -> None:
            self._pid = process.pid
            self._mark = f"{MARK}={mark}"
            self._groups: dict[int, float] = {process.pid: time.monotonic()}  # -> when it was seen
            self._on = threading.Event()
            self._over = False
            self._watcher: threading.Thread | None = None

        def watch(self, on: bool) -> None:
            if not on:
                self._on.clear()
                return
            # Its number can go to another program once a group is empty.
            for group in list(self._groups):  # a list, as `_look` adds to them meanwhile
                if not _has_members(group):
                    self._groups.pop(group, None)
            self._on.set()
            if self._watcher is None:
                self._watcher = threading.Thread(target=self._look, daemon=True)
                self._watcher.start()

        def _look(self) -> None:
            while not self._over:
                if not self._on.wait(1):
                    continue
                for pid in _children(self._pid):
                    with contextlib.suppress(OSError):  # it has just ended
                        self._groups.setdefault(os.getpgid(pid), time.monotonic())
                time.sleep(LOOKS_EVERY)

        def members(self) -> set[int]:
            """Everything but the program itself."""
            rows = _everything()
            old = {pid: age for pid, _, _, age, _ in rows}
            now = time.monotonic()
            # A group whose first program is younger than when it was noted is someone else's.
            groups = {
                group for group, seen in list(self._groups.items())
                if group not in old or old[group] + 2 >= now - seen
            }
            groups.discard(os.getpgrp())
            found: set[int] = {self._pid}
            while True:
                more = {
                    pid for pid, parent, group, _, line in rows
                    if pid not in found and (parent in found or group in groups or self._mark in line)
                }
                if not more:
                    break
                found |= more
                groups |= {group for pid, _, group, _, _ in rows if pid in more and group != os.getpgrp()}
            return found - {self._pid, os.getpid(), 0, 1}

        def end(self, known: set[int]) -> None:
            """Ask first, then end what's left. What's known may have lost its parent by now."""
            self._over = True
            self._on.set()
            for sign in (signal.SIGTERM, signal.SIGKILL):
                until = time.monotonic() + THE_REST_WITHIN
                asked: set[int] = set()
                while True:
                    left = self.members() | {pid for pid in known if _is_there(pid)}
                    if not left:
                        return
                    for pid in left - asked:
                        with contextlib.suppress(OSError):
                            os.kill(pid, sign)
                    asked |= left
                    if time.monotonic() > until:
                        break
                    time.sleep(LOOKS_EVERY)

    def _everything() -> list[tuple[int, int, int, float, str]]:
        """Each program's number, its parent's, its group, its age, and its command with what's in
        its environment, where macOS shows that."""
        shows = ["-Eww", "-axo"] if sys.platform == "darwin" else ["axeww", "-o"]
        # By its full path, as without it nothing that's left would be found, whatever the PATH is.
        ask = ["/bin/ps", *shows, "pid=,ppid=,pgid=,etime=,command="]
        try:
            done = subprocess.run(ask, capture_output=True, timeout=ENDS_WITHIN)
        except (OSError, subprocess.TimeoutExpired):
            return []
        rows = []
        for line in done.stdout.decode("utf-8", errors="replace").splitlines():
            parts = line.split(None, 4)
            if len(parts) >= 4 and all(part.isdigit() for part in parts[:3]):
                pid, parent, group = map(int, parts[:3])
                rows.append((pid, parent, group, _seconds(parts[3]), "".join(parts[4:])))
        return rows

    def _seconds(age: str) -> float:
        """From 1-02:03:04, where the days and hours can be missing."""
        days, _, rest = age.rpartition("-")
        total = 0
        for part in rest.split(":"):
            total = total * 60 + int(part)
        return total + 86400 * int(days or 0)

    def _has_members(group: int) -> bool:
        try:
            os.killpg(group, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        return True

    def _is_there(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except OSError:
            return False
        return True

    def _children(pid: int) -> list[int]:
        """Without starting a program, as this is asked many times a second."""
        import ctypes

        try:
            ask = ctypes.CDLL(None).proc_listchildpids
        except AttributeError:  # not a Mac
            return []
        room = (ctypes.c_int * 1024)()
        count = ask(pid, room, ctypes.sizeof(room))
        return [child for child in room[: max(count, 0)] if child > 0]
