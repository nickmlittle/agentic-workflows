"""Real git throughout: a repo called `shop`, and `origin`, which stands in for GitHub."""

import json
import os
import shutil
import subprocess
import sys

import pytest
from worktree_tools import (  # noqa: F401
    colleague, commit, detached, env_file, everything, finish, ignore, make, pulls, one_more_commit, pushed, said,
    squash, tip, untracked, with_env_files,
)

from ae import process, worktrees
from ae.errors import AeError
from ae.settings import ProjectSettings, Settings, save_project, save_settings

pytestmark = pytest.mark.git


@pytest.fixture
def installs(monkeypatch):
    """Stands in for the programs that install dependencies."""
    really_run, calls = process._execute, []

    def execute(args, cwd, text, *rest):
        if args[0] not in ("npm", "pnpm", "yarn", "uv"):
            return really_run(args, cwd, text, *rest)
        calls.append((" ".join(args), cwd))
        (cwd / {"uv": ".venv"}.get(args[0], "node_modules")).mkdir()  # even when it fails
        if calls.interrupted:
            raise KeyboardInterrupt
        return subprocess.CompletedProcess(args, calls.code, "", "no network")

    class Calls(list):
        code = 0
        interrupted = False

    calls = Calls()
    monkeypatch.setattr(process, "_execute", execute)
    return calls


# Making one


def test_a_new_worktree_starts_from_what_is_on_github_now(make, colleague, commit, git, repo):
    latest = commit(colleague, "new.txt")
    git("push", cwd=colleague)

    tree = make()

    assert tree.folder == repo.parent / "shop-fix-login"
    assert git("branch", "--show-current", cwd=tree.folder) == "fix-login"
    assert git("rev-parse", "HEAD", cwd=tree.folder) == latest
    # Tracking main would send a plain `git push` there.
    assert git("config", "--default", "", "branch.fix-login.merge", cwd=repo) == ""
    # Main, clean and checked out, came along.
    assert git("rev-parse", "main", cwd=repo) == latest


def test_the_main_branch_can_have_any_name(repo, origin, make, git):
    git("branch", "-m", "main", "trunk", cwd=repo)
    git("push", "origin", "trunk", cwd=repo)
    git("symbolic-ref", "HEAD", "refs/heads/trunk", cwd=origin)
    git("push", "origin", "--delete", "main", cwd=repo)

    tree = make()

    assert (tree.folder / "readme.txt").exists()
    with pytest.raises(AeError, match="trunk"):
        make("trunk")


@pytest.mark.parametrize("state", ["changed", "on another branch", "diverged"])
def test_main_is_left_alone_when_it_is_in_use(state, make, colleague, commit, git, repo):
    commit(colleague, "readme.txt", "theirs\n")
    git("push", cwd=colleague)
    if state == "changed":
        (repo / "readme.txt").write_text("mine\n", encoding="utf-8")
    elif state == "diverged":
        commit(repo, "mine.txt")
    else:
        git("switch", "-c", "mine", cwd=repo)
    before = git("rev-parse", "HEAD", "main", cwd=repo), git("status", "--short", cwd=repo)

    tree = make()

    assert (git("rev-parse", "HEAD", "main", cwd=repo), git("status", "--short", cwd=repo)) == before
    assert (tree.folder / "readme.txt").read_text(encoding="utf-8") == "theirs\n"


def test_the_same_name_goes_back_to_the_same_worktree(make):
    first = make()
    (first.folder / "half-done.txt").write_text("x", encoding="utf-8")

    assert make() == first
    assert (first.folder / "half-done.txt").exists()


def test_going_back_to_a_worktree_works_offline(make, origin, said):
    first = make()
    origin.rename(origin.with_name("unplugged"))

    assert make() == first
    assert any("fetch" in line for line in said)
    with pytest.raises(AeError):
        make("something-new")


def test_a_branch_left_from_before_is_picked_up(make, commit, git, repo, said):
    git("branch", "fix-login", cwd=repo)
    git("switch", "fix-login", cwd=repo)
    tip = commit(repo, "started.txt")
    git("switch", "main", cwd=repo)

    tree = make()

    assert git("rev-parse", "HEAD", cwd=tree.folder) == tip
    assert any("already" in line for line in said)


def test_a_branch_only_on_github_is_picked_up(make, colleague, commit, git):
    git("switch", "-c", "fix-login", cwd=colleague)
    tip = commit(colleague, "started.txt")
    git("push", "-u", "origin", "fix-login", cwd=colleague)

    tree = make()

    assert git("rev-parse", "HEAD", cwd=tree.folder) == tip
    assert git("rev-parse", "--abbrev-ref", "@{u}", cwd=tree.folder) == "origin/fix-login"


def test_a_slash_in_the_name_stays_out_of_the_folder(make, git, repo):
    tree = make("ana/fix")

    assert tree.folder == repo.parent / "shop-ana-fix"
    assert git("branch", "--show-current", cwd=tree.folder) == "ana/fix"
    with pytest.raises(AeError, match="ana/fix"):
        make("ana-fix")  # the same folder, but someone else's work


