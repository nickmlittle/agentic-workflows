"""A project whose work stays on the laptop: nothing is fetched, asked for or pushed."""

import re
import sys

import pytest

from ae import process, skill, worktrees
from ae.errors import AeError
from ae.settings import ProjectSettings, save_project


@pytest.fixture
def said():
    return []


@pytest.fixture
def commit(git):
    def run(folder, name, text="x\n"):
        (folder / name).write_text(text, encoding="utf-8")
        git("add", "-f", name, cwd=folder)
        git("commit", "-m", f"Change {name}", cwd=folder)
        return git("rev-parse", "HEAD", cwd=folder)

    return run


@pytest.fixture
def programs(monkeypatch):
    """Every program `ae` runs, as it was asked to."""
    really_run, calls = process._execute, []

    def execute(args, *rest, **options):
        calls.append(args)
        return really_run(args, *rest, **options)

    monkeypatch.setattr(process, "_execute", execute)
    return calls


@pytest.fixture
def shop(repo):
    save_project("shop", ProjectSettings(local_main="main"))
    return repo


@pytest.fixture
def make(shop, said):
    return lambda name="fix-login": worktrees.make("shop", name, said.append)


@pytest.fixture
def worked(make, commit):
    """A worktree with a commit of its own."""
    tree = make()
    commit(tree.folder, "login.txt")
    return tree


def never_asked(question, answer):
    raise AssertionError(f"The owner was asked: {question}")


@pytest.fixture
def finish(said):
    def run(tree, close_agent=lambda: None):
        worktrees.finish(tree, said.append, never_asked, close_agent)

    return run


def branches(git, place):
    return git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=place).split()


def contents(folder):
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def test_a_worktree_starts_from_the_laptops_own_main(make, shop, commit, git, said):
    latest = commit(shop, "new.txt")

    tree = make()

    assert git("rev-parse", "HEAD", cwd=tree.folder) == latest
    assert git("branch", "--show-current", cwd=tree.folder) == "fix-login"
    assert make() == tree
    assert said == []


def test_it_starts_from_main_when_another_branch_is_checked_out(make, shop, commit, git):
    main = git("rev-parse", "main", cwd=shop)
    git("switch", "-c", "elsewhere", cwd=shop)
    commit(shop, "mine.txt")

    assert git("rev-parse", "HEAD", cwd=make().folder) == main


def test_uncommitted_work_in_the_main_checkout_is_left_alone(make, finish, shop, said):
    (shop / "readme.txt").write_text("mine\n", encoding="utf-8")
    (shop / "notes.txt").write_text("mine\n", encoding="utf-8")

    finish(make())

    assert (shop / "readme.txt").read_text(encoding="utf-8") == "mine\n"
    assert (shop / "notes.txt").read_text(encoding="utf-8") == "mine\n"
    assert not any(line.startswith("Left main") for line in said)


def test_the_main_branch_can_have_any_name(repo, git, commit, said, finish):
    git("branch", "-m", "main", "trunk", cwd=repo)
    save_project("shop", ProjectSettings(local_main="trunk"))

    with pytest.raises(AeError, match="trunk is the main branch"):
        worktrees.make("shop", "trunk", said.append)
    tree = worktrees.make("shop", "fix-login", said.append)
    commit(tree.folder, "login.txt")
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=repo)
    finish(tree)

    assert branches(git, repo) == ["trunk"]


@pytest.mark.parametrize("name", ["trunk", "Main"])
def test_a_main_branch_that_is_not_there_is_explained(repo, said, name):
    save_project("shop", ProjectSettings(local_main=name))

    with pytest.raises(AeError, match=name) as refusal:
        worktrees.make("shop", "fix-login", said.append)

    assert "shop.json" in refusal.value.next_step
    assert not (repo.parent / "shop-fix-login").exists()


def test_a_merged_worktree_is_finished(worked, finish, shop, git):
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=shop)
    merged = git("rev-parse", "main", cwd=shop)
    closed = []

    finish(worked, close_agent=lambda: closed.append(worked.folder.exists()))

    assert closed == [True]
    assert not worked.folder.exists()
    assert branches(git, shop) == ["main"]
    assert git("rev-parse", "main", cwd=shop) == merged
    assert (shop / "login.txt").exists()


def not_merged(tree, git):
    pass


def squashed(tree, git):
    git("merge", "--squash", "fix-login", cwd=tree.main)
    git("commit", "-m", "Squashed", cwd=tree.main)


