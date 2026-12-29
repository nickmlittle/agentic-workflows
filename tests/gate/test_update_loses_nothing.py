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
import threading
from contextlib import closing
from pathlib import Path

import pytest
from outside import Killed

from ae import files, installed, owner, service
from ae.commands import app
from ae.errors import AeError
from ae.service import schema, work
from ae.service.store import Store
from ae.sessions import program

WINDOWS = sys.platform == "win32"
REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "update.py"
MORE = "ALTER TABLE project ADD COLUMN colour TEXT NOT NULL DEFAULT 'green'"  # what the next ae does to the data
STARTER = "Scripts/ae.cmd" if WINDOWS else "bin/ae"


def tree(folder):
    """All that's in a folder but the lock, which is there or not."""
    return {
        one.relative_to(folder).as_posix(): os.readlink(one) if one.is_symlink() else one.read_bytes()
        for one in folder.rglob("*") if (one.is_symlink() or one.is_file()) and one.name != "lock"
    }


def words(db):
    with closing(sqlite3.connect(db)) as it:
        return [text for (text,) in it.execute("SELECT text FROM entry WHERE by = 'owner' ORDER BY place")]


def loaded(name):
    found = importlib.util.spec_from_file_location(name, SCRIPT)
    script = importlib.util.module_from_spec(found)
    found.loader.exec_module(script)
    return script


class Laptop:
    """An ae that says which one it is, in a file. A `new` one has one more step for the data.

    It's all laid out as uv does: `ae` on the PATH is a link to the program's own, or a copy of that on Windows."""

    def __init__(self, home, monkeypatch, capsys):
        self.script = loaded("update_script")
        self.patch, self.capsys, self.steps = monkeypatch, capsys, schema.STEPS
        self.tools, self.bin = home / "uv" / "tools", home / "bin"
        self.has_its_data_in(home / ".local" / "share" / "ae")
        self.next = "new"
        self.is_installed("old", self.tools, self.bin)  # by the installer, before there was an update.sh
        monkeypatch.setenv("UV_TOOL_BIN_DIR", str(self.bin))
        for name, does in {
            "places": lambda uv: (self.tools, self.bin), "check_code": lambda: None, "get_code": lambda: None,
            "install": lambda lock, folder: self.is_installed(self.next, folder / "tools", folder / "bin"),
            "_try": self.tries,
            # Only a power cut tells the difference, and these wait for the whole laptop.
            "on_disk": lambda folder: None, "moved": lambda folder: None,
        }.items():
            monkeypatch.setattr(self.script, name, does)

    def has_its_data_in(self, folder):
        self.data, self.service, self.db = folder, folder / "service", folder / "service" / "ae.db"

    def is_installed(self, which, tools, bin):
        program = tools / "agentic-workflows"
        shutil.rmtree(program, ignore_errors=True)
        place = program / "lib" / "python3.12" / "site-packages"
        (place / "ae").mkdir(parents=True)
        (place / "ae" / "which.txt").write_text(which)
        (place / f"only_{which}.py").write_text(which)
        own = program / STARTER
        own.parent.mkdir()
        own.write_text(str(program))
        bin.mkdir(exist_ok=True)
        there = bin / own.name
        there.unlink(missing_ok=True)
        shutil.copy2(own, there) if WINDOWS else there.symlink_to(own)

    @property
    def program(self):
        """The one that `ae` starts now."""
        return Path((self.bin / Path(STARTER).name).read_text())

    @property
    def which(self):
        return self.is_whole(self.program)

    @staticmethod
    def is_whole(program):
        place = program / "lib" / "python3.12" / "site-packages"
        which = (place / "ae" / "which.txt").read_text()
        if [one.name for one in place.glob("only_*.py")] != [f"only_{which}.py"]:
            raise AeError("It's in pieces.")
        return which

    def store(self, which, db):
        with self.patch.context() as patch:
            patch.setattr(schema, "STEPS", self.steps if which == "old" else (*self.steps, (MORE,)))
            return Store(db)

    def tries(self, command, env):
        """In place of the programs that the script starts to see whether an ae works."""
        which = self.is_whole(Path(command[0]).parents[1])
        if "AE_DATA_DIR" in env:
            assert Path(env["AE_DATA_DIR"]) != self.data
            self.store(which, Path(env["AE_DATA_DIR"]) / "service" / "ae.db").close()

    def opens(self):
        """What the owner gets if they type `ae app` right now. It's tried on a copy."""
        copy = self.data.parent / "tried"
        copy.mkdir()
        for one in self.service.glob("ae.db*"):
            shutil.copy(one, copy)
        self.store(self.which, copy / "ae.db").close()
        found = words(copy / "ae.db")
        shutil.rmtree(copy)
        return self.which, found

    def says(self, text):
        """The app that's installed is opened, and the owner says something."""
        store = self.store(self.which, self.db)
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
        return tree(self.tools.parent), tree(self.bin), tree(self.service)

    def is_now(self, which, *said):
        """It's this ae, whole, with exactly this data, and it opens."""
        assert self.opens() == (which, list(said))
        assert sorted(one.stem for one in (self.service / "places" / "garden").iterdir()) == sorted(said)
        assert not self.script.load()["doing"]

    def is_killed_at(self, name, time, when, go):
        """Right before or after it does this for the so-manieth time. Nothing gets to put anything back."""
        whose = self.script.Copy if hasattr(self.script.Copy, name) else self.script
        really, times = getattr(whose, name), []

        def dies(*args):
            times.append(1)
            if len(times) == time and when == "before":
                raise Killed
            done = really(*args)
            if len(times) == time:
                raise Killed
            return done

        with self.patch.context() as patch:
            patch.setattr(self.script, "put_back", killed)
            patch.setattr(whose, name, dies)
            with pytest.raises(Killed):
                go()
        self.capsys.readouterr()


