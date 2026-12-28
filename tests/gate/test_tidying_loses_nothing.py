"""Deleting worktrees from the list never loses anything."""

import json
import subprocess

import pytest
from test_panel import LOCAL, at_the_keys, hear, quick_hands, terminal  # noqa: F401
from tidy_tools import (  # noqa: F401
    branches, commit, flat, github, new_repo, new_tree, on_github, press, squash, tidy_up, under,
)

from ae import agents, worktrees
from ae.commands import terminals as opening
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.night_on_windows


def test_commits_added_after_a_squash_merge_mean_it_is_not_merged(
    new_repo, new_tree, squash, commit, git
):
    repo = new_repo("recipe-box")
    tree = new_tree(repo, "16-metric-units", pushed=True)
    squash(tree, 19)
    tip = commit(tree, "typo.txt")

    here = tidy_up((100, 30))

    assert "1 commit since #19 merged" in under(here, "Not merged: its branch is kept")
    here.to("16-metric-units")
    assert "#19 merged, but 1 commit was added after it. Only here." in here.text
    assert "keeps the branch with its 1 commit." in here.text

    press(here, "d")
    assert here.panel.message.endswith("Its branch is kept, with 1 commit.")
    assert not tree.exists() and git("rev-parse", "16-metric-units", cwd=repo) == tip
    assert "16-metric-units" in on_github(git, repo)


@pytest.mark.parametrize("state, into", [("CLOSED", "main"), ("MERGED", "develop")])
def test_a_pull_request_that_did_not_reach_main_does_not_count(
    new_repo, new_tree, github, git, state, into
):
    tree = new_tree(new_repo("shop"), "fix")
    github.add(4, "fix", git("rev-parse", "HEAD", cwd=tree), state=state, into=into)

    assert "fix" in under(tidy_up(), "Not merged: its branch is kept")


def test_one_with_a_pull_request_open_keeps_its_branch(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "15-search", pushed=True)
    github.add(51, "15-search", git("rev-parse", "HEAD", cwd=tree), state="OPEN")
    here = tidy_up()
    assert "#51, waiting for review" in under(here, "Pull request open: its branch is kept")

    press(here.to("15-search"), "d")

    assert not tree.exists()
    assert "15-search" in branches(git, repo) and "15-search" in on_github(git, repo)


@pytest.mark.parametrize("branch", [
    "trunk", "develop", "release/2.1", "next", "1.x", "v2", "stable/2", "qa", "beta",
    "next-major", "support/1.2", "2.0-stable", "uat"])
def test_a_branch_others_start_from_is_never_deleted(new_repo, new_tree, github, git, branch):
    repo = new_repo("shop")
    tree = new_tree(repo, branch, pushed=True)
    git("push", "--quiet", "origin", f"{branch}:main", cwd=repo)

    here = tidy_up().to(branch)
    assert "keeps the branch, as others start from it" in here.text
    press(here, "d")

    assert not tree.exists()
    assert branch in branches(git, repo) and branch in on_github(git, repo)


def test_a_worktree_switched_to_another_branch_keeps_that_branch(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix")
    git("switch", "--no-track", "-c", "shared-with-robin", "origin/main", cwd=tree)

    here = tidy_up().to("shared-with-robin")
    assert "keeps the branch, as it isn't this task's." in here.text
    press(here, "d")

    assert not tree.exists() and {"fix", "shared-with-robin"} <= set(branches(git, repo))


def test_commits_only_on_github_keep_the_branch_there(
    new_repo, new_tree, squash, commit, git, home
):
    """A colleague went on with it after it was merged."""
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 7)
    colleague = home / "colleague-7"
    git("switch", "--quiet", "fix", cwd=colleague)
    theirs = commit(colleague, "more.txt")
    git("push", "--quiet", "origin", "fix", cwd=colleague)

    here = tidy_up().to("fix")
    assert "its branch here. The one on GitHub stays" in here.text
    press(here, "d")

    assert not tree.exists() and branches(git, repo) == ["main"]
    assert git("rev-parse", "fix", cwd=home / "github" / "shop.git") == theirs


