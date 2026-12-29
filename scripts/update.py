"""Update ae, or go back to the one from before the last update. `update.sh` and `update.ps1` start this.

It runs on a Python apart from the ae that it replaces, and everything it needs is loaded before the code here
changes. So it uses only what comes with Python, and the parts of ae that do too.

How there's always an ae that opens, with all of its data, whenever this is cut off:

- Each new ae is installed in a folder of its own, beside the one that's in use, and tried there on a copy of the
  data. The one in use isn't touched. Which one that is, is up to `ae` in the folder on the PATH, and that's replaced
  in one go: see `switch`.
- An update never touches the data. There's a copy of it from before in `updates`, beside that data.
- Going back puts back the data first, and then switches to the old ae, which is still where it was. In between the
  newer ae is in use with the older data, which it opens too. The other way around nothing would open. So the data is
  on the disk for sure before the switch is made, as they can be on two disks and a power cut can hit only one.
- `state.json` says what's going on. If that's cut off, the next run first puts things right: see `put_right`.
- It holds the app's own lock from the first look to the end, so the app can't be opened meanwhile. One that was
  starting just then looks again once it has the lock: see `ae/installed.py`.
- It only removes the programs that it noted in `state.json` as its own.
"""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import os
import secrets
import shutil
import signal
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing, contextmanager, nullcontext, suppress
from datetime import datetime
from pathlib import Path
from typing import Any, BinaryIO, Callable, Iterator, NoReturn

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from ae import files, installed, owner, settings  # noqa: E402
from ae.errors import AeError  # noqa: E402
from ae.installed import is_in_use, starter  # noqa: E402
from ae.sessions import program as programs  # noqa: E402

WINDOWS = sys.platform == "win32"
AGAIN = r"powershell -ExecutionPolicy RemoteSigned -File .\update.ps1" if WINDOWS else "./update.sh"
BACK = f"{AGAIN} {'-Back' if WINDOWS else '--back'}"
INSTALL = "install.ps1" if WINDOWS else "./install.sh"
NAME = "agentic-workflows"  # what uv calls ae
PATIENCE = 1.0  # seconds, for an app that's just closing
STARTS_WITHIN = 120  # seconds, on a slow laptop that looks through each new program first
LISTS_WITHIN = 30  # seconds, as it asks a terminal about each agent
DATABASE = "ae.db"
# In the folder with the app's data, but only about an app that runs.
NOT_DATA = {"lock", "address", "leads"}
ITS_PARTS = {f"{DATABASE}{end}" for end in ("", "-wal", "-shm", "-journal")}

State = dict[str, Any]


def say(text: str) -> None:
    with suppress(OSError):  # the terminal may have been closed, and putting things back still has to go on
        print(text, flush=True)


# The two commands.


def update(uv: str) -> None:
    with app_closed() as lock:
        if load()["doing"]:
            say(f"{cut_off()} Putting that right first.")
            say(recover())
        check_code()
        tools, bin = places(uv)
        is_apart(tools)
        now = in_use(tools, bin)
        with stops_noted() as asked:
            say("Backing up the app's data.")
            before, state = Copy.make(now, bin), load()
            folder = versions(tools) / f"{datetime.now():%y%m%d}-{secrets.token_hex(3)}"
            program = folder / "tools" / NAME
            is_new = False
            try:
                state["programs"] = [*(one for one in state["programs"] if Path(one).is_dir()), str(folder)]
                save(state)
                for what, step in (
                    ("Getting the new code from GitHub.", get_code),
                    ("Installing it.", lambda: install(lock, folder)),
                    ("Checking that it starts.", lambda: starts(program, before.data)),
                ):
                    unless(asked)
                    say(what)
                    step()
                is_new = its_id(program) != before.about["id"]
                unless(asked)
                if is_new:
                    on_disk(folder)
                    state["doing"] = {"what": "update", "before": before.name, "program": str(program)}
                    save(state)
                    switch(program, bin)
                    save({**state, "last": before.name, "doing": None})
            except BaseException as error:
                put_back(error, state, before, folder)
            if is_new:
                tidy(tools, state, program, now)
                say(f"Updated. To open the app again: ae app\nTo go back to the ae from before: {BACK}")
                if names := cut_off_agents(program):
                    say("These agents were opened before the update, so ae may not hear them any more. Close each with "
                        f"`ae close <name>`, then open it again: {', '.join(names)}")
            else:
                before.remove()  # or going back would no longer reach the ae before this one
                forget(folder)
                say("You had the newest ae already. To open the app again: ae app")


