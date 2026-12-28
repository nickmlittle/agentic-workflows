"""Update ae, or go back to the one from before the last update. `update.sh` and `update.ps1` start this.

It runs on a Python apart from the ae that it replaces, and everything it needs is loaded before the code here
changes. So it uses only what comes with Python, and the parts of ae that do too.

How nothing is lost:

- It holds the app's own lock from the first look to the end, so the app can't be opened meanwhile.
- Before anything changes there's a whole copy of the ae that's installed and of the app's data, in `updates` beside
  that data. Going back uses that copy, so it needs neither the network nor to know which commit it was.
- An update never touches the data: whether the new ae opens it is tried on a copy.
- `state.json` says what's going on. If that's cut off, even by a power cut, the next run first puts things right.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
import shutil
import signal
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing, contextmanager, suppress
from datetime import datetime
from pathlib import Path
from typing import Any, BinaryIO, Callable, Iterator, NoReturn

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from ae import files, owner, settings  # noqa: E402
from ae.errors import AeError  # noqa: E402

WINDOWS = sys.platform == "win32"
AGAIN = r"powershell -ExecutionPolicy RemoteSigned -File .\update.ps1" if WINDOWS else "./update.sh"
INSTALL = "install.ps1" if WINDOWS else "./install.sh"
NAME = "agentic-workflows"  # what uv calls ae
PATIENCE = 1.0  # seconds, for an app that's just closing
STARTS_WITHIN = 120  # seconds, on a slow laptop that looks through each new program first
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
        if said := recover():
            say(said)
        check_code()
        program, bin = installed(uv)
        say("Backing up the app's data and the ae that's installed.")
        before = Copy.make(program, bin)
        with stops_noted() as asked:
            state = {**load(), "doing": {"what": "update", "before": before.name, "was": look(database())}}
            save(state)
            try:
                for what, step in (
                    ("Getting the new code from GitHub.", get_code),
                    ("Installing it.", lambda: install(lock)),
                    ("Checking that it starts.", lambda: starts(program, bin, before.data)),
                ):
                    say(what)
                    step()
                    if asked:
                        raise AeError("It was stopped.")
                new = not before.is_same_ae()
                save({"last": before.name if new else state["last"], "doing": None})
            except BaseException as error:
                put_back(error, before)
            if new:
                forget_old_programs(before.name)
                say("Updated. To open the app again: ae app\n"
                    f"To go back to the ae from before: {AGAIN} {'-Back' if WINDOWS else '--back'}")
            else:
                before.remove()  # or going back would no longer reach the ae before this one
                say("You had the newest ae already. To open the app again: ae app")


def go_back(uv: str) -> None:
    with app_closed():
        if said := recover():
            say(f"{said}\nIf you still want to go back, run this again.")
            return
        last = load()["last"]
        if not last or not (old := Copy(last)).is_whole():
            stop("There's no update to go back from. Nothing was changed.")
        program, bin = installed(uv)
        if (program, bin) != (old.program, old.bin):
            stop(f"ae was in {old.program} before the last update, and now it's in {program}. Nothing was changed.",
                 "Install it where it was, then run this again.")
        ask(old)
        say("Keeping the data as it is now.")
        newer = Copy.make(program, bin)
        with stops_noted() as asked:
            state = {**load(), "doing": {"what": "back", "before": newer.name, "was": look(database())}}
            save(state)
            try:
                say("Putting back the ae from before.")
                old.put_program()
                runs(bin)
                if asked:
                    raise AeError("It was stopped.")
                old.put_database(state)
                old.put_other_data()
                save({"last": None, "doing": None})
            except BaseException as error:
                put_back(error, newer, data=True)
            forget_old_programs("")
            say(f"Went back. {newer.is_kept()}\nTo open the app again: ae app")


def ask(old: Copy) -> None:
    say(f"This puts back the ae from before the update of {old.made}, with the app's data from then.\n"
        "What was said and done in the app since then won't be in there: messages, decisions and pieces of work.\n"
        "Merges, tickets and settings stay as they are now.\n"
        f"The newer data is kept, in a folder of its own in {updates()}.")
    if not owner.can_be_asked():
        stop("Only the owner can say yes to that, in a terminal. Nothing was changed.", "Run this in a terminal of your own.")
    try:
        answer = input("Go back? [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("y", "yes"):
        stop("Nothing was changed.")


def put_back(why: BaseException, before: Copy, data: bool = False) -> NoReturn:
    """Everything as it was, and then say what went wrong."""
    what = f"{why or type(why).__name__}"
    if isinstance(why, AeError) and why.next_step:
        what += f"\n{why.next_step}"
    say(f"{what}\nPutting back the ae from before.")
    try:
        state = load()
        before.put_program()
        if data:
            if look(database()) != state["doing"]["was"]:
                before.put_database()
            before.put_other_data()
        save({**state, "doing": None})
    except BaseException as error:
        raise AeError(
            f"Not everything could be put back: {error or type(error).__name__}",
            f"It's all in {before.folder}. Close other programs that use ae, and run {AGAIN} again: it goes on with this first.",
        ) from why
    before.remove()
    try:
        runs(before.bin)
    except AeError as error:
        raise AeError(f"The ae from before is back, but: {error}", f"Run {INSTALL} to install it again.") from why
    raise AeError("It didn't work. The ae and the data from before are as they were. To open the app: ae app") from why


def recover() -> str:
    """Put right what was cut off, such as by a power cut. What it did, or nothing if nothing was going on."""
    state = load()
    if not state["doing"]:
        return ""
    say(f"{'Going back' if state['doing']['what'] == 'back' else 'The last update'} was cut off. Putting that right first.")
    try:
        with stops_noted():
            return put_right(state)
    except (OSError, AeError) as error:
        raise AeError(
            f"That didn't work: {error}",
            f"What was there before is in {updates() / state['doing']['before']}. Close other programs that use ae, "
            "and run this again.") from error


def put_right(state: State) -> str:
    doing = state["doing"]
    before, now = Copy(doing["before"]), look(database())
    back = doing["what"] == "back"
    old = Copy(state["last"]) if back else before
    if back and now != doing["was"] and now == doing.get("placed", doing["was"]):
        old.put_program()
        old.put_other_data()
        save({"last": None, "doing": None})
        forget_old_programs("")
        return f"It's done now: the ae and the data from before the update are back. {before.is_kept()}"
    if now == doing["was"]:
        before.put_program()
        if back:
            before.put_other_data()
        save({**state, "doing": None})
        before.remove()
        return "The ae and the data are as they were before it."
    # The app was opened since. What was said then must stay, and so must the program that could open it.
    try:
        settle(database())
        starts(old.program, old.bin, service())
    except (AeError, OSError):
        old.put_program()
    if not back and not before.is_same_ae():
        state["last"] = before.name
    save({**state, "doing": None})
    return f"The app was used since then, so its data stays as it is now. The data from before is in {before.data}."


# What's kept from before.


class Copy:
    """The ae that was installed and the app's data, as they were at one moment."""

    def __init__(self, name: str) -> None:
        self.name, self.folder = name, updates() / name
        self.data = self.folder / "data"
        self._about: dict[str, str] | None = None

    @classmethod
    def make(cls, program: Path, bin: Path) -> Copy:
        """It only gets its name once it's whole."""
        half = updates() / "half"
        gone(half)
        half.mkdir(parents=True, mode=0o700)
        try:
            shutil.copytree(program, half / "program", symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
            (half / "bin").mkdir()
            for one in starters(bin):
                shutil.copy2(one, half / "bin", follow_symlinks=False)
            settle(database())
            (half / "data").mkdir(mode=0o700)
            for one in service().iterdir():
                if one.name in NOT_DATA:
                    continue
                if one.is_dir() and not one.is_symlink():
                    shutil.copytree(one, half / "data" / one.name, symlinks=True)
                else:
                    shutil.copy2(one, half / "data", follow_symlinks=False)
            is_sound(half / "data" / DATABASE)
            now = datetime.now()
            about = {"made": f"{now.day} {now:%B %Y at %H:%M}", "program": str(program), "bin": str(bin)}
            (half / "about.json").write_text(json.dumps(about), encoding="utf-8")
            name = stem = f"{now:%Y-%m-%d-%H%M%S}"
            count = 1
            while (updates() / name).exists():
                count += 1
                name = f"{stem}-{count}"
            files.insist(lambda: half.rename(updates() / name))
        except (OSError, AeError) as error:
            with suppress(OSError):
                gone(half)
            raise AeError(f"Couldn't make a backup: {error}", "Nothing was changed.") from error
        return cls(name)

    def is_whole(self) -> bool:
        return (self.folder / "about.json").is_file() and (self.folder / "program").is_dir()

    @property
    def about(self) -> dict[str, str]:
        if self._about is None:
            self._about = json.loads((self.folder / "about.json").read_text(encoding="utf-8"))
        return self._about

    @property
    def made(self) -> str:
        return self.about["made"]

    @property
    def program(self) -> Path:
        return Path(self.about["program"])

    @property
    def bin(self) -> Path:
        return Path(self.about["bin"])

    def is_kept(self) -> str:
        return f"The newer data is kept in {self.data}."

    def is_same_ae(self) -> bool:
        """Whether the ae that's installed now is no other than this one."""
        there, here = its_parts(self.program), its_parts(self.folder / "program")
        return bool(here) and there.keys() == here.keys() and all(is_same(there[one], here[one]) for one in here)

    def put_program(self) -> None:
        mirror(self.folder / "program", self.program)
        self.bin.mkdir(parents=True, exist_ok=True)
        for one in (self.folder / "bin").iterdir():
            if not is_same(one, self.bin / one.name):
                place(one, self.bin / one.name)

    def put_database(self, state: State | None = None) -> None:
        """All of it at one moment. What's put there is noted first in that state, to know it by later."""
        kept, there = self.data / DATABASE, database()
        settle(there)
        if (there.with_name(f"{DATABASE}-wal")).exists():
            raise AeError("Another program has the app's data open.")
        fresh = None
        if kept.exists():
            fresh = there.with_name(f"{DATABASE}.new")
            shutil.copy2(kept, fresh)
            with fresh.open("rb+") as file:
                os.fsync(file.fileno())
        if state is not None:
            state["doing"]["placed"] = look(fresh) if fresh else None
            save(state)
        if fresh:
            files.insist(lambda: os.replace(fresh, there))
        else:
            files.remove(there)

    def put_other_data(self) -> None:
        mirror(self.data, service(), apart=NOT_DATA | ITS_PARTS)

    def remove(self) -> None:
        """Only for one that's the same as what's in use."""
        with suppress(OSError):
            gone(self.folder)


def forget_old_programs(last: str) -> None:
    """A program is only needed to go back from the last update. The data of each stays."""
    for one in updates().iterdir():
        if one.is_dir() and one.name != last:
            with suppress(OSError):
                gone(one / "program")
                gone(one / "bin")


def starters(bin: Path) -> list[Path]:
    """`ae`, or `ae.exe` on Windows, in the folder that's on the PATH."""
    return [one for one in bin.iterdir() if one.stem == "ae"] if bin.is_dir() else []


def its_parts(program: Path) -> dict[str, Path]:
    """ae's own files, and which versions of others it has. uv writes the rest anew each time."""
    found = {}
    for place in (*program.glob("lib/python*/site-packages"), program / "Lib" / "site-packages"):
        if not place.is_dir():
            continue
        found.update({one.name: place for one in place.glob("*.dist-info")})
        for one in (place / "ae").rglob("*"):
            if one.is_file() and "__pycache__" not in one.parts:
                found[one.relative_to(program).as_posix()] = one
    return found


# Files.


def mirror(source: Path, target: Path, apart: set[str] = frozenset()) -> None:  # type: ignore[assignment]
    """Make the target the same. It only touches what differs, so it can go on where another one was cut off, and
    leaves alone what Windows keeps locked if that never changed."""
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
    if one.is_dir() and other.is_dir():
        return True  # for `its_parts`, where the name says it all
    return (one.is_file() and other.is_file() and one.stat().st_mode == other.stat().st_mode
            and filecmp.cmp(one, other, shallow=False))


def place(one: Path, there: Path) -> None:
    """Beside it first, then in its place, so there's never half a file."""
    if there.is_dir() and not there.is_symlink():
        gone(there)
    fresh = there.with_name(f"{there.name}.ae-new")
    gone(fresh)
    shutil.copy2(one, fresh, follow_symlinks=False)
    try:
        files.insist(lambda: os.replace(fresh, there))
    except PermissionError:
        # Windows doesn't replace a program that runs, but lets it have another name.
        aside = there.with_name(f"{there.name}.ae-old")
        gone(aside)
        os.replace(there, aside)
        os.replace(fresh, there)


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


def on_disk() -> None:
    if hasattr(os, "sync"):
        os.sync()


# The app's data.


def service() -> Path:
    return settings.data_dir().absolute() / "service"


def database() -> Path:
    return service() / DATABASE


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
    path = updates() / "state.json"
    try:
        return {"last": None, "doing": None, **json.loads(path.read_text(encoding="utf-8"))}
    except FileNotFoundError:
        return {"last": None, "doing": None}
    except ValueError as error:
        raise AeError(f"Can't read {path}: {error}", "Nothing was changed.") from error


def save(state: State) -> None:
    on_disk()  # what it tells of has to be there before it is
    path = updates() / "state.json"
    fresh = path.with_suffix(".new")
    with fresh.open("w", encoding="utf-8") as file:
        json.dump(state, file)
        file.flush()
        os.fsync(file.fileno())
    files.insist(lambda: os.replace(fresh, path))
    if not WINDOWS:  # which doesn't open a folder
        folder = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)