def test_a_commit_pushed_after_the_look_stays_on_github(
    new_repo, new_tree, squash, commit, git, home
):
    repo = new_repo("shop")
    squash(new_tree(repo, "fix", pushed=True), 7)
    here = tidy_up().to("fix")
    colleague = home / "colleague-7"
    git("switch", "--quiet", "fix", cwd=colleague)
    theirs = commit(colleague, "more.txt")
    git("push", "--quiet", "origin", "fix", cwd=colleague)

    press(here, "d")

    assert git("rev-parse", "fix", cwd=home / "github" / "shop.git") == theirs
    assert repo.with_name("shop-fix").exists() and "it has changed since you looked" in flat(here)
    press(here, "d")
    assert branches(git, repo) == ["main"]
    assert git("rev-parse", "fix", cwd=home / "github" / "shop.git") == theirs


@pytest.fixture
def merged_then_not(new_repo, new_tree, github, git):
    """Merged into main, and a way to take it back out of there."""

    def run(shared):
        repo = new_repo("tide", shared)
        tree = new_tree(repo, "moon", pushed=shared)
        before = git("rev-parse", "main", cwd=repo)
        if shared:
            git("push", "--quiet", "origin", "moon:main", cwd=repo)
            undo = lambda: git("push", "--quiet", "--force", "origin", f"{before}:main", cwd=repo)
        else:
            git("merge", "--ff-only", "moon", cwd=repo)
            undo = lambda: git("reset", "--hard", before, cwd=repo)
        return repo, tree, undo

    return run


@pytest.mark.parametrize("shared", [True, False])
def test_the_only_branch_with_the_work_is_kept_if_main_no_longer_has_it(
    merged_then_not, git, shared
):
    repo, tree, undo = merged_then_not(shared)
    here = tidy_up().choose("Tick the merged one")
    undo()

    here.choose("Delete the one ticked")

    assert tree.exists() and "moon" in branches(git, repo)
    assert not shared or "moon" in on_github(git, repo)
    assert "it has changed since you looked" in flat(here)
    here.panel.move(0)
    assert "moon" in under(here, "Not merged: its branch is kept")


def test_it_is_kept_too_if_main_loses_it_while_the_agent_closes(
    merged_then_not, git, terminal, monkeypatch
):
    repo, tree, undo = merged_then_not(False)
    save_project("tide", LOCAL)
    opening.quick_task("tide", "other", print)
    path = agents.record_path("tide-other")
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")),
                                "folder": str(tree)}), encoding="utf-8")
    hear("tide-other", "finished")
    really_close = terminal.close
    monkeypatch.setattr(terminal, "close", lambda window: (undo(), really_close(window)))

    press(tidy_up().to("moon"), "d")

    assert tree.exists() and "moon" in branches(git, repo)


def test_commits_that_no_branch_keeps_ask_first(new_repo, new_tree, github, commit, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", commits=0)
    git("switch", "--detach", cwd=tree)
    commit(tree, "a.txt")
    commit(tree, "b.txt")

    here = tidy_up().to("shop-fix")
    assert "! 2 commits on no branch" in here.text
    press(here, "d")

    assert "2 commits that no branch has" in here.text and tree.exists()
    here.choose("Delete it, and lose 2 commits on no branch")
    assert not tree.exists() and branches(git, repo) == ["fix", "main"]


def _locked(tree, git):
    git("worktree", "lock", str(tree), "--reason", "on a USB stick", cwd=tree)


def _overlooked(tree, git):
    git("update-index", "--assume-unchanged", "fix-0.txt", cwd=tree)


def _repo_inside(tree, git):
    (tree / ".envs" / "library").mkdir(parents=True)  # which git ignores
    git("init", cwd=tree / ".envs" / "library")


def _submodule(tree, git):
    tip = git("rev-parse", "HEAD", cwd=tree)
    git("update-index", "--add", "--cacheinfo", f"160000,{tip},vendor", cwd=tree)
    git("commit", "-m", "Vendor", cwd=tree)


@pytest.mark.parametrize("spoil, why", [
    (_locked, "USB stick"), (_overlooked, "fix-0.txt"), (_repo_inside, "library"),
    (_submodule, "submodules"),
])
def test_one_that_git_cannot_remove_safely_says_why_and_stays(
    new_repo, new_tree, github, git, spoil, why
):
    tree = new_tree(new_repo("shop"), "fix")
    spoil(tree, git)

    here = tidy_up().to("fix")
    assert "! ae can't delete it safely" in here.text
    press(here, "d")
    assert why in here.panel.message
    here.panel.enter()

    assert why in here.panel.message and "[x]" not in here.text
    assert tree.exists()


def _writes(tree, git, commit):
    (tree / "notes.txt").write_text("x", encoding="utf-8")


def _commits(tree, git, commit):
    commit(tree, "more.txt")


def _copies_env(tree, git, commit):
    (tree / ".env").write_text("KEY=1\n", encoding="utf-8")


def _switches(tree, git, commit):
    git("switch", "--no-track", "-c", "elsewhere", cwd=tree)


def _locks(tree, git, commit):
    _locked(tree, git)


CHANGES = [_writes, _commits, _copies_env, _switches, _locks]


@pytest.mark.parametrize("change", CHANGES)
def test_one_that_has_changed_since_the_look_stays(
    new_repo, new_tree, squash, git, commit, change
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 7)
    here = tidy_up().to("fix")
    change(tree, git, commit)

    press(here, "d")

    assert tree.exists() and "fix" in branches(git, repo) and "fix" in on_github(git, repo)
    assert "is still there: it has changed since you looked." in flat(here)
    here.panel.message = ""
    row = next(line for line in here.lines() if "[ ]" in line)
    assert "merged as #7" not in row  # it's shown as it is now


def test_what_comes_after_the_last_look_is_kept(new_repo, new_tree, squash, git, monkeypatch):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 7)
    here, remove = tidy_up().to("fix"), worktrees._remove

    def later(*args):
        (tree / "late.txt").write_text("x", encoding="utf-8")
        remove(*args)

    monkeypatch.setattr(worktrees, "_remove", later)
    press(here, "d")
    assert (tree / "late.txt").exists() and "fix" in branches(git, repo)


