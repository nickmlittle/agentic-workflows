"""A reviewer's own copy of a commit: exactly that, with what was installed linked in."""

import json
import os
import shutil
import subprocess
import sys

import pytest

from ae import worktrees
from ae.errors import AeError
from ae.service import copies, workers
from ae.sessions.program import WINDOWS

pytestmark = pytest.mark.git


@pytest.fixture
def tree(repo, git):
    """A worktree with a commit of its own, and what a setup installed in it."""
    folder = repo.parent / "shop-1"
    git("worktree", "add", "-b", "1", str(folder), cwd=repo)
    (folder / ".gitignore").write_text(".venv/\nnode_modules/\n__pycache__/\n*.gen\n.env\n")
    (folder / "src/shop").mkdir(parents=True)
    (folder / "src/shop/__init__.py").write_text("WHERE = __file__\n")
    (folder / "packages/till").mkdir(parents=True)
    (folder / "packages/till/index.js").write_text("module.exports = __filename\n")
    (folder / "packages/till/package.json").write_text(json.dumps({"name": "@shop/till", "version": "1.0.0"}))
    (folder / "packages/till/till.js").write_text("console.log(require('@shop/till')); console.log(require('paint'))\n")
    git("add", "-A", cwd=folder)
    git("commit", "-m", "All", cwd=folder)
    return folder


@pytest.fixture
def make(repo, tree, git):
    return lambda task="t": copies.make(repo, tree, git("rev-parse", "HEAD", cwd=tree), task)


def link(there, place):
    place.parent.mkdir(parents=True, exist_ok=True)
    copies._link(there, place)


def installed(tree):
    """An environment with the project itself in it, and a workspace with a package of its own."""
    packages = tree / (".venv/Lib/site-packages" if WINDOWS else ".venv/lib/python3.10/site-packages")
    packages.mkdir(parents=True)
    (tree / ".venv/pyvenv.cfg").write_text("home = x\n")
    (packages / "_shop.pth").write_text(f"{tree / 'src'}\nimport os\n{tree.parent}\nnot/whole\n")
    (tree / "node_modules/paint").mkdir(parents=True)
    (tree / "node_modules/paint/index.js").write_text("module.exports = 'green'\n")
    link(tree / "packages/till", tree / "node_modules/@shop/till")


def test_it_is_exactly_that_commit_whatever_is_in_the_worktree(make, tree, git):
    sha = git("rev-parse", "HEAD", cwd=tree)
    (tree / "report.txt").write_text("left by a test")
    (tree / "src/shop/__init__.py").write_text("changed by a test")
    copy = make()
    assert copy.folder == tree.with_name("shop-1-review") and copy.of == tree
    assert git("rev-parse", "HEAD", cwd=copy.folder) == sha and git("status", "--porcelain", cwd=copy.folder) == ""
    assert "WHERE" in (copy.folder / "src/shop/__init__.py").read_text() and not (copy.folder / "report.txt").exists()
    assert "All" in git("log", "--format=%s", "main..HEAD" if git("branch", "--list", "main", cwd=copy.folder) else "origin/main..HEAD",
                        cwd=copy.folder)


def test_no_other_file_for_secrets_is_there_either(make, tree):
    (tree / ".gitignore").write_text("*.pem\nsecrets/\nsecrets.py\n.env.*\nout/\n")
    for name in ("server.pem", "secrets/db", "secrets.py", ".env.shop", "out/till.js"):
        (tree / name).parent.mkdir(exist_ok=True)
        (tree / name).write_text("made-up")
    copy = make()
    assert (copy.folder / "out/till.js").exists()
    for name in ("server.pem", "secrets", "secrets.py", ".env.shop"):
        assert not os.path.lexists(copy.folder / name), name


def test_what_git_ignores_is_there_but_no_secret_and_git_overlooks_it(make, tree, git):
    installed(tree)
    (tree / "version.gen").write_text("1.2")
    (tree / "a [1]*.gen").write_text("odd") if not WINDOWS else None
    (tree / ".env").write_text("KEY=made-up")
    (tree / "src/shop/__pycache__").mkdir()
    copy = make()
    assert copy.tests_run and (copy.folder / "version.gen").read_text() == "1.2"
    assert (copy.folder / ".venv/pyvenv.cfg").is_file() and (copy.folder / "node_modules/paint/index.js").is_file()
    assert not (copy.folder / ".env").exists() and not (copy.folder / "src/shop/__pycache__").exists()
    assert git("status", "--porcelain", cwd=copy.folder) == ""


def test_an_installed_project_is_taken_from_the_copy(make, tree):
    installed(tree)
    copy = make()
    assert copy.python_path == (copy.folder / "src",)  # and nothing that leads elsewhere
    says = "import sys; sys.path.append(sys.argv[1]); import shop; print(shop.WHERE)"  # as the environment does it
    done = subprocess.run([sys.executable, "-c", says, str(tree / "src")], capture_output=True, text=True,
                          env={**os.environ, **workers._found_first(copy.python_path)})
    assert done.stdout.strip() == str(copy.folder / "src/shop/__init__.py")


@pytest.mark.skipif(not shutil.which("node"), reason="no node here")
def test_a_workspaces_own_package_is_taken_from_the_copy(make, tree):
    installed(tree)
    copy = make()
    done = subprocess.run(["node", "packages/till/till.js"], cwd=copy.folder, capture_output=True, text=True)
    where, paint = done.stdout.split()
    assert os.path.samefile(where, copy.folder / "packages/till/index.js") and paint == "green"


