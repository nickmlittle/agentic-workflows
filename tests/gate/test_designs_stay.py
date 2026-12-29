"""A version of a design shows exactly what it was, for good. And only what runs in ae itself can add one."""

import ast
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest
from designs_tools import a_design

import ae
from ae.errors import AeError
from ae.rules import designs as rules
from ae.service import designs, schema
from ae.service.store import Store

ONE, TWO = "<!doctype html>\n<h1>One</h1>\r\n<p>caf\u00e9  \n", "<!doctype html><h1>Two</h1>"
SOURCE = Path(ae.__file__).parent


@pytest.fixture
def path(home):
    return home / "ae.db"


@pytest.fixture
def store(path):
    with closing(Store(path)) as store:
        yield store


@pytest.fixture
def chat(store, repo):
    return store.make_project("Shop", [str(repo)])["conversation"]["id"]


@pytest.fixture
def commit(git, repo):
    def commits(**files):
        for name, text in files.items():
            (repo / f"{name}.html").write_bytes(text if isinstance(text, bytes) else text.encode())
        git("add", "-A", cwd=repo)
        git("commit", "-qm", "Designs", cwd=repo)
        return git("rev-parse", "HEAD", cwd=repo)

    return commits


@pytest.fixture
def take(store, chat, repo):
    def takes(sha, version=1, keys="A", **more):
        given = {"name": "The list", "folder": repo, "designs": [a_design(key) for key in keys], **more}
        return designs.take(store, chat, version=version, commit=sha, **given)

    return takes


# An older version stays


def test_an_older_version_stays_what_it_was(store, take, commit, git, repo, path):
    first = take(commit(a=ONE))
    second = take(commit(a=TWO), 2)
    (repo / "a.html").write_text("<h1>In the folder now</h1>", encoding="utf-8")
    was = git("rev-parse", f"{first['sha']}:a.html", cwd=repo)
    git("replace", was, git("rev-parse", "HEAD:a.html", cwd=repo), cwd=repo)  # git by itself shows the other one now
    assert git("show", f"{first['sha']}:a.html", cwd=repo) == TWO
    for _ in range(2):  # also once ae was ended and started again
        with closing(Store(path)) as again:
            assert designs.read(again, first["id"], "A") == ONE.encode()
            assert designs.read(again, second["id"], "A") == TWO.encode()


def test_ae_ended_and_started_again_has_all_versions_and_what_was_said(path, store, take, commit, chat):
    sha = commit(a=ONE, b=TWO)
    store.say(chat, "Show me two", "1")
    take(sha, keys="AB", pick="B", says="B is quicker.\nA is safer.")
    take(sha, 2)
    store.design_opened(store.state()["design_sets"][0]["id"], "B", False, "Oh")
    before = store.state()["design_sets"], store.conversation(chat)["entries"]
    store.close()
    with closing(Store(path)) as again:
        assert (again.state()["design_sets"], again.conversation(chat)["entries"]) == before
        first, second = again.state()["design_sets"]
    assert (first["pick"], first["says"], first["failed"]) == ("B", "B is quicker.\nA is safer.", {"B": "Oh"})
    assert [one["design_set"] for one in before[1]] == [None, first["id"], second["id"]]


@pytest.mark.parametrize("change", ["sha = 'x'", "designs = '[]'", "says = 'x'", "pick = 'A'", "version = 3", "name = 'x'"])
def test_nothing_in_ae_can_change_a_version(path, take, commit, change):
    take(commit(a=ONE))
    records = sqlite3.connect(path)
    with pytest.raises(sqlite3.IntegrityError, match="never changes"):
        records.execute(f"UPDATE design_set SET {change}")
    records.close()


def test_the_same_version_is_kept_once_and_no_other_takes_its_place(store, take, commit):
    first, other = commit(a=ONE), commit(a=TWO)
    made = take(first)
    assert take(first)["id"] == made["id"]  # as after ae was cut off just then
    for sha, version, more in ((other, 1, {}), (first, 1, {"says": "Else"}), (other, 3, {}), (other, 2, {"name": "Another"})):
        with pytest.raises(AeError):
            take(sha, version, **more)
    assert len(store.state()["design_sets"]) == 1


# What can't be shown


def test_one_that_cannot_be_shown_says_why_and_the_others_open(store, take, commit, git, repo):
    if sys.platform != "win32":
        (repo / "b.html").symlink_to("a.html")
    kept = take(commit(a=ONE, c=b"<h1>\xff\xfe"), keys="ABC")
    assert designs.problem(store, kept["id"], "A") == ""
    assert "ordinary" in designs.problem(store, kept["id"], "B") or sys.platform == "win32"
    assert "UTF-8" in designs.problem(store, kept["id"], "C")
    large = take(commit(a="<p>" + "x" * rules.BIGGEST, c="No page"), 2, keys="ABC")
    assert "larger than 5 MB" in designs.problem(store, large["id"], "A")
    assert "no page" in designs.problem(store, large["id"], "C")
    gone = take(commit(d=ONE), 3, designs=[a_design(file="not/there.html")])
    assert "isn't in commit" in designs.problem(store, gone["id"], "A")
    with pytest.raises(AeError):
        designs.read(store, kept["id"], "D")
    (repo / ".git").rename(repo / "gone")
    assert designs.problem(store, kept["id"], "A") == f"Its commit, {kept['sha'][:7]}, isn't there any more."


# What comes in is checked


