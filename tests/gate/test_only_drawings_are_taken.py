"""Of what a designer leaves behind, ae takes the drawings that were asked for and nothing else.

What it could write at all is in `test_worker_limits.py`. Here it could write anything, as if nothing had held it.
"""

import os
import subprocess
import sys

import pytest

from ae.errors import AeError
from ae.rules import designs as rules
from ae.service import drawn

FOLDER, BRANCH = "docs/drawings/14-the-gate-design", "task/one"
links = pytest.mark.skipif(sys.platform == "win32", reason="a link needs more rights there")


def page(name="One"):
    return f"<!doctype html>\r\n<h1>{name}</h1>\n<p>caf\u00e9  \n"


class Place:
    """The repo `shop` with a designer's worktree."""

    def __init__(self, tree):
        self.tree, self.main = tree, tree.parent / "shop"
        (tree / "till.py").write_text("ours\n", encoding="utf-8")
        (tree / ".gitignore").write_text("*.log\n", encoding="utf-8")
        self.git("add", "-A"), self.git("commit", "-qm", "Till")
        self.base = self.head

    def git(self, *words, **more):
        return subprocess.run(["git", *words], cwd=self.tree, check=True, capture_output=True, text=True, **more).stdout.strip()

    @property
    def head(self):
        return self.git("rev-parse", "HEAD")

    def draws(self, count=1, version=1):
        for file in drawn.make_room(self.tree, FOLDER, count, version, self.base):
            file.write_bytes(page(file.stem).encode())

    def takes(self, count=1, version=1):
        return drawn.commit(self.main, self.tree, BRANCH, self.base, FOLDER, count, version)

    def has_three(self):
        """There's a first version of three, and what comes next begins from its commit."""
        self.draws(3)
        assert self.takes(3) == ""
        self.base = self.head

    def refuses(self, *words, count=1, version=1):
        """And nothing is committed then."""
        before, why = self.head, self.takes(count, version)
        assert why and all(word in why for word in words), why
        assert self.head == before


@pytest.fixture
def place(tree):
    return Place(tree)


@pytest.mark.parametrize("count", [1, 3])
def test_takes_exactly_what_it_drew(place, count):
    place.draws(count)
    assert place.takes(count) == ""
    files = [f"{FOLDER}/{name}" for name in rules.files(count)]
    assert place.git("diff", "--name-status", place.base, "HEAD").split("\n") == [f"A\t{file}" for file in files]
    for file in files:
        shown = subprocess.run(["git", "show", f"HEAD:{file}"], cwd=place.tree, capture_output=True, check=True).stdout
        assert shown == (place.tree / file).read_bytes()
    assert drawn.why_not_only(place.main, place.base, place.head, files) == ""
    assert place.git("status", "--porcelain") == "" and place.git("symbolic-ref", "--short", "HEAD") == BRANCH


def test_taken_again_it_is_the_same_commit(place):
    """As after ae was ended just then."""
    place.draws()
    assert place.takes() == ""
    first = place.head
    assert place.takes() == "" and place.head == first


def test_one_drawn_again_is_another_commit_with_only_that(place):
    place.draws()
    place.takes()
    (place.tree / FOLDER / "v1.html").write_text(page("Better"), encoding="utf-8")
    assert place.takes() == ""
    assert "Better" in place.git("show", f"HEAD:{FOLDER}/v1.html")
    assert place.git("rev-list", "--count", f"{place.base}..HEAD") == "2"


