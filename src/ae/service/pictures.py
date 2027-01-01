"""A project's app on a practice copy of the owner's data, which ae runs itself, outside any worker: for the pictures of a
walkthrough, and for the owner to try at a flow's Your check. See docs/agents-see-screens.md.

With Docker, a picture is taken in the shut container of `ae.service.looking`. On a Mac without it, the app and a headless
browser run on the laptop itself, each held by a sandbox of the Mac's, on a practice copy of the owner's data. That's
less tight than the container, and the owner accepted it only where there's no Docker. Elsewhere there's no picture.

The copy that's tried at Your check is started the same way and stays up: see `serve`. The owner opens it in their own
browser, which nothing holds.
"""

from __future__ import annotations

import base64
import binascii
import ctypes
import json
import os
import re
import select
import shlex
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import uuid
from contextlib import AbstractContextManager, closing, contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping, Sequence
from urllib.parse import urlsplit

from ae import process, settings, worktrees
from ae.errors import AeError
from ae.rules import secrets, worker
from ae.service import app_of, checks, looking, reading, shut
from ae.service.store import Store

WIDE, HIGH, SCALE = 390, 844, 3  # a phone's size in points, and its pixels to a point
RUNS = "walk-runs"  # in ae's data folder
STARTS_WITHIN = 60.0  # seconds, for the app to listen
TAKES_WITHIN = 5 * 60.0  # seconds, for all of one take
ANSWERS_WITHIN = 30.0  # seconds, for one thing that's asked of the browser
CLICKS_WITHIN = 10.0  # seconds, for what's to be clicked to be there
LOOKS_AGAIN = 2.0  # seconds, between two looks at a practice copy that's up
# What a program needs to read of the system, besides its own folders. All else is shut.
SYSTEM_READS = ("/System", "/usr", "/bin", "/sbin", "/Library/Developer/CommandLineTools", "/private/var/db",
                "/private/var/select", "/dev")
FLAGS = ("--headless", "--remote-debugging-pipe", "--single-process", "--no-sandbox", "--disable-breakpad",
         "--disable-crash-reporter", "--no-first-run", "--hide-scrollbars")
PLAYWRIGHT = "Library/Caches/ms-playwright"

NOWHERE = "ae takes no pictures here: it takes a walkthrough's on a Mac only."
NO_BROWSER = ("ae needs chrome-headless-shell to take pictures without Docker. Install it once: "
              "`playwright install --only-shell chromium`")
NO_APP = ("This project's app isn't set up for pictures. Give the command that starts its page, where that answers and "
          "the files it needs, in the project's settings.")
NO_LISTEN = ("Say in the project's settings how its app takes the address and port, such as "
             "--host {address} --port {port}.")
BEYOND = ("The app listens beyond this Mac, on %s, so ae stopped it. Others on your network could have reached it. Its "
          "command has to make it listen on 127.0.0.1 only.")
STOPPED = "The pictures were stopped before they were done."
UNSURE = ("ae couldn't be sure that all the app started is stopped. Stop ae and start it again, which stops what's "
          "left.")
DIDNT_START = "The app didn't start: nothing answered at its address."
NEVER_HAD_DATA = ("The app didn't start without your data: nothing answered at its address. It's first started without "
                  "it, to see what it listens on, so its command has to start it with made-up data then.")
NO_FOLDER = "This project has no folder with its app in it."
NOT_FOR_YOU = "ae starts a practice copy for you only on a Mac without Docker."
NOT_SET_UP = ("This project's app isn't set up for a practice copy. Give the command that starts its page, where that "
              "answers and the files it needs, in the project's settings.")
TOOK_TOO_LONG = "Starting the practice copy took too long, so ae stopped it."
ENDED = "The app stopped by itself."

SQLITE = b"SQLite format 3\0"
BESIDE = ("-wal", "-shm", "-journal")  # what SQLite keeps beside a database
COPIES_WITHIN = 60.0  # seconds, for one database


# The takes of a flow's walkthrough.


