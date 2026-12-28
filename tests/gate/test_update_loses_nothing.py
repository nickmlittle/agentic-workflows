"""Updating ae and going back (`scripts/update.py`): there's always an ae that works, with all of its data.

Most use a stand-in for the ae that's installed, in this process. The last one runs the real scripts from start to
end, with only uv made up.
"""

import importlib.util
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest
from outside import Killed

from ae import files, owner
from ae.errors import AeError
from ae.service import schema
from ae.service.store import Store

WINDOWS = sys.platform == "win32"
REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "update.py"
MORE = "ALTER TABLE project ADD COLUMN colour TEXT NOT NULL DEFAULT 'green'"  # what the next ae does to the data


def tree(folder):
    """All that's in a folder but the lock, which is there or not."""
    return {
        one.relative_to(folder).as_posix(): os.readlink(one) if one.is_symlink() else one.read_bytes()
        for one in folder.rglob("*") if (one.is_symlink() or one.is_file()) and one.name != "lock"
    }


def words(db):
    with closing(sqlite3.connect(db)) as it:
        return [text for (text,) in it.execute("SELECT text FROM entry WHERE by = 'owner' ORDER BY place")]


class Laptop:
    """An ae that says which one it is, in a file. A `new` one has one more step for the data."""

    def __init__(self, home, monkeypatch, capsys):
        found = importlib.util.spec_from_file_location("update_script", SCRIPT)
        self.script = importlib.util.module_from_spec(found)
        found.loader.exec_module(self.script)
        self.patch, self.capsys, self.steps = monkeypatch, capsys, schema.STEPS
        self.program, self.bin = home / "tools" / "agentic-workflows", home / "bin"
        self.data = home / ".local" / "share" / "ae"
        self.service, self.db = self.data / "service", self.data / "service" / "ae.db"
        self.next = "new"
        self.is_installed("old")
        monkeypatch.setenv("UV_TOOL_BIN_DIR", str(self.bin))
        for name, does in {
            "installed": lambda uv: (self.program, self.bin), "check_code": lambda: None, "get_code": lambda: None,
            "install": lambda lock: self.is_installed(self.next), "runs": lambda bin: self.is_whole(),
            "starts": lambda program, bin, data: self.starts(data),
            "on_disk": lambda: None,  # only a power cut tells the difference, and it waits for the whole laptop
        }.items():
            monkeypatch.setattr(self.script, name, does)

    def is_installed(self, which):
        shutil.rmtree(self.program, ignore_errors=True)
        place = self.program / "lib" / "python3.12" / "site-packages"
        (place / "ae").mkdir(parents=True)
        (place / "ae" / "which.txt").write_text(which)
        (place / f"only_{which}.py").write_text(which)
        self.bin.mkdir(exist_ok=True)
        (self.bin / "ae").write_text(which)

    @property
    def which(self):
        return (self.program / "lib" / "python3.12" / "site-packages" / "ae" / "which.txt").read_text()

    def is_whole(self):
        found = [one.name for one in self.program.rglob("only_*.py")]
        if found != [f"only_{self.which}.py"] or (self.bin / "ae").read_text() != self.which:
            raise AeError("It's in pieces.")

    def starts(self, data):
        self.is_whole()
        with self.patch.context() as patch:
            patch.setattr(schema, "STEPS", self.steps if self.which == "old" else (*self.steps, (MORE,)))
            copy = data.parent / "tried"
            shutil.copytree(data, copy, ignore=shutil.ignore_patterns("lock"))
            Store(copy / "ae.db").close()
            shutil.rmtree(copy)

    def says(self, text):
        """The app that's installed is opened, and the owner says something."""
        self.is_whole()
        with self.patch.context() as patch:
            patch.setattr(schema, "STEPS", self.steps if self.which == "old" else (*self.steps, (MORE,)))
            store = Store(self.db)
            projects = store.state()["conversations"]
            chat = projects[0]["id"] if projects else store.make_project("Garden")["conversation"]["id"]
            store.say(chat, text, text)
            store.close()
        self.script.settle(self.db)  # the same data, but as a backup leaves the file. For comparing it
        place = self.service / "places" / "garden"
        place.mkdir(parents=True, exist_ok=True)
        (place / f"{text}.txt").write_text(text)

    def run(self, *args):
        code = self.script.main(["--uv", "uv", *args])
        self.said = self.capsys.readouterr().out
        return code

    def back(self, answer="y"):
        with self.patch.context() as patch:
            patch.setattr(owner, "can_be_asked", lambda: True)
            patch.setattr("builtins.input", lambda _: answer)
            return self.run("--back")

    def all(self):
        return tree(self.program), tree(self.bin), tree(self.service)

    def is_now(self, which, *said):
        """It's this ae, whole, with exactly this data, and it opens."""
        assert self.which == which
        assert words(self.db) == list(said)
        assert sorted(one.stem for one in (self.service / "places" / "garden").iterdir()) == sorted(said)
        self.starts(self.service)
        assert not self.script.load()["doing"]


