"""Finishing a worktree never loses anything."""

import sys

import pytest
from worktree_tools import (  # noqa: F401
    colleague, commit, detached, env_file, everything, finish, ignore, make, one_more_commit, pulls, pushed,
    said, squash, tip, untracked, with_env_files,
)

from ae import worktrees
from ae.errors import AeError
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.night_on_windows


def test_an_ignored_file_in_main_is_not_overwritten(make, colleague, commit, git, repo, said):
    """git would do it without a word."""
    (repo / ".git" / "info" / "exclude").write_text("local.txt\n", encoding="utf-8")
    (repo / "local.txt").write_text("mine\n", encoding="utf-8")
    commit(colleague, "local.txt", "theirs\n")
    git("push", cwd=colleague)

    make()

    assert (repo / "local.txt").read_text(encoding="utf-8") == "mine\n"
    assert any("main" in line for line in said)


def test_env_files_are_copied_only_when_the_owner_said_so(make, commit, git, repo):
    commit(repo, ".gitignore", ".env*\n!.env.example\nnode_modules\n")
    commit(repo, ".env.example", "KEY=\n")
    (repo / "web").mkdir()
    commit(repo, "web/page.txt")
    git("push", cwd=repo)
    (repo / ".env").write_text("KEY=1\n", encoding="utf-8")
    (repo / "web" / ".env.local").write_text("KEY=2\n", encoding="utf-8")
    (repo / ".env.from-18-import").write_text("KEY=3\n", encoding="utf-8")  # another worktree's
    (repo / "node_modules" / "thing").mkdir(parents=True)
    (repo / "node_modules" / "thing" / ".env").write_text("x", encoding="utf-8")

    assert not (make("without").folder / ".env").exists()

    save_project("shop", ProjectSettings(copy_env_files=True))
    folder = make("with").folder

    assert (folder / ".env").read_text(encoding="utf-8") == "KEY=1\n"
    assert (folder / "web" / ".env.local").read_text(encoding="utf-8") == "KEY=2\n"
    assert not (folder / "node_modules").exists()
    assert not (folder / ".env.from-18-import").exists()
    assert git("status", "--porcelain", cwd=folder) == ""

    (folder / ".env").write_text("KEY=changed\n", encoding="utf-8")
    make("with")
    assert (folder / ".env").read_text(encoding="utf-8") == "KEY=changed\n"


def test_an_env_file_the_worktree_would_not_ignore_is_not_copied(make, git, repo):
    """The next `git add .` there would publish it."""
    save_project("shop", ProjectSettings(copy_env_files=True))
    (repo / ".gitignore").write_text(".env\n", encoding="utf-8")  # not on main yet
    (repo / ".env").write_text("KEY=1\n", encoding="utf-8")

    assert not (make().folder / ".env").exists()


def edited(tree, git):
    (tree.folder / "login.txt").write_text("more\n", encoding="utf-8")


def staged(tree, git):
    edited(tree, git)
    git("add", ".", cwd=tree.folder)


def untracked_and_hidden(tree, git):
    """With this setting `git status` and `git worktree remove` both say all is clean."""
    git("config", "status.showUntrackedFiles", "no", cwd=tree.main)
    untracked(tree, git)


def hidden_edit(flag):
    def run(tree, git):
        edited(tree, git)
        git("update-index", flag, "login.txt", cwd=tree.folder)

    return run


def nested_repo(tree, git):
    ignore(tree, "scratch")
    (tree.folder / "scratch" / "library").mkdir(parents=True)
    git("init", cwd=tree.folder / "scratch" / "library")


def nested_worktree(tree, git):
    """Where Claude Code and the old version of ae put theirs."""
    ignore(tree, ".claude")
    git("worktree", "add", ".claude/worktrees/sub", cwd=tree.folder)
    (tree.folder / ".claude" / "worktrees" / "sub" / "notes.txt").write_text("x", encoding="utf-8")


def on_another_branch(tree, git):
    """Perhaps one that others share."""
    git("switch", "--no-track", "-c", "develop", "origin/main", cwd=tree.folder)


def locked(tree, git):
    git("worktree", "lock", str(tree.folder), "--reason", "on a USB stick", cwd=tree.main)


@pytest.mark.parametrize(
    "spoil, reason",
    [
        (edited, "uncommitted"),
        (staged, "uncommitted"),
        (untracked, "notes.txt"),
        (untracked_and_hidden, "notes.txt"),
        (detached, "branch"),
        (one_more_commit, "#7"),
        (locked, "USB stick"),
        (hidden_edit("--skip-worktree"), "login.txt"),
        (hidden_edit("--assume-unchanged"), "login.txt"),
        (nested_repo, "library"),
        (nested_worktree, "sub"),
        (env_file, ".env"),
        (on_another_branch, "develop"),
    ],
)
def test_merged_work_with_something_left_over_is_kept(
    spoil, reason, pushed, tip, squash, finish, git, everything
):
    squash(tip)
    spoil(pushed, git)
    before = everything()

    with pytest.raises(AeError, match=reason):
        finish(pushed, close_agent=lambda: pytest.fail("It closed the agent"))

    assert everything() == before