def go_back(uv: str) -> None:
    with app_closed(changes=False):  # until the owner agreed, this only looks
        state = load()
        if state["doing"]:
            ask(f"{cut_off()} That has to be put right first. What you said and did in the app stays.", "Do that now?")
        else:
            *_, old = to_go_back_to(uv, state)
            runs(old.program)
            ask(f"This puts back the ae from before the update of {old.about['made']}, with the app's data from then.\n"
                "What was said and done in the app since then won't be in there: messages, decisions and pieces of work.\n"
                "Merges, tickets and settings stay as they are now.\n"
                f"The newer data is kept, in a folder of its own in {updates()}.", "Go back?")
    with app_closed():
        if load() != state:
            stop("Another update, or going back, came in between. Nothing was changed.", "Run this again.")
        if state["doing"]:
            say(f"{recover()}\nIf you still want to go back, run this again.")
            return
        tools, bin, now, old = to_go_back_to(uv, state)
        with stops_noted() as asked:
            say("Keeping the data as it is now.")
            newer = Copy.make(now, bin)
            try:
                unless(asked)
                state["doing"] = {"what": "back", "before": newer.name, "program": str(old.program), "was": look(database())}
                state["left"] = installed.leaving(now, bin)
                save(state)
                say("Putting back the ae and the data from before.")
                old.put_database(state)
                old.put_other_data()
                unless(asked)
                switch(old.program, bin)
                save({**state, "last": None, "doing": None})
            except BaseException as error:
                put_back(error, state, newer)
            tidy(tools, state, old.program)
            say(f"Went back. The newer data is kept in {newer.data}.\nTo open the app again: ae app")


def to_go_back_to(uv: str, state: State) -> tuple[Path, Path, Path, Copy]:
    """The two places, the ae that's in use, and what was there before it. This changes nothing."""
    if not state["last"] or not (old := Copy(state["last"])).is_whole():
        stop("There's no update to go back from. Nothing was changed.")
    tools, bin = places(uv)
    is_apart(tools)
    now = in_use(tools, bin)
    if bin != old.bin or now == old.program or its_id(old.program) != old.about["id"]:
        stop("The ae from before the last update isn't there any more: another one was installed by hand since, or "
             "it was removed. Nothing was changed.", f"The app's data from before that update is in {old.data}.")
    return tools, bin, now, old


