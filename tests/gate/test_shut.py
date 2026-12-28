"""Which files with a name for secrets are shut in a project: those that git doesn't have with exactly that content."""

import hashlib
import os
import subprocess
import sys
import threading

import pytest

from ae.errors import AeError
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
    outside, plain = put("vault.txt", "another", at=tmp_path), put("data/one.txt")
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


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_a_link_with_another_name_opens_nothing_either(put, tree, tmp_path):
    key, other = put("vault/certs/server.pem", at=tmp_path), put("vault/till.pem", at=tmp_path)
    put("vault/certs/readme.txt", at=tmp_path)
    (tree / "config").symlink_to(tmp_path / "vault/certs")
    (tree / "cert").symlink_to(other)
    (tree / "up").symlink_to(tmp_path)  # it holds the worktree itself, and is no part of the project
    assert around(tree) == {key, other}


def test_a_mark_of_another_repo_does_not_open_code_that_the_main_folder_ignores(put, tree):
    """An agent can make that file."""
    code = put("conf/secrets.py")
    put(".gitignore", "secrets.py\n", at=tree.parent / "shop")
    put("conf/.git", "")
    assert around(tree) == {code}


def test_a_build_and_its_second_run_are_left_alone(put, add, tree):
    put(".gitignore", "dist/\n__pycache__/\ntarget/\n")
    put("src/credentials.js", "exports.a = 1"), put("src/secrets.yaml", "shape: 1"), put("src/credentials.py")
    add(".")
    for name in ("dist/credentials.js", "dist/credentials.js.map", "target/classes/Credentials.class",
                 "src/__pycache__/credentials.cpython-312.pyc"):
        put(name, "made of it")
    put("target/classes/secrets.yaml", "shape: 1")  # a copy of what git has
    assert not around(tree)
    assert put("dist/server.pem", "not in git") in around(tree)


def test_what_python_keeps_of_a_shut_file_is_shut_too(put, tree):
    put(".gitignore", "__pycache__/\nsecrets.py\n")
    there = {put("conf/secrets.py"), put("conf/__pycache__/secrets.cpython-312.pyc", "made of it")}
    assert around(tree) == there


def test_a_python_environment_is_open_whatever_it_is_called(put, tree):
    put(".gitignore", ".env/\nconda/\n")
    for name in (".env/bin/activate", ".env/lib/python3.12/site.py", ".env/pyvenv.cfg", "conda/lib/python3.12/secrets.py"):
        put(name)
    assert not around(tree)
    assert around(tree) == set() and {put(".env/live"), put(".env/lib/server.pem")} == around(tree)


def test_very_many_in_one_folder_are_shut_as_that_folder(put, add, tree, monkeypatch):
    monkeypatch.setattr(shut, "MANY", 3)
    for number in range(4):
        put(f"in/secrets/{number}/db", f"{number}")
    assert around(tree) == {tree.resolve() / "in/secrets"}
    add("in/secrets/2/db")
    assert len(around(tree)) == 3 and tree.resolve() / "in/secrets/2/db" not in around(tree)


@pytest.mark.parametrize("most", ["MOST", "LETTERS"])
def test_more_than_a_sandbox_takes_is_said(put, tree, monkeypatch, most):
    monkeypatch.setattr(shut, most, 1)
    put("a.pem"), put("b.pem")
    with pytest.raises(AeError, match="2 files in .* may hold a secret"):
        around(tree)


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


def test_goes_by_the_ids_that_git_gives(tmp_path):
    (tmp_path / "one").write_bytes(b"hello\n")
    newer = hashlib.sha256(b"blob 6\0hello\n").hexdigest()
    for ids in ({"ce013625030ba8dba906f756967f9e9ca394464a"}, {newer}):
        assert shut._is_committed(tmp_path / "one", ids)
    assert not shut._is_committed(tmp_path / "one", {"a" * 40}) and not shut._is_committed(tmp_path / "one", set())


def test_a_large_file_that_git_has_is_open_too(put, add, tree, monkeypatch):
    monkeypatch.setattr(shut, "LARGE", 5)
    key = put("server.pem", "longer than that")
    assert around(tree) == {key}
    add("server.pem")
    assert not around(tree)