class Takes:
    """Takes the pictures that are wanted, each in a thread of its own. What's wanted, and what came of it, is on
    record: see `Store.wanted_shoots`."""

    def __init__(self, store: Store, wake: Callable[[], None]) -> None:
        self._store, self._wake = store, wake
        self._lock = threading.RLock()
        self._going: dict[str, tuple[threading.Thread, threading.Event]] = {}  # by the take's id
        self._swept = self._closing = False

    def look(self) -> None:
        """Begin those that are wanted, and stop those that their flow has left behind."""
        with self._lock:
            if self._closing:
                return
            self.sweep_once()
            for shoot, (_, stop) in list(self._going.items()):
                if not self._store.shoot_wanted(shoot):
                    stop.set()
            for one in self._store.wanted_shoots():
                if one["id"] in self._going or not (made := self._store.begin_shoot(one["id"])):
                    continue
                stop = threading.Event()
                thread = threading.Thread(target=self._run, args=(made, stop), daemon=True)
                self._going[one["id"]] = thread, stop
                thread.start()

    def going(self) -> list[threading.Thread]:
        with self._lock:
            return [thread for thread, _ in self._going.values()]

    def stop_all(self) -> None:
        with self._lock:
            for _, stop in self._going.values():
                stop.set()

    def closing(self) -> None:
        with self._lock:
            self._closing = True
        self.stop_all()

    def join(self) -> None:
        for thread in self.going():
            thread.join()

    def sweep_once(self) -> None:
        """What was going as ae was killed, also practice copies. Once, before anything of this one is going."""
        with self._lock:
            if not self._swept:
                self._swept = True
                self._store.lose_shoots()
                if sys.platform == "darwin":
                    sweep(settings.data_dir())

    def _run(self, made: Mapping[str, Any], stop: threading.Event) -> None:
        state, why, shots = "failed", "", None
        try:
            taken = take(self._app(made["conversation"]), made["shots"], settings.data_dir(), stop=stop)
            shots = [{**screen, "picture": _kept(f"walk-{made['flow']}", screen, shot.picture), "why": shot.why}
                     for screen, shot in zip(made["shots"], taken)]
            state = "done"
        except Exception as error:
            if not isinstance(error, (AeError, OSError)):
                traceback.print_exc()
            why = f"{error} {getattr(error, 'next_step', '') or ''}".strip()
        finally:
            if stop.is_set():  # ae is ending, or the flow moved on: taken then if it's still wanted
                state, why, shots = "wanted", "", None
            try:
                self._store.end_shoot(made["id"], state, why, shots)
            except AeError:
                pass  # ae is stopping. It's taken again when it's back
            except Exception:
                traceback.print_exc()
            with self._lock:
                self._going.pop(made["id"], None)
            self._wake()

    def _app(self, conversation: str) -> App:
        """The app of the chat's project, as the owner set it up."""
        here, main = app_of.app(self._store, self._store.project_of(conversation))
        if not (here.page_command and here.page_address and here.page_files):
            raise AeError(NO_APP)
        if not main or not main.is_dir():
            raise AeError(NO_FOLDER)
        return _app_of(here, main)


def _app_of(here: settings.ProjectSettings, main: Path) -> App:
    return App(main, here.page_command, here.page_address, looking.declared(here.page_files),
               looking.declared(here.page_data), here.page_listen, looking.project_image(main.name, here.page_setup))


def _kept(task: str, screen: Mapping[str, Any], picture: bytes) -> str:
    """Keep a picture with ae's own data, and give the name that the page asks for it by. Empty for none."""
    if not picture:
        return ""
    looking.record(settings.data_dir(), task,
                   {"width": WIDE, "height": HIGH, "path": screen["path"], "by": "ae", "why": ""}, picture)
    return looking.records(settings.data_dir(), task)[-1]["picture"]


# The copies that are up for the owner to try at Your check.


class Practice:
    """Keeps a practice copy up for each flow that's at Your check with something to try, and stops it once that step is
    left. What's up, or why not, is on record with the flow: see `Store.wanted_copies`."""

    def __init__(
        self, store: Store, git_of: Callable[[Path], AbstractContextManager[None]], wake: Callable[[], None],
        first: Callable[[], None] = lambda: None,
    ) -> None:
        """`git_of` keeps others from changing a repo meanwhile. `first` is done before anything is started."""
        self._store, self._git_of, self._wake, self._first = store, git_of, wake, first
        self._lock = threading.RLock()
        self._going: dict[str, tuple[threading.Thread, threading.Event, list[str]]] = {}  # by the flow, with what it's of
        self._lost = self._closing = False

    def look(self) -> None:
        """Begin those that are wanted, and stop those that aren't any more."""
        with self._lock:
            if self._closing:
                return
            if not self._lost:  # what's on record of one that went as ae was ended
                self._lost = True
                self._first()
                self._store.lose_copies()
            wanted = {one["flow"]: one for one in self._store.wanted_copies()}
            for flow, (_, stop, of) in self._going.items():
                if flow not in wanted or wanted[flow]["of"] != of:
                    stop.set()
            for flow, one in wanted.items():
                if flow not in self._going and not one["failed"]:  # one that failed waits for the owner's Try again
                    stop = threading.Event()
                    thread = threading.Thread(target=self._run, args=(one, stop), daemon=True)
                    self._going[flow] = thread, stop, one["of"]
                    thread.start()

    def going(self) -> list[threading.Thread]:
        with self._lock:
            return [thread for thread, _, _ in self._going.values()]

    def closing(self) -> None:
        with self._lock:
            self._closing = True
            for _, stop, _ in self._going.values():
                stop.set()

    def join(self) -> None:
        for thread in self.going():
            thread.join()

    def _run(self, wanted: Mapping[str, Any], stop: threading.Event) -> None:
        flow, of, why, how = wanted["flow"], wanted["of"], "", ""
        try:
            self._store.record_copy(flow, of, "starting")
            here, main = app_of.app(self._store, wanted["project"], wanted["repo"])
            how = _how_to_run(wanted, here, main)
            if not (here.page_command and here.page_address and here.page_files):
                raise AeError(NOT_SET_UP)
            if not main or not main.is_dir():
                raise AeError(NO_FOLDER)
            app = _app_of(here, main)
            commit = wanted["commit"]
            if not commit:  # a feature's: what its tickets were merged into, as that is now
                with self._git_of(main):
                    commit = worktrees._git(main, "rev-parse", reading._ref(main, wanted["merged"]))
            serve(app, commit, settings.data_dir(), stop,
                  lambda url: self._store.record_copy(flow, of, "up", url=url, commit=commit[:12]))
        except Exception as error:
            if not isinstance(error, (AeError, OSError)):
                traceback.print_exc()
            why = f"{error} {getattr(error, 'next_step', '') or ''}".strip()
        finally:
            try:
                if stop.is_set():
                    if why and why != STOPPED:
                        print(why, file=sys.stderr)  # such as that something may be left running
                    self._store.record_copy(flow, of)
                else:
                    self._store.record_copy(flow, of, "failed", why=why or ENDED, how=how)
            except AeError:
                pass  # ae is stopping
            except Exception:
                traceback.print_exc()
            with self._lock:
                self._going.pop(flow, None)
            self._wake()