@pytest.fixture
def laptop(home, monkeypatch, capsys):
    laptop = Laptop(home, monkeypatch, capsys)
    laptop.says("before")
    return laptop


def killed(*_, **__):
    raise Killed


def test_going_back_gives_the_old_ae_with_the_old_data_and_keeps_the_newer(laptop):
    assert laptop.run() == 0 and "ae app" in laptop.said, laptop.said
    laptop.says("after")
    laptop.is_now("new", "before", "after")
    with pytest.raises(AeError, match="newer ae"):
        schema.connect(laptop.db)  # so the old one needs the old data

    assert laptop.back() == 0, laptop.said

    laptop.is_now("old", "before")
    assert "won't be in there" in laptop.said and "ae app" in laptop.said
    (kept,) = [line for line in laptop.said.splitlines() if "is kept in" in line and "Went back" in line]
    assert words(Path(kept.partition("kept in ")[2].rstrip(".")) / "ae.db") == ["before", "after"]
    assert laptop.back() == 1 and "no update to go back from" in laptop.said
    laptop.is_now("old", "before")


@pytest.mark.parametrize("answer", ["", "n", "later", None])
def test_only_a_yes_goes_back(laptop, answer):
    laptop.run()
    laptop.says("after")
    was = laptop.all()
    assert (laptop.run("--back") if answer is None else laptop.back(answer)) == 1
    assert "Nothing was changed" in laptop.said and "won't be in there" in laptop.said
    assert laptop.all() == was
    assert laptop.back() == 0  # it still can


def test_refuses_while_the_app_runs_and_not_after_it_was_killed(laptop):
    laptop.run()
    laptop.says("after")
    (laptop.service / "address").write_text("127.0.0.1:8137")
    was = tree(laptop.data), laptop.all()
    laptop.patch.setattr(laptop.script, "PATIENCE", 0)
    with files.lock(laptop.service / "lock", 0) as mine:
        assert mine
        for go in (laptop.run, laptop.back):
            assert go() == 1 and "ae is running" in laptop.said
    assert (tree(laptop.data), laptop.all()) == was
    assert laptop.back() == 0, laptop.said


def test_the_app_cannot_be_opened_before_it_is_done(laptop):
    tried = []

    def look(*_):
        with files.lock(laptop.service / "lock", 0) as free:
            tried.append(free)

    install = laptop.script.install
    laptop.patch.setattr(laptop.script, "get_code", look)
    laptop.patch.setattr(laptop.script, "install", lambda lock: (look(), install(lock)))
    assert laptop.run() == 0 and tried == [False, False]


def breaks(laptop, error):
    def install(lock):
        """The old one is gone, and half of the new one is there."""
        laptop.is_installed("new")
        next(laptop.program.rglob("only_new.py")).unlink()
        (laptop.bin / "ae").unlink()
        raise error("No room left")

    return install


@pytest.mark.parametrize("part", ["is_sound", "get_code", "install", "starts", "stopped"])
def test_whatever_fails_the_ae_from_before_is_back(laptop, part):
    laptop.run()  # there's one to go back from already, and that has to stay
    laptop.says("after")
    laptop.next = "newest"
    was = laptop.all()

    def fails(*_):
        raise AeError("No room left")

    with laptop.patch.context() as patch:
        if part == "stopped":
            patch.setattr(laptop.script, "install", lambda lock: (laptop.is_installed("newest"), signal.raise_signal(signal.SIGINT)))
        else:
            patch.setattr(laptop.script, part, breaks(laptop, AeError) if part == "install" else fails)
        assert laptop.run() == 1

    assert ("stopped" if part == "stopped" else "No room left") in laptop.said
    assert laptop.all() == was
    laptop.is_now("new", "before", "after")
    assert laptop.back() == 0, laptop.said
    laptop.is_now("old", "before")