def killed(*_, **__):
    raise Killed


@pytest.fixture
def laptop(home, monkeypatch, capsys):
    laptop = Laptop(home, monkeypatch, capsys)
    laptop.says("before")
    return laptop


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
    (laptop.service / "lock").unlink()  # `install.ps1` removes it
    (laptop.data / "panels").mkdir()
    (laptop.data / "panels" / "1.txt").touch()  # from a panel that was killed
    os.utime(laptop.data / "panels" / "1.txt", (1, 1))
    was = laptop.all(), sorted(laptop.data.rglob("*"))
    assert (laptop.run("--back") if answer is None else laptop.back(answer)) == 1
    assert "Nothing was changed" in laptop.said and "won't be in there" in laptop.said
    assert (laptop.all(), sorted(laptop.data.rglob("*"))) == was
    assert laptop.back() == 0  # it still can


def test_nor_does_it_make_anything_where_there_is_nothing_to_go_back_to(laptop, tmp_path):
    laptop.patch.setenv("AE_DATA_DIR", str(tmp_path / "fresh"))
    assert laptop.back() == 1 and "no update to go back from" in laptop.said
    assert not (tmp_path / "fresh").exists()


def test_what_came_in_between_the_yes_and_going_back_stays(laptop):
    laptop.run()
    laptop.next = "newest"

    def answers(_):
        laptop.patch.setattr(laptop.script.files, "take", lambda *_: True)  # as if that had just ended
        assert laptop.script.main(["--uv", "uv"]) == 0
        return "y"

    with laptop.patch.context() as patch:
        patch.setattr(owner, "can_be_asked", lambda: True)
        patch.setattr("builtins.input", answers)
        assert laptop.run("--back") == 1 and "came in between" in laptop.said
    laptop.is_now("newest", "before")