def ask(what: str, question: str) -> None:
    """Comes back only if the owner says yes."""
    say(what)
    if not owner.can_be_asked():
        stop("Only the owner can say yes to that, in a terminal. Nothing was changed.", "Run this in a terminal of your own.")
    try:
        answer = input(f"{question} [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("y", "yes"):
        stop("Nothing was changed.")


def unless(asked: list[int]) -> None:
    if asked:
        raise AeError("It was stopped.")


# When it goes wrong, or was cut off.


def put_back(why: BaseException, state: State, before: Copy, folder: Path | None = None) -> None:
    """Everything as it was, and then say what went wrong. It only returns if it had been done by then after all.

    It goes by `state` as this program knows it: when saving it failed, what's in the file can be either one."""
    what = f"{why or type(why).__name__}"
    if isinstance(why, AeError) and why.next_step:
        what += f"\n{why.next_step}"
    say(what)
    if state["doing"]:
        try:
            if put_right(state)[0]:
                return
        except BaseException as error:
            raise AeError(
                f"Not everything could be put right: {error or type(error).__name__}",
                f"ae still opens, and nothing is lost: what was there before is in {before.folder} too. Close other "
                f"programs that use ae, and run {AGAIN} again: it goes on with this first.") from why
    before.remove()
    if folder:
        forget(folder)
    raise AeError("It didn't work. The ae and the data from before are as they were. To open the app: ae app") from why


def cut_off() -> str:
    return f"{'Going back' if load()['doing']['what'] == 'back' else 'The last update'} was cut off."


def recover() -> str:
    """Put right what was cut off, such as by a power cut. What came of it."""
    state = load()
    try:
        with stops_noted():
            return put_right(state)[1]
    except (OSError, AeError) as error:
        raise AeError(
            f"That didn't work: {error}",
            f"What was there before is in {updates() / state['doing']['before']}. Close other programs that use ae, "
            "and run this again.") from error


def put_right(state: State) -> tuple[bool, str]:
    """Whether it had been done by then, and that in words. It's done from the moment that the other ae is in use:
    then this only notes it. Until then, whatever else was changed is put back."""
    doing, last = state["doing"], state["last"]
    before, program = Copy(doing["before"]), Path(doing["program"])
    done = is_in_use(program, before.bin)
    if doing["what"] == "update":
        save({**state, "last": before.name if done else last, "doing": None})
        if done:
            return True, "It had been done already: the new ae is in use."
        before.remove()
        forget(program.parents[1])
        return False, "The ae and the data are as they were before it."
    if done:
        data_too(Copy(last), before, doing["placed"])
        save({**state, "last": None, "doing": None})
        return True, ("It had been done already: the ae and the data from before the update are back. "
                      f"The newer data is kept in {before.data}.")
    now = look(database())
    if now not in (doing["was"], doing.get("placed", doing["was"])):
        # What was said since then must stay. It's still possible to go back.
        save({**state, "doing": None})
        return False, ("The app was used since then, so its data stays as it is now. "
                       f"The data from when you went back is in {before.data}.")
    if now != doing["was"]:
        before.put_database()
    before.put_other_data()
    save({**state, "doing": None})
    before.remove()
    return False, "The ae and the data are as they were before it."


def data_too(old: Copy, newer: Copy, placed: list[int] | None) -> None:
    """The old ae is in use. Be sure that it has the old data: a disk that lost its power may have lost that again, and
    the old ae can't open the newer data. If the old ae was opened since, what's there now stays."""
    settle(database())  # what was said since may only be in the file beside it
    is_newer = newer.has_database_that_is_there()
    if not is_newer and look(database()) != placed:
        return
    if not old.is_whole():
        raise AeError(f"The data from before the update isn't in {old.folder} any more.")
    if is_newer:
        old.put_database()
    old.put_other_data()


# What's kept from before.


class Copy:
    """The app's data as it was at one moment, and which ae was in use then."""

    def __init__(self, name: str) -> None:
        self.name, self.folder = name, updates() / name
        self.data = self.folder / "data"
        self._about: dict[str, str] | None = None

    @classmethod
    def make(cls, program: Path, bin: Path) -> Copy:
        """It only gets its name once it's whole."""
        half = updates() / "half"
        try:
            gone(half)
            half.mkdir(parents=True, mode=0o700)
            (half / "data").mkdir(mode=0o700)
            settle(database())
            if database().exists():
                shutil.copy2(database(), half / "data" / DATABASE)  # never a link: a newer ae would change what it leads to
            for one in service().iterdir():
                if one.name in NOT_DATA | ITS_PARTS:
                    continue
                if one.is_symlink():
                    raise AeError(f"{one} is a link, and what it leads to wouldn't be in there.")
                if one.is_dir():
                    shutil.copytree(one, half / "data" / one.name, symlinks=True)
                else:
                    shutil.copy2(one, half / "data")
            is_sound(half / "data" / DATABASE)
            now = datetime.now()
            about = {"made": f"{now.day} {now:%B %Y at %H:%M}", "program": str(program), "bin": str(bin), "id": its_id(program)}
            (half / "about.json").write_text(json.dumps(about), encoding="utf-8")
            on_disk(half)
            name = stem = f"{now:%Y-%m-%d-%H%M%S}"
            count = 1
            while (updates() / name).exists():
                count += 1
                name = f"{stem}-{count}"
            files.insist(lambda: half.rename(updates() / name))
            moved(updates())
        except (OSError, AeError) as error:
            with suppress(OSError):
                gone(half)
            raise AeError(f"Couldn't make a backup: {error}", "Nothing was changed.") from error
        return cls(name)

    def is_whole(self) -> bool:
        return (self.folder / "about.json").is_file() and self.data.is_dir()

    @property
    def about(self) -> dict[str, str]:
        if self._about is None:
            self._about = json.loads((self.folder / "about.json").read_text(encoding="utf-8"))
        return self._about

    @property
    def program(self) -> Path:
        return Path(self.about["program"])

    @property
    def bin(self) -> Path:
        return Path(self.about["bin"])

    def put_database(self, state: State | None = None) -> None:
        """All of it at one moment. What's put there is noted first in that state, to know it by later."""
        kept, there = self.data / DATABASE, database()
        settle(there)
        if there.with_name(f"{there.name}-wal").exists():
            raise AeError("Another program has the app's data open.")
        fresh = there.with_name(f"{there.name}.new")
        try:
            if kept.exists():
                shutil.copy2(kept, fresh)
                flush(fresh)
            if state is not None:
                state["doing"]["placed"] = look(fresh)
                save(state)
            if kept.exists():
                swap(fresh, there)
            else:
                files.remove(there)
            moved(there.parent)
        finally:
            with suppress(OSError):
                gone(fresh)

    def has_database_that_is_there(self) -> bool:
        kept, there = self.data / DATABASE, database()
        return kept.exists() and there.exists() and filecmp.cmp(kept, there, shallow=False)

    def put_other_data(self) -> None:
        mirror(self.data, service(), apart=NOT_DATA | ITS_PARTS)
        moved(service())

    def remove(self) -> None:
        """Only for one that's the same as what's in use, and that nothing goes by any more."""
        forget(self.folder)


# The programs. uv puts one in `tools`, and each update in a folder of its own beside that. So they can only run from
# where the owner said that they may.


def places(uv: str) -> tuple[Path, Path]:
    """uv's folder for programs, and the one with the `ae` that starts ours."""
    try:
        done = subprocess.run([uv, "tool", "dir"], capture_output=True, encoding="utf-8", errors="replace")
    except OSError as error:
        raise AeError(f"This laptop wouldn't run {uv}: {error}", "Nothing was changed.") from error
    if done.returncode or not done.stdout.strip():
        stop(f"uv doesn't say where it keeps programs. Nothing was changed.\n{done.stderr.strip()}")
    return Path(done.stdout.strip()).absolute(), Path(os.environ["UV_TOOL_BIN_DIR"]).absolute()


def versions(tools: Path) -> Path:
    return tools.with_name("ae-updates")  # short, as Windows has a limit for the whole path


def is_apart(tools: Path) -> None:
    """Programs come and go there, and data is put back as it was. So neither may be inside the other."""
    ours = _plain(versions(tools))
    for data in (service(), database(), updates()):
        its = _plain(data)
        if its == ours or its in ours.parents or ours in its.parents:
            stop(f"The app's data is in {data}, and an update would put programs in {versions(tools)}. Those have to be "
                 "apart. Nothing was changed.", "Move the app's data to another folder, and set AE_DATA_DIR to that.")


def _plain(path: Path) -> Path:
    return Path(os.path.realpath(path).casefold())  # most laptops take capitals and small letters for the same


def in_use(tools: Path, bin: Path) -> Path:
    for one in (tools / NAME, *versions(tools).glob(f"*/tools/{NAME}")):
        if is_in_use(one, bin):
            return one
    stop(f"There's no ae in {bin} that the installer put there. Nothing was changed.", f"Run {INSTALL} first.")


def switch(program: Path, bin: Path) -> None:
    """From one moment to the next, `ae` is this one."""
    own = starter(program)
    there = bin / own.name
    fresh = there.with_name(f"{there.name}.ae-new")
    gone(fresh)
    if WINDOWS:
        shutil.copy2(own, fresh)
        flush(fresh)
    else:
        fresh.symlink_to(own)
    try:
        swap(fresh, there)
    except OSError as error:
        with suppress(OSError):
            gone(fresh)
        raise AeError(f"Couldn't replace {there}: {error}") from error


def its_id(program: Path) -> str:
    """Tells one ae from another: by its own files, and which versions of others it has. Nothing if it isn't there."""
    found: dict[str, Path | None] = {}
    for place in (*program.glob("lib/python*/site-packages"), program / "Lib" / "site-packages"):
        if (place / "ae").is_dir():
            found.update({one.name: None for one in place.glob("*.dist-info")})
            found.update({one.relative_to(place).as_posix(): one for one in (place / "ae").rglob("*")
                          if one.is_file() and "__pycache__" not in one.parts})
    all_of_it = hashlib.sha256()
    for name in sorted(found):
        one = found[name]
        text = one.read_bytes() if one else b""
        all_of_it.update(f"{len(name.encode())} {name} {len(text)} ".encode() + text)
    return all_of_it.hexdigest() if found else ""


def tidy(tools: Path, state: State, *needed: Path) -> None:
    """Only what an update noted that it installed there. What uv has in `tools` stays, as uv keeps a record of it."""
    for one in map(Path, state["programs"]):
        if one.parent == versions(tools) and one / "tools" / NAME not in needed:
            forget(one)


# Files.


def mirror(source: Path, target: Path, apart: set[str] = frozenset()) -> None:  # type: ignore[assignment]
    """Make the target the same. It only touches what differs, so it can go on where another one was cut off."""
    if target.is_symlink() or target.exists() and not target.is_dir():
        gone(target)
    target.mkdir(parents=True, exist_ok=True)
    wanted = {one.name: one for one in source.iterdir() if one.name not in apart}
    for there in list(target.iterdir()):
        if there.name not in wanted and there.name not in apart:
            gone(there)
    for name, one in wanted.items():
        if one.is_dir() and not one.is_symlink():
            mirror(one, target / name)
        elif not is_same(one, target / name):
            place(one, target / name)


def is_same(one: Path, other: Path) -> bool:
    if one.is_symlink() or other.is_symlink():
        return one.is_symlink() and other.is_symlink() and os.readlink(one) == os.readlink(other)
    return (one.is_file() and other.is_file() and one.stat().st_mode == other.stat().st_mode
            and filecmp.cmp(one, other, shallow=False))


def place(one: Path, there: Path) -> None:
    """Beside it first, then in its place, so there's never half a file."""
    if there.is_dir() and not there.is_symlink():
        gone(there)
    fresh = there.with_name(f"{there.name}.ae-new")
    gone(fresh)
    shutil.copy2(one, fresh, follow_symlinks=False)
    if WINDOWS and not fresh.is_symlink():
        flush(fresh)
    files.insist(lambda: os.replace(fresh, there))


def gone(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        for one in list(path.iterdir()):
            gone(one)
        files.insist(path.rmdir)
    elif path.is_symlink() or path.exists():
        try:
            path.unlink()
        except PermissionError:
            if not path.is_symlink():
                path.chmod(stat.S_IWRITE | stat.S_IREAD)  # Windows doesn't remove one that's read-only
            files.insist(path.unlink)


def forget(path: Path) -> None:
    """If it can't be removed, that's no reason to stop."""
    with suppress(OSError):
        gone(path)


# A power cut takes what isn't on the disk yet. A Mac puts all of it there at once, if asked. Windows has to be asked
# about each file, and about what was replaced or removed on each disk.


def flush(path: Path) -> None:
    mode = path.stat().st_mode
    is_read_only = not mode & stat.S_IWRITE
    if is_read_only:
        path.chmod(mode | stat.S_IWRITE)
    try:
        with files.insist(lambda: path.open("rb+")) as file:
            os.fsync(file.fileno())
    finally:
        if is_read_only:
            path.chmod(mode)


def on_disk(folder: Path) -> None:
    """All that was written in there."""
    if WINDOWS:
        for one in folder.rglob("*"):
            if one.is_file() and not one.is_symlink():
                flush(one)
    moved(folder)


def moved(folder: Path) -> None:
    """That files were replaced or removed, on the disk that this folder is on. Windows writes such changes down in
    their order, so once a file that came after them is there for sure, they are too."""
    if not WINDOWS:
        os.sync()
        return
    last = folder / "sure.ae-new"
    try:
        last.write_bytes(b"1")
        flush(last)
    finally:
        gone(last)


def swap(fresh: Path, there: Path) -> None:
    """Put it in the place of the other, from one moment to the next, and be sure that it's on the disk."""
    if WINDOWS:
        files.insist(lambda: _move(fresh, there))
        moved(there.parent)
        return
    os.replace(fresh, there)
    folder = os.open(there.parent, os.O_RDONLY)
    try:
        os.fsync(folder)
    finally:
        os.close(folder)


if WINDOWS:
    import ctypes
    from ctypes import wintypes

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel.MoveFileExW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD)
    _kernel.CreateFileW.restype = wintypes.HANDLE
    _kernel.CreateFileW.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                                    wintypes.DWORD, wintypes.HANDLE)
    _kernel.CloseHandle.argtypes = (wintypes.HANDLE,)

    def _move(fresh: Path, there: Path) -> None:
        if not _kernel.MoveFileExW(str(fresh), str(there), 0x1 | 0x8):  # replace it, and wait for the disk
            raise ctypes.WinError(ctypes.get_last_error())

    def _is_kept_open(path: Path) -> bool:
        """Whether Windows would refuse to remove it. Nothing is removed: this only asks to be allowed."""
        handle = _kernel.CreateFileW(str(path), 0x10000, 0x7, None, 3, 0, None)
        if handle == ctypes.c_void_p(-1).value:
            return ctypes.get_last_error() not in (2, 3)  # it isn't there
        _kernel.CloseHandle(handle)
        return False