def test_a_source_only_copy_has_what_git_has_and_stands_by_itself(repo, tree, git):
    installed(tree)
    (tree / "data.gen").write_text("the owner's own")  # git ignores it
    (repo / "export.csv").write_text("the owner's own export")  # added by mistake and taken out again, git keeps it
    git("add", "export.csv", cwd=repo)
    slip = git("rev-parse", ":export.csv", cwd=repo)
    git("reset", "-q", cwd=repo)
    sha = git("rev-parse", "HEAD", cwd=tree)
    copy = copies.make(repo, tree, sha, "t", source_only=True)
    assert git("rev-parse", "HEAD", cwd=copy.folder) == sha and "WHERE" in (copy.folder / "src/shop/__init__.py").read_text()
    for name in ("data.gen", ".venv", "node_modules"):
        assert not os.path.lexists(copy.folder / name), name
    assert copy.python_path == () and not copy.tests_run and copies.changed(copy.folder, sha) == ""
    with pytest.raises(subprocess.CalledProcessError):
        git("cat-file", "-e", slip, cwd=copy.folder)
    away = repo.rename(repo.with_name("away"))  # nothing in the copy leads back to the main folder
    try:
        assert "All" in git("log", "--format=%s", cwd=copy.folder)
    finally:
        away.rename(repo)
    copies.clear(tree, "t")
    assert not copy.folder.exists() and (tree / "data.gen").exists()


def test_without_a_link_it_goes_on_and_says_that_tests_cannot_run(make, tree, monkeypatch):
    installed(tree)
    monkeypatch.setattr(copies, "_link", lambda there, place: (_ for _ in ()).throw(OSError("not allowed")))
    copy = make()
    assert not copy.tests_run and (copy.folder / "src").is_dir()


def test_removing_it_leaves_what_its_links_lead_to(make, tree):
    installed(tree)
    (tree / "version.gen").write_text("1.2")
    (tree / "version.gen").chmod(0o444)
    copy = make()
    copies.clear(tree, "t")
    assert not copy.folder.exists()
    assert (tree / ".venv/pyvenv.cfg").read_text() and (tree / "node_modules/paint/index.js").read_text()
    assert (tree / "packages/till/index.js").read_text() and (tree / "version.gen").read_text() == "1.2"


@pytest.mark.skipif(WINDOWS, reason="no such rights there")
def test_what_cannot_be_removed_is_left_and_the_next_one_goes_elsewhere(make, tree):
    shut = make().folder / "shut"
    (shut / "in").mkdir(parents=True)
    shut.chmod(0)
    try:
        assert make().folder == tree.with_name("shop-1-review-2")
    finally:
        shut.chmod(0o755)
    copies.clear(tree, "t")
    assert not list(tree.parent.glob("shop-1-review*"))


def test_it_is_never_taken_for_another_project(make, repo, tree):
    before = worktrees.main_checkouts()
    copy = make()
    assert copy.folder.parent == repo.parent == worktrees.load_settings().projects_path
    assert worktrees.main_checkouts() == before == [repo]


def test_it_is_made_anew_in_the_same_place(make, tree):
    first = make()
    (first.folder / "mine.txt").write_text("x")
    second = make()
    assert second.folder == first.folder and not (second.folder / "mine.txt").exists()


def test_what_is_not_its_own_is_never_touched(make, tree):
    others = [tree.with_name("shop-1-review"), tree.with_name("shop-1-review-2")]
    others[0].mkdir()
    (others[0] / "mine.txt").write_text("the owner's")
    assert make("another").folder == others[1]
    assert make().folder == tree.with_name("shop-1-review-3")
    copies.clear(tree, "t")
    assert (others[0] / "mine.txt").read_text() and others[1].exists()
    assert not tree.with_name("shop-1-review-3").exists()


def test_with_no_place_left_it_says_so(make, tree):
    for place in copies._places(tree):
        place.mkdir()
    with pytest.raises(AeError, match="no place left"):
        make()


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_a_link_that_an_agent_left_gives_the_reviewer_nothing_new(make, tree, tmp_path):
    """ae itself never opens what one leads to. The reviewer's own sandbox says what it may read there."""
    (tmp_path / "secret").write_text("made-up")
    (tree / "a.gen").symlink_to(tmp_path / "secret")
    assert (make().folder / "a.gen").is_symlink()


def test_no_hook_runs_for_it(make, tree, git, home):
    hooks = home / "hooks"
    hooks.mkdir()
    for name in ("post-checkout", "reference-transaction"):
        (hooks / name).write_text(f"#!/bin/sh\ntouch '{(home / 'ran').as_posix()}'\n")
        (hooks / name).chmod(0o755)
    git("config", "--global", "init.templateDir", str(home), cwd=tree)
    make()
    assert not (home / "ran").exists()


def test_a_reviewer_in_a_copy_can_change_neither_that_nor_the_worktree(make, repo, tree, tmp_path):
    installed(tree)
    (tree / ".env").write_text("KEY=made-up")
    copy = make()
    start = workers._start(
        workers.Job("reviewer", "r", copy.folder, "Look.", "claude", copy_of=copy.of, python_path=copy.python_path),
        tmp_path, None)
    box = start.limits.sandbox
    for place in (copy.folder / "a", copy.folder / ".venv/a", copy.folder / "node_modules/paint/a", tree / "a",
                  repo / ".git/config", repo / ".git/worktrees/shop-1/a", copy.folder / ".git/a"):
        assert not box.may_change(place), place
        assert any(kept in (place.resolve(), *place.resolve().parents) for kept in map(copies.Path.resolve, box.keeps)), place
    assert not box.may_read(tree / ".env") and box.may_read(copy.folder / ".venv/pyvenv.cfg")
    assert str(copy.folder / "src") in start.env["PYTHONPATH"].split(os.pathsep)[:2] and start.folder == copy.folder.resolve()