def test_an_app_that_was_starting_as_the_owner_went_back_leaves_the_old_data_alone(laptop, monkeypatch):
    """It's the newer ae, and it only gets the app's lock once going back is done."""
    laptop.run()
    laptop.says("after")
    newer, really = laptop.program, files.lock

    def once_that_is_done(*given):
        monkeypatch.setattr(files, "lock", really)
        assert laptop.back() == 0, laptop.said
        return really(*given)

    monkeypatch.setattr(files, "lock", once_that_is_done)
    monkeypatch.setattr(sys, "prefix", str(newer))
    with pytest.raises(AeError, match="went back"):
        service.start(None, port=0)
    laptop.is_now("old", "before")

    # Also if the newer one couldn't be removed. But one that was installed there again is another one.
    laptop.is_installed("new", newer.parent, laptop.data.parent / "elsewhere")
    os.utime(newer / STARTER, ns=(1, json.loads(installed.state_path().read_text())["left"]["made"]))
    assert installed.was_left()
    os.utime(newer / STARTER, ns=(1, 1))
    assert not installed.was_left()
    monkeypatch.setattr(sys, "prefix", str(laptop.program))
    assert not installed.was_left()


@pytest.mark.parametrize("what", ["update", "back"])
def test_nor_does_anything_go_on_without_a_yes_that_was_cut_off(laptop, what):
    laptop.run()
    laptop.says("after")
    laptop.next = "newest"
    laptop.is_killed_at("switch", 1, "after", laptop.run if what == "update" else laptop.back)
    was = tree(laptop.data), laptop.all()

    assert laptop.run("--back") == 1 and "Only the owner" in laptop.said and "cut off" in laptop.said
    assert laptop.back("n") == 1 and "Nothing was changed" in laptop.said

    assert (tree(laptop.data), laptop.all()) == was
    assert laptop.back() == 0, laptop.said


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
    laptop.patch.setattr(laptop.script, "install", lambda *given: (look(), install(*given)))
    assert laptop.run() == 0 and tried == [False, False]


def half_of_it(laptop, error):
    def install(lock, folder):
        laptop.is_installed(laptop.next, folder / "tools", folder / "bin")
        next(folder.rglob(f"only_{laptop.next}.py")).unlink()
        raise error("No room left")

    return install


@pytest.mark.parametrize("part", ["is_sound", "get_code", "install", "_try", "stopped", "switch"])
def test_whatever_fails_the_ae_from_before_is_still_there(laptop, part):
    laptop.run()  # there's one to go back from already, and that has to stay
    laptop.says("after")
    laptop.next = "newest"
    was = laptop.all()
    install = laptop.script.install

    def fails(*_):
        assert laptop.opens() == ("new", ["before", "after"])
        raise AeError("No room left")

    with laptop.patch.context() as patch:
        if part == "stopped":
            patch.setattr(laptop.script, "install", lambda *given: (install(*given), signal.raise_signal(signal.SIGINT)))
        else:
            patch.setattr(laptop.script, part, half_of_it(laptop, AeError) if part == "install" else fails)
        assert laptop.run() == 1

    assert ("stopped" if part == "stopped" else "No room left") in laptop.said
    assert laptop.all() == was
    laptop.is_now("new", "before", "after")
    assert laptop.back() == 0, laptop.said
    laptop.is_now("old", "before")


# Cut off from one moment to the next, as by a power cut. ae has to open right then, before anyone runs this again.


@pytest.mark.parametrize("name, time, when, ends", [
    ("get_code", 1, "after", "old"), ("install", 1, "after", "old"), ("_try", 2, "after", "old"),
    ("save", 1, "after", "old"), ("save", 2, "before", "old"), ("save", 2, "after", "old"),
    ("switch", 1, "before", "old"), ("switch", 1, "after", "new"), ("save", 3, "after", "new"),
])
def test_an_update_that_was_cut_off_leaves_an_ae_that_opens(laptop, name, time, when, ends):
    laptop.is_killed_at(name, time, when, laptop.run)

    assert laptop.opens() == (ends, ["before"])

    assert laptop.run() == 0, laptop.said  # and the next run knows how far it got
    laptop.is_now("new", "before")
    assert laptop.back() == 0, laptop.said
    laptop.is_now("old", "before")


