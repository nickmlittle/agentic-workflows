"""Tidy up: every worktree in the projects folder, and deleting them from there.

Real git throughout. `origin` is a folder that stands in for GitHub, and `gh` is answered here.
"""

import sys
import threading
import time
from functools import partial

import pytest
from test_panel import LOCAL, Owner, Screen, at_the_keys, hear, opened, quick_hands, terminal  # noqa: F401
from tidy_tools import (  # noqa: F401
    branches, commit, flat, github, new_repo, new_tree, on_github, press, squash, tidy_up, under,
)

from ae import agents, panel, process, settings, tidy_pages, worktrees
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.plain import width
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.old


# It's right when, as signed off by the owner on 26 December 2026


def test_example_1_a_squash_merged_worktree_shows_as_merged_even_in_a_repo_ae_never_worked_on(
    new_repo, new_tree, squash, git
):
    """And: `d` deletes its folder and its branch, here and on GitHub."""
    repo = new_repo("bird-log")
    tree = new_tree(repo, "colour-picker", commits=3, pushed=True)
    squash(tree, 7)
    assert settings.load_project("bird-log") is None

    here = tidy_up()

    row = under(here, "Merged into main: probably safe to delete")
    assert "bird-log" in row and "colour-picker" in row and "merged as #7" in row
    here.to("colour-picker")
    assert "d deletes the folder and its branch, here and on GitHub." in here.text

    press(here, "d")

    assert not tree.exists()
    assert branches(git, repo) == on_github(git, repo) == ["main"]
    assert here.panel.message == "Deleted bird-log colour-picker and its branch."


def test_example_2_d_on_one_that_is_not_merged_deletes_the_folder_and_the_branch_is_still_there(
    new_repo, new_tree, github, git
):
    repo = new_repo("harbor-shop")
    tree = new_tree(repo, "11-teapot-zoom", commits=2)
    tip = git("rev-parse", "HEAD", cwd=tree)

    here = tidy_up()

    assert "2 commits, only here" in under(here, "Not merged: its branch is kept")
    here.to("11-teapot-zoom")
    assert "d deletes the folder and keeps the branch with its 2 commits." in here.text

    press(here, "d")

    assert not tree.exists()
    assert git("rev-parse", "11-teapot-zoom", cwd=repo) == tip
    said = "Deleted harbor-shop 11-teapot-zoom. Its branch is kept, with 2 commits."
    assert here.panel.message == said


def test_example_5_without_github_it_says_cant_tell_for_any_it_cant_be_sure_are_merged(
    new_repo, new_tree, squash, github, git
):
    repo = new_repo("recipe-box")
    sure = new_tree(repo, "7-moon-phase")
    git("push", "--quiet", "origin", "7-moon-phase:main", cwd=repo)
    unsure = new_tree(repo, "18-import", pushed=True)
    squash(unsure, 23)
    github.is_out_of_reach()

    here = tidy_up()

    assert "18-import" in under(here, "Can't tell, as GitHub can't be reached: its branch is kept")
    assert "7-moon-phase" in under(here, "Merged into main")
    here.to("18-import")
    assert "GitHub can't be asked whether it's merged." in here.text
    assert "d deletes the folder and keeps the branch" in here.text

    press(here, "d")

    assert not unsure.exists() and sure.exists()
    assert "18-import" in branches(git, repo) and "18-import" in on_github(git, repo)


# What's merged, and what isn't


def test_someone_elses_pull_request_from_a_branch_of_that_name_is_not_this_one(
    new_repo, new_tree, github
):
    new_tree(new_repo("shop"), "fix")
    github.add(4, "fix", "0" * 40, state="OPEN", isCrossRepository=True)

    assert "fix" in under(tidy_up(), "Not merged: its branch is kept")


def test_one_nothing_was_done_in_is_not_called_merged(new_repo, new_tree, github, git):
    """Someone may have just begun there. So ticking the merged ones leaves it alone."""
    repo = new_repo("tide-tables", shared=False)
    empty, merged = new_tree(repo, "spring-tides", commits=0), new_tree(repo, "7-moon-phase")
    git("merge", "--ff-only", "7-moon-phase", cwd=repo)

    here = tidy_up()

    assert "spring-tides" in under(here, "Nothing in it yet: someone may have just begun")
    assert "merged, only on this laptop" in under(here, "Merged into main")
    here.choose("Tick the merged one with nothing to lose", "Delete the one ticked")
    assert empty.exists() and not merged.exists()

    here.to("spring-tides")
    assert "d deletes the folder and its empty branch." in here.text
    press(here, "d")
    assert not empty.exists() and branches(git, repo) == ["main"]
    assert "Deleted tide-tables spring-tides and its empty branch." in here.text
    assert "There's nothing left to delete." in here.text


def test_one_that_was_started_over_is_not_called_merged(new_repo, new_tree, github, git):
    git("reset", "--hard", "main", cwd=new_tree(new_repo("shop"), "fix"))

    assert "fix" in under(tidy_up(), "Nothing in it yet")


