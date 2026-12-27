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
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from ae import settings
from ae.errors import AeError
from ae.sessions.program import WINDOWS, Program

MAC = sys.platform == "darwin"
HOUR = 60 * 60
KEPT = 30_000  # letters of what it said, from the end, where the reason is
LOOKS_EVERY = 0.2
SANDBOX = "/usr/bin/sandbox-exec"

# In the owner's home folder: sign-ins and keys, and what browsers, shells and AI tools remember. A
# browser keeps the key of ae's page too.
SIGN_INS = (
    ".ssh", ".gnupg", ".netrc", "_netrc", ".git-credentials", ".config/git/credentials", ".config/gh",
    ".config/glab-cli", ".aws", ".azure", ".config/gcloud", ".kube", ".docker", ".terraform.d", ".vault-token",
    "Library/Keychains", "Library/Cookies", ".npmrc", ".yarnrc.yml", ".pypirc", ".codex", ".claude", ".claude.json",
    *(f"Library/Application Support/{name}" for name in (
        "Google", "Chromium", "Firefox", "Microsoft Edge", "BraveSoftware", "Arc", "Vivaldi", "com.operasoftware.Opera",
        "Claude", "Code", "1Password")),
    "Library/Safari", "Library/WebKit", "Library/HTTPStorages", "Library/Containers", "Library/Group Containers",
    ".zsh_history", ".zsh_sessions", ".bash_history", ".bash_sessions", ".python_history", ".node_repl_history",
)
# Not `.env.example`, which is there to be read.
ENV_FILES = r"/\.[eE][nN][vV]([rR][cC]|\.(local|dev|development|test|staging|prod|production)|\.[^/]*\.local)?$"
# A variable that has one, by its name or by a password in an address. A proxy's is needed to get out.
KEY_NAME = re.compile(
    r"(^|_)(TOKEN|KEY|KEY_ID|SECRET|PAT|AUTH|CREDENTIALS?)$|(PASSWORD|PASSWD|PASSPHRASE|PASS|APIKEY)$", re.IGNORECASE)
WITH_PASSWORD = re.compile(r"://[^/\s:@]*:[^/\s@]+@")

NOT_SIGNED_IN = {
    # `gh` takes the first over what it kept in the system's own store.
    "GH_TOKEN": "none", "GITHUB_TOKEN": "", "GH_ENTERPRISE_TOKEN": "none", "GITHUB_ENTERPRISE_TOKEN": "",
    "SSH_AUTH_SOCK": "", "GIT_ASKPASS": "", "SSH_ASKPASS": "", "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never",
    "GIT_SSH_COMMAND": "ssh -F none -o BatchMode=yes -o IdentityAgent=none -o IdentityFile=none",
    # Or an `ae` in there would use the owner's. Empty counts as not set.
    "AE_CONFIG_DIR": "", "AE_DATA_DIR": "",
}
GIT_SETTINGS = {
    "credential.helper": "",  # which forgets all that were named before
    "core.askPass": "", "commit.gpgSign": "false", "tag.gpgSign": "false",
}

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

    def __init__(self) -> None:
        super().__init__("ae stopped before that was done.")


@dataclass(frozen=True)
class Ran:
    code: int | None  # None if it was ended, as it took too long
    said: str  # the end of it
    seconds: float
    why: str  # it failed, or empty

    @property
    def passed(self) -> bool:
        return not self.why