# The app's data. The owner may have it on another disk, by a link: then it stays there.


def service() -> Path:
    return (settings.data_dir().absolute() / "service").resolve()


def database() -> Path:
    return (service() / DATABASE).resolve()


def updates() -> Path:
    return settings.data_dir().absolute() / "updates"


def look(db: Path) -> list[int] | None:
    """What tells that a database was changed: the app writes in it as soon as it's opened."""
    try:
        there = db.stat()
    except FileNotFoundError:
        return None
    try:
        more = db.with_name(f"{db.name}-wal").stat().st_size
    except FileNotFoundError:
        more = 0
    return [there.st_size, there.st_mtime_ns, more]


def settle(db: Path) -> None:
    """Have all of it in one file, also after an app that was killed, and be sure that nobody has it open."""
    if not db.exists():
        return
    try:
        with closing(sqlite3.connect(db, timeout=PATIENCE)) as it:
            if it.execute("PRAGMA journal_mode = DELETE").fetchone()[0] != "delete":
                raise AeError("Another program has the app's data open.")
    except sqlite3.Error as error:
        raise AeError(f"Can't use {db}: {error}") from error


def is_sound(db: Path) -> None:
    if not db.exists():
        return
    try:
        with closing(sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)) as it:
            found = it.execute("PRAGMA quick_check").fetchone()[0]
    except sqlite3.Error as error:
        found = str(error)
    if found != "ok":
        raise AeError(f"The copy of the app's data isn't whole: {found}")