def test_one_rebased_and_then_merged_is_merged(new_repo, new_tree, github, commit, git):
    repo = new_repo("shop", shared=False)
    tree = new_tree(repo, "fix", commits=2)
    commit(repo, "other.txt")
    git("rebase", "main", cwd=tree)
    git("reflog", "expire", "--expire=all", "--all", cwd=repo)  # as if the commits were long ago
    git("commit", "--amend", "--no-edit", "--reset-author", cwd=tree)
    git("reflog", "expire", "--expire=all", "--all", cwd=repo)
    commit(repo, "another.txt")
    git("rebase", "main", cwd=tree)
    git("merge", "--ff-only", "fix", cwd=repo)

    assert "fix" in under(tidy_up(), "Merged into main")


def test_one_only_brought_up_to_date_is_not_merged(new_repo, new_tree, github, commit, git):
    repo = new_repo("shop", shared=False)
    tree = new_tree(repo, "fix", commits=0)
    commit(repo, "other.txt")
    git("rebase", "main", cwd=tree)

    assert "fix" in under(tidy_up(), "Nothing in it yet")


def test_one_begun_without_a_commit_is_not_called_empty(new_repo, new_tree, github):
    (new_tree(new_repo("shop"), "fix", commits=0) / "notes.txt").write_text("x", encoding="utf-8")

    assert "! 1 file not committed" in under(tidy_up(), "Not merged: its branch is kept")