def not_held() -> str:
    """What nothing keeps these commands from on this system. For the owner to read, or empty."""
    if MAC:
        return ""
    return (
        f"On {'Windows' if WINDOWS else 'this system'} ae has nothing that holds what the checks run. They don't get "
        "your sign-ins from ae, but a test that an agent wrote can do whatever you can."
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
    said, over, codes = _End(), threading.Event(), []

    def ended(code: int) -> None:
        codes.append(code)
        over.set()

    began = time.monotonic()
    one = Program(
        _held_in(command, folder, cache, temporary, network), folder, "checks", said.add, ended,
        env=_environment(cache, temporary, network), spoken_to=False,
    )
    one.watch(True)
    late = False
    while not over.wait(LOOKS_EVERY):
        late = time.monotonic() - began > within
        if late or stop.is_set():
            one.stop()
            break
    if stop.is_set():
        raise Stopped
    took = time.monotonic() - began
    if late:
        return Ran(None, said.text(), took, f"It took longer than {within / 60:g} minutes, so ae ended it.")
    return Ran(codes[0], said.text(), took, f"It ended with {codes[0]}." if codes[0] else "")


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


def _held_in(command: str, folder: Path, cache: Path, temporary: Path, network: bool) -> list[str] | str:
    if WINDOWS:
        return f'cmd.exe /d /s /c "{command}"'
    shell = ["/bin/sh", "-c", command]
    return [SANDBOX, "-p", _profile(folder, cache, temporary, network), *shell] if MAC else shell


def _profile(folder: Path, cache: Path, temporary: Path, network: bool) -> str:
    """For the Mac's sandbox. Of the rules about one thing, the last counts."""
    home = Path.home()
    hides = [home / name for name in SIGN_INS] + [settings.config_dir(), settings.data_dir()]
    return "\n".join([
        SYSTEM, NETWORK if network else LAPTOP,
        f"(allow file-write* {_in(folder, cache, temporary)})",
        # With another `.git`, the git that ae runs here later would take someone else's settings. It
        # also mustn't get another place, where this no longer counts. And with a link where the cache
        # was, the next run would write wherever that leads.
        f"(deny file-write* {_in(folder / '.git')})",
        f"(deny file-write-unlink (literal {_quoted(folder)}) (literal {_quoted(cache)}))",
        f"(deny file-read* file-write* {_in(*hides, *(path.resolve() for path in hides))})",
        f"(deny file-read* file-write-unlink (regex #\"{ENV_FILES}\"))",  # nor by another name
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


def _environment(cache: Path, temporary: Path, network: bool) -> dict[str, str]:
    place = str(temporary)
    without = {
        name: "" for name, value in os.environ.items()
        if _is_a_key(name, value) or (not network and name.lower().endswith("_proxy"))  # one here is a way out
    }
    offline = {} if network else {"UV_OFFLINE": "1", "npm_config_offline": "true"}
    return {
        **without, **NOT_SIGNED_IN, **_git_settings(), **offline,
        "ZDOTDIR": place, "BASH_ENV": "", "ENV": "",  # the owner's own could set a sign-in again
        "TMPDIR": place, "TMP": place, "TEMP": place,
        "UV_CACHE_DIR": str(cache / "uv"), "PIP_CACHE_DIR": str(cache / "pip"),
        "npm_config_cache": str(cache / "npm"), "XDG_CACHE_HOME": str(cache / "cache"),
    }


def _is_a_key(name: str, value: str) -> bool:
    if name.startswith("GIT_CONFIG_") or name.lower().endswith("_proxy"):
        return False
    return bool(KEY_NAME.search(name) or WITH_PASSWORD.search(value))


def _git_settings() -> dict[str, str]:
    """After those that are there already. git counts them, so one with a sign-in is replaced."""
    count = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    kept = [
        tuple(os.environ.get(f"GIT_CONFIG_{what}_{number}", "") for what in ("KEY", "VALUE")) for number in range(count)
    ]
    kept = [("ae.nothing", "") if _has_sign_in(*one) else one for one in kept]
    return {"GIT_CONFIG_PARAMETERS": "", **_numbered([*kept, *GIT_SETTINGS.items()])}


def _has_sign_in(name: str, value: str) -> bool:
    return name.lower().endswith(".extraheader") or bool(WITH_PASSWORD.search(name) or WITH_PASSWORD.search(value))


def _numbered(pairs: Iterable[tuple[str, str]]) -> dict[str, str]:
    pairs = list(pairs)
    told = {"GIT_CONFIG_COUNT": str(len(pairs))}
    for number, (name, value) in enumerate(pairs):
        told.update({f"GIT_CONFIG_KEY_{number}": name, f"GIT_CONFIG_VALUE_{number}": value})
    return told