@pytest.mark.parametrize(
    "name",
    ["", "..", "../x", "-f", "a b", "a..b", "@{-1}", "a.lock", "a:b", 'a"b', "a|b", "/a", "a/", "a\\b"],
)
def test_a_name_that_would_not_work_everywhere_is_refused(make, name, repo):
    with pytest.raises(AeError, match="name"):
        make(name)
    assert [path.name for path in repo.parent.iterdir()] == ["shop"]


def test_main_does_not_get_a_worktree(make, git, repo):
    git("switch", "-c", "elsewhere", cwd=repo)

    with pytest.raises(AeError, match="main"):
        make("main")
    assert not (repo.parent / "shop-main").exists()


@pytest.mark.skipif(sys.platform == "linux", reason="It tells capitals apart")
@pytest.mark.parametrize("place", ["here", "origin"])
def test_a_name_that_differs_only_in_capitals_is_refused(place, make, git, repo, colleague):
    """Most Macs and Windows would open the other branch, which may be in use."""
    if place == "here":
        git("branch", "Login", cwd=repo)
    else:
        git("push", "origin", "main:Login", cwd=colleague)

    for name, taken in (("login", "Login"), ("Main", "main")):
        with pytest.raises(AeError, match=taken):
            make(name)
        assert not (repo.parent / f"shop-{name}").exists()

    make("fix")
    with pytest.raises(AeError, match="fix"):
        make("Fix")


def test_the_part_before_a_slash_cannot_differ_only_in_capitals_either(make, git, repo):
    """git would store it beside the other, and lose sight of it when it packs its branches."""
    git("branch", "Ana/one", cwd=repo)

    with pytest.raises(AeError, match="Ana/one"):
        make("ana/two")

    assert make("Ana/two").folder.is_dir()


def test_a_free_name_is_the_one_wanted_if_nothing_has_it(make, repo):
    assert worktrees.free_name("shop", "teapot") == "teapot"


@pytest.mark.parametrize(
    "older", ["a worktree", "a removed folder", "a branch", "below a branch", "on GitHub", "main"]
)
def test_a_free_name_never_leads_to_older_work(older, make, git, repo, colleague):
    wanted = "main" if older == "main" else "teapot"
    if older in ("a worktree", "a removed folder"):
        folder = make("Teapot").folder
        git("switch", "--quiet", "-c", "other", cwd=folder)
        git("branch", "-D", "Teapot", cwd=repo)
        if older == "a removed folder":
            shutil.rmtree(folder)
    elif older == "a branch":
        git("branch", "Teapot", cwd=repo)
    elif older == "below a branch":
        git("branch", "teapot/lid", cwd=repo)
    elif older == "on GitHub":
        git("push", "origin", "HEAD:refs/heads/teapot", cwd=colleague)

    assert worktrees.free_name("shop", wanted) == f"{wanted}-2"
    assert make(f"{wanted}-2").folder.is_dir()


def test_a_free_name_keeps_to_what_the_caller_refuses(make):
    taken = ("teapot", "teapot-2")
    assert worktrees.free_name("shop", "teapot", taken.__contains__) == "teapot-3"


# A repo with no commits


@pytest.fixture
def new_repo(home, git):
    folder = home / "Projects" / "new"
    folder.mkdir(parents=True)
    git("init", "--quiet", "-b", "trunk", cwd=folder)
    return folder


def test_an_empty_first_commit_leaves_the_owners_files_alone(new_repo, git):
    (new_repo / "added.txt").write_text("mine\n", encoding="utf-8")
    (new_repo / "other.txt").write_text("mine\n", encoding="utf-8")
    git("add", "added.txt", cwd=new_repo)
    assert worktrees.needs_first_commit(new_repo)

    worktrees.add_first_commit(new_repo)

    assert not worktrees.needs_first_commit(new_repo)
    assert git("ls-tree", "-r", "HEAD", cwd=new_repo) == ""
    assert git("rev-list", "--count", "trunk", cwd=new_repo) == "1"
    assert git("status", "--porcelain", cwd=new_repo) == "A  added.txt\n?? other.txt"


def test_a_repo_that_has_commits_gets_no_other(repo, git):
    before = git("rev-parse", "HEAD", cwd=repo)
    assert not worktrees.needs_first_commit(repo)

    worktrees.add_first_commit(repo)

    assert git("rev-parse", "HEAD", cwd=repo) == before


def missing(folder):
    with pytest.raises(worktrees.NoName) as refusal:
        worktrees.add_first_commit(folder)
    assert worktrees.needs_first_commit(folder)
    return refusal.value


def test_git_never_guesses_who_made_the_first_commit(new_repo, nameless):
    refusal = missing(new_repo)

    assert refusal.missing == ("name", "email") and refusal.folder == new_repo
    assert "git doesn't know your name and email yet" in str(refusal)
    assert 'git config --global user.name "your name"' in refusal.next_step
    assert 'git config --global user.email "your email"' in refusal.next_step


@pytest.mark.parametrize(("there", "lacks"), [("name", "email"), ("email", "name")])
def test_only_what_git_lacks_is_missing(new_repo, nameless, git, there, lacks):
    git("config", f"user.{there}", "me@users.noreply.github.com", cwd=new_repo)

    refusal = missing(new_repo)

    assert refusal.missing == (lacks,)
    assert f"user.{lacks}" in refusal.next_step and f"user.{there}" not in refusal.next_step


