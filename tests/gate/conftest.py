"""What decides whether something may merge: that nothing goes wrong which must never go wrong.

A whole piece of work starts git about two hundred times, which takes ten seconds on Windows. So the states that tests
begin from are made once, by whichever of pytest's workers is first, and each test gets a copy: see `World.at`.
"""

import os
import pickle
import shutil
import sqlite3
import stat
from contextlib import closing

import pytest
from outside import Killed, colleague, commit, github, programs, ran  # noqa: F401
from simulated_work import Bench

from ae import process
from ae.files import lock
from ae.rules import workflow
from ae.service import merging


def pytest_collection_modifyitems(config, items):
    """On GitHub, Windows shares the set over some machines: AE_PART=2/3 runs each third test, from the second on."""
    if "AE_PART" not in os.environ:
        return
    part, parts = map(int, os.environ["AE_PART"].split("/"))
    assert 1 <= part <= parts
    config.hook.pytest_deselected(items=[one for place, one in enumerate(items) if place % parts != part - 1])
    items[:] = items[part - 1::parts]


def _writable(remove, path, _):
    """git's own files are read-only, which Windows doesn't delete."""
    os.chmod(path, stat.S_IWRITE)
    remove(path)


def _empty(folder):
    if folder.exists():
        shutil.rmtree(folder, onerror=_writable)


def _moved(folder, was, now):
    """A copy of a home, made to fit another place: git and the records have whole paths in them."""
    if was == now:
        return
    for file in (one for one in folder.rglob("*") if one.is_file() and "objects" not in one.parts):
        if file.suffix == ".db":
            with closing(sqlite3.connect(file)) as records:
                for (table,) in records.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
                    for column in [one[1] for one in records.execute(f'PRAGMA table_info("{table}")')]:
                        records.execute(f'UPDATE "{table}" SET "{column}" = replace("{column}", ?, ?) '
                                        f'WHERE typeof("{column}") = \'text\' AND instr("{column}", ?)', (was, now, was))
                records.commit()
        elif was.encode() in (there := file.read_bytes()):
            # Not made anew: git hides some of its files on Windows, which refuses that.
            with file.open("r+b") as same:
                same.write(there.replace(was.encode(), now.encode()))
                same.truncate()


@pytest.fixture(scope="session")
def made_before(tmp_path_factory):
    """One home for all tests of the world that a worker runs, a place of its own to keep it in, and the one where all
    workers keep the states that tests begin from. Only one part of the path differs between them."""
    own = tmp_path_factory.getbasetemp()
    shared = (own.parent if "PYTEST_XDIST_WORKER" in os.environ else own) / "states"
    shared.mkdir(exist_ok=True)
    return own / "world", own / "ended", shared


class World(Bench):
    """One piece of work in one project. Everything is real but the AI tools, the project's checks and GitHub."""

    def __init__(self, places, repo, commit, git, github, ran):  # noqa: F811
        self.home, self.ended, self.states = places
        self.git, self.github, self.ran = git, github, ran
        self.lands = "laptop"
        super().__init__(self.home / "service" / "ae.db", repo, commit)

    def at(self, state, lands="laptop"):
        """Just before the owner's yes to the work ("agreed") or to the merge ("merge"), which is asked about."""
        kept = self.states / f"{state} {lands}"
        with lock(kept.with_suffix(".lock"), patience=120) as mine:
            assert mine, "Another worker didn't get this state made."
            if not (kept / "known").exists():
                self.propose(lands=lands)
                self.goes_on()
                if state == "merge":
                    self.answer("work", "yes")
                    self.goes_on()
                assert self.question("work" if state == "agreed" else "merge")
                self.close()
                self.keeps(kept)
        self.back_to(kept)
        self.lands = lands
        return self

    def keeps(self, place):
        _empty(place)
        # sqlite makes `-shm` anew. On Windows it can't be read while it's in use.
        shutil.copytree(self.home, place / "home", symlinks=True, ignore=shutil.ignore_patterns("*-shm"))
        (place / "known").write_bytes(pickle.dumps((self.home.parent.name, self.task, self.github.pulls, self.github.merges)))

    def back_to(self, place):
        self.close()
        _empty(self.home)
        shutil.copytree(place / "home", self.home, symlinks=True)
        made_by, self.task, self.github.pulls, self.github.merges = pickle.loads((place / "known").read_bytes())
        _moved(self.home, made_by, self.home.parent.name)
        self.open()

    def is_kept_as_it_is(self):
        """What's there if ae ends now. `comes_back` goes on from it."""
        with self.store._changed:
            self.keeps(self.ended)

    def ends(self, when, *words):
        """ae is gone right before or after it runs the program that has these words."""
        really, ended = process._execute, []

        def execute(args, *rest):
            here = not ended and all(word in args for word in words)
            done = really(args, *rest) if when == "after" or not here else None
            if here:
                ended.append(args)
                self.is_kept_as_it_is()
                raise Killed
            return done

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(process, "_execute", execute)
            with pytest.raises(Killed):
                self.goes_on()

    def comes_back(self):
        self.back_to(self.ended)

    @property
    def there(self):
        """Where main is."""
        return self.github.folder if self.lands == "github" else self.repo

    def main(self):
        return self.git("rev-parse", "main", cwd=self.there)

    def is_merged_once(self, sha):
        """Exactly this commit, with all that comes after a merge."""
        assert self.work.task["state"] == "done", workflow.next_step(self.work)
        assert self.git("rev-parse", "main^{tree}", cwd=self.there) == self.git("rev-parse", f"{sha}^{{tree}}", cwd=self.repo)
        if self.lands == "github":
            assert (len(self.github.pulls), self.github.merges) == (1, 1)
        else:
            assert self.main() == sha and not self.github.asked
        assert self.ticket.status == "done" and self.work.task["tidied"] == "yes" and not self.folder.exists()
        assert not self.git("branch", "--list", self.work.task["branch"], cwd=self.repo)
        assert not self.open_questions()


@pytest.fixture
def home_folder(request, made_before):
    """Always the same place for those that use the world."""
    if "world" not in request.fixturenames:
        return request.getfixturevalue("tmp_path") / "home"
    _empty(made_before[0])
    return made_before[0]


@pytest.fixture
def world(home, made_before, repo, commit, git, github, ran, monkeypatch):  # noqa: F811
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    world = World(made_before, repo, commit, git, github, ran)
    yield world
    world.close()