@pytest.mark.parametrize("name, time, when, ends", [
    ("save", 1, "after", "new"), ("put_database", 1, "before", "new"),
    ("save", 2, "before", "new"), ("save", 2, "after", "new"),  # as it's about to swap the data
    ("put_database", 1, "after", "new"), ("put_other_data", 1, "before", "new"), ("put_other_data", 1, "after", "new"),
    ("switch", 1, "before", "new"), ("switch", 1, "after", "old"), ("save", 3, "after", "old"),
])
def test_going_back_that_was_cut_off_leaves_an_ae_that_opens(laptop, name, time, when, ends):
    laptop.run()
    laptop.says("after")
    laptop.is_killed_at(name, time, when, laptop.back)

    which, said = laptop.opens()
    assert which == ends and said in (["before"], ["before", "after"])

    laptop.back()
    laptop.is_now(ends, *(["before", "after"] if ends == "new" else ["before"]))
    if ends == "new":
        assert laptop.back() == 0, laptop.said
        laptop.is_now("old", "before")


def test_the_old_data_is_there_for_sure_before_the_old_ae_is(laptop):
    """They can be on two disks, and a power cut can hit only one."""
    laptop.run()
    laptop.says("after")
    done = []
    with laptop.patch.context() as patch:
        for name in ("swap", "moved", "place", "switch"):
            really = getattr(laptop.script, name)
            patch.setattr(laptop.script, name, lambda *given, name=name, really=really: (
                done.append((name, given[-1])), really(*given)))
        assert laptop.back() == 0, laptop.said
    names = [name for name, _ in done]
    before = done[:names.index("switch")]
    db, folder = laptop.script.database(), laptop.script.service()
    assert before.index(("swap", db)) < before.index(("moved", folder))
    assert before[-1] == ("moved", folder)


@pytest.mark.parametrize("go", ["back", "run"])
def test_a_disk_that_lost_the_old_data_again_gets_it_once_more(laptop, go):
    """The old ae is in use, and there's the newer data, which it can't open."""
    laptop.run()
    laptop.says("after")
    newer = laptop.data / "newer"
    shutil.copytree(laptop.service, newer)
    laptop.is_killed_at("switch", 1, "after", laptop.back)
    shutil.rmtree(laptop.service)
    newer.rename(laptop.service)
    with pytest.raises(AeError, match="newer ae"):
        laptop.store(laptop.which, laptop.db)

    kept = laptop.script.Copy(laptop.script.load()["last"]).folder
    kept.rename(kept.with_name("away"))
    assert laptop.back() == 1 and "isn't in" in laptop.said and laptop.script.load()["doing"]
    assert words(laptop.db) == ["before", "after"]  # nothing was taken away for it
    kept.with_name("away").rename(kept)

    assert getattr(laptop, go)() == 0, laptop.said
    laptop.is_now("old" if go == "back" else "new", "before")


def test_what_was_said_in_the_old_ae_after_the_switch_stays(laptop):
    laptop.run()
    laptop.says("after")
    laptop.is_killed_at("switch", 1, "after", laptop.back)
    laptop.says("since")
    assert laptop.back() == 0, laptop.said
    laptop.is_now("old", "before", "since")


@pytest.mark.parametrize("name", ["put_database", "put_other_data"])
def test_what_was_said_after_going_back_was_cut_off_stays(laptop, name):
    """The newer ae has the older data then, and the owner opened it."""
    laptop.run()
    laptop.says("after")
    laptop.is_killed_at(name, 1, "after", laptop.back)
    laptop.says("since")

    assert laptop.back() == 0 and "used since" in laptop.said
    assert laptop.opens() == ("new", ["before", "since"])
    (kept,) = [line for line in laptop.said.splitlines() if "used since" in line]
    assert words(Path(kept.rpartition(" is in ")[2].rstrip(".")) / "ae.db") == ["before", "after"]
    assert laptop.back() == 0, laptop.said
    laptop.is_now("old", "before")


