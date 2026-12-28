"""Which files with a name for secrets are shut in a project: those that git doesn't have with exactly that content."""

import hashlib
import os
import subprocess
import sys

import pytest

from ae.service import shut

WINDOWS = sys.platform == "win32"


@pytest.fixture
def put(tree):
    def put(name, text="made-up", at=tree):
        (at / name).parent.mkdir(parents=True, exist_ok=True)
        (at / name).write_text(text, encoding="utf-8")
        return (at / name).resolve()

    return put


@pytest.fixture
def add(tree):
    def add(*names, at=tree):
        for words in (["add", "-f", *names], ["commit", "-qm", "More"]):
            subprocess.run(["git", *words], cwd=at, check=True, capture_output=True)

    return add


def around(tree):
    return set(shut.around(tree))


@pytest.mark.parametrize("name", [
    "server.pem", "service_account.json", "prod.env", ".envs/live", "secrets/db", "in/deep/Server.KEY", ".env.shop", ".npmrc"])
def test_shut_in_the_worktree_and_in_the_main_folder_whether_git_ignores_it_or_not(put, tree, name):
    main = tree.parent / "shop"
    there = {put(name), put(name, at=main)}
    assert around(tree) == there
    put(".gitignore", f"{name}\n")
    assert around(tree) == there


def test_what_git_has_with_that_content_is_open_and_shut_once_it_differs(put, add, tree):
    npm, key = put(".npmrc", "save-exact=true\n"), put("tests/server.pem")
    add(".npmrc", "tests/server.pem")
    assert not around(tree)
    npm.write_text("token=made-up", encoding="utf-8")
    assert around(tree) == {npm}
    npm.write_bytes(b"save-exact=true\r\n")  # as git writes it on Windows
    key.unlink()
    assert not around(tree)


def test_a_name_that_was_put_in_git_without_the_content_opens_nothing(put, tree):
    """An agent can do that without reading the file."""
    key = put("server.pem", "really secret")

    def git(*words, text=None):
        return subprocess.run(["git", *words], cwd=tree, input=text, check=True, capture_output=True, text=True).stdout.strip()

    empty = git("hash-object", "-w", "--stdin", text="nothing")
    git("update-index", "--add", "--cacheinfo", f"100644,{empty},server.pem")
    assert around(tree) == {key}
    git("commit", "-qm", "It looks as if git had it")
    git("update-index", "--assume-unchanged", "server.pem")
    assert not git("status", "--porcelain") and around(tree) == {key}


def test_source_code_and_examples_are_shut_only_if_git_ignores_them(put, tree):
    main = tree.parent / "shop"
    names = ("src/credentials.py", "secrets.h", ".env.example")
    here = {put(name) for name in names}
    assert not around(tree)
    put(".gitignore", "secrets.h\n.env*\nsrc/credentials.py\n")
    assert around(tree) == here
    # An agent can change that one, and not the main folder's.
    put(".gitignore", "")
    put(".gitignore", "secrets.h\n", at=main)
    assert around(tree) == {tree.resolve() / "secrets.h"}


def test_what_is_installed_is_open(put, tree):
    for name in ("node_modules/a/.env", ".venv/lib/python3.12/site-packages/certifi/cacert.pem"):
        put(name)
    assert not around(tree)


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_a_link_is_shut_where_it_leads(put, add, tree, tmp_path):
    outside, plain = put("vault.txt", at=tmp_path), put("data/one.txt")
    (tree / "server.pem").symlink_to(outside)
    add("server.pem")  # git has only where it leads
    (tree / "secrets").symlink_to(tree / "data")
    assert around(tree) == {outside, plain}
    add("data/one.txt")
    assert around(tree) == {outside}
    # Not all that an agent works on, and nothing that's installed.
    (tree / "all.pem").symlink_to(tree)
    (tree / "ca.pem").symlink_to(put(".venv/lib/site-packages/certifi/cacert.pem"))
    assert around(tree) == {outside}


def test_looks_into_another_repo_in_there_and_runs_nothing_of_it(put, tree):
    inner = tree / "inner"
    subprocess.run(["git", "init", "-q", str(inner)], check=True)
    key = put("inner/server.pem")
    put("inner/secrets.py")
    marker = tree.parent / "ran"
    subprocess.run(["git", "config", "core.fsmonitor", f"touch {marker.as_posix()}; false"], cwd=inner, check=True)
    assert around(tree) == {key} and not marker.exists()


def test_without_git_all_of_them_are_shut(tmp_path):
    (tmp_path / "secrets.py").write_text("x", encoding="utf-8")
    assert shut.inside(tmp_path) == [(tmp_path / "secrets.py").resolve()]


def test_goes_by_the_ids_that_git_gives():
    assert shut._id(b"hello\n", "a" * 40) == "ce013625030ba8dba906f756967f9e9ca394464a"
    assert len(shut._id(b"", "a" * 64)) == hashlib.sha256().digest_size * 2


@pytest.mark.skipif(WINDOWS or not hasattr(os, "geteuid") or os.geteuid() == 0, reason="nothing is shut to it")
def test_a_file_that_ae_cannot_open_either_is_shut(put, add, tree):
    key = put("server.pem")
    add("server.pem")
    key.chmod(0)
    assert around(tree) == {key}