def one_more_commit(tree, git):
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=tree.main)
    git("commit", "--allow-empty", "-m", "One more", cwd=tree.folder)


def merged_somewhere_else(tree, git):
    git("switch", "-c", "next", cwd=tree.main)
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=tree.main)


@pytest.mark.parametrize("state", [not_merged, squashed, one_more_commit, merged_somewhere_else])
def test_work_that_is_not_on_the_laptops_main_is_kept(state, worked, finish, shop, git, gh):
    state(worked, git)
    tip = git("rev-parse", "fix-login", cwd=shop)

    with pytest.raises(AeError, match="isn't merged into main on this laptop"):
        finish(worked, close_agent=lambda: pytest.fail("It closed the agent"))

    assert (worked.folder / "login.txt").exists()
    assert git("rev-parse", "fix-login", cwd=shop) == tip
    assert gh.calls == []


def test_a_worktree_on_main_is_kept(shop, finish, git):
    """One made by hand. Its commit is on main, but finishing would delete main."""
    git("switch", "-c", "elsewhere", cwd=shop)
    git("worktree", "add", "../shop-main", "main", cwd=shop)

    with pytest.raises(AeError, match="the main branch"):
        finish(worktrees.Worktree("shop", "main", shop, shop.parent / "shop-main"))

    assert (shop.parent / "shop-main").exists()
    assert "main" in branches(git, shop)


def test_a_tag_called_main_is_not_the_main_branch(worked, make, finish, shop, git):
    git("tag", "main", "fix-login", cwd=shop)
    main = git("rev-parse", "refs/heads/main", cwd=shop)

    with pytest.raises(AeError, match="isn't merged"):
        finish(worked)

    assert git("rev-parse", "HEAD", cwd=make("other").folder) == main


def test_uncommitted_work_is_kept(worked, finish, shop, git):
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=shop)
    (worked.folder / "notes.txt").write_text("x", encoding="utf-8")

    with pytest.raises(AeError, match="notes.txt"):
        finish(worked)

    assert (worked.folder / "notes.txt").exists()


# With an `origin` as well


@pytest.fixture
def origin(home, repo, git):
    """It has newer work on main, and a branch with the name of the task."""
    path, colleague = home / "origin.git", home / "colleague"
    git("init", "--bare", "-b", "main", str(path), cwd=home)
    git("remote", "add", "origin", str(path), cwd=repo)
    git("push", "-u", "origin", "main", cwd=repo)
    git("clone", str(path), str(colleague), cwd=home)
    git("commit", "--allow-empty", "-m", "Theirs", cwd=colleague)
    git("push", "origin", "main", "main:fix-login", cwd=colleague)
    return path


@pytest.mark.parametrize("fetched", [False, True])
def test_origin_is_never_contacted_or_changed(
    fetched, origin, make, finish, commit, git, shop, programs, monkeypatch
):
    if fetched:  # so that git knows of origin's branch with this name
        git("fetch", "origin", cwd=shop)
    ours = git("rev-parse", "main", cwd=shop)
    remembered = git("for-each-ref", "refs/remotes", cwd=shop)
    before = contents(origin)

    tree = make()
    assert git("rev-parse", "HEAD", cwd=tree.folder) == ours
    assert git("config", "--default", "", "branch.fix-login.merge", cwd=shop) == ""
    commit(tree.folder, "login.txt")
    git("merge", "--no-ff", "--no-edit", "fix-login", cwd=shop)
    monkeypatch.chdir(shop)
    finish(worktrees.find("fix-login"))

    assert not tree.folder.exists()
    assert branches(git, shop) == ["main"]
    assert contents(origin) == before
    assert git("for-each-ref", "refs/remotes", cwd=shop) == remembered
    asked = {word for args in programs for word in (args[0], *args[1:2])}
    assert "worktree" in asked  # it was listening
    assert not asked & {"gh", "fetch", "pull", "push", "ls-remote", "remote"}


def test_a_branch_pushed_before_stays_on_origin(origin, make, finish, git, shop):
    """Deleting it there would be a push too."""
    git("fetch", "origin", cwd=shop)
    git("branch", "--track", "fix-login", "origin/fix-login", cwd=shop)
    git("merge", "fix-login", cwd=shop)
    before = contents(origin)

    finish(make())

    assert branches(git, shop) == ["main"]
    assert contents(origin) == before