@pytest.mark.skipif(WINDOWS, reason="it has no such files")
def test_never_waits_for_a_pipe(put, add, tree):
    """Reading one waits until someone writes to it. A test can leave one behind, and git doesn't list it."""
    put("till.pem")
    add("till.pem")
    for at in (tree, tree.parent / "shop"):
        os.mkfifo(at / "live.key")
    found = []
    looks = threading.Thread(target=lambda: found.extend(around(tree)), daemon=True)
    looks.start()
    looks.join(20)
    assert set(found) == {(tree / "live.key").resolve(), (tree.parent / "shop/live.key").resolve()}


def test_what_other_tools_install_is_open_if_git_ignores_that_folder(put, tree):
    names = ("vendor/aws/src/Credentials/credentials.json", "vendor/composer/ca-bundle/res/cacert.pem", "deps/castore/priv/cacerts.pem",
             "ios/Pods/a/secrets.py")
    there = {put(name) for name in names} - {(tree / names[-1]).resolve()}  # that's code
    assert around(tree) == there
    put(".gitignore", "/vendor/\ndeps\nPods/\n")
    assert not around(tree)
    assert {put("vendor/a/.env.live"), put("vendor/a/.env")} == around(tree)


def test_ruby_installs_in_a_folder_beside_what_the_project_has(put, tree):
    put(".gitignore", "vendor/bundle/\n")
    put("vendor/bundle/ruby/3.4.0/gems/aws/cacert.pem")
    key = put("vendor/server.pem")
    assert around(tree) == {key}


def test_a_folder_of_the_projects_own_with_such_a_name_opens_nothing(put, tree):
    """That git ignores the one file, or the folder that it's in there, says nothing about `vendor`."""
    put(".gitignore", "credentials.json\nkeys/\nsecrets.py\n")
    there = {put(name) for name in ("app/vendor/credentials.json", "app/vendor/keys/live.pem", "build/credentials.json", "build/secrets.py")}
    assert around(tree) == there
    put("app/vendor/.git", "")  # nor that git can't tell
    assert around(tree) == there


@pytest.mark.parametrize("rules, own, installed", [
    ("vendor/*\n!vendor/ours/\n*.key\n*.pem\n", ["vendor/ours/server.key", "vendor/ours/in/dev.pem", "vendor/a.pem"], ["vendor/aws/res/cacert.pem"]),
    ("*\n!*/\n!*.c\n!.gitignore\n", ["deps/net/server.pem", "deps/a.pem", "build/credentials.json"], []),  # usual for C
    ("*\n!*/\n!*.*\n", ["deps/server.pem", "vendor/ours/server.key", "build/credentials.json", "out/secrets.yml"], []),
    ("build/*\n!build/keep/\ncredentials.json\n", ["build/keep/credentials.json"], ["build/js/secrets.json"]),
    ("keys/\n", ["app/vendor/keys/live.pem"], []),
])
def test_a_folder_that_git_ignores_only_in_part_opens_only_that_part(put, tree, rules, own, installed):
    """What's in the main folder is the owner's, and `.gitignore` there is an ordinary one."""
    main = tree.parent / "shop"
    put(".gitignore", rules, at=main)
    there = {put(name, at=main) for name in own}
    for name in installed:
        put(name, at=main)
    assert around(tree) == there


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_a_link_in_what_was_built_is_shut_where_it_leads(put, tree, tmp_path):
    put(".gitignore", "build/\ndist/\n")
    (tree / "build").mkdir(), (tree / "dist").mkdir()
    there = {put("live/server.key", at=tmp_path), put("one.txt", at=tmp_path), put("config/live/token.txt")}
    (tree / "build/secrets").symlink_to(tmp_path / "live")
    (tree / "dist/credentials.json").symlink_to(tmp_path / "one.txt")
    (tree / "dist/secrets").symlink_to(tree / "config/live")
    found = around(tree)
    assert all(any(one == place or place in one.parents for place in found) for one in there), found


def test_other_env_files_among_what_is_installed_stay_shut(put, tree):
    put(".gitignore", "vendor/\n")
    there = {put("vendor/prod.env"), put("vendor/a/shop.env.live"), put("vendor/a/.envs/b")}
    put("vendor/a/prod.env.js"), put("vendor/a/.env.example")
    assert around(tree) == there