@pytest.mark.parametrize("part", ["get_code", "install", "starts"])
@pytest.mark.parametrize("then", [(), ("--back",)])
def test_an_update_that_was_killed_is_put_right_by_the_next_run(laptop, part, then):
    with laptop.patch.context() as patch:
        patch.setattr(laptop.script, "put_back", killed)  # nothing gets to do anything any more
        patch.setattr(laptop.script, part, breaks(laptop, Killed) if part == "install" else killed)
        with pytest.raises(Killed):
            laptop.run()

    assert laptop.run(*then) == 0 and "cut off" in laptop.said, laptop.said

    laptop.is_now("old" if then else "new", "before")
    if not then:
        assert laptop.back() == 0
        laptop.is_now("old", "before")


def test_what_was_said_after_an_update_was_killed_stays(laptop):
    """All was installed but it wasn't noted yet, and then the owner opened the app."""
    with laptop.patch.context() as patch:
        patch.setattr(laptop.script, "put_back", killed)
        patch.setattr(laptop.script, "starts", killed)
        with pytest.raises(Killed):
            laptop.run()
    laptop.says("since")
    assert laptop.run("--back") == 0 and "used since" in laptop.said
    laptop.is_now("new", "before", "since")
    assert laptop.back() == 0
    laptop.is_now("old", "before")


@pytest.mark.parametrize("part, when, ends", [
    ("Copy.put_program", "before", "new"), ("Copy.put_program", "after", "new"),
    ("look", "after", "new"),  # as it's about to swap the data
    ("Copy.put_other_data", "before", "old"), ("Copy.put_other_data", "after", "old"),
])
def test_going_back_that_was_killed_is_all_or_nothing(laptop, part, when, ends):
    laptop.run()
    laptop.says("after")
    owner_of = laptop.script.Copy if part.startswith("Copy.") else laptop.script
    name = part.rpartition(".")[2]
    really, times = getattr(owner_of, name), []

    def dies(*args):
        times.append(1)
        done = really(*args) if when == "after" else None
        if name == "look" and len(times) < 2:  # the first is before anything changes
            return done
        raise Killed

    with laptop.patch.context() as patch:
        patch.setattr(laptop.script, "put_back", killed)
        patch.setattr(owner_of, name, dies)
        with pytest.raises(Killed):
            laptop.back()

    assert laptop.run("--back") == 0 and "cut off" in laptop.said, laptop.said
    laptop.is_now(ends, *(["before", "after"] if ends == "new" else ["before"]))


@pytest.mark.parametrize("part", ["put_program", "put_database", "put_other_data"])
def test_going_back_that_fails_leaves_the_newer_ae_and_data(laptop, part):
    laptop.run()
    laptop.says("after")
    was = laptop.all()
    really, times = getattr(laptop.script.Copy, part), []

    def fails_once(*args):
        times.append(1)
        really(*args)
        if len(times) == 1:
            raise OSError("No room left")

    laptop.patch.setattr(laptop.script.Copy, part, fails_once)
    assert laptop.back() == 1 and "No room left" in laptop.said
    assert laptop.all() == was
    laptop.is_now("new", "before", "after")
    assert laptop.back() == 0


def test_the_same_ae_once_more_does_not_replace_the_one_to_go_back_to(laptop):
    laptop.run()
    assert laptop.run() == 0 and "newest" in laptop.said
    assert laptop.back() == 0
    laptop.is_now("old", "before")


def test_what_an_app_that_was_killed_had_not_put_away_is_in_the_backup(laptop):
    """What it said last is only in the file beside the database."""
    laptop.run()
    laptop.back()
    lives = Store(laptop.db)
    lives.say(lives.state()["conversations"][0]["id"], "last words", "2")
    copy = laptop.data / "copy"
    shutil.copytree(laptop.service, copy, ignore=shutil.ignore_patterns("*-shm", "lock"))
    lives.close()
    for one in laptop.service.glob("ae.db*"):
        one.unlink()
    for one in copy.glob("ae.db*"):
        shutil.copy(one, laptop.service)
    assert (laptop.service / "ae.db-wal").stat().st_size
    laptop.next = "newest"
    assert laptop.run() == 0
    assert words(Path(laptop.script.Copy(laptop.script.load()["last"]).data) / "ae.db") == ["before", "last words"]


# The folder with the code.