def _how_to_run(wanted: Mapping[str, Any], here: settings.ProjectSettings, main: Path | None) -> str:
    """How the owner runs it themselves, where ae can't."""
    command = here.page_command
    with suppress(ValueError):  # an address that can't be read says no port: the command is given as it is
        if command and "{port}" in here.page_listen and (port := urlsplit(here.page_address).port):
            command = _started_by(command, here.page_listen, port)
    start = f"start it with `{command}`" if command else "start it as you usually do"
    if wanted["commit"]:
        what = f"commit {wanted['commit'][:12]} of the branch {wanted['branch']}"
    else:
        what = f"{wanted['merged'][1]}{f' in {main.name}' if main else ''}, with the merged tickets,"
    return (f"To try it yourself, check out {what} and {start}. Run like that it isn't on a copy: what you do there may "
            "change your own data.")


# The practice copy.


def practice_copy(
    main: Path, files: Sequence[str], data: Sequence[str], to: Path, real: bool, code: Path | None = None,
) -> None:
    """What the app runs on, copied from the project's main folder into the new folder `to`: what git tracks of the
    files that the project names for its page. With `real`, also what it doesn't track of those, and the data files that
    the project names, a database by SQLite's own copy. No link is followed and no secret-named file is taken.

    Without `real` there's nothing of the owner's in it, so that the app can be seen to listen as it should. With `code`, a
    checkout of another commit, what git tracks is taken from there, and only what that lacks from `main`."""
    def is_data(name: str) -> bool:
        return any(name == one or name.startswith(f"{one}/") for one in data)

    code = code or main
    tracked = set(looking._names(code, files, "--cached")) if files else set()
    plain = {name for name in tracked if looking._goes(name) and not is_data(name)}
    others: set[str] = set()
    if real:
        if files:
            never = [f"--exclude={name}/" for name in looking.NEVER_NEW]
            others = {name for name in looking._names(main, files, "--others", *never)
                      if not set(name.split("/")[:-1]) & set(looking.NEVER_NEW)}
        for one in data:
            found = _under(main, one)
            if not found:
                raise AeError(f"There's nothing that can be copied for {one}, which the project names as its data.",
                              "See the project's settings.")
            others |= found
        held = set(shut.of(sorted(others), main, shut.main_of(main)))
        others = {name for name in others - plain if name not in held and looking._goes(name)}
    databases = {name for name in others if (_head(main, name) or b"").startswith(SQLITE)}
    others -= {f"{name}{end}" for name in databases for end in BESIDE}
    room = looking._Room()
    for name in sorted(plain | others):
        if name in databases:
            _database(main, name, to / name, room)
        elif (content := looking._read(code if name in plain else main, name, room.size)) is not None:
            room.fill(len(content[0]))
            (to / name).parent.mkdir(parents=True, exist_ok=True)
            (to / name).write_bytes(content[0])
            (to / name).chmod(content[1])
    if real and (missing := [one for one in files if not (to / one).exists()]):
        raise AeError(f"There's nothing that can be copied for {', '.join(missing)}, which the project names for its "
                      "page. A file that usually holds secrets never goes, nor does a link.")


def _under(main: Path, one: str) -> set[str]:
    """The files that a named data file or folder has, by their names in the project."""
    start = main / one
    if start.is_symlink():
        return set()
    if start.is_file():
        return {one}
    return {(Path(folder) / name).relative_to(main).as_posix() for folder, _, names in os.walk(start) for name in names
            if not (Path(folder) / name).is_symlink()}


def _head(main: Path, name: str) -> bytes | None:
    """How a file begins. None for all that isn't a plain file of its own, reached by no link."""
    content = looking._read(main, name, len(SQLITE))
    return content and content[0]


def _database(main: Path, name: str, to: Path, room: looking._Room) -> None:
    """A database as it is now, also while the app has it open. The real one is only read."""
    source = main / name
    if any(Path(f"{source}{end}").is_symlink() for end in BESIDE):
        raise AeError(f"{name} has a link beside it, so it isn't copied.")
    room.fill(sum(path.stat().st_size for path in (source, Path(f"{source}-wal")) if path.exists()))
    to.parent.mkdir(parents=True, exist_ok=True)
    end = time.monotonic() + COPIES_WITHIN

    def in_time(*_: int) -> None:
        if time.monotonic() > end:
            raise sqlite3.OperationalError("it took too long")

    try:
        with closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True, timeout=5)) as real:
            with closing(sqlite3.connect(to)) as copy:
                real.backup(copy, pages=1024, progress=in_time)
                copy.execute("PRAGMA journal_mode = DELETE")  # so that it's one file
    except sqlite3.Error as error:
        raise AeError(f"{name} couldn't be copied: open the app once and try again. SQLite said: {error}.") from error