def test_a_name_for_only_the_author_is_not_enough(new_repo, nameless, monkeypatch):
    monkeypatch.setenv("GIT_AUTHOR_NAME", "Robin")
    monkeypatch.setenv("EMAIL", "robin@users.noreply.github.com")

    assert missing(new_repo).missing == ("name",)


def test_an_email_variable_git_is_told_to_ignore_does_not_count(
    new_repo, nameless, git, monkeypatch
):
    monkeypatch.setenv("EMAIL", "robin@users.noreply.github.com")
    git("config", "--global", "user.name", "Robin", cwd=new_repo)
    git("config", "--global", "user.useConfigOnly", "true", cwd=new_repo)

    assert missing(new_repo).missing == ("email",)


@pytest.mark.parametrize("role", ["author", "committer"])
def test_an_email_for_one_role_does_not_leave_the_other_empty(new_repo, nameless, git, role):
    git("config", "user.name", "Robin", cwd=new_repo)
    git("config", f"{role}.email", "robin@users.noreply.github.com", cwd=new_repo)

    assert missing(new_repo).missing == ("email",)


@pytest.mark.parametrize("empty", ["", " "])
def test_an_empty_email_does_not_count(new_repo, nameless, git, monkeypatch, empty):
    monkeypatch.setenv("EMAIL", empty)
    git("config", "--global", "user.name", "Robin", cwd=new_repo)
    git("config", "--global", "user.email", "", cwd=new_repo)
    assert missing(new_repo).missing == ("email",)

    worktrees.sign_as(new_repo, {"email": "robin@users.noreply.github.com"})

    worktrees.add_first_commit(new_repo)


@pytest.mark.parametrize(("roles", "lacks"), [
    (["AUTHOR"], ("email",)), (["AUTHOR", "COMMITTER"], ("name",)),
])
def test_an_empty_email_variable_does_not_let_git_guess_the_rest(
    new_repo, nameless, git, monkeypatch, roles, lacks
):
    for role in roles:
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "")
    if "name" not in lacks:
        git("config", "--global", "user.name", "Robin", cwd=new_repo)

    assert missing(new_repo).missing == lacks


def in_the_repo(git, folder, home, monkeypatch):
    git("config", "user.name", "Robin", cwd=folder)
    git("config", "user.email", "robin@users.noreply.github.com", cwd=folder)


def for_some_folders(git, folder, home, monkeypatch):
    theirs = home / "work.gitconfig"
    git("config", "--file", str(theirs), "user.name", "Robin", cwd=folder)
    git("config", "--file", str(theirs), "user.email", "robin@users.noreply.github.com", cwd=folder)
    where = f"includeIf.gitdir/i:{folder.resolve().parent.as_posix()}/.path"
    git("config", "--global", where, theirs.as_posix(), cwd=folder)


def in_variables(git, folder, home, monkeypatch):
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "Robin")
    monkeypatch.setenv("EMAIL", "robin@users.noreply.github.com")


@pytest.mark.parametrize("given", [in_the_repo, for_some_folders, in_variables])
def test_a_name_and_email_from_anywhere_git_reads_will_do(
    new_repo, nameless, git, home, monkeypatch, given
):
    given(git, new_repo, home, monkeypatch)

    worktrees.add_first_commit(new_repo)

    signed = git("log", "-1", "--format=%an %ae %cn %ce", cwd=new_repo)
    assert signed == "Robin robin@users.noreply.github.com Robin robin@users.noreply.github.com"


def test_what_is_wrong_with_something_else_is_not_taken_for_a_missing_name(
    new_repo, nameless, git, home, monkeypatch
):
    in_the_repo(git, new_repo, home, monkeypatch)
    monkeypatch.setenv("GIT_AUTHOR_DATE", "not a date")

    with pytest.raises(AeError, match="date") as refusal:
        worktrees.add_first_commit(new_repo)

    assert not isinstance(refusal.value, worktrees.NoName)


@pytest.mark.parametrize("name", ["Robin Finch", 'Zoë "Zo" O\'Neil \\ #1; x', "-x", "--unset", "修理"])
def test_git_is_told_the_name_and_email_as_typed(new_repo, nameless, git, name):
    worktrees.sign_as(new_repo, {"name": name, "email": "robin@users.noreply.github.com"})

    assert git("config", "--global", "user.name", cwd=new_repo) == name
    assert git("config", "--global", "user.email", cwd=new_repo) == "robin@users.noreply.github.com"
    worktrees.add_first_commit(new_repo)


def test_what_was_set_meanwhile_is_never_changed(new_repo, nameless, git):
    git("config", "--global", "user.name", "Robin", cwd=new_repo)

    worktrees.sign_as(new_repo, {"name": "Someone Else", "email": "robin@users.noreply.github.com"})

    assert git("config", "--global", "user.name", cwd=new_repo) == "Robin"
    assert git("config", "--global", "user.email", cwd=new_repo) == "robin@users.noreply.github.com"


