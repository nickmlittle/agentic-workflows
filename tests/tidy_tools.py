"""Worktrees in all states with their pull requests, and the panel that lists them, in tests."""

import json
import shutil

import pytest
from test_panel import Owner, terminal


class GitHub:
    """The pull requests `gh pr list` gives, for every repo."""

    def __init__(self, gh):
        self.pulls, self.problem, self.asked = [], "", []
        gh.when("pr", "list", answer=self._answer)
        self._gh = gh

    def add(self, number, branch, tip, state="MERGED", into="main", **more):
        self.pulls.append({
            "number": number, "headRefName": branch, "headRefOid": tip, "state": state,
            "baseRefName": into, "isDraft": False, "reviewDecision": "",
            "isCrossRepository": False, **more,
        })

    def _answer(self, args, _):
        asked = dict(zip(args, args[1:]))
        if "--base" in asked:
            assert asked["--state"] == "open"
            return json.dumps([{"number": pull["number"]} for pull in self.pulls
                               if pull["baseRefName"] == asked["--base"] and pull["state"] == "OPEN"])
        self.asked.append(asked["--head"])
        assert asked["--state"] == "all"
        return json.dumps([
            {name: pull[name] for name in asked["--json"].split(",")}
            for pull in reversed(self.pulls) if pull["headRefName"] == asked["--head"]
        ])

    def is_out_of_reach(self, why="error connecting to api.github.com"):
        self._gh.when("pr", "list", code=1, stderr=why)

    def is_back(self):
        self._gh.when("pr", "list", answer=self._answer)


@pytest.fixture
def github(gh):
    return GitHub(gh)


@pytest.fixture
def new_repo(home, git, terminal, monkeypatch, made_once):
    """Makes a repo with one commit. With `shared` it has an `origin`. ae has never worked on it."""
    monkeypatch.chdir(home)

    def fill(folder):
        alone, shares = folder / "alone", folder / "shares"
        alone.mkdir()
        git("init", "-b", "main", cwd=alone)
        (alone / ".gitignore").write_text(".env*\nnode_modules\n", encoding="utf-8")
        git("add", ".", cwd=alone)
        git("commit", "-m", "First", cwd=alone)
        shutil.copytree(alone, shares)
        git("remote", "add", "origin", str(alone), cwd=shares)
        git("fetch", "--quiet", cwd=shares)
        git("clone", "--quiet", "--bare", str(alone), str(folder / "origin.git"), cwd=home)

    made = made_once("tidy-up", fill)

    def run(name, shared=True):
        folder = home / "Projects" / name
        shutil.copytree(made / ("shares" if shared else "alone"), folder)
        if shared:
            origin = home / "github" / f"{name}.git"
            shutil.copytree(made / "origin.git", origin)
            git("config", "remote.origin.url", str(origin), cwd=folder)
        return folder

    return run


@pytest.fixture
def commit(git):
    def run(folder, name):
        (folder / name).write_text(f"{name}\n", encoding="utf-8")
        git("add", "-f", name, cwd=folder)
        git("commit", "-m", f"Change {name}", cwd=folder)
        return git("rev-parse", "HEAD", cwd=folder)

    return run


@pytest.fixture
def new_tree(git, commit):
    """Makes a worktree beside its repo, with some commits, pushed or not."""

    def run(repo, branch, commits=1, pushed=False):
        folder = repo.with_name(f"{repo.name}-{branch.replace('/', '-')}")
        git("worktree", "add", "--no-track", "-b", branch, str(folder), "main", cwd=repo)
        for number in range(commits):
            commit(folder, f"{branch.replace('/', '-')}-{number}.txt")
        if pushed:
            git("push", "--quiet", "origin", branch, cwd=folder)
        return folder

    return run


@pytest.fixture
def squash(home, git, github):
    """Merges a worktree's branch as GitHub's squash button does: one new commit, not its own."""

    def run(tree, number):
        branch = git("branch", "--show-current", cwd=tree)
        tip = git("rev-parse", "HEAD", cwd=tree)
        origin = git("remote", "get-url", "origin", cwd=tree)
        other = home / f"colleague-{number}"
        git("clone", "--quiet", origin, str(other), cwd=home)
        git("fetch", "--quiet", str(tree), tip, cwd=other)
        git("merge", "--squash", tip, cwd=other)
        git("commit", "-m", f"Squashed (#{number})", cwd=other)
        git("push", "--quiet", "origin", "main", cwd=other)
        github.add(number, branch, tip)
        return tip

    return run


def branches(git, place):
    return git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=place).split()


def on_github(git, repo):
    return branches(git, git("config", "remote.origin.url", cwd=repo))


def tidy_up(size=(80, 24)):
    here = Owner(size=size).choose("Something else", "Tidy up")
    assert here.text  # it only looks once it's drawn
    return here


def press(here, key):
    here.panel.press(key)
    return here


def flat(here):
    return " ".join(here.text.split())


def under(here, heading):
    """The rows below a heading, up to the next one."""
    lines = here.text.splitlines()
    start = next(at for at, line in enumerate(lines) if line.strip().startswith(heading)) + 1
    found = []
    for line in lines[start:]:
        if "[ ]" not in line and "[x]" not in line:
            break
        found.append(line)
    return "\n".join(found)