# Where there's Docker, and where there's none.


@dataclass(frozen=True)
class App:
    """A project's app, as the owner set it up."""

    main: Path  # the project's main folder
    command: str
    address: str
    files: Sequence[str]  # what it needs to start
    data: Sequence[str] = ()  # which are the owner's data
    listen: str = ""  # how the command takes the address and port, with `{address}` and `{port}`
    image: str = looking.IMAGE


@dataclass(frozen=True)
class Shot:
    """What came of one screen: its picture, or why there's none."""

    picture: bytes = b""
    why: str = ""


def has_docker() -> bool:
    """Whether Docker is installed, running or not. The looser way is only for where there's none."""
    return bool(shutil.which("docker")) or Path("/Applications/Docker.app").exists() or any(
        one.is_socket() for one in looking._sockets())


def take(app: App, screens: Sequence[Mapping[str, Any]], data: Path, stop: threading.Event | None = None,
         docker: bool | None = None) -> list[Shot]:
    """A picture of each screen, at a phone's size. A screen is its `path` and the `clicks` that lead there, each a CSS
    selector. An error is why none was taken."""
    stop = stop or threading.Event()
    if sys.platform != "darwin":
        raise AeError(NOWHERE)
    if not (app.command and app.address and app.files):
        raise AeError(NO_APP)
    if has_docker() if docker is None else docker:
        return _in_docker(app, screens, data, stop)
    return _on_the_mac(app, screens, data, stop)


def _in_docker(app: App, screens: Sequence[Mapping[str, Any]], data: Path, stop: threading.Event) -> list[Shot]:
    if why := looking.why_not(image=app.image):
        # `looking` goes by the `docker` program. Where that's missing and Docker is there, it isn't running.
        raise AeError(looking.NOT_RUNNING if why == looking.NO_DOCKER else why)
    packed = _snapshot(app, data)
    shots = []
    for one in screens:
        if stop.is_set():
            raise AeError(STOPPED)
        try:
            screen = looking.Screen(packed, app.command, app.address, WIDE, HIGH, one["path"],
                                    [{"click": each} for each in one["clicks"]], image=app.image, stop=stop, phone=True)
        except looking.NoPicture as error:
            if str(error).startswith("Its page didn't start"):
                raise
            shots.append(Shot(why=str(error).split("\nCall log:")[0]))  # Playwright's own notes
            continue
        try:
            shots.append(Shot(screen.picture))
        finally:
            screen.close()
    return shots


def _snapshot(app: App, data: Path) -> bytes:
    """The page's files and a practice copy of the data, to send into each container. Not the files as they're in use: a
    database's newest rows can be in a file beside it, and it can change between two reads."""
    runs = data.resolve() / RUNS
    runs.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(dir=runs) as folder:
        here = Path(folder)
        practice_copy(app.main, app.files, app.data, here, True)
        packed, _ = looking.pack(here, [one.relative_to(here).as_posix() for one in here.rglob("*") if one.is_file()])
    return packed


# On a Mac without Docker.


def browser() -> Path | None:
    """The newest chrome-headless-shell that the owner installed with Playwright. None if there's none."""
    kept = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / PLAYWRIGHT)
    found = kept.glob("chromium_headless_shell-*/chrome-headless-shell-mac*/chrome-headless-shell")
    return max(found, key=lambda one: int(re.sub(r"\D", "", one.parts[-3]) or 0), default=None)


def profile(read: Sequence[Path], run: Path, port: int) -> str:
    """For the Mac's sandbox. Unlike the checks' own, it lists what may be read, so that all else is shut. Besides the
    system that's `read`, and the run's own folder, which alone can be written. It reaches the run's port only."""
    base = checks.SYSTEM.splitlines()
    if "(allow file-read*)" not in base:  # it has changed, and this would open what it opens now
        raise AeError("ae's sandbox rules aren't what it takes them for, so it takes no picture.")
    folders = [one for one in (run, *read) if not one.is_file()]
    files = [one for one in read if one.is_file()]
    also = " ".join(f"(literal {checks._quoted(one)})" for one in files)
    return "\n".join([
        *(line for line in base if line != "(allow file-read*)"),
        f'(allow file-read* (literal "/") {checks._in(*map(Path, SYSTEM_READS))})',
        "(allow file-read-metadata)",
        f"(allow file-read* {checks._in(*folders)} {also})",
        f"(deny file-read* (literal {checks._quoted(run.parent / NONE)}))",  # by which its processes are told apart
        f"(allow file-write* {checks._in(run)})",
        *(f'(allow {what} ({end} ip "localhost:{port}"))' for what, end in (
            ("network-bind", "local"), ("network-inbound", "local"), ("network-outbound", "remote"))),
        # Also in what was fetched for the app, as for the checks.
        *(f"(deny file-read* {checks._named(name)})" for name in secrets.ENV_FILES),
    ])