@pytest.mark.parametrize("part", ["put_database", "put_other_data", "switch"])
def test_going_back_that_fails_leaves_the_newer_ae_and_data(laptop, part):
    laptop.run()
    laptop.says("after")
    was = laptop.all()
    whose = laptop.script if part == "switch" else laptop.script.Copy
    really, times = getattr(whose, part), []

    def fails_once(*args):
        times.append(1)
        if part != "switch":  # that's the moment from which it's done
            really(*args)
        if len(times) == 1:
            raise OSError("No room left")

    with laptop.patch.context() as patch:
        patch.setattr(whose, part, fails_once)
        assert laptop.back() == 1 and "No room left" in laptop.said
    assert laptop.all() == was
    laptop.is_now("new", "before", "after")
    assert laptop.back() == 0


@pytest.mark.parametrize("what, time", [("update", 1), ("update", 2), ("update", 3), ("back", 1), ("back", 2), ("back", 3)])
@pytest.mark.parametrize("again", [False, True])
def test_a_note_that_is_there_but_could_not_be_made_sure_of(laptop, what, time, again):
    """`state.json` was replaced already, and then saving it failed. Also once more, as it put things right."""
    if what == "back":
        laptop.run()
        laptop.says("after")
    really, times = laptop.script.save, []

    def fails(state):
        times.append(1)
        really(state)
        if len(times) == time or again and len(times) > time:
            raise OSError("The disk has gone")

    with laptop.patch.context() as patch:
        patch.setattr(laptop.script, "save", fails)
        code = laptop.run() if what == "update" else laptop.back()

    done = time == 3
    assert code == (0 if done and not again else 1), laptop.said
    before, after = ("old", ["before"]), ("new", ["before", "after"] if what == "back" else ["before"])
    assert laptop.opens() == (after if done == (what == "update") else before)
    # And there's nothing in it that isn't so.
    assert (laptop.back() if laptop.script.load()["doing"] else 0) == 0, laptop.said
    if what == "update":
        assert laptop.back() == (0 if done else 1), laptop.said
        laptop.is_now("old", "before")
    else:
        assert laptop.back() == (1 if done else 0), laptop.said
        laptop.is_now("old", "before")


def test_the_same_ae_once_more_does_not_replace_the_one_to_go_back_to(laptop):
    laptop.run()
    assert laptop.run() == 0 and "newest" in laptop.said
    assert laptop.back() == 0
    laptop.is_now("old", "before")


def test_only_the_programs_that_may_still_be_needed_stay(laptop):
    for laptop.next in ("new", "newer", "newest"):
        assert laptop.run() == 0
    place = laptop.script.versions(laptop.tools)
    assert sorted(laptop.is_whole(one / "tools" / "agentic-workflows") for one in place.iterdir()) == ["newer", "newest"]
    assert laptop.is_whole(laptop.tools / "agentic-workflows") == "old"  # uv's own record is about that one
    assert laptop.back() == 0 and laptop.which == "newer"


def test_says_which_agents_have_to_be_opened_again(laptop, monkeypatch):
    """Agents may stay open during an update. ae no longer hears one whose own version is gone."""
    asked, done = [], laptop.script.subprocess.run

    def run(command, **how):
        if command[1:] != ["list", "--json"]:
            return done(command, **how)
        asked.append(command[0])
        return subprocess.CompletedProcess(command, 0, json.dumps({"agents": listed}))

    monkeypatch.setattr(laptop.script.subprocess, "run", run)
    listed = [{"name": "garden-lead", "open_again": True}, {"name": "garden-7", "open_again": False}]
    assert laptop.run() == 0
    assert "then open it again: garden-lead" in laptop.said and "garden-7" not in laptop.said
    assert asked == [str(laptop.script.starter(laptop.program))]  # the new one

    laptop.next, listed = "newer", [{"name": "garden-lead"}]
    assert laptop.run() == 0 and "Updated." in laptop.said and "open it again" not in laptop.said


