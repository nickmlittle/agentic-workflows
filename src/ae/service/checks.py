"""Runs a project's own commands for ae: what checks the work, and what gets a worktree ready for it.

An agent wrote part of what runs here, such as a test, so it could do whatever the owner can. On a Mac
its own sandbox holds it. It writes only in its worktree, and gets no further than this laptop unless
the owner agreed to that. Elsewhere nothing holds it: `not_held` says so.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from ae import settings
from ae.errors import AeError
from ae.rules import secrets, worker
from ae.rules.counting import Counting
from ae.service import shut, workers
from ae.sessions.program import WINDOWS, Program

MAC = sys.platform == "darwin"
HOUR = 60 * 60
KEPT = 30_000  # letters of what it said, from the end, where the reason is
SHOWN = 2_000  # letters of that while it still runs
LOOKS_EVERY = 0.2
NAMED = 3  # files that were shut
REFUSED = re.compile(r"Operation not permitted|Permission denied|PermissionError|\bE(PERM|ACCES)\b", re.IGNORECASE)
SANDBOX = "/usr/bin/sandbox-exec"

# What a program needs of the system. Everything that isn't here is shut, such as the keychain, and
# asking another program to do something.
SYSTEM = """\
(version 1)
(deny default)
(allow process-exec*)
(allow process-fork)
(allow signal (target same-sandbox))
(allow process-info* (target same-sandbox))
(allow sysctl-read)
(deny sysctl-read (sysctl-name-prefix "kern.procargs"))
(allow ipc-posix-sem)
(allow ipc-posix-shm*)
(allow pseudo-tty)
(allow system-socket)
(allow file-read*)
(allow file-ioctl (literal "/dev/ptmx") (literal "/dev/tty") (literal "/dev/null"))
(allow file-write* (literal "/dev/null") (literal "/dev/ptmx") (literal "/dev/tty"))
(deny file-read* (regex #"^/dev/ttys[0-9]+$"))
(allow file-read* file-write* file-ioctl
  (require-all (regex #"^/dev/ttys[0-9]+$") (extension "com.apple.sandbox.pty")))
(allow mach-lookup
  (global-name "com.apple.system.opendirectoryd.libinfo")
  (global-name "com.apple.system.opendirectoryd.membership")
  (global-name "com.apple.system.logger")
  (global-name "com.apple.logd")
  (global-name "com.apple.system.notification_center")
  (global-name "com.apple.bsd.dirhelper")
  (global-name "com.apple.PowerManagement.control"))
"""
# Any program's on this laptop: the sandbox can't tell whose server it is.
LAPTOP = """\
(allow network-bind (local ip "localhost:*"))
(allow network-inbound (local ip "localhost:*"))
(allow network-outbound (remote ip "localhost:*"))
"""
NETWORK = """\
(allow network-bind (local ip))
(allow network-inbound (local ip))
(allow network-outbound (remote ip))
(allow network-outbound (literal "/private/var/run/mDNSResponder"))
(allow mach-lookup
  (global-name "com.apple.SystemConfiguration.configd")
  (global-name "com.apple.SystemConfiguration.DNSConfiguration")
  (global-name "com.apple.dnssd.service")
  (global-name "com.apple.networkd")
  (global-name "com.apple.trustd")
  (global-name "com.apple.trustd.agent"))
"""


class Stopped(AeError):
    """ae itself was told to stop. It says nothing about the work."""

    def __init__(self, why: str = "ae stopped before that was done.") -> None:
        super().__init__(why)


@dataclass(frozen=True)
class Ran:
    code: int | None  # None if it was ended, as it took too long
    said: str  # the end of it
    seconds: float
    why: str  # it failed, or empty
    tests: tuple[int, ...] = ()  # how many it had, for each tool that ran some. Empty if that isn't known

    @property
    def passed(self) -> bool:
        return not self.why


def not_held() -> str:
    """What nothing keeps these commands from on this system. For the owner to read, or empty."""
    if MAC:
        return ""
    return (
        f"On {'Windows' if WINDOWS else 'this system'} ae has nothing that holds what the checks run. They don't get "
        "your sign-ins from ae, but a test that an agent wrote can do whatever you can. It can also read files with secrets."
    )


def run(
    command: str,
    folder: Path,
    cache: Path,
    network: bool = False,
    within: float = HOUR,
    stop: threading.Event | None = None,
) -> Ran:
    """Run it in this worktree, to its end, and end all that it left running.

    `cache` is where uv, npm and the like keep what they fetch, instead of in the owner's own, which
    everything else on the laptop uses too. Without `network`, they have to do with that.
    """
    if not command.strip():
        raise AeError("There's no command to run.")
    stop = stop or threading.Event()
    if stop.is_set():
        raise Stopped
    temporary = Path(tempfile.mkdtemp(prefix="ae-checks-")).resolve()
    try:
        # Whoever could write there may have put a link in its place, and this opens what that leads to.
        if cache.is_symlink():
            raise AeError(f"{cache} leads elsewhere, so nothing is run with it.", "Look at who made it, and delete it.")
        cache.mkdir(parents=True, exist_ok=True)
        return _run(command, folder.resolve(), cache.resolve(), temporary, network, within, stop)
    finally:
        shutil.rmtree(temporary, ignore_errors=True)


def _run(
    command: str, folder: Path, cache: Path, temporary: Path, network: bool, within: float, stop: threading.Event
) -> Ran:
    said, counting, over, codes = _End(), Counting(), threading.Event(), []

    def heard(line: str) -> None:
        said.add(line)
        counting.hear(line)

    def ended(code: int) -> None:
        codes.append(code)
        over.set()

    closed = shut.around(folder) if MAC else []
    began = time.monotonic()
    one = Program(
        _held_in(command, folder, cache, temporary, network, closed), folder, "checks", heard, ended,
        env=_environment(cache, temporary, network), spoken_to=False,
    )
    one.watch(True)
    late = False
    with _lock:
        _running[folder] = (command, began, said, counting)
    try:
        while not over.wait(LOOKS_EVERY):
            late = time.monotonic() - began > within
            if late or stop.is_set():
                one.stop()
                break
    finally:
        with _lock:
            _running.pop(folder, None)
    if stop.is_set():
        raise Stopped
    took = time.monotonic() - began
    if late:
        return Ran(None, said.text(), took, f"It took longer than {within / 60:g} minutes, so ae ended it.")
    why = f"It ended with {codes[0]}. {_why_shut(said.text(), folder, closed)}".strip() if codes[0] else ""
    return Ran(codes[0], said.text(), took, why, counting.had())


def _why_shut(said: str, folder: Path, closed: Sequence[Path]) -> str:
    """Which of the files that ae shut can be why it failed: those it names, or else those in there if it was refused
    something."""
    refused = REFUSED.search(said)
    closed = dict.fromkeys([*closed, *(shut.by_name(folder) if refused else ())])
    names = [one.name for one in closed if re.search(rf"(?<![\w.-]){re.escape(one.name)}(?![\w-])", said)]
    if not names and refused:
        names = [one.relative_to(folder).as_posix() for one in closed if folder in one.parents]
    names = list(dict.fromkeys(names))
    if not names:
        return ""
    more = f" and {len(names) - NAMED} more" if len(names) > NAMED else ""
    its = "its name says that it" if len(names) == 1 else "their names say that they"
    return (f"That can be because ae keeps {', '.join(names[:NAMED])}{more} shut here, as {its} may hold a secret. One "
            "that holds none can be used once it's committed. An `.env` file stays shut.")


@dataclass(frozen=True)
class Now:
    """A command that's running."""

    command: str
    seconds: float  # so far
    said: str  # the end of it. The project's own tests wrote it, so it can say anything
    counting: Counting = field(default_factory=Counting)  # how far they are


def running(folder: Path) -> Now | None:
    """What runs in this worktree right now. It's never kept, so nothing seems to run after ae was killed."""
    with _lock:
        now = _running.get(folder.resolve())
    if not now:
        return None
    command, began, said, counting = now
    return Now(command, time.monotonic() - began, said.text()[-SHOWN:], counting)


class _End:
    """The last of what's said, however much that is."""

    def __init__(self) -> None:
        self._lines: deque[str] = deque()
        self._size = 0
        self._lock = threading.Lock()

    def add(self, line: str) -> None:
        with self._lock:
            self._lines.append(line[-KEPT:])
            self._size += len(self._lines[-1]) + 1
            while self._size - len(self._lines[0]) > KEPT:
                self._size -= len(self._lines.popleft()) + 1

    def text(self) -> str:
        with self._lock:
            return "\n".join(self._lines)[-KEPT:]


_running: dict[Path, tuple[str, float, _End, Counting]] = {}  # by the worktree
_lock = threading.Lock()


def _held_in(
    command: str, folder: Path, cache: Path, temporary: Path, network: bool, closed: Sequence[Path] = ()
) -> list[str] | str:
    if WINDOWS:
        return f'cmd.exe /d /s /c "{command}"'
    shell = ["/bin/sh", "-c", command]
    return [SANDBOX, "-p", _profile(folder, cache, temporary, network, closed), *shell] if MAC else shell


def _profile(folder: Path, cache: Path, temporary: Path, network: bool, closed: Sequence[Path] = ()) -> str:
    """For the Mac's sandbox. Of the rules about one thing, the last counts. `closed` are files that may hold secrets."""
    home = Path.home()
    hides = [home / name for name in (*worker.SIGN_INS, *worker.REMEMBERS)] + [settings.config_dir(), settings.data_dir()]
    # And the folders that a shut file is in, as only its place is shut.
    stays = dict.fromkeys(parent for file in closed for parent in file.parents if folder in parent.parents)
    return "\n".join([
        SYSTEM, NETWORK if network else LAPTOP,
        f"(allow file-write* {_in(folder, cache, temporary)})",
        # With another `.git`, the git that ae runs here later would take someone else's settings. It
        # also mustn't get another place, where this no longer counts. And with a link where the cache
        # was, the next run would write wherever that leads.
        f"(deny file-write* {_in(folder / '.git')})",
        f"(deny file-write-unlink {' '.join(f'(literal {_quoted(one)})' for one in (folder, cache, *stays))})",
        f"(deny file-read* file-write* {_in(*hides, *(path.resolve() for path in hides))})",
        # Nor by another name. One rule each, as it can't read a very long one. In the project `closed` has the others,
        # without what git has.
        *(f"(deny file-read* file-write-unlink {_named(name)})" for name in secrets.ENV_FILES),
        "(deny file-read* file-write-unlink (require-all "
        f"{' '.join(f'(require-not {_in(one)})' for one in (folder, shut.main_of(folder)) if one)} {_named('.env.*')} {' '.join(f'(require-not {_named(one)})' for one in (f'.env*{end}' for end in secrets.EXAMPLES))}))",
        *(f"(deny file-read* file-write-unlink {_in(file)})" for file in closed),
        # Tests make such files, and talk to their own programs through one.
        f"(allow file-read* file-write-unlink {_in(temporary)})",
        f"(allow network-bind (local unix-socket {_in(temporary)}))",
        f"(allow network-outbound (remote unix-socket {_in(temporary)}))",
    ])


def _in(*places: Path) -> str:
    return " ".join(f"(subpath {_quoted(place)})" for place in dict.fromkeys(places))


def _quoted(place: Path) -> str:
    text = str(place).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def _named(pattern: str) -> str:
    """Files with this name, for the Mac's sandbox. Its disk takes `.ENV` for the same file."""
    def one(letter: str) -> str:
        return "[^/]*" if letter == "*" else f"[{letter}{letter.upper()}]" if letter.isalpha() else f"[{letter}]"

    return f"(regex #\"/{''.join(map(one, pattern))}$\")"


def _environment(cache: Path, temporary: Path, network: bool) -> dict[str, str]:
    """A builder's, so that both find the same things and neither is signed in."""
    without = {
        name: "" for name, value in os.environ.items() if worker.is_kept_back(name, value, network)
    }
    told = workers._environment(temporary, network, cache)
    told.pop("UV_NO_SYNC", None)  # what main brought in is in the cache, but not in the worktree yet
    # An `ae` in there would use the owner's. Empty counts as not set.
    return {**without, **told, "AE_CONFIG_DIR": "", "AE_DATA_DIR": ""}