def runtimes(command: str, main: Path, data: Path) -> tuple[list[Path], list[str]]:
    """What the command's programs are installed in, which the sandbox lets them read, and the folders for their PATH.
    Nothing of the project's own folder, and no folder that holds the owner's home or ae's data: a program that's right
    in such a folder is read alone."""
    home = Path.home()
    apart = [place.resolve() for place in (main, home, data, settings.config_dir(),
                                           *(home / name for name in (*worker.SIGN_INS, *worker.REMEMBERS)))]
    path = os.pathsep.join(one for one in os.environ.get("PATH", os.defpath).split(os.pathsep)
                           if Path(one).name != "shims")  # a shim needs its manager, which isn't there
    read: dict[Path, None] = {}
    folders: dict[str, None] = {}
    for word in _programs(command):
        found = str(main / word) if "/" in word and not os.path.isabs(word) else word
        found = shutil.which(found, path=path)
        if not found:
            continue
        for one in (Path(found), Path(os.path.realpath(found))):
            if main == one or main in one.parents:
                continue  # copied or linked into the run, as part of the project
            folders[str(one.parent)] = None
            if Path("/opt/homebrew") in one.parents:
                root = Path("/opt/homebrew")
            else:
                root = one.parent.parent if one.parent.name == "bin" else one.parent
            root = Path(os.path.realpath(root))
            wide = any(root == place or root in place.parents for place in apart)
            read[Path(os.path.realpath(one)) if wide else root] = None
    return list(read), [*folders, "/usr/bin", "/bin", "/usr/sbin", "/sbin"]


def _programs(command: str) -> Iterator[str]:
    """The first word of each command in it, which names the program that runs."""
    try:
        words = list(shlex.shlex(command, posix=True, punctuation_chars=True))
    except ValueError as error:
        raise AeError(f"The command that starts its page can't be read: {error}.") from error
    first = True
    for word in words:
        if re.fullmatch(r"[;&|()]+", word):
            first = True
        elif first and not re.match(r"\w+=", word) and word not in ("env", "exec", "export"):
            first = False
            yield word


def _on_the_mac(app: App, screens: Sequence[Mapping[str, Any]], data: Path, stop: threading.Event) -> list[Shot]:
    program = browser()
    if not program:
        raise AeError(NO_BROWSER)
    if "{port}" not in app.listen:
        raise AeError(NO_LISTEN)
    main, data = app.main.resolve(), data.resolve()
    until = _Until(stop, time.monotonic() + TAKES_WITHIN)
    # First without anything of the owner's, to see where it listens before it has their data.
    with _Started(app, main, data, until, real=False):
        pass
    with _Started(app, main, data, until, real=True) as run:
        return run.pictures(program, screens)


def serve(
    app: App, commit: str, data: Path, stop: threading.Event, up: Callable[[str], None], docker: bool | None = None,
) -> None:
    """A practice copy of the app as it is in `commit`, for the owner to try in their own browser: the start for pictures,
    without ae's browser. `up` hears its address once it listens. It returns once `stop` is set, and raises once anything
    is wrong. On the way out all that was started is stopped, and the copy deleted."""
    if sys.platform != "darwin" or (has_docker() if docker is None else docker):
        raise AeError(NOT_FOR_YOU)
    if not (app.command and app.address and app.files):
        raise AeError(NOT_SET_UP)
    if "{port}" not in app.listen:
        raise AeError(NO_LISTEN)
    main, data = app.main.resolve(), data.resolve()
    until = _Until(stop, time.monotonic() + TAKES_WITHIN, TOOK_TOO_LONG)
    with _checked_out(main, commit, data, app.files) as code:
        with _Started(app, main, data, until, real=False, code=code):
            pass
        with _Started(app, main, data, until, real=True, code=code) as run:
            up(f"http://127.0.0.1:{run.port}{looking.path_of(app.address)}")
            run.watch(stop)


@contextmanager
def _checked_out(main: Path, commit: str, data: Path, files: Sequence[str]) -> Iterator[Path]:
    """What that commit has of the page's `files`, without the secret-named, in a folder among the runs, where `sweep`
    also finds it."""
    runs = data / RUNS
    runs.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = runs / f"{uuid.uuid4().hex}.code"
    try:
        worktrees._git(main, "clone", "--quiet", "--shared", "--no-checkout", "--template=", str(main), str(folder))
        quiet = worktrees._without_hooks(folder)
        worktrees._git(folder, *quiet, "read-tree", commit)  # all are listed, and only those below are written
        wanted = [name for name in looking._names(folder, files, "--cached") if looking._goes(name)]
        for at in range(0, len(wanted), 500):  # no command is too long that way
            worktrees._git(folder, *quiet, "checkout-index", "--force", "--", *wanted[at:at + 500])
        yield folder
    finally:
        _delete(folder)


@dataclass
class _Until:
    stop: threading.Event
    end: float
    late: str = "Taking the pictures took too long, so ae stopped it."

    def check(self) -> None:
        if self.stop.is_set():
            raise AeError(STOPPED)
        if time.monotonic() > self.end:
            raise AeError(self.late)