def test_nothing_else_beside_them_is_ever_removed(laptop):
    """The owner may keep the app's data in the folder that they gave the installer, or something of their own."""
    place = laptop.script.versions(laptop.tools)
    laptop.has_its_data_in(laptop.tools.parent / "ae")
    laptop.patch.setenv("AE_DATA_DIR", str(laptop.data))
    laptop.says("before")
    (place / "mine").mkdir(parents=True)
    (place / "mine" / "notes.txt").write_text("Mine")
    for laptop.next in ("new", "newer", "newest"):
        assert laptop.run() == 0, laptop.said
    assert laptop.back() == 0, laptop.said
    laptop.is_now("newer", "before")
    assert (place / "mine" / "notes.txt").read_text() == "Mine"


@pytest.mark.parametrize("inside", ["", "mine", "MINE/deeper"])
def test_refuses_to_put_programs_where_the_data_is(laptop, inside):
    laptop.has_its_data_in(laptop.script.versions(laptop.tools) / inside)
    laptop.patch.setenv("AE_DATA_DIR", str(laptop.data))
    laptop.says("before")
    was = laptop.all()
    assert laptop.run() == 1 and "have to be apart" in laptop.said and "Nothing was changed" in laptop.said
    assert laptop.all() == was


def test_does_not_go_back_to_an_ae_that_was_replaced_by_hand(laptop):
    """`install.sh` puts it where the old one still was."""
    laptop.run()
    laptop.is_installed("by hand", laptop.tools, laptop.bin)
    was = laptop.all()
    assert laptop.back() == 1 and "installed by hand" in laptop.said and "Nothing was changed" in laptop.said
    assert laptop.all() == was
    laptop.next = "newest"
    assert laptop.run() == 0 and laptop.back() == 0 and laptop.which == "by hand"


def test_what_an_app_that_was_killed_had_not_put_away_is_in_the_backup(laptop):
    """What it said last is only in the file beside the database."""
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
    assert laptop.run() == 0
    assert words(laptop.script.Copy(laptop.script.load()["last"]).data / "ae.db") == ["before", "last words"]


@pytest.mark.skipif(WINDOWS, reason="Windows only lets an administrator make a link")
def test_data_on_another_disk_stays_there_and_is_not_what_the_new_ae_is_tried_on(laptop, tmp_path):
    there = tmp_path / "disk" / "mine.db"
    there.parent.mkdir()
    laptop.db.rename(there)
    laptop.db.symlink_to(there)
    was = there.read_bytes()

    assert laptop.run() == 0, laptop.said
    assert there.read_bytes() == was
    laptop.says("after")
    assert laptop.back() == 0, laptop.said

    assert laptop.db.is_symlink() and [one.name for one in there.parent.iterdir()] == ["mine.db"]
    laptop.is_now("old", "before")
    there.rename(tmp_path / "gone")  # the disk isn't connected
    assert laptop.run() == 1 and "isn't there now" in laptop.said


# Whether the new one starts.


def test_a_trial_makes_everyone_and_nobody_begins(home, monkeypatch):
    """The lead has a message waiting, so with `ae app` it would begin at once."""
    store = Store(home / ".local" / "share" / "ae" / "service" / "ae.db")
    store.say(store.make_project("Garden")["conversation"]["id"], "Hello", "1")
    store.close()
    begun, really = [], threading.Thread.start

    def start(thread):
        begun.append(getattr(thread._target, "__module__", ""))
        really(thread)

    monkeypatch.setattr(threading.Thread, "start", start)
    with app.starts(port=0, open_page=killed, runs=False) as running:
        assert isinstance(running.runner, work.Team) and running.runner.leads._leads
    assert not {"ae.service.work", "ae.service.leads", "ae.service.trying"} & set(begun)


# The folder with the code.