def load() -> State:
    """`last` is the copy from before the last update, and `doing` what goes on now. `programs` has the folder of each
    ae that an update installed, and `left` the newer ae that the owner went back from."""
    path = installed.state_path()
    nothing: State = {"last": None, "doing": None, "programs": [], "left": None}
    try:
        return {**nothing, **json.loads(path.read_text(encoding="utf-8"))}
    except FileNotFoundError:
        return nothing
    except ValueError as error:
        raise AeError(f"Can't read {path}: {error}", "Nothing was changed.") from error


def save(state: State) -> None:
    """If this fails, the file can have either the old state or this one."""
    path = installed.state_path()
    moved(path.parent)  # what it tells of has to be there before it is
    fresh = path.with_suffix(".new")
    with fresh.open("w", encoding="utf-8") as file:
        json.dump(state, file)
        file.flush()
        os.fsync(file.fileno())
    swap(fresh, path)


# Whether ae is open.


@contextmanager
def app_closed(changes: bool = True) -> Iterator[BinaryIO | None]:
    """Holds the app's lock, so it isn't running and can't be opened. Refuses if it is, or if the panel is.

    Without `changes` it makes nothing. Then there may be no lock to hold, and so no app that's running."""
    lock = service() / "lock"
    if changes:
        service().mkdir(parents=True, exist_ok=True, mode=0o700)
    with lock.open("ab" if changes else "rb") if changes or lock.exists() else nullcontext() as file:
        if file and not files.take(file, PATIENCE):
            stop("ae is running. Nothing was changed.",
                 "Press Ctrl-C in the window where `ae app` runs, and run this again.")
        for note in (settings.data_dir() / "panels").glob("*.txt"):
            if is_open(note):
                stop("ae is open in another window. Nothing was changed.",
                     "Close ae there (Something else, then Close ae), and run this again. Agents can stay open.")
        if (service() / DATABASE).is_symlink() and not database().exists():
            stop(f"The app's data is in {database()}, and that isn't there now. Nothing was changed.")
        if changes:
            updates().mkdir(exist_ok=True, mode=0o700)
        yield file


