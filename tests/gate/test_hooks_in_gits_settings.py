"""Since 2.54 git also runs hooks that its settings name, whatever the folder for hooks is. An agent can't have ae
run one of those in a worktree either. An older git runs none anyway, so these look at what ae tells git.
In the main checkout the owner's own hooks do run."""

import pytest

from ae import process
from ae.errors import AeError
from ae.service import changed, copies
from ae.worktrees import _without_hooks

pytestmark = pytest.mark.usefixtures("asks_first")

# What can run a hook. ae's other questions to git only look.
CAN_RUN = {"status", "merge", "checkout", "remove", "ls-files"}


@pytest.fixture
def asked(monkeypatch):
    """What git was asked that can run a hook, and where."""
    asked, really = [], process._execute

    def execute(args, cwd, *rest):
        if args[0] == "git" and CAN_RUN & set(args) and "-v" not in args:
            asked.append((cwd, args))
        return really(args, cwd, *rest)

    monkeypatch.setattr(process, "_execute", execute)
    return asked


def leaves_two(git, folder):
    for name in ("share.it", "Check"):
        git("config", f"hook.{name}.event", "post-index-change", cwd=folder)
        git("config", f"hook.{name}.command", "true", cwd=folder)


def are_off(asked, *what):
    assert {word for args in asked for word in args} >= set(what)
    for args in asked:
        assert {"core.hooksPath=/dev/null", "hook.share.it.enabled=false", "hook.Check.enabled=false"} <= set(args), args


def test_ae_switches_off_every_one_as_it_merges_and_clears_up(world, git, commit, asked):
    world.at("merge")
    folder = world.folder
    leaves_two(git, folder)
    commit(world.repo, "new.txt")
    asked.clear()
    for _ in range(2):  # what's new on main comes in first, and then it's asked again
        world.answer("merge", "yes")
        world.goes_on()

    assert world.work.task["state"] == "done" and not folder.exists()
    there = [args for cwd, args in asked if cwd == folder or str(folder) in args]
    are_off([args for args in there if "--others" not in args], "status", "merge", "remove")


def test_and_as_it_makes_a_copy_or_shows_what_changed(repo, git, asked):
    folder, sha = repo.parent / "shop-1", git("rev-parse", "HEAD", cwd=repo)
    git("worktree", "add", "-b", "1", str(folder), cwd=repo)
    leaves_two(git, folder)
    copies.make(repo, folder, sha, "t")
    changed.so_far(repo, folder, sha)
    are_off([args for cwd, args in asked if cwd == folder], "ls-files", "status")


def test_one_without_a_name_is_switched_off_too(repo):
    with (repo / ".git" / "config").open("a", encoding="utf-8") as file:
        file.write('[hook ""]\n\tevent = post-commit\n\tcommand = true\n[hook]\n\tjobs = 2\n')
    off = _without_hooks(repo)
    assert "hook..enabled=false" in off and not any("jobs" in one for one in off)


@pytest.mark.parametrize("name", [b"a=b", b"caf\xe9"])
def test_with_one_that_cannot_be_switched_off_ae_runs_nothing_there(repo, name):
    """git takes what's before the first = for the setting's name, and ae can't write what isn't UTF-8."""
    with (repo / ".git" / "config").open("ab") as file:
        file.write(b'[hook "' + name + b'"]\n\tevent = post-commit\n\tcommand = true\n')
    with pytest.raises(AeError, match="switch off"):
        _without_hooks(repo)