@pytest.mark.parametrize(
    "name, why",
    [
        (".env", "differs from the one in shop"),
        ("web/.env.local", "differs from the one in shop"),
        (".env.test", "not in shop"),
        ("only-env/.env", "not in shop"),  # git calls the whole folder ignored
        (" only-env/.env", "not in shop"),
        (".ENV.TEST", "not in shop"),
    ],
)
def test_an_env_file_that_would_be_lost_is_kept(name, why, with_env_files, finish, everything):
    for ignored in (" only-env", ".ENV*"):
        ignore(with_env_files, ignored)
    file = with_env_files.folder / name
    file.parent.mkdir(exist_ok=True)
    file.write_text("KEY=changed\n", encoding="utf-8")
    before = everything()

    with pytest.raises(AeError) as refusal:
        finish(with_env_files, close_agent=lambda: pytest.fail("It closed the agent"))

    said = f"{refusal.value} {refusal.value.next_step}"
    assert f": {name} ({why})" in said.splitlines()[0]  # Tidy up shows only that line
    assert str(with_env_files.main) in refusal.value.next_step
    assert "owner decides" in refusal.value.next_step
    assert "hush" not in said and "changed" not in said
    assert everything() == before


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
@pytest.mark.parametrize(
    "folder",
    [
        "shop-fix-login",
        pytest.param(
            "Shop-Fix-Login",
            marks=pytest.mark.skipif(sys.platform == "linux", reason="It tells capitals apart"),
        ),
    ],
)
def test_an_env_file_the_main_checkout_only_links_to_is_kept(folder, with_env_files, finish):
    kept = with_env_files.main / ".env"
    kept.unlink()
    kept.symlink_to(with_env_files.folder.with_name(folder) / ".env")

    with pytest.raises(AeError, match=r"\.env \(only a link to it in shop\)"):
        finish(with_env_files)

    assert kept.read_bytes() == b"KEY=hush\nOTHER=2\n"


@pytest.mark.parametrize(
    "name", [".envs/production", ".envs/.local/django", "web/.ENV.d/live", "only-env/.envs/a b.pem"])
def test_a_file_in_an_ignored_env_folder_is_kept(name, with_env_files, finish, everything):
    """Whatever it's called: git names only the folder."""
    ignore(with_env_files, ".ENV*")
    file = with_env_files.folder / name
    file.parent.mkdir(parents=True)
    file.write_text("KEY=hush\n", encoding="utf-8")
    before = everything()

    with pytest.raises(AeError) as refusal:
        finish(with_env_files, close_agent=lambda: pytest.fail("It closed the agent"))

    assert f": {name} (not in shop)." in str(refusal.value)
    assert "KEY" not in str(refusal.value) and "hush" not in str(refusal.value)
    assert everything() == before

    kept = with_env_files.main / name
    kept.parent.mkdir(parents=True)
    kept.write_text("KEY=other\n", encoding="utf-8")
    with pytest.raises(AeError, match="differs from the one in shop"):
        finish(with_env_files)

    kept.write_text("KEY=hush\n", encoding="utf-8")
    finish(with_env_files)
    assert not with_env_files.folder.exists() and kept.exists()


def test_unmerged_work_is_kept(pushed, finish, pulls, tip, everything):
    pulls.append({"number": 7, "branch": "fix-login", "base": "main", "state": "open", "tip": tip})
    before = everything()

    with pytest.raises(AeError, match="merged"):
        finish(pushed)

    assert everything() == before


def test_work_merged_somewhere_other_than_main_is_kept(pushed, tip, squash, finish, everything):
    """That branch may never reach main itself."""
    squash(tip, base="next")
    before = everything()

    with pytest.raises(AeError, match="merged"):
        finish(pushed)

    assert everything() == before


def test_commits_only_on_github_are_kept(pushed, tip, squash, finish, colleague, commit, git, everything):
    squash(tip)
    git("switch", "fix-login", cwd=colleague)
    commit(colleague, "theirs.txt")
    git("push", cwd=colleague)
    before = everything()

    with pytest.raises(AeError, match="origin"):
        finish(pushed)

    assert everything() == before


def test_a_worktree_on_main_is_kept(repo, origin, finish, git, everything):
    """One made by hand: ae doesn't make them."""
    git("switch", "-c", "elsewhere", cwd=repo)
    git("worktree", "add", "../shop-main", "main", cwd=repo)
    tree = worktrees.Worktree("shop", "main", repo, repo.parent / "shop-main")
    before = everything()

    with pytest.raises(AeError, match="main"):
        finish(tree)

    assert everything() == before


def test_nothing_goes_when_origin_cannot_be_reached(make, finish, origin):
    tree = make()
    origin.rename(origin.with_name("unplugged"))

    with pytest.raises(AeError, match="fetch"):
        finish(tree)

    assert tree.folder.exists()


def test_a_commit_pushed_at_the_last_moment_stays_on_github(
    pushed, tip, squash, finish, colleague, commit, git, origin, said
):
    squash(tip)
    git("fetch", cwd=colleague)
    git("switch", "fix-login", cwd=colleague)
    late = commit(colleague, "late.txt")

    finish(pushed, close_agent=lambda: git("push", cwd=colleague))

    assert git("rev-parse", "fix-login", cwd=origin) == late
    assert any("origin" in line for line in said)