def is_open(note: Path) -> bool:
    """Whether the panel that left this note is still there. It keeps it open, which on Windows is enough to tell."""
    if WINDOWS:
        return _is_kept_open(note)
    if not note.stem.isdigit():
        return False
    try:
        began = subprocess.run(["ps", "-o", "lstart=", "-p", note.stem], capture_output=True, text=True,
                               env={**os.environ, "LC_ALL": "C"}).stdout
        return datetime.strptime(" ".join(began.split()), "%a %b %d %H:%M:%S %Y").timestamp() <= note.stat().st_mtime
    except (OSError, ValueError):
        return False


@contextmanager
def stops_noted() -> Iterator[list[int]]:
    """Ctrl-C or a closed window is only noted in here: things have to be put back first. The programs that this
    started do end at once by it."""
    asked: list[int] = []
    names = ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK")
    before = {one: signal.signal(one, lambda number, _: asked.append(number))
              for one in (getattr(signal, name) for name in names if hasattr(signal, name))}
    try:
        yield asked
    finally:
        for one, handler in before.items():
            signal.signal(one, handler)


# The new code, and installing it.


def git(*words: str, apart: bool = False) -> str:
    """With `apart`, Ctrl-C doesn't reach it, so it's never stopped halfway through changing files."""
    more: dict[str, Any] = {}
    if apart:
        more = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
    try:
        done = subprocess.run(["git", *words], cwd=REPO, capture_output=True, encoding="utf-8", errors="replace", **more)
    except OSError as error:
        raise AeError(f"git wouldn't run: {error}") from error
    if done.returncode:
        raise AeError(f"git couldn't do it (git {words[0]}): {done.stderr.strip() or 'it was stopped.'}")
    return done.stdout.rstrip("\n")


