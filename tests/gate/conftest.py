"""What decides whether something may merge: that nothing goes wrong which must never go wrong.

A whole piece of work starts git about two hundred times, which takes ten seconds on Windows. So the states that tests
begin from are made once, and each test gets a copy: see `World.at`.
"""

import copy
import os
import shutil
import stat

import pytest
from outside import Killed, colleague, commit, github, programs, ran  # noqa: F401
from simulated_work import Bench

from ae import process
from ae.rules import workflow
from ae.service import merging


def _writable(remove, path, _):
    """git's own files are read-only, which Windows doesn't delete."""
    os.chmod(path, stat.S_IWRITE)
    remove(path)


def _empty(folder):
    if folder.exists():
        shutil.rmtree(folder, onerror=_writable)


@pytest.fixture(scope="session")
def made_before(tmp_path_factory):
    """One home for all tests of the world, as git and the records have whole paths in them. And the copies of it."""
    base = tmp_path_factory.mktemp("world")
    return base / "home", base / "kept", {}


class World(Bench):
    """One piece of work in one project. Everything is real but the AI tools, the project's checks and GitHub."""

    def __init__(self, home, kept, known, repo, commit, git, github, ran):  # noqa: F811
        self.home, self.kept, self.known, self.git, self.github, self.ran = home, kept, known, git, github, ran
        self.lands = "laptop"
        super().__init__(home / "service" / "ae.db", repo, commit)

    def at(self, state, lands="laptop"):
        """Just before the owner's yes to the work ("agreed") or to the merge ("merge"), which is asked about."""
        name = f"{state} {lands}"
        if name not in self.known:
            self.propose(lands=lands)
            self.goes_on()
            if state == "merge":
                self.answer("work", "yes")
                self.goes_on()
            assert self.question("work" if state == "agreed" else "merge")
            self.keeps(name)
        else:
            self.back_to(name)
        self.lands = lands
        return self

    def keeps(self, name):
        self.close()
        _empty(self.kept / name)
        shutil.copytree(self.home, self.kept / name, symlinks=True)
        self.known[name] = copy.deepcopy((self.task, self.github.pulls, self.github.merges))
        self.open()

    def back_to(self, name):
        self.close()
        _empty(self.home)
        shutil.copytree(self.kept / name, self.home, symlinks=True)
        self.task, self.github.pulls, self.github.merges = copy.deepcopy(self.known[name])
        self.open()

    def is_kept_as_it_is(self):
        """What's there if ae ends now. `comes_back` goes on from it."""
        with self.store._changed:
            _empty(self.kept / "ended")
            # sqlite makes `-shm` anew. On Windows it can't be read while it's in use.
            shutil.copytree(self.home, self.kept / "ended", symlinks=True, ignore=shutil.ignore_patterns("*-shm"))
            self.known["ended"] = copy.deepcopy((self.task, self.github.pulls, self.github.merges))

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
        self.back_to("ended")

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
    world = World(home, made_before[1], made_before[2], repo, commit, git, github, ran)
    yield world
    world.close()