def test_work_that_is_only_on_origins_main_is_kept(origin, make, finish, commit, git, shop):
    """The setting says where finished work is, and it isn't there."""
    tree = make()
    tip = commit(tree.folder, "login.txt")
    git("push", "--force", "origin", f"{tip}:main", cwd=shop)

    with pytest.raises(AeError, match="on this laptop"):
        finish(tree)

    assert tree.folder.exists()


def test_settings_that_do_not_mention_it_go_through_origin(origin, git, repo, said):
    save_project("shop", ProjectSettings())

    tree = worktrees.make("shop", "other", said.append)

    theirs = git("rev-parse", "main", cwd=origin)
    assert git("rev-parse", "HEAD", cwd=tree.folder) == theirs
    assert git("rev-parse", "main", cwd=repo) == theirs


def test_a_repo_without_origin_is_told_how_to_stay_on_the_laptop(repo, said):
    with pytest.raises(AeError, match="origin") as refusal:
        worktrees.make("shop", "fix-login", said.append)

    assert "`ae setup shop`" in refusal.value.next_step


# Merging, with the command the lead is given


@pytest.fixture
def merge(shop):
    text = (skill.SOURCE / "SKILL.md").read_text(encoding="utf-8")
    (command,) = re.findall(r"`(git merge [^`]*)`", text)

    def run(commit):
        return process.run([*command.split()[:-1], commit], shop)

    return run


def test_merging_keeps_the_commits_so_finishing_works(worked, merge, finish, shop, git):
    tip = git("rev-parse", "HEAD", cwd=worked.folder)

    assert merge(tip).returncode == 0
    finish(worked)

    assert git("rev-parse", "main", cwd=shop) == tip
    assert branches(git, shop) == ["main"]


def test_merging_never_overwrites_an_ignored_file(worked, merge, commit, shop, git):
    """git usually does it without a word."""
    (shop / ".git" / "info" / "exclude").write_text(".env\n", encoding="utf-8")
    (shop / ".env").write_text("mine\n", encoding="utf-8")
    tip = commit(worked.folder, ".env", "theirs\n")
    before = git("rev-parse", "main", cwd=shop)

    assert merge(tip).returncode != 0

    assert (shop / ".env").read_text(encoding="utf-8") == "mine\n"
    assert git("rev-parse", "main", cwd=shop) == before


def test_when_main_has_moved_the_branch_catches_up_first(worked, merge, commit, shop, git):
    """So a conflict can't come up in the owner's folder."""
    moved = commit(shop, "login.txt", "another\n")

    assert merge("fix-login").returncode != 0
    assert git("rev-parse", "main", cwd=shop) == moved
    assert git("status", "--porcelain", cwd=shop) == ""

    git("merge", "--no-edit", "-X", "ours", "main", cwd=worked.folder)
    assert merge("fix-login").returncode == 0


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no folders like this")
def test_a_merge_that_stops_half_way_shows_in_the_status_the_lead_compares(
    make, merge, commit, shop, git
):
    """git leaves what it had written, although main hasn't moved."""
    text = (skill.SOURCE / "SKILL.md").read_text(encoding="utf-8")
    (status,) = re.findall(r"`git (status [^`]*)` must print nothing", text)
    stuck = shop / "stuck"
    stuck.mkdir()
    main = commit(shop, "stuck/file.txt")
    # A folder that git would name as a whole, hiding what's new in it.
    (shop / "drafts").mkdir()
    (shop / "drafts" / "mine.txt").write_text("mine\n", encoding="utf-8")
    tree = make()
    (tree.folder / "drafts").mkdir()
    commit(tree.folder, "drafts/a.txt")
    commit(tree.folder, "stuck/file.txt", "changed\n")

    assert git(*status.split(), cwd=shop) == "?? drafts/mine.txt"
    stuck.chmod(0o500)
    try:
        assert merge("fix-login").returncode != 0
    finally:
        stuck.chmod(0o700)

    assert git("rev-parse", "main", cwd=shop) == main
    left = git(*status.split(), cwd=shop).splitlines()
    assert left == ["?? drafts/a.txt", "?? drafts/mine.txt"]


def test_agents_are_told_never_to_push():
    for name in ("SKILL.md", "developer.md", "designer.md"):
        text = (skill.SOURCE / name).read_text(encoding="utf-8")
        assert re.search(r"never (`git )?push", text, re.I), name