def check_code() -> None:
    """The owner's own work in there is never touched, so with any of that it stops."""
    try:
        inside = git("rev-parse", "--show-prefix")
    except AeError as error:
        raise AeError(f"{REPO} isn't a clone from GitHub. Nothing was changed.", str(error)) from error
    if inside:
        stop(f"{REPO} isn't a clone from GitHub. Nothing was changed.")
    branch = git("branch", "--show-current")
    if branch != "main":
        stop(f"The code in {REPO} is on {f'the branch {branch}' if branch else 'no branch'}, and not on main. Nothing was changed.",
             "Switch it to main, then run this again.")
    if changed := git("status", "--porcelain", "--untracked-files=normal").splitlines():
        more = f"\n  and {len(changed) - 10} more" if len(changed) > 10 else ""
        stop(f"The code in {REPO} has changes of its own. Nothing was changed.\n"
             + "\n".join(f"  {one}" for one in changed[:10]) + more,
             "Commit them on a branch or move them away, then run this again.")


def get_code() -> None:
    git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main")
    if ahead := git("rev-list", "refs/remotes/origin/main..HEAD").split():
        stop(f"main in {REPO} has {len(ahead)} commit{'' if len(ahead) == 1 else 's'} that GitHub's main doesn't have.",
             "Put them on a branch of their own, then run this again.")
    # Otherwise git replaces a file of the owner's own that's ignored here, if main has one there now.
    git("merge", "--quiet", "--ff-only", "--no-autostash", "--no-overwrite-ignore", "refs/remotes/origin/main", apart=True)