@pytest.fixture
def code(laptop, repo, origin, git, tmp_path):
    """`repo` is that folder, and GitHub's main has one commit more."""
    found = importlib.util.spec_from_file_location("the_real_one", SCRIPT)
    real = importlib.util.module_from_spec(found)
    found.loader.exec_module(real)
    for name in ("check_code", "get_code"):
        laptop.patch.setattr(laptop.script, name, getattr(real, name))
    real.REPO = repo
    other = tmp_path / "other"
    git("clone", "-q", str(origin), str(other), cwd=tmp_path)
    (other / "readme.txt").write_text("newer\n")
    git("commit", "-qam", "Newer", cwd=other)
    git("push", "-q", cwd=other)
    return repo


def test_gets_the_code_only_into_a_clean_main_and_throws_nothing_away(laptop, code, git):
    def refuses(what):
        was, status, head = laptop.all(), git("status", "--porcelain", cwd=code), git("rev-parse", "HEAD", cwd=code)
        assert laptop.run() == 1 and what in laptop.said, laptop.said
        assert laptop.all() == was
        assert (git("status", "--porcelain", cwd=code), git("rev-parse", "HEAD", cwd=code)) == (status, head)

    (code / "idea.txt").write_text("Mine")
    refuses("changes of its own")
    git("switch", "-qc", "idea", cwd=code)
    git("add", ".", cwd=code)
    git("commit", "-qm", "Idea", cwd=code)
    refuses("on the branch idea")
    git("switch", "-q", "main", cwd=code)
    git("merge", "-q", "idea", cwd=code)
    refuses("1 commit that GitHub's main doesn't have")
    git("reset", "-q", "--keep", "HEAD~1", cwd=code)
    assert laptop.run() == 0, laptop.said
    assert (code / "readme.txt").read_text() == "newer\n" and laptop.which == "new"


# The real scripts, from start to end.

UV = """
import json, os, shutil, subprocess, sys, venv
from pathlib import Path

here, args, windows = Path(__file__).parent, sys.argv[1:], os.name == "nt"
tools, bin = Path(os.environ["UV_TOOL_DIR"]), Path(os.environ["UV_TOOL_BIN_DIR"])
program = tools / "agentic-workflows"
python = program / ("Scripts/python.exe" if windows else "bin/python")
if args[:2] == ["tool", "dir"]:
    print(tools)
elif args[:2] == ["python", "find"]:
    print(sys.executable)
elif args[0] == "run":
    sys.exit(subprocess.call([sys.executable, *args[args.index("python") + 1:]]))
elif args[:2] == ["tool", "list"] and program.exists():
    print("agentic-workflows v0.1.0")
elif args[:2] == ["tool", "install"]:
    shutil.rmtree(program, ignore_errors=True)
    if (here / "breaks").exists():
        sys.exit("No room left")
    venv.create(program, symlinks=not windows)
    (place,) = [*program.glob("lib/python*/site-packages"), *program.glob("Lib/site-packages")]
    shutil.copytree(Path(args[-1]) / "src" / "ae", place / "ae", ignore=shutil.ignore_patterns("__pycache__"))
    (place / "others.pth").write_text((here / "others.txt").read_text(encoding="utf-8"), encoding="utf-8")
    bin.mkdir(parents=True, exist_ok=True)
    if windows:
        (bin / "ae.cmd").write_text(f'@"{python}" -m ae.cli %*\\n')
    else:
        (bin / "ae").write_text(f'#!/bin/sh\\nexec "{python}" -m ae.cli "$@"\\n')
        (bin / "ae").chmod(0o755)
"""


