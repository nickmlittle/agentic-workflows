"""Worktrees with an origin and pull requests, in tests."""

import json

import pytest

from ae import worktrees
from ae.settings import ProjectSettings, save_project


@pytest.fixture
def said():
    return []


@pytest.fixture
def colleague(home, origin, git):
    """Another clone, for what happens on GitHub while the laptop isn't looking."""
    path = home / "colleague"
    git("clone", str(origin), str(path), cwd=home)
    return path


@pytest.fixture
def commit(git):
    def run(folder, name, text="x\n"):
        (folder / name).write_text(text, encoding="utf-8")
        git("add", "-f", name, cwd=folder)
        git("commit", "-m", f"Change {name}", cwd=folder)
        return git("rev-parse", "HEAD", cwd=folder)

    return run


@pytest.fixture
def make(origin, said):
    return lambda name="fix-login": worktrees.make("shop", name, said.append)


@pytest.fixture
def pulls(gh):
    """Pull requests on the stand-in GitHub, which filters them as the real one does."""
    pulls = []

    def answer(args, _):
        asked = dict(zip(args, args[1:]))
        return json.dumps(
            [
                {"number": pull["number"], "headRefOid": pull["tip"]}
                for pull in pulls
                if (pull["branch"], pull["base"], pull["state"])
                == (asked["--head"], asked.get("--base", pull["base"]), asked["--state"])
            ]
        )

    gh.when("pr", "list", answer=answer)
    return pulls


@pytest.fixture
def squash(colleague, commit, git, pulls):
    """Merge a branch as GitHub's squash button does: one new commit, not the branch's own."""

    def run(tip, branch="fix-login", base="main"):
        git("fetch", cwd=colleague)
        if base != "main":
            git("push", "origin", f"origin/main:refs/heads/{base}", cwd=colleague)
            git("fetch", cwd=colleague)
        git("switch", "--detach", f"origin/{base}", cwd=colleague)
        git("merge", "--squash", tip, cwd=colleague)
        git("commit", "-m", "Squashed", cwd=colleague)
        git("push", "origin", f"HEAD:{base}", cwd=colleague)
        pulls.append({"number": 7, "branch": branch, "base": base, "state": "merged", "tip": tip})
        return git("rev-parse", "HEAD", cwd=colleague)

    return run


@pytest.fixture
def pushed(make, commit, git):
    """A worktree with a commit of its own, pushed."""
    tree = make()
    commit(tree.folder, "login.txt")
    git("push", "-u", "origin", "fix-login", cwd=tree.folder)
    return tree


@pytest.fixture
def tip(pushed, git):
    return git("rev-parse", "HEAD", cwd=pushed.folder)


def never_asked(question, answer):
    raise AssertionError(f"The owner was asked: {question}")


@pytest.fixture
def finish(said):
    def run(tree, confirm=never_asked, close_agent=lambda: None):
        worktrees.finish(tree, said.append, confirm, close_agent)

    return run


@pytest.fixture
def everything(repo, origin, git):
    """All that finishing could change, to compare before and after."""

    def look():
        folders = sorted(repo.parent.iterdir())
        return (
            [git("for-each-ref", "refs/heads", cwd=place) for place in (repo, origin)],
            git("worktree", "list", "--porcelain", cwd=repo),
            [
                (path, path.read_bytes())
                for folder in folders
                for path in sorted(folder.rglob("*"))
                if path.is_file() and ".git" not in path.relative_to(folder).parts
            ],
        )

    return look


def untracked(tree, git):
    (tree.folder / "notes.txt").write_text("x", encoding="utf-8")


def detached(tree, git):
    git("switch", "--detach", cwd=tree.folder)


def one_more_commit(tree, git):
    git("commit", "--allow-empty", "-m", "One more", cwd=tree.folder)


def ignore(tree, name):
    with (tree.main / ".git" / "info" / "exclude").open("a", encoding="utf-8") as file:
        file.write(f"{name}\n")


def env_file(tree, git):
    ignore(tree, ".env*")
    (tree.folder / ".env").write_text("KEY=hush\n", encoding="utf-8")


@pytest.fixture
def with_env_files(make, commit, git, repo):
    """A worktree with nothing to lose: its .env files are copies."""
    commit(repo, ".gitignore", ".env*\n!.env.example\nonly-env\nnode_modules\n")
    commit(repo, ".env.example", "KEY=\n")
    for folder in ("web", "only-env"):
        (repo / folder).mkdir()
    commit(repo, "web/page.txt")
    git("push", cwd=repo)
    (repo / ".env").write_bytes(b"KEY=hush\nOTHER=2\n")
    (repo / "web" / ".env.local").write_bytes(b"KEY=hush\n")
    save_project("shop", ProjectSettings(copy_env_files=True))
    tree = make()
    assert (tree.folder / ".env").is_file() and (tree.folder / "web" / ".env.local").is_file()
    return tree