def test_an_ordinary_merge_counts_without_github(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    git("merge", "--no-ff", "--no-edit", "fix", cwd=repo)
    git("push", "--quiet", "origin", "main", cwd=repo)
    github.is_out_of_reach()

    here = tidy_up()

    assert "fix" in under(here, "Merged into main")
    assert "its branch here. GitHub's stays, as gh can't answer." in here.to("fix").text
    press(here, "d")
    assert not tree.exists() and branches(git, repo) == ["main"]
    assert "fix" in on_github(git, repo)  # a pull request from it may still be open


def test_a_merged_branch_stays_on_an_origin_that_is_not_github(new_repo, new_tree, github, git):
    """ae can't ask there whether a request from it is still open."""
    repo = new_repo("shop")
    new_tree(repo, "fix", pushed=True)
    git("push", "--quiet", "origin", "fix:main", cwd=repo)
    github.is_out_of_reach("none of the git remotes configured for this repository point to a "
                           "known GitHub host")

    here = tidy_up().to("fix")
    assert "its branch here. The one on origin stays." in here.text
    press(here, "d")

    assert branches(git, repo) == ["main"] and "fix" in on_github(git, repo)


def test_offline_what_origin_had_before_counts_but_nothing_goes_there(
    new_repo, new_tree, github, git, home
):
    repo = new_repo("shop")
    merged = new_tree(repo, "one", pushed=True)
    git("push", "--quiet", "origin", "one:main", cwd=repo)
    new_tree(repo, "two")
    (home / "github").rename(home / "gone")
    github.is_out_of_reach()

    here = tidy_up()

    assert "one" in under(here, "Merged into main")
    assert "two" in under(here, "Can't tell, as GitHub can't be reached")
    here.to(" one")
    assert "its branch here. The one on GitHub stays" in here.text
    press(here, "d")
    assert not merged.exists() and branches(git, repo) == ["main", "two"]
    assert "one" in branches(git, home / "gone" / "shop.git")


def test_look_again_asks_github_once_more(new_repo, new_tree, squash, github):
    repo = new_repo("shop")
    squash(new_tree(repo, "one", pushed=True), 7)
    new_tree(repo, "two")
    github.is_out_of_reach("gh isn't signed in")
    here = tidy_up().choose(" one", " two").to("Look again")
    assert "gh isn't signed in" in here.text
    github.is_back()

    here.panel.enter()

    assert "merged as #7" in under(here, "Merged into main")
    assert "can't be reached" not in here.text and "Look again" not in here.text
    assert "[x]" not in here.text  # they were ticked as something else


def test_a_repo_on_something_else_than_github_says_so(new_repo, new_tree, github):
    new_tree(new_repo("shop"), "fix")
    github.is_out_of_reach("none of the git remotes configured for this repository point to a "
                           "known GitHub host.")

    here = tidy_up().to("fix")

    assert "fix" in under(here, "Can't tell if it's merged: its branch is kept")
    assert "It isn't on GitHub" in here.text and "can't be reached" not in here.text


# What's kept


def test_ticked_ones_say_first_that_a_branch_is_kept(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    new_tree(repo, "develop", pushed=True)
    git("push", "--quiet", "origin", "develop:main", cwd=repo)

    here = tidy_up().choose("Tick the merged one")
    assert "nothing is lost" not in here.text
    here.choose("Delete the one ticked")

    assert "Merged, but the folder goes and its branch is kept" in here.text
    assert repo.with_name("shop-develop").exists()


@pytest.mark.parametrize("shared", [True, False])
def test_a_main_branch_is_never_deleted_whatever_it_is_called(
    new_repo, github, git, commit, home, shared
):
    repo = new_repo("shop", shared)
    if shared:
        git("push", "--quiet", "origin", "main:base", cwd=repo)
        git("symbolic-ref", "HEAD", "refs/heads/base", cwd=home / "github" / "shop.git")
        name = "base"
    else:
        save_project("shop", ProjectSettings(local_main="base"))
        name = "base"
    folder = repo.with_name("shop-base")
    git("worktree", "add", "-b", name, str(folder), "main", cwd=repo)

    press(tidy_up().to(name), "d")

    assert not folder.exists() and name in branches(git, repo)
    if shared:
        assert name in on_github(git, repo)


def test_a_branch_with_another_pull_request_open_stays_on_github(
    new_repo, new_tree, squash, github, git
):
    """GitHub closes a pull request when its branch is deleted."""
    repo = new_repo("shop")
    tip = squash(new_tree(repo, "fix", pushed=True), 3)
    github.add(4, "fix", tip, state="OPEN", into="release/2")

    here = tidy_up().to("fix")
    assert "deletes the folder and its branch here. GitHub's stays, as #4 is open." in here.text
    press(here, "d")

    assert branches(git, repo) == ["main"] and "fix" in on_github(git, repo)


def test_an_open_pull_request_counts_if_origin_is_the_owners_fork(
    new_repo, new_tree, squash, github, git
):
    repo = new_repo("shop")
    tip = squash(new_tree(repo, "fix", pushed=True), 4)
    github.pulls[-1]["isCrossRepository"] = True
    github.add(5, "fix", tip, state="OPEN", into="release/2", isCrossRepository=True)

    here = tidy_up().to("fix")
    assert "GitHub's stays, as #5 is open." in here.text
    press(here, "d")

    assert branches(git, repo) == ["main"] and "fix" in on_github(git, repo)


def test_a_branch_that_a_pull_request_goes_into_stays_on_github(
    new_repo, new_tree, squash, github, git
):
    repo = new_repo("shop")
    squash(new_tree(repo, "fix", pushed=True), 4)
    github.add(5, "fix-more", "0" * 40, state="OPEN", into="fix")

    here = tidy_up().to("fix")
    assert "GitHub's stays, as #5 goes into it." in here.text
    press(here, "d")

    assert branches(git, repo) == ["main"] and "fix" in on_github(git, repo)


def test_a_branch_that_stays_here_stays_on_github_too(new_repo, new_tree, squash, git):
    """git keeps one that another worktree has checked out."""
    repo = new_repo("shop")
    squash(new_tree(repo, "fix", pushed=True), 7)
    git("worktree", "add", "--force", str(repo.with_name("shop-again")), "fix", cwd=repo)

    here = press(tidy_up().to("fix"), "d")

    assert "Its branch is kept" in flat(here)
    assert "fix" in branches(git, repo) and "fix" in on_github(git, repo)


# What was merged when the list was made may not be any more


def test_nothing_is_pushed_for_a_project_kept_on_this_laptop_since_the_look(
    new_repo, new_tree, squash, git
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    squash(tree, 3)
    here = tidy_up().to("fix")
    save_project("shop", LOCAL)

    press(here, "d")

    assert tree.exists() and "fix" in branches(git, repo) and "fix" in on_github(git, repo)


# Projects whose work stays on this laptop, and those ae can't be sure of


def test_a_project_kept_on_this_laptop_never_contacts_a_remote(
    new_repo, new_tree, gh, git, monkeypatch
):
    """`gh` fails the test if it's called. The branch that's on GitHub already stays there."""
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    git("merge", "--ff-only", "fix", cwd=repo)
    new_tree(repo, "other")
    save_project("shop", LOCAL)
    really_run, calls = process._execute, []

    def execute(args, *rest):
        calls.append([word for word in args if not word.startswith("-")])
        return really_run(args, *rest)

    monkeypatch.setattr(process, "_execute", execute)

    here = tidy_up().to("fix")
    assert "The one on GitHub stays." in here.text
    press(here, "d")
    press(here.to("other"), "d")

    assert not tree.exists() and branches(git, repo) == ["main", "other"]
    assert "fix" in on_github(git, repo)
    asked = {word for args in calls for word in args[:2]}
    assert "worktree" in asked  # it was listening
    assert not asked & {"gh", "fetch", "pull", "push", "ls-remote"}


def test_one_squashed_in_a_project_kept_on_this_laptop_is_not_called_unmerged(
    new_repo, new_tree, squash, git
):
    """The lead's answer of 26 December: it was compared with this laptop's main only."""
    repo = new_repo("shop")
    squash(new_tree(repo, "fix", commits=2, pushed=True), 9)
    save_project("shop", LOCAL)

    here = tidy_up().to("fix")

    assert "2 commits, not in main here" in under(here, "Can't tell if it's merged")
    assert "Compared with this laptop's main only." in here.text
    assert "Not merged" not in here.text and "only here" not in here.text
    assert "can't be reached" not in here.text and "Look again" not in here.text


def test_a_copy_on_github_is_mentioned_for_a_project_kept_on_this_laptop(
    new_repo, new_tree, gh, git
):
    repo = new_repo("shop")
    new_tree(repo, "fix", commits=2, pushed=True)
    save_project("shop", LOCAL)

    assert "2 commits, and GitHub has a copy." in tidy_up((110, 24)).to("fix").text


def test_commits_of_a_colleague_on_top_do_not_make_it_only_here(
    new_repo, new_tree, github, commit, git, home
):
    repo = new_repo("shop")
    new_tree(repo, "fix", commits=2, pushed=True)
    other = home / "colleague"
    git("clone", "--quiet", "-b", "fix", str(home / "github" / "shop.git"), str(other), cwd=home)
    commit(other, "more.txt")
    git("push", "--quiet", "origin", "fix", cwd=other)

    here = tidy_up((110, 24)).to("fix")

    assert "2 commits, and GitHub has others" in under(here, "Not merged")
    assert "only here" not in here.text and "no copy" not in here.text


def test_a_copy_under_another_name_counts(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", commits=2)
    git("push", "--quiet", "origin", "fix:feature/fix", cwd=tree)

    here = tidy_up((110, 24)).to("fix")

    assert "2 commits, on GitHub too" in under(here, "Not merged")
    assert "2 commits, and GitHub has a copy." in here.text


def test_a_remote_called_something_else_is_not_looked_at_and_it_says_so(
    new_repo, new_tree, squash, git
):
    repo = new_repo("shop")
    squash(new_tree(repo, "fix", pushed=True), 9)
    git("remote", "rename", "origin", "upstream", cwd=repo)

    here = tidy_up().to("fix")

    assert "1 commit, not in main here" in under(here, "Can't tell if it's merged")
    assert "Only compared with main here, as it has no origin. Someone" in here.text
    assert "only here" not in here.text and "stays on this laptop" not in here.text


def test_with_settings_that_cannot_be_read_nobody_is_asked_and_the_branch_stays(
    new_repo, new_tree, gh, git
):
    """Its work may have to stay on this laptop."""
    repo = new_repo("shop")
    new_tree(repo, "fix", pushed=True)
    git("push", "--quiet", "origin", "fix:main", cwd=repo)
    path = settings.project_path("shop")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{oops", encoding="utf-8")

    here = tidy_up()
    assert "fix" in under(here, "Can't tell if it's merged")
    press(here.to("fix"), "d")

    assert branches(git, repo) == ["fix", "main"] and "fix" in on_github(git, repo)


def test_looking_changes_nothing_but_what_is_known_of_main(new_repo, new_tree, squash, git, home):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix", pushed=True)
    git("push", "--quiet", "origin", "main:old", cwd=repo)
    git("fetch", "--quiet", cwd=repo)
    squash(tree, 7)
    git("branch", "-D", "old", cwd=home / "github" / "shop.git")
    look = lambda: git("for-each-ref", "--format=%(refname) %(objectname)", cwd=repo).splitlines()
    before = set(look())

    tidy_up()

    changed = {line.split()[0] for line in before ^ set(look())}
    assert changed == {"refs/remotes/origin/main", "refs/remotes/origin/HEAD"}  # which is main


# What would be lost


def test_files_that_are_not_committed_are_named_before_they_go(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "9-gift-cards", commits=2)
    (tree / "9-gift-cards-0.txt").write_text("changed", encoding="utf-8")
    (tree / "9-gift-cards-1.txt").unlink()
    (tree / "new").mkdir()
    (tree / "new" / "notes.txt").write_text("x", encoding="utf-8")
    git("config", "status.showUntrackedFiles", "no", cwd=repo)  # and still it's seen

    here = tidy_up().to("9-gift-cards")
    assert "! 3 files not committed" in here.text
    assert "d asks first, as 3 uncommitted files would be lost." in here.text
    press(here, "d")

    assert "This would be lost:" in here.text and here.here == "Keep it"
    for line in ("9-gift-cards-0.txt, changed", "9-gift-cards-1.txt, deleted", "new/notes.txt, new"):
        assert line in here.text
    here.panel.enter()
    assert tree.exists() and "Nothing was deleted." in here.text

    press(here, "d").choose("Delete it, and lose the 3 files")
    assert not tree.exists() and "9-gift-cards" in branches(git, repo)


def test_an_env_file_only_there_asks_first_and_never_says_what_is_in_it(
    new_repo, new_tree, squash, git
):
    repo = new_repo("recipe-box")
    tree = new_tree(repo, "18-import", pushed=True)
    squash(tree, 23)
    (tree / ".env.local").write_text("KEY=hush\n", encoding="utf-8")

    here = tidy_up()
    assert "! .env.local is only here" in under(here, "Merged into main")
    assert "Tick the merged" not in here.text
    press(here.to("18-import"), "d")

    assert ".env.local, which recipe-box's own folder doesn't have" in here.text
    assert "Its work is merged, but this was never part of it." in here.text
    assert "hush" not in here.text
    here.choose("Delete it, and lose .env.local")
    assert not tree.exists() and branches(git, repo) == ["main"]


def test_an_env_file_that_differs_says_in_which_settings_and_never_a_value(
    new_repo, new_tree, github
):
    repo = new_repo("recipe-box")
    tree = new_tree(repo, "16-units")
    (repo / ".env").write_text("SAME=1\nUPLOADS=hush1\nPHOTOS=x\n", encoding="utf-8")
    (tree / ".env").write_text(
        'SAME=1\nUPLOADS=hush2\nexport PHOTOS="a\nHUSH3=b"\nhush4=5\nHUSH5+/==\n', encoding="utf-8")

    here = press(tidy_up().to("16-units"), "d")

    assert "differs from recipe-box's own in PHOTOS, UPLOADS and other lines" in flat(here)
    assert "hush" not in here.text.lower()


def test_a_file_in_an_ignored_env_folder_asks_first_and_only_its_name_is_said(
    new_repo, new_tree, squash
):
    """Not even the names of settings: it can be a key, whose lines may look like one."""
    repo = new_repo("recipe-box")
    tree = new_tree(repo, "18-import", pushed=True)
    squash(tree, 23)
    for folder, value in ((repo, "HUSH1=1"), (tree, "HUSH2=")):
        (folder / ".envs").mkdir()
        (folder / ".envs" / "production").write_text(f"{value}\n", encoding="utf-8")

    here = tidy_up()
    assert "! its .envs/production is different" in under(here, "Merged into main")
    assert "Tick the merged" not in here.text
    press(here.to("18-import"), "d")

    assert ".envs/production, which differs from recipe-box's own" in here.text
    assert "HUSH" not in here.text
    here.choose("Keep it")
    assert tree.exists()


def test_it_stays_if_the_main_folders_env_file_changed_since_the_owner_looked(
    new_repo, new_tree, github
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix")
    for folder in (repo, tree):
        (folder / ".env").write_text(f"KEY={folder.name}\n", encoding="utf-8")
    here = press(tidy_up().to("fix"), "d")
    (repo / ".env").write_text("KEY=\n", encoding="utf-8")

    here.choose("Delete it, and lose .env")

    assert (tree / ".env").exists() and "changed since you looked" in here.panel.message


def test_without_a_branch_but_with_nothing_to_lose_only_the_folder_goes(
    new_repo, new_tree, github, git
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix")
    git("switch", "--detach", cwd=tree)  # the branch still has its commit

    here = tidy_up().to("shop-fix")
    assert "It has no branch of its own." in here.text
    press(here, "d")

    assert not tree.exists() and branches(git, repo) == ["fix", "main"]


# Something changed since the list was made


@pytest.mark.parametrize("on_a_branch", [True, False])
def test_a_commit_made_during_the_last_look_is_kept(
    new_repo, new_tree, github, git, commit, monkeypatch, on_a_branch
):
    """Going through all of a folder can take a while, and git then calls it clean."""
    tree = new_tree(new_repo("shop"), "fix", commits=int(on_a_branch))
    if not on_a_branch:
        git("switch", "--detach", cwd=tree)
    here = tidy_up().to("shop")
    walks, really = [], worktrees._nothing_git_overlooks

    def walk(folder):
        really(folder)
        walks.append(folder)
        if len(walks) == 2:  # the first is before agents are closed
            commit(folder, "late.txt")

    monkeypatch.setattr(worktrees, "_nothing_git_overlooks", walk)
    press(here, "d")

    assert len(walks) > 1 and (tree / "late.txt").exists()
    assert "it has changed since you looked" in flat(here)


def _another_repos(tree, git, new_repo):
    git("worktree", "add", "-b", "theirs", str(tree), cwd=new_repo("other"))


def _an_ordinary_folder(tree, git, new_repo):
    """In a worktree of the same repo, so git still answers."""
    tree.mkdir()


def _a_link_to_the_main_checkout(tree, git, new_repo):
    if sys.platform == "win32":
        pytest.skip("Links need permission on Windows")
    tree.symlink_to(tree.parents[1] / "shop", target_is_directory=True)


@pytest.mark.parametrize("put", [
    _another_repos, _an_ordinary_folder, _a_link_to_the_main_checkout])
def test_what_took_the_place_of_a_worktree_stays(
    new_repo, new_tree, github, git, monkeypatch, put
):
    repo = new_repo("shop")
    tree = new_tree(repo, "outer") / "inner"
    git("worktree", "add", "-b", "inner", str(tree), cwd=repo)
    here = tidy_up().to("inner")
    tree.rename(repo.with_name("moved"))
    put(tree, git, new_repo)
    if tree.is_dir() and not tree.is_symlink():
        (tree / "mine.txt").write_text("x", encoding="utf-8")

    press(here, "d")

    assert tree.exists() and (repo / ".gitignore").exists() and "inner" in branches(git, repo)
    assert not (put is _another_repos) or (tree / "mine.txt").exists()
    assert "isn't a worktree of shop any more" in flat(here)


def test_files_the_owner_agreed_to_lose_stay_if_there_are_more(new_repo, new_tree, github):
    tree = new_tree(new_repo("shop"), "fix")
    (tree / "one.txt").write_text("x", encoding="utf-8")
    here = press(tidy_up().to("fix"), "d")
    (tree / "two.txt").write_text("x", encoding="utf-8")

    here.choose("Delete it, and lose the 1 file")

    assert (tree / "two.txt").exists() and "it has changed since you looked" in flat(here)
    assert "! 2 files not committed" in press(here, "x").to("fix").choose("fix").text


def test_one_made_again_in_the_same_folder_is_not_the_one_that_was_shown(
    new_repo, new_tree, github, git
):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix")
    here = tidy_up().to("fix")
    git("worktree", "remove", str(tree), cwd=repo)
    time.sleep(0.01)
    git("worktree", "add", str(tree), "fix", cwd=repo)

    press(here, "d")

    assert tree.exists()


def test_one_that_is_gone_already_says_so(new_repo, new_tree, github, git):
    repo = new_repo("shop")
    tree = new_tree(repo, "fix")
    here = tidy_up().to("fix")
    git("worktree", "remove", str(tree), cwd=repo)

    press(here, "d")

    assert "fix" in branches(git, repo) and "any more" in flat(here)


# Agents


@pytest.fixture
def task(new_repo, terminal, github):
    """A quick task's worktree, in a project that ae works on."""
    repo = new_repo("shop")
    save_project("shop", ProjectSettings(install_dependencies=False))
    opening.quick_task("shop", "Fix login", print)
    return repo.with_name("shop-fix-login")


@pytest.mark.parametrize("event, says", [
    ("asked", "working"), ("question", "waiting for you"), ("started", "")])
def test_an_agent_at_work_is_closed_only_once_the_owner_says_so(
    task, terminal, commit, event, says, git
):
    commit(task, "a.txt")
    hear("shop-fix-login", event, why="wants to run npm test")
    here = tidy_up().to("fix-login")
    if not says:
        press(here, "d")
        assert not task.exists() and opened(terminal) == []
        return
    assert f"! its agent is {says}" in here.text
    press(here, "d")
    assert "Deleting it closes the agent" in here.text and here.here == "Keep it"
    assert task.exists() and opened(terminal) == ["shop-fix-login"]
    # It goes on meanwhile, on a branch that's kept.
    tip = commit(task, "b.txt")
    (task / "c.txt").write_text("x", encoding="utf-8")

    here.choose("Close its agent and delete the folder")

    assert not task.exists() and opened(terminal) == []
    assert git("rev-parse", "fix-login", cwd=task.with_name("shop")) == tip
    assert agents.everyone() == []


def test_an_agent_that_began_since_the_look_keeps_its_worktree(task, terminal):
    hear("shop-fix-login", "finished")
    here = tidy_up().to("fix-login")
    hear("shop-fix-login", "asked")

    press(here, "d")

    assert task.exists() and opened(terminal) == ["shop-fix-login"]
    assert "an agent has begun there since you looked" in flat(here)
    here.panel.move(0)
    assert "! its agent is working" in here.text


def test_an_agent_that_will_not_close_does_not_stop_the_next(
    task, new_tree, terminal, monkeypatch, github
):
    hear("shop-fix-login", "finished")
    other = new_tree(task.with_name("shop"), "other", commits=0)

    def refuse(window):
        raise AeError("It won't close.")

    monkeypatch.setattr(terminal, "close", refuse)
    here = tidy_up().choose("fix-login", "other", "Delete the 2 ticked", "Delete these 2")

    assert task.exists() and not other.exists()
    assert "shop fix-login is still there: it won't close." in flat(here)


def test_ae_says_when_it_cannot_tell_who_is_there(new_repo, new_tree, github, task, standin_tool):
    standin_tool.reports_allowed = False
    opening.quick_task("shop", "Other", print)
    new_tree(task.with_name("shop"), "mine", commits=0)

    here = tidy_up((100, 30))

    assert "ae can't tell if someone is at work there." in here.to("mine").text
    assert "ae can't tell what its agent is doing." in here.to("other").text


# Several


@pytest.fixture
def several(new_repo, new_tree, squash, github, git):
    """Merged, empty, not merged, and with something to lose."""
    repo = new_repo("shop")
    trees = {name: new_tree(repo, name, commits=0 if name == "empty" else 1, pushed=name == "done")
             for name in ("done", "empty", "begun", "risky")}
    squash(trees["done"], 7)
    (trees["risky"] / "notes.txt").write_text("x", encoding="utf-8")
    return trees


def test_deleting_several_first_shows_what_happens_to_each(several, git):
    here = tidy_up().choose(" done", " empty", " begun", " risky", "Delete the 4 ticked")

    lines = [line.strip() for line in here.lines()]
    for title, name in (("Merged: the folder and its branch go", "shop done"),
                        ("Nothing in it yet: the folder and its empty branch go", "shop empty"),
                        ("Not merged: the folder goes, and its branch is kept", "shop begun")):
        assert lines[lines.index(title) + 1] == name
    at = lines.index("These would lose something, even if the branch is kept")
    assert lines[at + 1].split() == ["shop", "risky", "1", "uncommitted", "file"]
    assert here.here == "Delete the 3 with nothing to lose"

    here.panel.enter()

    assert [name for name, tree in several.items() if tree.exists()] == ["risky"]
    assert branches(git, several["risky"]) == ["begun", "main", "risky"]
    assert "Deleted 3 worktrees. Kept the branch begun." in here.text
    here.panel.move(0)
    assert "[ ] shop  risky" in here.text


def test_all_of_them_can_go_too_once_the_owner_has_seen_what_is_lost(several, git):
    here = tidy_up().choose(" done", " risky", "Delete the 2 ticked")
    here.choose("Delete all 2, and lose what's named above")

    assert not several["done"].exists() and not several["risky"].exists()
    assert branches(git, several["begun"]) == ["begun", "empty", "main", "risky"]


def test_the_merged_ones_go_with_two_keys(new_repo, new_tree, squash, git):
    repo = new_repo("shop")
    for number, name in enumerate(("one", "two")):
        squash_me = new_tree(repo, name, pushed=True)
        git("fetch", "--quiet", cwd=repo)
        squash(squash_me, number + 7)

    here = tidy_up().choose("Tick the 2 merged ones with nothing to lose")
    assert here.here == "Delete the 2 ticked"
    here.panel.enter()

    assert branches(git, repo) == on_github(git, repo) == ["main"]
    assert "Deleted 2 worktrees. Their branches went too, as all were merged." in here.text


def test_d_is_for_the_one_the_pointer_is_on_and_not_for_the_ticked(several):
    here = tidy_up().choose(" done").to(" begun")
    assert "Only this one." in here.text

    press(here, "d")

    assert several["done"].exists() and not several["begun"].exists()
    here.panel.move(0)
    assert "[x] shop  done" in here.text


def test_a_folder_in_use_stays_whole_with_its_branch(several, monkeypatch, git):
    monkeypatch.setattr(worktrees, "PAUSE", 0)
    really_move = worktrees._move

    def move(source, target):
        if source == several["begun"]:
            raise PermissionError(13, "in use")
        really_move(source, target)

    monkeypatch.setattr(worktrees, "_move", move)
    here = tidy_up().choose(" begun", " empty", "Delete the 2 ticked", "Delete these 2")

    assert several["begun"].is_dir() and not several["empty"].exists()
    assert "shop begun is still there: a program is using its folder." in flat(here) and "begun" in branches(git, several["begun"])


# The keys


def test_d_elsewhere_deletes_nothing(several):
    here = press(tidy_up().to("Back"), "d")

    assert "Move to a worktree first." in here.text
    assert all(tree.exists() for tree in several.values())


def test_d_held_down_does_not_go_on_to_the_next(several, monkeypatch):
    monkeypatch.setattr(panel, "STEADY", 0.4)
    here = tidy_up().to(" begun")
    now = [1000.0]
    monkeypatch.setattr(panel.time, "monotonic", lambda: now[0])

    for _ in range(100):  # three seconds of it
        press(here, "d")
        now[0] += 0.03
    assert sum(tree.exists() for tree in several.values()) == 3

    here.to(" empty")
    now[0] += 1
    press(here, "d")
    assert not several["empty"].exists()


def test_d_works_in_a_terminal_and_a_paste_of_it_does_not(ae, several, at_the_keys):
    """The pointer is on "done", the first one."""

    def until(is_so):
        end = time.monotonic() + 60
        while not is_so() and time.monotonic() < end:
            time.sleep(0.02)

    def run(*keys):
        screen = Screen()
        listed = partial(until, lambda: "nothing to lose" in "".join(screen.wrote))
        at_the_keys(ae, "\x1b[A", "\r", "\x1b[B", "\r", listed, *keys, screen=screen)

    run("\x1b[200~d\x1b[201~", lambda: time.sleep(1))
    assert several["done"].exists()

    run("d", lambda: until(lambda: not several["done"].exists()))
    assert not several["done"].exists() and several["begun"].exists()


# What can go wrong while looking


def test_worktrees_anywhere_in_the_projects_folder_are_listed(
    new_repo, new_tree, github, git, home, commit
):
    """Deep in a repo, and one of a repo that's somewhere else. But none that's elsewhere."""
    repo = new_repo("shop")
    deep = repo / ".claude" / "worktrees" / "old"
    git("worktree", "add", "-b", "old", str(deep), cwd=repo)
    git("worktree", "add", "-b", "outside", str(home / "outside"), cwd=repo)
    far = new_repo("far")
    git("worktree", "add", "-b", "near", str(repo.with_name("near")), cwd=far)
    far.rename(home / "far")
    git("worktree", "repair", str(repo.with_name("near")), cwd=home / "far")

    here = tidy_up()

    assert "shop  old" in here.text and "far   near" in here.text and "outside" not in here.text
    press(here.to("old"), "d")
    assert not deep.exists() and repo.is_dir()


def test_a_repo_inside_an_ordinary_folder_is_looked_at_too(new_repo, new_tree, github, git):
    repo = new_repo("client/shop")
    tree = new_tree(repo, "fix")

    here = tidy_up()
    press(here.to("fix"), "d")

    assert not tree.exists() and "fix" in branches(git, repo)


def test_unusual_names_and_a_broken_file_hide_nothing(new_repo, new_tree, github, git, home):
    repo = new_repo("shop")
    new_tree(repo, "fix", commits=2)
    git("worktree", "add", "-b", "one\u2028two", str(repo.with_name("shop-lines")), cwd=repo)
    git("update-ref", "refs/heads/HEAD", "main", cwd=repo)
    broken = home / "Projects" / "broken"
    broken.mkdir()
    (broken / ".git").write_text("gitdir: /no\0where/.git/worktrees/x\n", encoding="utf-8")

    here = tidy_up((100, 30))

    assert "2 worktrees in 1 project" in here.text and "any more" not in here.text
    assert "fix" in under(here, "Not merged")


@pytest.mark.parametrize("breaks", ["repo", "worktree", "bare"])
def test_what_is_broken_is_named_and_does_not_hide_the_others(
    new_repo, new_tree, github, git, breaks
):
    broken = new_repo("old-maps")
    tree = new_tree(broken, "new")
    new_tree(new_repo("shop"), "fix")
    if breaks == "repo":
        (broken / ".git" / "config").write_text("[oops", encoding="utf-8")
    elif breaks == "worktree":
        (broken / ".git" / "refs" / "heads" / "new").write_text("0" * 40 + "\n", encoding="utf-8")
    else:
        git("clone", "--quiet", "--bare", str(broken), str(broken.with_name("plans.git")),
            cwd=broken)
        git("worktree", "add", str(broken.with_name("plans-fix")), "main",
            cwd=broken.with_name("plans.git"))

    here = tidy_up()

    assert "shop      " in here.text or "shop  fix" in here.text
    assert "ae couldn't look at these" in here.text
    name = {"repo": "old-maps:", "worktree": f"{tree.name}:", "bare": "plans-fix:"}[breaks]
    assert name in here.text


def test_a_slow_repo_does_not_hold_up_the_others(new_repo, new_tree, github, monkeypatch):
    slow, quick = new_repo("old-maps"), new_repo("shop")
    new_tree(slow, "new")
    tree = new_tree(quick, "fix")
    really_ask, go_on = worktrees._around, threading.Event()

    def around(main):
        if main == slow:
            assert go_on.wait(20)
        return really_ask(main)

    monkeypatch.setattr(worktrees, "_around", around)
    monkeypatch.setattr(tidy_pages, "PATIENCE", 0)
    here = Owner()
    here.panel.apart = lambda work, looks=False: (
        threading.Thread(target=work, daemon=True).start() if looks else work())
    here.choose("Something else", "Tidy up")

    def shows(words):
        until = time.monotonic() + 15
        while words not in here.text and time.monotonic() < until:
            time.sleep(0.02)
        return words in here.text

    assert shows("] shop") and "Still looking at old-maps..." in here.text
    press(here.to("fix"), "d")
    assert not tree.exists()
    go_on.set()
    assert shows("] old-maps") and "Still looking" not in here.text
    assert "] shop" not in here.text


def test_one_that_never_answers_is_named_in_the_end(new_repo, new_tree, github, monkeypatch):
    new_tree(new_repo("old-maps"), "new")
    new_tree(new_repo("shop"), "fix")
    really_ask, go_on = worktrees._around, threading.Event()
    monkeypatch.setattr(worktrees, "_around", lambda main: (
        go_on.wait(20) if main.name == "old-maps" else None) or really_ask(main))
    monkeypatch.setattr(worktrees, "LOOKS_WITHIN", 3)

    here = tidy_up()
    go_on.set()

    assert "fix" in here.text and "old-maps: no answer within 3 seconds" in here.text


def test_while_it_looks_it_says_how_far_it_is_and_the_owner_can_leave(new_repo, new_tree, github):
    new_tree(new_repo("shop"), "fix")
    here, later = Owner(), []
    here.panel.apart = lambda work, looks=False: later.append(work) if looks else work()
    here.choose("Something else", "Tidy up")

    assert "Looking through ~/Projects, and asking GitHub: 0 of 0 worktrees..." in here.text
    here.panel.escape()
    later.pop()()
    assert "Quick task" in here.text


def test_the_pointer_is_on_the_first_one_once_it_has_looked(new_repo, new_tree, github):
    repo = new_repo("shop")
    new_tree(repo, "one")
    here, later = Owner(), []
    here.panel.apart = lambda work, looks=False: later.append(work) if looks else work()
    here.choose("Something else", "Tidy up")
    assert here.here == "Back"

    later.pop()()

    assert here.here.startswith("[ ] shop  one")


@pytest.mark.parametrize("size", [(80, 20), (80, 24), (120, 40)])
def test_nothing_is_wider_or_higher_than_the_window(new_repo, new_tree, github, size):
    # Long, but on Windows git needs all of a path to be under 260 characters.
    repo = new_repo("community-orchestra-planner")
    for number in range(12):
        tree = new_tree(repo, f"claude/{number}-let-players-swap-parts", commits=0)
        if number % 2:
            for name in range(20):
                (tree / f"修理{name}.txt").write_text("x", encoding="utf-8")
    here = tidy_up(size)

    def fits():
        for _ in range(3):
            assert max(map(width, here.lines())) <= size[0] - 1 and len(here.lines()) <= size[1]
            here.panel.move(1)

    fits()
    here.to("11-let")
    assert "claude/11-let-players-swap-parts" in here.text  # whole, as the list cuts it
    press(here, "d")
    fits()
    assert "This would be lost:" in here.text and ("  and " in here.text) == (size[1] < 40)
    here.panel.escape()
    for number in range(12):
        here.choose(f"claude/{number}-")
    here.choose("Delete the 12 ticked")
    fits()
    assert "even if the branch is kept" in here.text and "above" not in here.lines()[2]


@pytest.fixture
def thirty(new_repo, git):
    for name in ("alpha", "bravo", "delta"):
        repo = new_repo(name)
        for number in range(10):
            folder = repo.with_name(f"{name}-task-{number}")
            git("worktree", "add", "-b", f"task-{number}", str(folder), cwd=repo)


def test_thirty_worktrees_are_quick_to_look_at(thirty, github, monkeypatch):
    """What takes long is starting programs, on Windows most of all. So those are counted."""
    started, really = [], process._execute
    monkeypatch.setattr(
        process, "_execute", lambda args, *more: (started.append(args), really(args, *more))[1]
    )

    here = tidy_up((100, 60))

    assert "30 worktrees in 3 projects" in here.text
    assert len(started) <= 30 * 8 + 3 * 6  # for each worktree, and for each repo


# Changes that git has set aside are in neither its status nor its stash