def test_a_name_the_repo_empties_does_not_cost_the_one_for_all_repos(new_repo, nameless, git):
    git("config", "--global", "user.name", "Robin", cwd=new_repo)
    git("config", "--global", "user.email", "robin@users.noreply.github.com", cwd=new_repo)
    git("config", "user.name", "", cwd=new_repo)

    with pytest.raises(AeError):
        worktrees.sign_as(new_repo, {"name": "Someone Else"})

    assert git("config", "--global", "user.name", cwd=new_repo) == "Robin"


def test_git_settings_that_cannot_be_written_are_explained(new_repo, nameless, home):
    (home / "gitconfig.lock").write_text("", encoding="utf-8")  # as if git were writing them

    with pytest.raises(worktrees.NoName) as refusal:
        worktrees.sign_as(new_repo, {"name": "Robin", "email": "robin@users.noreply.github.com"})

    assert "couldn't be saved" in str(refusal.value)
    assert "git config --global user.name" in refusal.value.next_step


def test_one_with_history_it_has_only_fetched_is_not_given_another_start(new_repo, origin, git):
    git("remote", "add", "origin", str(origin), cwd=new_repo)
    git("fetch", "--quiet", "origin", cwd=new_repo)

    assert not worktrees.needs_first_commit(new_repo)


def test_a_worktree_whose_folder_was_deleted_by_hand_is_explained(make, repo):
    shutil.rmtree(make().folder)

    with pytest.raises(AeError) as refusal:
        make()

    assert "git worktree prune" in refusal.value.next_step


def test_a_folder_that_is_something_else_is_left_alone(make, repo, git):
    plain = repo.parent / "shop-notes"
    plain.mkdir()
    other = repo.parent / "shop-api"
    other.mkdir()
    git("init", cwd=other)

    for name in ("notes", "api"):
        with pytest.raises(AeError, match=f"shop-{name}"):
            make(name)


def test_a_plain_folder_inside_a_bigger_repo_is_not_a_worktree(make, repo, git):
    """git would answer for the repo around it."""
    git("init", cwd=repo.parent)
    (repo.parent / "shop-notes").mkdir()

    with pytest.raises(AeError, match="shop-notes"):
        make("notes")


@pytest.mark.parametrize("project", ["nothing", "shop-fix-login", "../shop"])
def test_a_project_is_a_main_checkout_in_the_projects_folder(make, said, project):
    make()

    with pytest.raises(AeError):
        worktrees.make(project, "x", said.append)


def test_a_repo_that_is_only_on_this_laptop_is_refused(repo, said):
    with pytest.raises(AeError, match="origin"):
        worktrees.make("shop", "fix-login", said.append)


# What a new worktree is given


@pytest.mark.parametrize(
    "lock, command",
    [
        ("package-lock.json", "npm ci"),
        ("pnpm-lock.yaml", "pnpm install --frozen-lockfile"),
        ("yarn.lock", "yarn install --frozen-lockfile"),
        ("uv.lock", "uv sync --frozen"),
    ],
)
def test_dependencies_are_installed_from_the_lock_file(lock, command, make, commit, git, repo, installs):
    commit(repo, lock)
    git("push", cwd=repo)

    tree = make()

    assert installs == [(command, tree.folder)]


def test_dependencies_already_there_are_not_installed_again(make, commit, git, repo, installs):
    commit(repo, "package-lock.json")
    git("push", cwd=repo)
    make()

    make()

    assert len(installs) == 1


def test_dependencies_are_left_when_the_owner_said_no(make, commit, git, repo, installs):
    commit(repo, "package-lock.json")
    git("push", cwd=repo)
    save_project("shop", ProjectSettings(install_dependencies=False))

    make()

    assert installs == []


def test_a_failed_install_is_reported_and_the_worktree_kept(make, commit, git, repo, installs, said):
    commit(repo, "package-lock.json")
    git("push", cwd=repo)
    installs.code = 1

    assert make().folder.is_dir()
    assert any("npm ci" in line and "no network" in line for line in said)

    installs.code = 0
    make()
    assert len(installs) == 2


def test_an_interrupted_install_is_done_again(make, commit, git, repo, installs):
    commit(repo, "package-lock.json")
    git("push", cwd=repo)
    installs.interrupted = True
    with pytest.raises(KeyboardInterrupt):
        make()

    installs.interrupted = False
    make()

    assert len(installs) == 2


# Finishing one


def branches(git, place):
    return git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=place).split()


def test_finishing_a_squash_merge_tidies_everything(pushed, tip, squash, finish, git, repo, origin):
    merged = squash(tip)
    closed = []

    finish(pushed, close_agent=lambda: closed.append(pushed.folder.exists()))

    assert closed == [True]  # before the folder went, or Windows would refuse
    assert not pushed.folder.exists()
    assert "fix-login" not in git("worktree", "list", cwd=repo)
    assert branches(git, repo) == branches(git, origin) == ["main"]
    assert git("rev-parse", "HEAD", cwd=repo) == merged


def test_finishing_an_ordinary_merge_does_not_need_github(pushed, tip, finish, git, repo, origin, gh):
    git("push", "origin", f"{tip}:main", cwd=repo)

    finish(pushed)

    assert gh.calls == []
    assert not pushed.folder.exists()
    assert branches(git, repo) == branches(git, origin) == ["main"]


def test_a_worktree_nothing_was_done_in_can_go(make, finish, git, repo):
    tree = make()

    finish(tree)

    assert not tree.folder.exists()
    assert branches(git, repo) == ["main"]