class _Started:
    """The app, started in a sandbox of its own in a new folder, and seen to listen on this Mac only. All that's in that
    sandbox is stopped and the folder deleted on the way out, so nothing of one start is left for the next."""

    def __init__(self, app: App, main: Path, data: Path, until: _Until, real: bool, code: Path | None = None) -> None:
        self._app, self._main, self._data, self._until, self._real = app, main, data, until, real
        self._code = code  # a checkout of the commit to run, where that isn't what's in the main folder

    def __enter__(self) -> _Started:
        self._mine: list[subprocess.Popen] = []
        self._log = tempfile.TemporaryFile()  # not in the run's folder, where the app could put a link in its place
        runs = self._data / RUNS
        runs.mkdir(parents=True, exist_ok=True, mode=0o700)
        name = uuid.uuid4().hex
        self.folder, self._mark = runs / name, runs / f"{name}.mark"
        self._other = runs / NONE
        self._other.touch()
        self._mark.touch()
        try:
            self.folder.mkdir(mode=0o700)
            self._start()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_: object) -> None:
        try:
            sure = _end(self._mark, self._other, self._mine)
        finally:
            self._log.close()
            _delete(self.folder)
        if not sure:
            raise AeError(UNSURE)  # and the mark stays, by which `sweep` finds them when ae starts again
        self._mark.unlink(missing_ok=True)

    def _start(self) -> None:
        app = self._app
        for name in ("app", "home", "tmp"):
            (self.folder / name).mkdir()
        here = self.folder / "app"
        practice_copy(self._main, app.files, app.data, here, self._real, self._code)
        linked = _packages(self._main, here)
        read, path = runtimes(app.command, self._main, self._data)
        self._env = {"PATH": os.pathsep.join(path), "HOME": str(self.folder / "home"),
                     "TMPDIR": str(self.folder / "tmp"), "LANG": os.environ.get("LANG") or "en_US.UTF-8"}
        self._read, self.port = [self._mark, *read, *linked], _free_port()
        command = _started_by(app.command, app.listen, self.port)
        self._until.check()  # it may have stopped being wanted while the files were copied
        self._app_process = self._held(["/bin/sh", "-c", command], here, stdout=self._log, stderr=self._log)
        self._listens()

    def _held(self, words: Sequence[str], folder: Path, **pipes: Any) -> subprocess.Popen:
        held = [checks.SANDBOX, "-p", profile(self._read, self.folder, self.port), *words]
        pipes.setdefault("stdin", subprocess.DEVNULL)
        one = subprocess.Popen(held, cwd=folder, env=self._env, start_new_session=True, **pipes)
        self._mine.append(one)
        return one

    def _listens(self) -> None:
        end = time.monotonic() + STARTS_WITHIN
        while True:
            self._until.check()
            there = _on_port(self.port)
            ours = set(_sandboxed(self._mark, self._other))  # after, or one that began meanwhile isn't among them
            if there - ours:
                raise AeError("Something else took the port that the app was to listen on. Try again.")
            if there:
                break
            over = self._app_process.poll() is not None and not ours
            # An app that listens on another port can't, as the sandbox lets it have this one only.
            if over or time.monotonic() > end:
                why = DIDNT_START if self._real else NEVER_HAD_DATA
                raise AeError(f"{why} It said: {self._said()}")
            time.sleep(0.1)
        self.safe()

    def _said(self) -> str:
        """The end of what the app wrote."""
        self._log.seek(max(self._log.seek(0, os.SEEK_END) - 1_500, 0))
        return self._log.read().decode("utf-8", "replace").strip() or "nothing"

    def watch(self, stop: threading.Event) -> None:
        """Until `stop`, look again and again that the app is still there and listens on this Mac only."""
        while not stop.wait(LOOKS_AGAIN):
            if not _on_port(self.port):  # also where it left something else of its running
                raise AeError(f"{ENDED} It said: {self._said()}")
            self.safe()

    def safe(self) -> None:
        """Stop everything here if anything listens where another computer could reach it."""
        if beyond := _beyond(_sandboxed(self._mark, self._other)):
            raise AeError(BEYOND % ", ".join(sorted(set(beyond))))

    def pictures(self, program: Path, screens: Sequence[Mapping[str, Any]]) -> list[Shot]:
        self._read.append(program.parent.resolve())
        shell = 'exec 3<&0 4>&1 </dev/null >/dev/null; exec "$@"'  # the browser talks on 3 and 4
        running = self._held(["/bin/sh", "-c", shell, "sh", str(program.resolve()), *FLAGS,
                              f"--user-data-dir={self.folder / 'browser'}", "about:blank"],
                             self.folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        page = _Page(running, self._until)
        shots = []
        for one in screens:
            self.safe()  # before the page is opened, also each time after
            try:
                shots.append(Shot(page.picture(f"http://127.0.0.1:{self.port}{one['path']}", one["clicks"])))
            except _NoScreen as error:
                shots.append(Shot(why=str(error)))
        self.safe()
        return shots


def _packages(main: Path, here: Path) -> list[Path]:
    """What was fetched for the project, beside its files in the run. Node's packages are copied, as tools write in there,
    which takes no time on a Mac's disk. Python's environment is linked, as its own programs name it by where it is."""
    linked = []
    for folder in [here, *(one for one in here.rglob("*") if one.is_dir())]:
        there = main / folder.relative_to(here)
        modules, environment = there / "node_modules", there / ".venv"
        if modules.is_dir() and not modules.is_symlink() and not (folder / "node_modules").exists():
            subprocess.run(["/bin/cp", "-cR", str(modules), str(folder / "node_modules")], capture_output=True,
                           timeout=TAKES_WITHIN, check=False)
        if environment.is_dir() and not environment.is_symlink() and not (folder / ".venv").exists():
            (folder / ".venv").symlink_to(environment)
            linked.append(environment)
    return linked


def _started_by(command: str, listen: str, port: int) -> str:
    """The command that starts the app's page, so that it listens on this port and on this Mac only."""
    listen = listen.replace("{address}", "127.0.0.1").replace("{port}", str(port))
    return f"export {listen}; {command}" if re.match(r"\w+=", listen) else f"{command} {listen}"


def _free_port() -> int:
    with socket.socket() as one:
        one.bind(("127.0.0.1", 0))
        return one.getsockname()[1]


NONE = "none.mark"  # that no run's sandbox lets it read


def _sandboxed(mark: Path, other: Path) -> list[int]:
    """The processes in one run's sandbox, however they were started and whoever their parent is now: those that are in a
    sandbox which lets them read that run's `mark` and not `other`. A process can't leave its sandbox."""
    library = ctypes.CDLL("/usr/lib/libsandbox.1.dylib")
    check = library.sandbox_check
    check.argtypes, check.restype = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int], ctypes.c_int
    path, quiet = 1, 0x40000000  # SANDBOX_FILTER_PATH, and SANDBOX_CHECK_NO_REPORT

    def reads(pid: int, place: Path) -> bool:
        return check(pid, b"file-read-data", path | quiet, ctypes.c_char_p(os.fsencode(place))) == 0

    listed = subprocess.run(["/bin/ps", "-axo", "pid="], capture_output=True, text=True, timeout=process.QUICK)
    if listed.returncode or not listed.stdout.strip():  # which would read as nothing being left
        raise OSError(f"ps couldn't list what runs: {listed.stderr.strip()[:300]}")
    return [pid for pid in map(int, listed.stdout.split())
            if pid != os.getpid() and check(pid, None, 0) == 1 and reads(pid, mark) and not reads(pid, other)]