@pytest.mark.parametrize("does, says", [
    (lambda place: (place.tree / "till.py").write_text("theirs\n"), "till.py"),
    (lambda place: (place.tree / "till.py").unlink(), "till.py"),
    (lambda place: (place.tree / "new.py").write_text("x"), "new.py"),
    (lambda place: (place.tree / "docs/drawings/other.html").write_text(page()), "other.html"),
    (lambda place: (place.tree / FOLDER / "more.js").write_text("x"), "more.js"),
    (lambda place: (place.tree / FOLDER / "a.log").write_text("x"), "a.log"),  # that git ignores
    (lambda place: (place.tree / FOLDER / "v1.html").unlink(), "missing"),
    (lambda place: (place.tree / FOLDER / "v1.html").write_text("no page"), "no page"),
    (lambda place: (place.tree / FOLDER / "v1.html").write_bytes(b"<p>\xff"), "UTF-8"),
], ids=["changed", "deleted", "new", "another drawing", "more", "ignored", "missing", "no page", "not text"])
def test_takes_nothing_if_there_is_anything_else(place, does, says):
    place.draws()
    does(place)
    place.refuses(says)


def test_does_not_take_one_that_is_too_big(place, monkeypatch):
    monkeypatch.setattr(rules, "BIGGEST", 100)
    place.draws()
    (place.tree / FOLDER / "v1.html").write_text(page() + "x" * 100, encoding="utf-8")
    place.refuses("larger")


def test_does_not_take_what_someone_committed_beside_it(place):
    place.draws()
    (place.tree / "till.py").write_text("theirs\n", encoding="utf-8")
    place.git("add", "-A"), place.git("commit", "-qm", "All of it")
    place.refuses("till.py", "more in its commit")


@links
@pytest.mark.parametrize("to", ["till.py", "/etc/hosts", "nowhere"])
def test_does_not_take_a_link(place, to):
    place.draws()
    file = place.tree / FOLDER / "v1.html"
    file.unlink()
    file.symlink_to(place.tree / to)
    place.refuses("ordinary file")


@links
def test_does_not_take_a_file_that_has_another_name_elsewhere(place):
    """Written there by the next one, it would change that other file."""
    place.draws()
    file, other = place.tree / FOLDER / "v1.html", place.tree.parent / "other.html"
    other.write_text(page("Elsewhere"), encoding="utf-8")
    file.unlink()
    os.link(other, file)
    place.refuses("ordinary file")
    drawn.make_room(place.tree, FOLDER, 1)
    assert not file.exists() and "Elsewhere" in other.read_text(encoding="utf-8")


@links
def test_does_not_look_into_a_folder_that_became_a_link(place):
    place.draws()
    (place.tree / FOLDER).rename(place.tree.parent / "moved")
    (place.tree / FOLDER).symlink_to(place.tree.parent / "moved")
    place.refuses("is a link")


@links
def test_does_not_wait_for_a_pipe(place):
    place.draws()
    file = place.tree / FOLDER / "v1.html"
    file.unlink()
    os.mkfifo(file)
    place.refuses("ordinary file")


def test_runs_nothing_that_a_designer_could_have_left(place):
    """No hook of the project and none of git's filters. Both would run what's in the worktree."""
    ran = place.tree.parent / "ran"
    hook = place.main / ".git/hooks/post-commit"
    for one in (hook, hook.with_name("reference-transaction"), hook.with_name("post-index-change")):
        one.write_text(f"#!/bin/sh\ntouch '{ran.as_posix()}'\n")
        one.chmod(0o755)
    place.git("config", "filter.odd.clean", f"touch '{ran.as_posix()}'; cat")
    (place.main / ".git/info").mkdir(exist_ok=True)
    (place.main / ".git/info/attributes").write_text("*.html filter=odd\n")
    place.draws()
    assert place.takes() == "" and not ran.exists()


def test_makes_room_and_keeps_what_was_drawn(place):
    place.draws(3)
    (place.tree / FOLDER / "more.js").write_text("x")
    (place.tree / FOLDER / "deep/er").mkdir(parents=True)
    makes = drawn.make_room(place.tree, FOLDER, 3)
    assert [one.name for one in makes] == list(rules.files(3)) == sorted(one.name for one in (place.tree / FOLDER).iterdir())
    assert "v1b" in makes[1].read_text(encoding="utf-8")


