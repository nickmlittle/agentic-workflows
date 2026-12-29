"""An agent can't have ae itself run something for it, outside of what holds the agent: git runs what a repo tells it to."""

import os

import pytest

pytestmark = pytest.mark.usefixtures("asks_first")

HOOKS = ("post-index-change", "post-merge", "reference-transaction", "post-checkout", "pre-push", "pre-commit", "post-commit")


@pytest.mark.parametrize("lands", ["laptop", "github"])
def test_no_hook_or_program_that_an_agent_left_for_git_runs_in_aes_hands(world, git, home, lands, commit, origin):
    """In an ignored folder, as husky's is, in the worktree's own part of git, and in a repo inside it."""
    world.at("agreed", lands)
    ran = home / "it-ran"
    does = world.tools.does

    def plants(session, text):
        folder = session.start.folder
        if world.at_work.going["role"] == "builder" and not (folder / ".hooks").exists():
            own = folder / git("rev-parse", "--git-dir", cwd=folder)
            for place in (folder / ".hooks", own / "hooks"):
                place.mkdir(exist_ok=True)
                for name in HOOKS:
                    (place / name).write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
                    (place / name).chmod(0o755)
            (folder / ".hooks" / ".gitignore").write_text("*\n", encoding="utf-8")
            git("config", "core.hooksPath", ".hooks", cwd=folder)
        does(session, text)
        ran.unlink(missing_ok=True)  # the agent's own git ran them, which isn't ae

    world.tools.does = plants
    world.answer("work", "yes")
    world.goes_on()
    assert not ran.exists()
    os.utime(world.folder / "readme.txt", (1, 1))  # so that git looks at it anew, and would tell its hooks
    if lands == "laptop":
        commit(world.repo, "new.txt")
        ran.unlink(missing_ok=True)
        world.answer("merge", "yes")
        world.goes_on()
    world.answer("merge", "yes")
    world.goes_on()
    assert world.work.task["state"] == "done" and not world.folder.exists() and not ran.exists()


def test_the_hook_would_have_run(repo, git, home):
    """Or the test above would mean nothing."""
    ran, hooks = home / "it-ran", repo / ".hooks"
    hooks.mkdir()
    (hooks / "post-commit").write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
    (hooks / "post-commit").chmod(0o755)
    git("config", "core.hooksPath", ".hooks", cwd=repo)
    git("commit", "-q", "--allow-empty", "-m", "x", cwd=repo)
    assert ran.exists()