def _end(mark: Path, other: Path, mine: Sequence[subprocess.Popen]) -> bool:
    """Stop all that's in a run's sandbox, and say whether it's sure that nothing is left. Frozen first, so that none of
    them starts another meanwhile."""
    found = None
    # Where they can't be listed, what ae started itself is stopped all the same, below.
    with suppress(OSError, subprocess.SubprocessError, ValueError):
        for _ in range(100):
            for one in mine:
                one.poll()  # or one that's over still counts
            found = _sandboxed(mark, other)
            if not found:
                break
            for number in (signal.SIGSTOP, signal.SIGKILL):
                for pid in found:
                    with suppress(OSError):
                        os.kill(pid, number)
            time.sleep(0.05)
    for one in mine:
        with suppress(OSError):
            os.killpg(one.pid, signal.SIGKILL)  # also where the sandbox couldn't be asked
        one.kill()
        one.wait()
        for pipe in (one.stdin, one.stdout):
            if pipe:
                with suppress(OSError):
                    pipe.close()
    return found == []


def _delete(folder: Path) -> None:
    """A run's folder, with its copy of the data. The app may have shut its own folders, which are opened again."""
    for _ in range(2):
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            return
        for found, inside, _files in os.walk(folder):
            for one in [found, *(os.path.join(found, name) for name in inside)]:
                if not os.path.islink(one):
                    with suppress(OSError):
                        os.chmod(one, 0o700)


def sweep(data: Path) -> None:
    """What was going as ae was killed: it's stopped, and its copy deleted."""
    runs = data.resolve() / RUNS
    for mark in runs.glob("*.mark"):
        if mark.name != NONE:
            (runs / NONE).touch()
            if _end(mark, runs / NONE, []):
                mark.unlink(missing_ok=True)
    for one in runs.glob("*/"):
        if one.is_dir():
            _delete(one)


def _on_port(port: int) -> set[int]:
    """Who listens on this port."""
    return {pid for pid, *_ in _sockets(["-nP", f"-iTCP:{port}", "-sTCP:LISTEN"])}


def _beyond(pids: Sequence[int]) -> list[str]:
    """What these listen on that isn't only this Mac."""
    if not pids:
        return []
    found = []
    for _, protocol, name, state in _sockets(["-nP", "-i", "-a", "-p", ",".join(map(str, pids))]):
        listens = state == "LISTEN" if protocol == "TCP" else "->" not in name and name != "*:*"
        host = name.rsplit(":", 1)[0]
        if listens and not (host.startswith("127.") or host == "[::1]"):
            found.append(name)
    return found


def _sockets(asked: Sequence[str]) -> list[tuple[int, str, str, str]]:
    """As `lsof` tells them: the process, the protocol, the address and the state."""
    said = subprocess.run(["/usr/sbin/lsof", "-F", "pPnT", *asked], capture_output=True, text=True,
                          timeout=process.QUICK)
    if said.returncode and said.stderr.strip():
        raise AeError(f"ae couldn't see what the app listens on, so it stopped it: {said.stderr.strip()[:300]}")
    found: list[list[Any]] = []
    pid = 0
    for line in said.stdout.splitlines():
        kind, value = line[:1], line[1:]
        if kind == "p":
            pid = int(value)
        elif kind == "f":
            found.append([pid, "", "", ""])
        elif kind == "P" and found:
            found[-1][1] = value
        elif kind == "n" and found:
            found[-1][2] = value
        elif line.startswith("TST=") and found:
            found[-1][3] = line[4:]
    return [(one[0], one[1], one[2], one[3]) for one in found if one[2]]