def test_a_branch_the_agent_renamed_is_finished(pushed, tip, squash, finish, git, repo, origin):
    git("branch", "-m", "12-fix-login", cwd=pushed.folder)
    git("push", "origin", "12-fix-login", ":fix-login", cwd=pushed.folder)
    squash(tip, branch="12-fix-login")

    finish(pushed)

    assert not pushed.folder.exists()
    assert branches(git, repo) == branches(git, origin) == ["main"]


def test_ignored_files_do_not_keep_a_worktree(make, finish, repo):
    (repo / ".git" / "info" / "exclude").write_text("built\n", encoding="utf-8")
    tree = make()
    (tree.folder / "built").mkdir()
    (tree.folder / "built" / "app.txt").write_text("x", encoding="utf-8")

    finish(tree)

    assert not tree.folder.exists()


def test_a_branch_github_already_deleted_is_fine(pushed, tip, squash, finish, git, repo, origin):
    squash(tip)
    git("update-ref", "-d", "refs/heads/fix-login", cwd=origin)

    finish(pushed)

    assert branches(git, repo) == ["main"]


def test_env_files_that_are_the_same_in_the_main_checkout_can_go(with_env_files, finish):
    """Windows editors may change line endings and nothing else."""
    (with_env_files.folder / ".env").write_bytes(b"KEY=hush\r\nOTHER=2\r\n")

    finish(with_env_files)

    assert not with_env_files.folder.exists()


def test_every_env_file_that_would_be_lost_is_named(with_env_files, finish):
    (with_env_files.main / ".env").unlink()
    (with_env_files.main / "web" / ".env.local").write_text("KEY=newer\n", encoding="utf-8")

    with pytest.raises(AeError, match=r"\.env \(not in shop\), web/\.env\.local \(differs"):
        finish(with_env_files)


def test_a_long_list_of_env_files_is_cut_short(with_env_files, finish):
    for number in range(300):
        (with_env_files.folder / f".env.{number}").touch()

    with pytest.raises(AeError, match="and 290 more") as refusal:
        finish(with_env_files)

    assert str(refusal.value).count("not in shop") == 10


def test_an_env_file_that_cannot_be_compared_is_kept(with_env_files, finish, monkeypatch):
    def refuse(path):
        raise PermissionError(13, "Permission denied", str(path))

    monkeypatch.setattr(type(with_env_files.main), "read_bytes", refuse)

    with pytest.raises(AeError, match=r"\.env \(can't be compared"):
        finish(with_env_files)

    assert with_env_files.folder.exists()


def test_env_files_that_came_with_dependencies_can_go(with_env_files, finish):
    package = with_env_files.folder / "node_modules" / "thing"
    package.mkdir(parents=True)
    (package / ".env").write_text("x", encoding="utf-8")

    finish(with_env_files)

    assert not with_env_files.folder.exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
def test_a_link_to_the_main_checkouts_env_file_can_go(with_env_files, finish):
    file = with_env_files.folder / ".env"
    file.unlink()
    file.symlink_to(with_env_files.main / ".env")
    (with_env_files.folder / ".env.gone").symlink_to("nowhere")

    finish(with_env_files)

    assert not with_env_files.folder.exists()
    assert (with_env_files.main / ".env").read_bytes() == b"KEY=hush\nOTHER=2\n"


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no folders like this")
def test_an_env_file_in_a_folder_that_cannot_be_opened_is_kept(with_env_files, finish):
    folder = with_env_files.folder / "only-env"
    folder.mkdir()
    (folder / ".env").write_text("KEY=1\n", encoding="utf-8")
    (with_env_files.main / "only-env" / ".env").write_text("KEY=1\n", encoding="utf-8")
    folder.chmod(0o444)
    try:
        with pytest.raises(AeError, match=r"only-env/\.env \(can't be compared"):
            finish(with_env_files)
    finally:
        folder.chmod(0o755)


@pytest.mark.parametrize("made_by", ["pyvenv.cfg", "conda-meta/history"])
@pytest.mark.parametrize("place", [".env", ".envs/py313"])
def test_a_python_environment_in_an_env_folder_can_go(place, made_by, with_env_files, finish):
    if place == ".env":
        for folder in (with_env_files.folder, with_env_files.main):
            (folder / ".env").unlink()
    for name in (made_by, "lib/thing/code.py"):
        file = with_env_files.folder / place / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x", encoding="utf-8")

    finish(with_env_files)

    assert not with_env_files.folder.exists()


def test_what_is_beside_a_python_environment_is_kept(with_env_files, finish):
    folder = with_env_files.folder / ".envs"
    (folder / "py313").mkdir(parents=True)
    for name in ("production", "py313/pyvenv.cfg", "py313/.env"):
        (folder / name).write_text("x", encoding="utf-8")

    with pytest.raises(AeError) as refusal:
        finish(with_env_files)

    # One that is itself called .env is named wherever it is, as before.
    assert ": .envs/production (not in shop), .envs/py313/.env (not in shop)." in str(refusal.value)