def install(lock: BinaryIO, folder: Path) -> None:
    """In that folder, with the installer that came with the new code. It goes by install.txt, as it always does."""
    folder.mkdir(parents=True)
    env = {**os.environ, "AE_UPDATING": str(folder)}
    if WINDOWS:
        code = programs.call(["powershell", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File",
                              str(REPO / "install.ps1")], env)
    else:
        # All that it starts has these two open. So this waits until the last of them has ended, and if this is
        # killed the app still can't be opened before then.
        read, write = os.pipe()
        with open(read, "rb") as until_all_ended:
            try:
                code = subprocess.call(["/bin/bash", str(REPO / "install.sh")], env=env, pass_fds=(write, lock.fileno()))
            finally:
                os.close(write)
            until_all_ended.read()
    if code:
        raise AeError("The new ae couldn't be installed. What was said about it is above.")


def runs(program: Path) -> None:
    _try([str(starter(program)), "--help"], {"PYTHONDONTWRITEBYTECODE": "1"})  # it may only be a look: see `go_back`


def cut_off_agents(program: Path) -> list[str]:
    """Agents may stay open during an update. The new ae knows which of them it doesn't hear."""
    try:
        done = subprocess.run([str(starter(program)), "list", "--json"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, encoding="utf-8", timeout=LISTS_WITHIN)
        return [one["name"] for one in json.loads(done.stdout)["agents"] if one.get("open_again")]
    except (AeError, OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return []  # that's no reason to call the update a failure


def starts(program: Path, data: Path) -> None:
    """Whether it runs, and opens a copy of that data and serves the page. No agent begins."""
    runs(program)
    for one in updates().glob("trial-*"):  # from one that was cut off
        forget(one)
    trial = updates() / f"trial-{secrets.token_hex(3)}"
    try:
        shutil.copytree(data, trial / "service", symlinks=True)
        python = program / "Scripts" / "python.exe" if WINDOWS else program / "bin" / "python"
        _try([str(python), "-I", str(REPO / "scripts" / "starts.py")], {"AE_DATA_DIR": str(trial)})
    finally:
        forget(trial)


def _try(command: list[str], env: dict[str, str]) -> None:
    try:
        done = subprocess.run(command, env={**os.environ, **env}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", timeout=STARTS_WITHIN)
    except subprocess.TimeoutExpired as error:
        raise AeError(f"ae didn't start within {STARTS_WITHIN} seconds.") from error
    except OSError as error:
        raise AeError(f"This laptop wouldn't run {command[0]}: {error}") from error
    if done.returncode:
        raise AeError("ae doesn't start:\n" + "\n".join(done.stdout.strip().splitlines()[-10:]))


def stop(what: str, next_step: str = "") -> NoReturn:
    raise AeError(what, next_step)


def main(args: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
    parser = argparse.ArgumentParser(prog="update", description=(
        "Update ae to what's on GitHub's main, or with --back go back to the ae from before the last update, with "
        "the app's data from then. Close the app first."))
    parser.add_argument("--uv", required=True, help=argparse.SUPPRESS)
    parser.add_argument("--back", action="store_true", help="go back. It says what that means and asks first")
    given = parser.parse_args(args)
    does: Callable[[str], None] = go_back if given.back else update
    try:
        does(given.uv)
    except AeError as error:
        say("\n".join(filter(None, (str(error), error.next_step))))
        return 1
    except OSError as error:
        say(f"{error}\nNothing was changed.")
        return 1
    except KeyboardInterrupt:
        say("\nStopped. Nothing was changed.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