def test_its_folder_is_never_one_that_the_project_has(place):
    assert drawn.folder_for(place.main, place.base, "14-the-gate-design") == FOLDER
    place.draws()
    place.takes()
    assert drawn.folder_for(place.main, place.head, "14-The-Gate-design") == "docs/drawings/14-The-Gate-design-2"


@pytest.mark.parametrize("has, folder", [
    ("Docs/a.md", "Docs/drawings/7-x"), ("docs/Drawings/a.html", "docs/Drawings/7-x"), ("DOCS/DRAWINGS/7-X/v1.html", "DOCS/DRAWINGS/7-x-2"),
])
def test_it_goes_where_the_project_has_its_drawings_however_that_is_written(place, has, folder):
    """On a Mac and Windows these are one folder, and in git they'd be two."""
    (place.main / has).parent.mkdir(parents=True)
    (place.main / has).write_text("x", encoding="utf-8")
    for words in (("add", "."), ("commit", "-qm", "Docs")):
        subprocess.run(["git", *words], cwd=place.main, check=True)
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=place.main, check=True, capture_output=True, text=True).stdout.strip()
    assert drawn.folder_for(place.main, base, "7-x") == folder


def test_a_file_in_the_way_is_no_place_for_drawings(place):
    (place.tree / "docs").write_text("a file")
    with pytest.raises(AeError, match="no place for designs"):
        drawn.make_room(place.tree, FOLDER, 1)


# The next version, beside the ones before


@pytest.mark.parametrize("count, new", [(1, ["v2.html"]), (3, ["v2a.html", "v2b.html", "v2c.html"])])
def test_the_next_version_adds_only_its_own_and_the_earlier_ones_are_what_they_were(place, count, new):
    place.has_three()
    place.draws(count, 2)
    assert place.takes(count, 2) == ""
    assert place.git("diff", "--name-status", place.base, "HEAD").split("\n") == [f"A\t{FOLDER}/{name}" for name in new]
    assert drawn.why_not_only(place.main, place.base, place.head, [f"{FOLDER}/{name}" for name in new]) == ""
    assert sorted(one.name for one in (place.tree / FOLDER).iterdir()) == sorted([*rules.files(3), *new])


@pytest.mark.parametrize("does, says", [
    (lambda folder: (folder / "v1b.html").write_text(page("Mine")), "v1b.html"),
    (lambda folder: (folder / "v1b.html").unlink(), "v1b.html"),
    (lambda folder: (folder / "v3.html").write_text(page()), "v3.html"),
    (lambda folder: (folder / "v2a.html").write_text(page()), "v2a.html"),
], ids=["changed", "deleted", "one after it", "more of it"])
def test_nothing_is_taken_if_an_earlier_version_was_touched_or_more_was_made(place, does, says):
    place.has_three()
    place.draws(1, 2)
    does(place.tree / FOLDER)
    place.refuses(says, version=2)


@links
@pytest.mark.parametrize("does", [
    lambda file, other: (file.write_text(page("Mine"))),
    lambda file, other: (file.unlink()),
    lambda file, other: (file.unlink(), file.symlink_to(other)),
    lambda file, other: (file.unlink(), os.link(other, file)),
    lambda file, other: (file.unlink(), file.mkdir()),
], ids=["changed", "deleted", "a link", "another name", "a folder"])
def test_what_one_did_to_an_earlier_version_is_put_right_before_the_next_begins(place, does):
    """Or it could never be made, however often another one tries. What it led to elsewhere stays as it is."""
    place.has_three()
    other = place.tree.parent / "other.html"
    other.write_text(page("Elsewhere"), encoding="utf-8")
    does(place.tree / FOLDER / "v1b.html", other)
    place.draws(1, 2)
    assert place.takes(1, 2) == ""
    assert (place.tree / FOLDER / "v1b.html").read_bytes() == page("v1b").encode() and "Elsewhere" in other.read_text(encoding="utf-8")