def test_a_copy_in_a_build_of_a_file_from_a_folder_for_secrets_is_shut(put, tree):
    put(".gitignore", "dist/\n")
    there = {put("secrets/dist/pw.txt"), put("dist/secrets/pw.txt")}
    assert around(tree) == there


def test_a_build_of_a_page_about_secrets_can_be_cleared(put, tree):
    put(".gitignore", ".next/\n")
    for name in ("app/secrets/page.js.nft.json", "app/credentials.rsc", "pages/secrets.json", "app/credentials/a.meta"):
        put(f".next/server/{name}")
    assert not around(tree)
    assert {put(".next/standalone/.env.production"), put(".next/server.pem"), put(".next/service_account.json"),
            put(".next/secrets/.aws/config")} == around(tree)


def test_what_a_build_copied_of_a_shut_file_is_shut_too(put, tree):
    """The owner's own build can read it, and `dist` in the main folder then has the real one."""
    main = tree.parent / "shop"
    put(".gitignore", "dist/\ncredentials.json\nsecrets.py\n", at=main)
    names = ("conf/credentials.json", "dist/credentials.json", "conf/secrets.py", "dist/lib/secrets.py")
    there = {put(name, at=main) for name in names}
    assert around(tree) == there


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_what_is_installed_is_open_through_a_link_too(put, tree, tmp_path):
    """As in a reviewer's copy, where `vendor` leads to the worktree's."""
    put(".gitignore", "vendor/\n", at=tree.parent / "shop")
    put("vendor/a/cacert.pem", at=tree.parent / "shop")
    (tree / "vendor").symlink_to(tree.parent / "shop/vendor")
    assert not around(tree)
    (tree / "deps").symlink_to(tmp_path / "deps")
    assert around(tree) == set() and {put("deps/cacert.pem", at=tmp_path)} == around(tree)  # no git there that says so


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
@pytest.mark.parametrize("name", ["185-secret-files", "secrets", "secrets.app", "kubeconfig-view", "prod.env"])
def test_what_the_project_is_called_shuts_nothing(tmp_path, put, name):
    """In a reviewer's copy, what git ignores is a link to the worktree's."""
    main, tree, copy = tmp_path / name, tmp_path / f"{name}-7", tmp_path / f"{name}-7-review"
    for words in (["init", "-q", str(main)], ["-C", str(main), "config", "user.name", "a"], ["-C", str(main), "config", "user.email", "a@b"],
                  ["-C", str(main), "commit", "-q", "--allow-empty", "-m", "One"],
                  *(["-C", str(main), "worktree", "add", "-q", str(at)] for at in (tree, copy))):
        subprocess.run(["git", *words], check=True, capture_output=True)
    for at in (main, tree):
        put("cache", at=at), put("kept/a.txt", at=at)
    (copy / "cache").symlink_to(tree / "cache"), (copy / "kept").symlink_to(tree / "kept"), (tree / "all").symlink_to(main)
    assert not any(around(at) for at in (main, tree, copy))
    key = put("kept/server.pem", at=tree)
    assert around(tree) == around(copy) == {key}


@pytest.mark.skipif(WINDOWS, reason="a link needs more rights there")
def test_what_another_repo_is_called_still_counts(put, tree, tmp_path):
    """Some keep a repo of its own for them, called just that."""
    key = put("secrets/db", at=tmp_path)
    subprocess.run(["git", "init", "-q", str(tmp_path / "secrets")], check=True)
    (tree / "conf").symlink_to(tmp_path / "secrets")
    (tree / "one").symlink_to(key)
    assert key in around(tree)


def test_an_env_file_in_a_language_is_shut_until_git_has_it(put, add, tree):
    there = {put(".env.php"), put(".env.local.php"), put(".env.js")}
    put("config/prod.env.js")  # that's Vue's, and code
    assert around(tree) == there
    add(".")
    assert not around(tree)


@pytest.mark.skipif(WINDOWS or not hasattr(os, "geteuid") or os.geteuid() == 0, reason="nothing is shut to it")
def test_a_file_that_ae_cannot_open_either_is_shut(put, add, tree):
    key = put("server.pem")
    add("server.pem")
    key.chmod(0)
    assert around(tree) == {key}