@pytest.mark.parametrize("made_by", ["pyvenv.cfg", "conda-meta/history"])
def test_an_env_folder_below_a_python_environment_is_kept(made_by, with_env_files, finish):
    """Only one that is in the .env folder, or is it, is left out."""
    ignore(with_env_files, "backend")
    for name in (made_by, ".envs/production"):
        file = with_env_files.folder / "backend" / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x", encoding="utf-8")

    with pytest.raises(AeError, match=r": backend/\.envs/production \(not in shop\)\."):
        finish(with_env_files)


def with_a_link(tree, to, *names):
    """In both folders, each with the same files in .envs and private, and a link in .envs."""
    ignore(tree, "private")
    for folder in (tree.folder, tree.main):
        for name in names:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text("KEY=1\n", encoding="utf-8")
        (folder / ".envs" / "current").symlink_to(to)


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
def test_a_link_to_a_folder_that_the_main_checkout_has_too_can_go(with_env_files, finish):
    with_a_link(with_env_files, "v2", ".envs/v2/production")

    finish(with_env_files)

    assert not with_env_files.folder.exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
@pytest.mark.parametrize("why", ["only there", "elsewhere", "to what ae does not look at", "to it"])
def test_another_link_to_a_folder_is_kept(why, with_env_files, finish):
    to = "../private" if why == "to what ae does not look at" else "v2"
    with_a_link(with_env_files, to, ".envs/v2/production", ".envs/v1/production", "private/x")
    kept = with_env_files.main / ".envs" / "current"
    if why != "to what ae does not look at":
        kept.unlink()
    if why == "elsewhere":
        kept.symlink_to("v1")
    if why == "to it":
        kept.symlink_to(with_env_files.folder / ".envs" / "v2")

    with pytest.raises(AeError, match=r": \.envs/current \(a link to a folder\)\."):
        finish(with_env_files)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no folders like this")
def test_an_env_folder_that_cannot_be_opened_in_the_main_checkout(with_env_files, finish):
    for folder in (with_env_files.folder, with_env_files.main):
        (folder / ".envs").mkdir()
        (folder / ".envs" / "production").write_text("KEY=1\n", encoding="utf-8")
    (with_env_files.main / ".envs").chmod(0o000)
    try:
        with pytest.raises(AeError, match=r"\.envs/production \(can't be compared"):
            finish(with_env_files)
    finally:
        (with_env_files.main / ".envs").chmod(0o755)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no folders like this")
def test_a_file_in_an_env_folder_that_cannot_be_entered_is_kept(with_env_files, finish):
    """git still lists it, but nothing in there can be looked at."""
    folder = with_env_files.folder / ".envs" / "a"
    folder.mkdir(parents=True)
    (folder / "production").write_text("KEY=1\n", encoding="utf-8")
    folder.chmod(0o644)
    try:
        with pytest.raises(AeError, match=r": \.envs/a/production \("):
            finish(with_env_files)
    finally:
        folder.chmod(0o755)


@pytest.mark.skipif(sys.platform == "win32", reason="Links need permission on Windows")
def test_a_link_to_a_folder_that_is_itself_called_env_is_kept_as_before(
    with_env_files, finish, home
):
    (home / "shared").mkdir()
    for folder in (with_env_files.folder, with_env_files.main):
        (folder / ".envs").symlink_to(home / "shared")

    with pytest.raises(AeError, match=r": \.envs \(a link to a folder\)\."):
        finish(with_env_files)


def test_only_a_copy_of_its_own_name_counts_as_kept_beside(with_env_files):
    tree, beside = with_env_files, f".env.other{worktrees.BESIDE}fix-login"
    (tree.folder / ".env").write_text("KEY=1\n", encoding="utf-8")
    (tree.main / beside).write_text("KEY=1\n", encoding="utf-8")
    assert not worktrees._is_kept_beside(tree, ".env", {})

    (tree.main / f".env{worktrees.BESIDE}fix-login").write_text("KEY=1\n", encoding="utf-8")
    assert worktrees._is_kept_beside(tree, ".env", {})


def test_a_long_list_of_files_is_cut_short(pushed, tip, squash, finish):
    squash(tip)
    for number in range(500):
        (pushed.folder / f"{number}.txt").touch()

    with pytest.raises(AeError, match="490 more") as refusal:
        finish(pushed)

    assert len(str(refusal.value).splitlines()) < 15


def test_a_worktree_with_submodules_is_kept(make, finish, git, commit, home, everything):
    """git removes those only by force."""
    library = home / "library"
    library.mkdir()
    git("init", cwd=library)
    commit(library, "code.txt")
    tree = make()
    git("-c", "protocol.file.allow=always", "submodule", "add", str(library), "lib", cwd=tree.folder)
    git("commit", "-m", "Use the library", cwd=tree.folder)
    git("push", "origin", "HEAD:main", cwd=tree.folder)
    before = everything()

    with pytest.raises(AeError, match="submodules"):
        finish(tree, close_agent=lambda: pytest.fail("It closed the agent"))

    assert everything() == before


def test_the_folder_ae_is_running_in_is_kept(pushed, tip, squash, finish, monkeypatch, everything):
    squash(tip)
    inside = pushed.folder / "deeper"
    inside.mkdir()
    monkeypatch.chdir(inside)
    before = everything()

    with pytest.raises(AeError, match="in it"):
        finish(pushed)

    assert everything() == before