# Whether ae is open.


@contextmanager
def app_closed() -> Iterator[BinaryIO]:
    """Holds the app's lock, so it isn't running and can't be opened. Refuses if it is, or if the panel is."""
    service().mkdir(parents=True, exist_ok=True, mode=0o700)
    with (service() / "lock").open("ab") as file:
        if not files.take(file, PATIENCE):
            stop("ae is running. Nothing was changed.",
                 "Press Ctrl-C in the window where `ae app` runs, and run this again.")
        for note in (settings.data_dir() / "panels").glob("*.txt"):
            if is_open(note):
                stop("ae is open in another window. Nothing was changed.",
                     "Close ae there (Something else, then Close ae), and run this again. Agents can stay open.")
        updates().mkdir(exist_ok=True, mode=0o700)
        yield file


def is_open(note: Path) -> bool:
    """Whether the panel that left this note is still there. The installers look the same way."""
    if WINDOWS:
        try:
            note.unlink()
        except FileNotFoundError:
            pass
        except OSError:
            return True
        return False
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
    git("merge", "--quiet", "--ff-only", "refs/remotes/origin/main", apart=True)


def installed(uv: str) -> tuple[Path, Path]:
    """Where uv keeps the program, and the folder with the `ae` that starts it."""
    try:
        done = subprocess.run([uv, "tool", "dir"], capture_output=True, encoding="utf-8", errors="replace")
    except OSError as error:
        raise AeError(f"This laptop wouldn't run {uv}: {error}", "Nothing was changed.") from error
    program, bin = Path(done.stdout.strip()) / NAME, Path(os.environ["UV_TOOL_BIN_DIR"]).absolute()
    if done.returncode or not done.stdout.strip() or not program.is_dir() or not starters(bin):
        stop(f"ae isn't installed in {bin} yet. Nothing was changed.", f"Run {INSTALL} first.")
    return program, bin


def install(lock: BinaryIO) -> None:
    """With the installer that came with the new code. It goes by install.txt, as it always does."""
    env = {**os.environ, "AE_UPDATING": "1"}
    if WINDOWS:
        code = subprocess.call(["powershell", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File",
                                str(REPO / "install.ps1")], env=env)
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


def runs(bin: Path) -> None:
    ae = shutil.which("ae", path=str(bin))
    if not ae:
        raise AeError(f"There's no ae in {bin}.")
    _try([ae, "--help"], {})


def starts(program: Path, bin: Path, data: Path) -> None:
    """Whether it runs, and opens a copy of that data and serves the page. No agent begins."""
    runs(bin)
    trial = updates() / "trial"
    gone(trial)
    try:
        shutil.copytree(data, trial / "service", symlinks=True,
                        ignore=lambda folder, names: NOT_DATA & set(names) if Path(folder) == data else ())
        python = program / "Scripts" / "python.exe" if WINDOWS else program / "bin" / "python"
        _try([str(python), "-I", str(REPO / "scripts" / "starts.py")], {"AE_DATA_DIR": str(trial)})
    finally:
        with suppress(OSError):
            gone(trial)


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