@pytest.mark.parametrize("change", CHANGES)
def test_what_an_agent_does_as_it_closes_is_kept(
    new_repo, new_tree, squash, git, commit, change, monkeypatch, terminal
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 7)
    save_project("shop", ProjectSettings(install_dependencies=False))
    opening.quick_task("shop", "other", print)
    said = json.loads(agents.record_path("shop-other").read_text(encoding="utf-8"))
    said["folder"] = str(tree)
    agents.record_path("shop-other").write_text(json.dumps(said), encoding="utf-8")
    hear("shop-other", "finished")
    really_close = terminal.close

    def close(window):
        change(tree, git, commit)
        really_close(window)

    monkeypatch.setattr(terminal, "close", close)
    here = tidy_up().to("fix")
    assert "Its agent is done, and closes too." in here.text

    press(here, "d")

    assert tree.exists() and "fix" in branches(git, repo) and "fix" in on_github(git, repo)
    assert "it has changed since you looked" in flat(here)


@pytest.mark.parametrize("how, format", [
    ("rebase", "files"), ("merge", "files"), ("stopped", "files"), ("merge", "reftable")])
def test_changes_set_aside_during_a_rebase_or_merge_are_not_lost(
    new_repo, new_tree, github, commit, git, how, format
):
    repo = new_repo("shop")
    if format == "reftable":
        migrate = ["git", "refs", "migrate", "--ref-format=reftable"]
        if subprocess.run(migrate, cwd=repo, capture_output=True).returncode:
            pytest.skip("This git can't keep branches that way")
    tree = new_tree(repo, "fix", commits=2)
    commit(repo, "other.txt" if how == "stopped" else "fix-0.txt")
    if how != "stopped":
        (repo / "fix-0.txt").write_text("another\n", encoding="utf-8")
        git("commit", "-a", "--amend", "--no-edit", cwd=repo)
    (tree / "fix-1.txt").write_text("hours of work\n", encoding="utf-8")
    does = {"rebase": ["rebase", "--autostash", "main"], "merge": ["merge", "--autostash", "main"],
            "stopped": ["rebase", "--autostash", "--exec", "exit 1", "main"]}[how]
    assert subprocess.run(["git", *does], cwd=tree, capture_output=True).returncode
    assert "fix-1.txt" not in git("status", "--porcelain", cwd=tree)

    here = tidy_up().to("shop")
    press(here, "d")

    assert tree.exists()
    assert "changes that git set aside" in here.panel.message
    git("merge" if how == "merge" else "rebase", "--abort", cwd=tree)
    assert (tree / "fix-1.txt").read_text(encoding="utf-8") == "hours of work\n"