@pytest.fixture
def code(laptop, repo, origin, git, tmp_path):
    """`repo` is that folder, and GitHub's main has one commit more."""
    real = loaded("the_real_one")
    for name in ("check_code", "get_code"):
        laptop.patch.setattr(laptop.script, name, getattr(real, name))
    real.REPO = repo
    other = tmp_path / "other"
    git("clone", "-q", str(origin), str(other), cwd=tmp_path)
    (other / "readme.txt").write_text("newer\n")
    (other / "notes.txt").write_text("GitHub's\n")
    git("add", ".", cwd=other)
    git("commit", "-qm", "Newer", cwd=other)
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
    # One that git doesn't tell of, and that GitHub's main has now.
    (code / ".git" / "info").mkdir(exist_ok=True)
    (code / ".git" / "info" / "exclude").write_text("notes.txt\n")
    (code / "notes.txt").write_text("Mine")
    refuses("notes.txt")
    assert (code / "notes.txt").read_text() == "Mine"
    (code / "notes.txt").unlink()
    assert laptop.run() == 0, laptop.said
    assert (code / "readme.txt").read_text() == "newer\n" and laptop.which == "new"


# What `install.ps1` has uv replace ae with.


def test_uv_only_runs_while_the_app_is_kept_closed(home):
    lock = home / ".local" / "share" / "ae" / "service" / "lock"  # it isn't there yet
    look = ("import sys; from pathlib import Path; from ae import files\n"
            "with files.lock(Path(sys.argv[1]), 0) as free: sys.exit(4 if free else 3)")
    command = [sys.executable, "-I", str(REPO / "scripts" / "while_closed.py"), sys.executable, "-c", look, str(lock)]
    env = {**os.environ, "PYTHONPATH": str(REPO / "src")}
    assert subprocess.run(command, env=env).returncode == 3
    with files.lock(lock, 0) as mine:
        assert mine and subprocess.run(command, env=env).returncode == 75