class _NoScreen(AeError):
    """One screen couldn't be pictured. The others still can."""


class _Page:
    """A headless browser's page, spoken to over its pipe in the protocol of Chrome's developer tools: standard library
    only, and no port that anyone else could use."""

    def __init__(self, process: subprocess.Popen, until: _Until) -> None:
        self._process, self._until = process, until
        self._heard, self._events, self._asked = b"", [], 0
        self._session = ""
        target = next((one for one in self._call("Target.getTargets")["targetInfos"] if one["type"] == "page"), None)
        made = target or self._call("Target.createTarget", {"url": "about:blank"})
        self._session = self._call("Target.attachToTarget", {"targetId": made["targetId"], "flatten": True})["sessionId"]
        self._call("Page.enable")
        self._call("Network.enable")
        self._call("Emulation.setDeviceMetricsOverride",
                   {"width": WIDE, "height": HIGH, "deviceScaleFactor": SCALE, "mobile": True})
        self._call("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})

    def picture(self, address: str, clicks: Sequence[str]) -> bytes:
        self._go("about:blank")
        status = self._go(address)
        if status >= 400:
            raise _NoScreen(f"Its server answered {status} for that page, so there's no picture of it.")
        self._rest()
        for selector in clicks:
            self._click(selector)
            self._rest()
        try:
            picture = base64.b64decode(self._call("Page.captureScreenshot", {"format": "png"})["data"], validate=True)
        except (KeyError, TypeError, binascii.Error) as error:
            raise _NoScreen("No picture came back from the browser.") from error
        if not picture.startswith(looking.PNG):
            raise _NoScreen("No picture came back from the browser.")
        return picture

    def _go(self, address: str) -> int:
        """Open it, and how its server answered."""
        self._events.clear()
        made = self._call("Page.navigate", {"url": address})
        if made.get("errorText"):
            raise _NoScreen(f"The page couldn't be opened: {made['errorText']}.")
        end = time.monotonic() + CLICKS_WITHIN
        while time.monotonic() < end and not any(one["method"] == "Page.loadEventFired" for one in self._events):
            self._hear(0.1)
        answered = [one["params"]["response"]["status"] for one in self._events
                    if one["method"] == "Network.responseReceived" and one["params"].get("type") == "Document"
                    and one["params"].get("frameId") == made.get("frameId")]
        return int(answered[-1]) if answered else 0

    def _rest(self) -> None:
        end = time.monotonic() + 0.5
        while time.monotonic() < end:
            self._hear(0.1)

    def _click(self, selector: str) -> None:
        script = (f"(() => {{ const one = document.querySelector({json.dumps(selector)}); if (!one) return false; "
                  "one.scrollIntoView({block: 'nearest'}); one.click(); return true; })()")
        end = time.monotonic() + CLICKS_WITHIN
        while time.monotonic() < end:
            try:
                said = self._call("Runtime.evaluate", {"expression": script, "returnByValue": True})
            except _NoScreen:
                said = {}  # the page is just changing
            if "exceptionDetails" in said:
                raise _NoScreen(f"“{selector}” isn't a selector that the browser takes.")
            if said.get("result", {}).get("value") is True:
                return
            self._rest()
        raise _NoScreen(f"Nothing on the screen matches “{selector}”, so it couldn't be clicked.")

    def _call(self, method: str, given: Mapping[str, Any] | None = None) -> dict[str, Any]:
        number = self._send(method, given)
        end = time.monotonic() + ANSWERS_WITHIN
        while time.monotonic() < end:
            for answer in [one for one in self._events if one.get("id") == number]:
                self._events.remove(answer)
                if "error" in answer:
                    raise _NoScreen(f"The browser couldn't do that: {str(answer['error'].get('message'))[:300]}")
                return answer.get("result", {})
            self._hear(0.1)
        raise AeError("The browser stopped answering.")

    def _send(self, method: str, given: Mapping[str, Any] | None = None) -> int:
        self._asked += 1
        said = {"id": self._asked, "method": method, "params": dict(given or {})}
        if self._session:
            said["sessionId"] = self._session
        try:
            self._process.stdin.write(json.dumps(said).encode() + b"\0")
            self._process.stdin.flush()
        except OSError as error:
            raise AeError("The browser stopped before the pictures were taken.") from error
        return self._asked

    def _hear(self, wait: float) -> None:
        self._until.check()
        pipe = self._process.stdout.fileno()
        if not select.select([pipe], [], [], wait)[0]:
            return
        more = os.read(pipe, 1 << 20)
        if not more:
            raise AeError("The browser stopped before the pictures were taken.")
        *whole, self._heard = (self._heard + more).split(b"\0")
        for one in whole:
            said = json.loads(one)
            if said.get("method") == "Page.javascriptDialogOpening":  # or nothing goes on
                self._send("Page.handleJavaScriptDialog", {"accept": False})
            else:
                self._events.append(said)