@pytest.mark.parametrize("wrong", [
    {"version": 0}, {"version": True}, {"version": "1"}, {"commit": "main"}, {"commit": "a" * 39}, {"commit": "--help"},
    {"designs": []}, {"designs": [a_design(key) for key in "ABCD"]}, {"designs": [a_design("B")]}, {"designs": [a_design("A"), a_design("A")]},
    {"designs": [a_design("A"), a_design("B", "a.html")]}, {"designs": [{**a_design(), "more": 1}]}, {"designs": [{"key": "A"}]}, {"designs": ["A"]},
    {"name": ""}, {"name": "x" * 81}, {"name": "a\nb"}, {"name": "a\u202eb"}, {"pick": "B"}, {"pick": None}, {"says": "x" * 1001}, {"says": 1},
    *({"designs": [a_design(**{name: value})]} for name, value in (
        ("line", "x" * 201), ("good", ""), ("bad", None), ("look", []), ("look", "ab"), ("look", ["x"] * 6), ("look", ["x" * 161]),
        ("file", "/etc/a.html"), ("file", "../a.html"), ("file", "a/../b.html"), ("file", "a\\b.html"), ("file", "a.js"), ("file", "a//b.html"))),
], ids=lambda one: str(one)[:60])
def test_a_set_that_is_not_right_is_refused(wrong):
    good = {"name": "The list", "version": 1, "commit": "a" * 40, "designs": [a_design()], "pick": "", "says": ""}
    assert rules.why_not(**good) == ""
    assert rules.why_not(**{**good, **wrong})


def test_only_a_commit_of_the_projects_own(store, take, commit, repo, git, tmp_path):
    sha = commit(a=ONE)
    other = tmp_path / "other"
    git("clone", "-q", str(repo), str(other), cwd=tmp_path)
    for folder, at in ((other, sha), (tmp_path, sha), (repo, "b" * 40)):
        with pytest.raises(AeError):
            take(at, folder=folder)
    assert store.state()["design_sets"] == []
    tree = tmp_path / "tree"
    git("worktree", "add", "-q", str(tree), cwd=repo)
    assert take(sha, folder=tree)["repo"] == str(repo.resolve())  # a worktree goes, and the repo stays


@pytest.mark.parametrize("length", [40, 64])
def test_a_branch_that_is_named_like_a_commit_is_none(store, take, commit, repo, git, length):
    """It moves, and what was kept would change with it."""
    sha = commit(a=ONE)
    name = "b" * length
    (repo / ".git/refs/heads" / name).write_text(f"{sha}\n", encoding="utf-8")  # as git itself may refuse to make one
    if length == 64:
        assert git("rev-parse", name, cwd=repo) == sha
    with pytest.raises(AeError, match="isn't in"):
        take(name)
    assert store.state()["design_sets"] == []


# The one way in


def uses(name):
    """The files of ae in which something is used or taken in by this name."""
    return {file.relative_to(SOURCE).as_posix() for file in SOURCE.rglob("*.py")
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))
            if (isinstance(node, ast.Attribute) and node.attr == name) or (isinstance(node, ast.alias) and node.name == name)}


def test_nothing_that_the_page_or_a_lead_can_send_adds_a_design():
    """Every request and every tool of a lead leads to code in here, and none of it calls either of these."""
    assert uses("keep_designs") == {"service/designs.py"}
    # A designer's, once ae has looked at what's in its commit. `Works._read` begins that for a report, and nothing else does.
    assert uses("take") == {"service/merging.py", "service/work.py"}
    adding = [file for file in SOURCE.rglob("*.py") if "design_set" in file.read_text(encoding="utf-8")]
    assert {one.name for one in adding} == {"schema.py", "store.py"}


def test_what_the_page_says_of_one_only_changes_that(store, take, commit):
    kept = take(commit(a=ONE, b=TWO), keys="AB")
    store.design_opened(kept["id"], "A", False, "x" * 9999)
    now = store.designs(kept["id"])
    assert now == {**kept, "failed": {"A": "x" * 300}, "rev": now["rev"]} and now["rev"] > kept["rev"]
    store.design_opened(kept["id"], "A", True)
    assert store.designs(kept["id"])["failed"] == {}
    for id, key in ((kept["id"], "C"), ("no", "A")):
        with pytest.raises(AeError):
            store.design_opened(id, key, False)


# The ae before this


def test_records_from_before_there_were_designs_open(path, monkeypatch, repo, git):
    step = next(at for at, one in enumerate(schema.STEPS) if "CREATE TABLE design_set" in one[0])
    with monkeypatch.context() as before:
        before.setattr(schema, "STEPS", schema.STEPS[:step])
        chat = "c"
        with closing(schema.connect(path)) as old:  # as the store of today has columns that weren't there yet
            old.execute("INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Shop', ?, 'then', 1)", (json.dumps([str(repo)]),))
            old.execute("INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', '', 'then', 1)")
            old.execute("INSERT INTO entry (id, conversation, place, kind, by, text, data, state, made, rev) "
                        "VALUES ('e1', 'c', 1, 'message', 'owner', 'Beans?', '{}', 'done', '2026-03-01T10:00:00Z', 1)")
    with closing(Store(path)) as now:
        assert now.state()["design_sets"] == []
        assert [(one["text"], one["design_set"]) for one in now.conversation(chat)["entries"]] == [("Beans?", None)]
        sha = git("rev-parse", "HEAD", cwd=repo)
        designs.take(now, chat, name="The list", version=1, folder=repo, commit=sha, designs=[a_design()])
        assert len(now.conversation(chat)["entries"]) == 2