@pytest.mark.parametrize("leave_behind", [untracked, one_more_commit, detached, env_file])
def test_what_the_agent_does_as_it_closes_is_kept(
    leave_behind, pushed, tip, squash, finish, git, repo, origin
):
    squash(tip)

    with pytest.raises(AeError, match="[Nn]othing was removed"):
        finish(pushed, close_agent=lambda: leave_behind(pushed, git))

    assert pushed.folder.exists()
    assert "fix-login" in branches(git, repo) and "fix-login" in branches(git, origin)


@pytest.mark.parametrize("moment", ["waiting for the folder", "after ae's last look"])
def test_a_commit_made_at_the_last_moment_keeps_its_branch(
    moment, pushed, tip, squash, finish, git, repo, monkeypatch
):
    squash(tip)
    late, really_rename, really_run = [], os.rename, process.run

    def commit_now():
        if not late:
            one_more_commit(pushed, git)
            late.append(git("rev-parse", "HEAD", cwd=pushed.folder))

    def rename(source, target):
        if moment == "waiting for the folder":
            commit_now()
        really_rename(source, target)

    def run(args, *rest, **options):
        if moment == "after ae's last look" and "remove" in args:
            commit_now()
        return really_run(args, *rest, **options)

    monkeypatch.setattr(os, "rename", rename)
    monkeypatch.setattr(process, "run", run)
    try:
        finish(pushed)
    except AeError:
        pass

    assert git("rev-parse", "fix-login", cwd=repo) == late[0]


def test_a_branch_github_will_not_delete_is_reported(pushed, tip, squash, finish, git, repo, origin, said):
    squash(tip)
    git("config", "receive.denyDeletes", "true", cwd=origin)

    finish(pushed)

    assert not pushed.folder.exists()
    assert branches(git, repo) == ["main"]
    assert any("origin" in line for line in said)


def test_main_with_changes_does_not_stop_the_tidying(pushed, tip, squash, finish, repo, said):
    squash(tip)
    (repo / "readme.txt").write_text("mine\n", encoding="utf-8")

    finish(pushed)

    assert not pushed.folder.exists()
    assert (repo / "readme.txt").read_text(encoding="utf-8") == "mine\n"
    assert any("uncommitted" in line for line in said)


# When GitHub can't be asked


@pytest.fixture(params=["not signed in", "not installed", "nonsense"])
def no_github(request, gh):
    def missing(*_):
        raise AeError("gh isn't installed, or isn't on the PATH.")

    if request.param == "not installed":
        gh.when("pr", "list", answer=missing)
    elif request.param == "nonsense":
        gh.when("pr", "list", stdout="<html>")
    else:
        gh.when("pr", "list", code=4, stderr="To get started, run: gh auth login")


def test_the_owner_can_confirm_a_squash_merge_github_cannot(pushed, tip, squash, no_github, finish, git, repo):
    squash(tip)
    asked = []

    finish(pushed, confirm=lambda question, answer: asked.append((question, answer)))

    (question, answer), = asked
    assert "Change login.txt" in question  # the commits that would go
    assert answer == "fix-login"
    assert not pushed.folder.exists()
    assert branches(git, repo) == ["main"]


def test_without_the_owners_answer_nothing_goes(pushed, tip, squash, no_github, finish, everything):
    squash(tip)
    before = everything()

    def refuse(question, answer):
        raise AeError("Not confirmed.")

    with pytest.raises(AeError, match="Not confirmed"):
        finish(pushed, confirm=refuse, close_agent=lambda: pytest.fail("It closed the agent"))

    assert everything() == before


def test_the_owner_is_not_asked_about_uncommitted_work(pushed, no_github, finish, git):
    untracked(pushed, git)

    with pytest.raises(AeError, match="notes.txt"):
        finish(pushed)


# When the folder is in use


@pytest.fixture
def quick(monkeypatch):
    monkeypatch.setattr(worktrees, "PAUSE", 0.01)


@pytest.mark.parametrize("busy", ["at first", "when put back"])
def test_a_folder_in_use_is_tried_again(busy, pushed, tip, squash, finish, monkeypatch, quick):
    """A virus scanner can hold on to a folder for a moment, at any moment."""
    squash(tip)
    really_rename, refusals = os.rename, [PermissionError("in use")] * 3

    def rename(source, target):
        if refusals and (source == pushed.folder) == (busy == "at first"):
            raise refusals.pop()
        really_rename(source, target)

    monkeypatch.setattr(os, "rename", rename)

    finish(pushed)

    assert not refusals
    assert not pushed.folder.exists()


def test_ctrl_c_puts_the_folder_back(pushed, tip, squash, finish, monkeypatch, quick):
    squash(tip)
    really_rename, troubles = os.rename, [KeyboardInterrupt(), PermissionError("in use")]

    def rename(source, target):
        if source != pushed.folder and troubles:
            raise troubles.pop()
        really_rename(source, target)

    monkeypatch.setattr(os, "rename", rename)

    with pytest.raises(KeyboardInterrupt):
        finish(pushed)

    assert (pushed.folder / "login.txt").exists()