@pytest.mark.skipif(not WINDOWS, reason="A Mac's lock goes on for as long as anything that was started has it")
def test_nothing_goes_on_changing_ae_once_what_keeps_the_app_closed_was_ended(home):
    child = "import os, sys; print(os.getpid(), flush=True); sys.stdin.read()"
    inner = f"import subprocess, sys; subprocess.call([sys.executable, '-c', {child!r}])"
    holds = subprocess.Popen([sys.executable, "-I", str(REPO / "scripts" / "while_closed.py"), sys.executable, "-c", inner],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    assert holds.stdout.readline().strip().isdigit()
    holds.kill()
    holds.wait()
    assert holds.stdout.read() == ""  # this only ends once nobody has it open any more


@pytest.mark.skipif(not WINDOWS, reason="Only Windows has to be asked to end it too")
def test_nothing_changes_ae_if_windows_would_not_end_it_too(tmp_path, monkeypatch):
    monkeypatch.setattr(program.Family, "_is_kept", lambda *_: False)
    with pytest.raises(OSError, match="ends together"):
        program.call([sys.executable, "-c", "import sys; open(sys.argv[1], 'w')", str(tmp_path / "changed")])
    assert not (tmp_path / "changed").exists()


# The disk.


def test_making_sure_of_files_leaves_them_as_they_are(tmp_path):
    script = loaded("the_real_one")
    folder = tmp_path / "some"
    (folder / "inside").mkdir(parents=True)
    (folder / "inside" / "fixed.txt").write_text("fixed")
    (folder / "inside" / "fixed.txt").chmod(0o444)
    (folder / "here.txt").write_text("old")
    (folder / "fresh.txt").write_text("new")
    script.swap(folder / "fresh.txt", folder / "here.txt")
    script.on_disk(folder)
    script.flush(folder / "inside" / "fixed.txt")
    assert tree(folder) == {"inside/fixed.txt": b"fixed", "here.txt": b"new"}
    assert not os.access(folder / "inside" / "fixed.txt", os.W_OK)
    (folder / "inside" / "fixed.txt").chmod(0o644)


@pytest.mark.skipif(not WINDOWS, reason="A Mac tells by the number of the program")
def test_an_open_panel_is_told_from_one_that_is_gone_without_removing_its_note(tmp_path):
    script, note = loaded("the_real_one"), tmp_path / "1.txt"
    with note.open("w"):
        assert script.is_open(note)
    assert not script.is_open(note) and note.exists()
    note.unlink()
    assert not script.is_open(note)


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
        own = program / "Scripts" / "ae.cmd"
        own.write_text(f'@"{python}" -m ae.cli %*\\n')
        shutil.copy2(own, bin / "ae.cmd")
    else:
        own = program / "bin" / "ae"
        own.write_text(f'#!/bin/sh\\nexec "{python}" -m ae.cli "$@"\\n')
        own.chmod(0o755)
        (bin / "ae").unlink(missing_ok=True)
        (bin / "ae").symlink_to(own)
"""


@pytest.mark.night_on_windows  # most of a minute there. If the scripts change, Install runs them for real
def test_the_real_scripts_from_an_ae_that_was_installed_before_they_existed(home, tmp_path, git, monkeypatch, capsys):
    folder, code, parts = tmp_path / "allowed tools", tmp_path / "code", tmp_path / "uv parts"
    github = tmp_path / "github.git"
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
    told = memory.read_bytes()
    monkeypatch.setenv("PATH", f"{folder / 'bin'}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("UV_TOOL_DIR", str(folder / "tools"))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(folder / "bin"))

    # GitHub's main has a newer one, which changes the form of the data. At first `ae app` breaks in that.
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
    leads = code / "src" / "ae" / "service" / "leads.py"
    right = leads.read_bytes()
    leads.write_bytes(right + b"\n\ndef _broken(*_):\n    raise OSError('It has no leads')\n\n\nLeads.__init__ = _broken\n")
    git("commit", "-qam", "Broken", cwd=code)
    git("clone", "-q", "--bare", str(code), str(github), cwd=tmp_path)
    git("remote", "add", "origin", str(github), cwd=code)
    leads.write_bytes(right)
    git("commit", "-qam", "New", cwd=code)
    git("push", "-q", "origin", "main:refs/heads/next", cwd=code)
    git("reset", "-q", "--hard", "HEAD~2", cwd=code)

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

    script = loaded("update_for_real")

    def opens():
        """`ae app`, as far as it goes without agents and a browser, with the ae that's on the PATH."""
        program = script.in_use(folder / "tools", folder / "bin")
        python = program / ("Scripts/python.exe" if WINDOWS else "bin/python")
        subprocess.run([str(python), "-I", str(REPO / "scripts" / "starts.py")], check=True)
        return program

    old = folder / "tools" / "agentic-workflows"

    def without_caches():
        return {name: text for name, text in tree(old).items() if "__pycache__" not in name}

    was = without_caches()
    with files.lock(service / "lock", 0):
        for command in (("update",), ("update", "-Back"), ("install", "-Yes")):
            code_, said = run(*command)
            assert code_ == 1 and "ae is running. Nothing was changed." in said, said
    assert git("log", "-1", "--format=%s", cwd=code) == "Old"

    (parts / "breaks").touch()
    code_, said = run("update")
    assert code_ == 1 and "No room left" in said and "as they were" in said, said
    (parts / "breaks").unlink()
    code_, said = run("update")
    assert code_ == 1 and "It has no leads" in said and "as they were" in said, said
    assert without_caches() == was and opens() == old and version() == len(schema.STEPS)
    git("update-ref", "refs/heads/main", "refs/heads/next", cwd=github)

    code_, said = run("update")
    assert code_ == 0 and "Updated." in said, said
    assert version() == len(schema.STEPS)  # the update itself leaves the data alone
    assert memory.read_bytes() == told
    new = opens()
    assert new != old and folder in new.parents and version() == len(schema.STEPS) + 1
    assert without_caches() == was

    code_, said = run("update", "-Back")
    assert code_ == 1 and "won't be in there" in said and "Only the owner" in said, said
    assert version() == len(schema.STEPS) + 1

    # With someone to answer, which takes a real terminal otherwise.
    monkeypatch.setattr(script.owner, "can_be_asked", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "yes")
    assert script.main(["--uv", str(uv), "--back"]) == 0, capsys.readouterr().out
    assert version() == len(schema.STEPS) and words(service / "ae.db") == ["before"]
    assert opens() == old and version() == len(schema.STEPS)
    state = json.loads((service.parent / "updates" / "state.json").read_text())
    assert (state["last"], state["doing"]) == (None, None)