def test_the_real_scripts_from_an_ae_that_was_installed_before_they_existed(home, tmp_path, git, monkeypatch, capsys):
    folder, code, parts = tmp_path / "allowed tools", tmp_path / "code", tmp_path / "uv parts"
    parts.mkdir()
    (parts / "uv.py").write_text(UV)
    (parts / "others.txt").write_text(str(Path(pytest.__file__).parents[1]) + "\n", encoding="utf-8")
    uv = parts / ("uv.cmd" if WINDOWS else "uv")
    uv.write_text(f'@"{sys.executable}" "{parts / "uv.py"}" %*\n' if WINDOWS
                  else f'#!/bin/sh\nexec "{sys.executable}" "{parts / "uv.py"}" "$@"\n')
    uv.chmod(0o755)
    memory = home / ".config" / "ae" / "install.txt"
    memory.parent.mkdir(parents=True)
    memory.write_text(f"folder={folder}\nuv={uv}\npython=\n", encoding="utf-8")
    monkeypatch.setenv("PATH", f"{folder / 'bin'}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("UV_TOOL_DIR", str(folder / "tools"))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(folder / "bin"))

    # GitHub's main has a newer one, which changes the form of the data.
    shutil.copytree(REPO / "src", code / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(REPO / "scripts", code / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("install.sh", "install.ps1", "update.sh", "update.ps1"):
        shutil.copy2(REPO / name, code / name)
    git("init", "-qb", "main", cwd=code)
    git("config", "core.autocrlf", "false", cwd=code)
    git("add", ".", cwd=code)
    git("commit", "-qm", "Old", cwd=code)
    subprocess.run([sys.executable, str(parts / "uv.py"), "tool", "install", str(code)], check=True)
    place = code / "src" / "ae" / "service" / "schema.py"
    place.write_bytes(place.read_bytes() + f'\nSTEPS = (*STEPS, ("{MORE}",))\n'.encode())
    for name in ("update.sh", "update.ps1", "scripts/update.py"):  # these change while they run
        (code / name).write_bytes(b"# One more line in front.\n" * 40 + (code / name).read_bytes()
                                  if name == "update.sh" else (code / name).read_bytes() + b"\n# One more line.\n")
    git("commit", "-qam", "New", cwd=code)
    git("clone", "-q", "--bare", str(code), str(tmp_path / "github.git"), cwd=tmp_path)
    git("remote", "add", "origin", str(tmp_path / "github.git"), cwd=code)
    git("reset", "-q", "--hard", "HEAD~1", cwd=code)

    service = home / ".local" / "share" / "ae" / "service"
    store = Store(service / "ae.db")
    store.say(store.make_project("Garden")["conversation"]["id"], "before", "1")
    store.close()

    def run(name, *args):
        if WINDOWS:
            command = ["powershell", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File", str(code / f"{name}.ps1"), *args]
        else:
            command = ["/bin/bash", str(code / f"{name}.sh"), *(f"--{one[1:].lower()}" for one in args)]
        done = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8", errors="replace", cwd=tmp_path)
        return done.returncode, done.stdout

    def version():
        with closing(sqlite3.connect(service / "ae.db")) as it:
            return it.execute("PRAGMA user_version").fetchone()[0]

    program = folder / "tools" / "agentic-workflows"
    was = tree(program)
    with files.lock(service / "lock", 0):
        for command in (("update",), ("update", "-Back"), ("install", "-Yes")):
            code_, said = run(*command)
            assert code_ == 1 and "ae is running. Nothing was changed." in said, said
    assert tree(program) == was and git("log", "-1", "--format=%s", cwd=code) == "Old"

    (parts / "breaks").touch()
    code_, said = run("update")
    assert code_ == 1 and "No room left" in said and "as they were" in said, said
    assert {name: text for name, text in tree(program).items() if "__pycache__" not in name} == {
        name: text for name, text in was.items() if "__pycache__" not in name}
    (parts / "breaks").unlink()

    code_, said = run("update")
    assert code_ == 0 and "Updated." in said, said
    assert "STEPS = (*STEPS," in next(program.rglob("ae/service/schema.py")).read_text(encoding="utf-8")
    assert version() == len(schema.STEPS)  # the update itself leaves the data alone
    assert str(folder) in memory.read_text(encoding="utf-8-sig")
    python = program / ("Scripts/python.exe" if WINDOWS else "bin/python")
    opens = [str(python), "-I", str(code / "scripts" / "starts.py")]
    subprocess.run(opens, check=True)
    assert version() == len(schema.STEPS) + 1

    code_, said = run("update", "-Back")
    assert code_ == 1 and "won't be in there" in said and "Only the owner" in said, said
    assert version() == len(schema.STEPS) + 1

    # With someone to answer, which takes a real terminal otherwise.
    found = importlib.util.spec_from_file_location("update_for_real", code / "scripts" / "update.py")
    script = importlib.util.module_from_spec(found)
    found.loader.exec_module(script)
    monkeypatch.setattr(script.owner, "can_be_asked", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "yes")
    monkeypatch.setattr(script, "installed", lambda _: (program, folder / "bin"))
    assert script.main(["--uv", str(uv), "--back"]) == 0, capsys.readouterr().out
    assert version() == len(schema.STEPS) and words(service / "ae.db") == ["before"]
    subprocess.run(opens, check=True)
    assert version() == len(schema.STEPS)
    assert json.loads((service.parent / "updates" / "state.json").read_text()) == {"last": None, "doing": None}