def test_a_folder_left_aside_is_explained(pushed, make):
    """After a power cut, say. Pruning, as git suggests, would make git forget it."""
    aside = pushed.folder.with_name("shop-fix-login.ae-moving")
    pushed.folder.rename(aside)

    for look in (make, lambda: worktrees.find("fix-login")):
        with pytest.raises(AeError, match="ae-moving") as refusal:
            look()
        assert "ename" in refusal.value.next_step


def test_a_folder_that_stays_in_use_is_left_whole(
    pushed, tip, squash, finish, monkeypatch, quick, git, repo, origin
):
    squash(tip)

    def rename(source, target):
        raise PermissionError("in use")

    monkeypatch.setattr(os, "rename", rename)

    with pytest.raises(AeError, match="using"):
        finish(pushed)

    assert (pushed.folder / "login.txt").exists()
    assert git("status", "--porcelain", cwd=pushed.folder) == ""
    assert "fix-login" in branches(git, repo) and "fix-login" in branches(git, origin)


@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows keeps a folder in use")
def test_windows_really_refuses_while_a_program_is_in_the_folder(
    pushed, tip, squash, finish, quick, git
):
    squash(tip)
    waits = [sys.executable, "-c", "print('in', flush=True); input()"]
    with subprocess.Popen(
        waits, cwd=pushed.folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as program:
        program.stdout.readline()
        with pytest.raises(AeError, match="using"):
            finish(pushed)
        assert (pushed.folder / "login.txt").exists()
        assert git("status", "--porcelain", cwd=pushed.folder) == ""

        # Closing the agent is what lets it go.
        finish(pushed, close_agent=lambda: program.communicate(b"\n"))
    assert not pushed.folder.exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no folders like this")
def test_a_folder_only_partly_removed_is_reported(pushed, tip, squash, finish, git, repo, said):
    """git forgets a worktree even when it couldn't delete all of its folder."""
    squash(tip)
    (repo / ".git" / "info" / "exclude").write_text("stuck\n", encoding="utf-8")
    stuck = pushed.folder / "stuck"
    stuck.mkdir()
    (stuck / "file.txt").write_text("x", encoding="utf-8")
    stuck.chmod(0o500)
    try:
        finish(pushed)
    finally:
        stuck.chmod(0o700)

    assert any(str(pushed.folder) in line and "by hand" in line for line in said)
    assert branches(git, repo) == ["main"]


# Finding one by name


def test_a_name_means_the_project_you_are_in(make, repo, git, monkeypatch, home):
    tree, other = make(), make("other")
    for place in (repo, tree.folder, other.folder):
        monkeypatch.chdir(place)
        assert worktrees.find("fix-login") == tree

    monkeypatch.chdir(repo)
    with pytest.raises(AeError, match="shop"):
        worktrees.find("nothing")


@pytest.mark.skipif(sys.platform == "linux", reason="It tells capitals apart")
def test_the_projects_folder_can_be_set_with_other_capitals(make, repo, finish, monkeypatch):
    save_settings(Settings(projects_folder="~/projects"))
    tree = make()
    monkeypatch.chdir(repo)

    finish(worktrees.find("fix-login"))

    assert not tree.folder.exists()


def test_a_name_is_looked_for_everywhere_from_outside(make, said, home, git, origin, monkeypatch):
    tree = make()
    monkeypatch.chdir(home)
    assert worktrees.find("fix-login") == tree
    with pytest.raises(AeError, match="nothing"):
        worktrees.find("nothing")

    git("clone", str(origin), str(home / "Projects" / "api"), cwd=home)
    worktrees.make("api", "fix-login", said.append)
    with pytest.raises(AeError, match="api.*shop"):
        worktrees.find("fix-login")


def test_worktrees_made_by_the_old_version_are_not_found(repo, origin, git, monkeypatch):
    git("worktree", "add", ".claude/worktrees/old", cwd=repo)
    monkeypatch.chdir(repo)

    with pytest.raises(AeError):
        worktrees.find("old")


# The command


def test_ae_finish_says_what_it_did(ae, pushed, tip, squash, repo, monkeypatch):
    squash(tip)
    monkeypatch.chdir(repo)

    result = ae("finish", "fix-login")

    assert result.exit_code == 0, result.stderr
    assert str(pushed.folder) in result.stdout
    assert not pushed.folder.exists()


def test_ae_finish_answers_agents_in_json(ae, pushed, tip, squash, repo, monkeypatch, git):
    squash(tip)
    monkeypatch.chdir(repo)
    untracked(pushed, git)

    refused = ae("finish", "fix-login", "--json")
    assert refused.exit_code == 1
    assert "notes.txt" in json.loads(refused.stdout)["error"]

    (pushed.folder / "notes.txt").unlink()
    done = ae("finish", "fix-login", "--json")
    assert done.exit_code == 0, done.stderr
    assert json.loads(done.stdout)["finished"] == "fix-login"


def test_ae_finish_without_a_terminal_leaves_a_squash_merge_to_the_owner(
    ae, pushed, tip, squash, no_github, repo, monkeypatch, everything
):
    squash(tip)
    monkeypatch.chdir(repo)
    before = everything()

    result = ae("finish", "fix-login", "--json", input="fix-login\n")

    assert result.exit_code == 1
    assert "owner" in json.loads(result.stdout)["next_step"]
    assert everything() == before
