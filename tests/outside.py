"""What's outside of ae, for its engine: git for real, and stand-ins for the checks and GitHub.

`origin` is a real repo in a folder. `GitHub` answers `gh` in its place, and merges in there.
"""

import json
import subprocess
from types import SimpleNamespace

import pytest

from ae import process
from ae.service import checks


class Killed(BaseException):
    """ae is gone from one moment to the next."""


@pytest.fixture
def commit(git):
    def run(folder, name, text="x\n"):
        (folder / name).write_text(text, encoding="utf-8")
        git("add", "-f", name, cwd=folder)
        git("commit", "-m", f"Change {name}", cwd=folder)
        return git("rev-parse", "HEAD", cwd=folder)

    return run


class Programs(list):
    """Every program that ae ran by `process.run`. It can be killed before or after one, or something
    can happen just before one."""

    def __init__(self):
        self.kill, self.before = None, {}

    def said(self, *words):
        return [one for one in self if all(word in one for word in words)]


@pytest.fixture
def programs(monkeypatch):
    calls, really_run = Programs(), process._execute

    def execute(args, *rest, **more):
        calls.append(args)
        for word in [word for word in calls.before if word in args]:
            calls.before.pop(word)()
        if calls.kill == ("before", len(calls)):
            raise Killed
        done = (calls.github.run(args[1:], rest[1]) if args[0] == "gh" else really_run(args, *rest, **more))
        if calls.kill == ("after", len(calls)):
            raise Killed
        return done

    calls.github = None
    monkeypatch.setattr(process, "_execute", execute)
    return calls


@pytest.fixture
def ran(monkeypatch):
    """The checks, and what they come to. `does` is what they do meanwhile."""
    now = SimpleNamespace(commands=[], why="", does=lambda folder: None, networks=[], caches=[])

    def run(command, folder, cache, network=False, stop=None, **more):
        now.commands.append((command, folder))
        now.networks.append(network)
        now.caches.append(sorted(path.name for path in cache.iterdir()) if cache.exists() else [])
        cache.mkdir(exist_ok=True)
        (cache / f"of {len(now.commands)}").touch()
        now.does(folder)
        return checks.Ran(1 if now.why else 0, "what it said", 1.0, now.why)

    monkeypatch.setattr(checks, "run", run)
    return now


class GitHub:
    """Pull requests of one repo. It merges for real, by squashing, in the folder that is `origin`."""

    def __init__(self, folder, git):
        self.folder, self.git = folder, git
        self.pulls, self.rollup, self.state = {}, [], "CLEAN"
        self.name = "/".join(folder.as_posix().removesuffix(".git").split("/")[-2:])
        self.asked, self.merges, self.down, self.loses = [], 0, "", ""
        self.main = []  # the checks of main's last commits, from the last on: see `on_main`
        self.main_has_more = False  # than it gives at once
        self.each_look = []  # what happens as ae looks at a pull request, one each time

    def tip(self, branch):
        return self.git("rev-parse", branch, cwd=self.folder)

    def run(self, args, text):
        self.asked.append((args, text))
        what = " ".join(args[:2])
        if self.down == what:
            return subprocess.CompletedProcess("gh", 1, "", "no network\n")
        given = dict(zip(args, args[1:]))
        answer = getattr(self, "_" + what.replace(" ", "_"))(args, given, text)
        if self.loses == what:  # it did it, but nobody hears
            self.loses = ""
            return subprocess.CompletedProcess("gh", 1, "", "timed out\n")
        if isinstance(answer, str):
            return subprocess.CompletedProcess("gh", 1, "", answer)
        return subprocess.CompletedProcess("gh", 0, json.dumps(answer), "")

    def _repo_view(self, args, given, text):
        return {"nameWithOwner": self.name, "url": f"https://github.example/{self.name}"}

    def _api_graphql(self, args, given, text):
        nodes = [{"statusCheckRollup": {"contexts": {"pageInfo": {"hasNextPage": self.main_has_more}, "nodes": one}}} for one in self.main]
        return {"data": {"repository": {"ref": {"target": {"history": {"nodes": nodes}}}}}}

    def _pr_create(self, args, given, text):
        if any(one["state"] == "OPEN" for one in self.pulls.values()):
            return "a pull request for that branch already exists"
        number = len(self.pulls) + 1
        self.pulls[number] = {
            "number": number, "state": "OPEN", "branch": given["--head"], "baseRefName": given["--base"],
            "isCrossRepository": False, "mergeCommit": None, "isDraft": False, "reviewDecision": "",
            "title": given["--title"], "text": text, "at": None,
        }
        return {}

    def _told(self, one):
        head = one["at"] or self.tip(one["branch"])
        return {**one, "headRefOid": head, "mergeStateStatus": self.state, "statusCheckRollup": self.rollup}

    def _pr_list(self, args, given, text):
        return [self._told(one) for one in self.pulls.values() if one["branch"] == given["--head"]]

    def _pr_view(self, args, given, text):
        if self.each_look:
            self.each_look.pop(0)()
        return self._told(self.pulls[int(args[2])])

    def _pr_merge(self, args, given, text):
        assert "--squash" in args and "--admin" not in args and "--auto" not in args
        one = self.pulls[int(args[2])]
        head, base = self.tip(one["branch"]), one["baseRefName"]
        if one["state"] != "OPEN":
            return "it was merged already"
        if given["--match-head-commit"] != head:
            return "Head branch was modified. Review and try the merge again."
        both = self.git("merge-tree", "--write-tree", base, head, cwd=self.folder)
        new = self.git("commit-tree", both, "-p", base, "-m", given["--subject"], "-m", text, cwd=self.folder)
        self.git("update-ref", f"refs/heads/{base}", new, cwd=self.folder)
        one.update(state="MERGED", mergeCommit={"oid": new}, at=head, address=given["--author-email"])
        self.merges += 1
        return {}


def on_main(conclusion, file="checks.yml", name="Tests"):
    """One check on a commit of main. Without a conclusion it isn't over."""
    return {"__typename": "CheckRun", "name": name, "status": "COMPLETED" if conclusion else "IN_PROGRESS", "conclusion": conclusion,
            "startedAt": "2026-01-01T10:00:00Z", "completedAt": "2026-01-01T10:05:00Z" if conclusion else None,
            "checkSuite": {"workflowRun": {"workflow": {"name": file.split(".")[0], "resourcePath": f"/a/b/actions/workflows/{file}"}}}}


@pytest.fixture
def github(origin, repo, git, programs, monkeypatch):
    git("config", "remote.origin.url", origin.as_posix(), cwd=repo)
    programs.github = GitHub(origin, git)
    return programs.github


@pytest.fixture
def colleague(home, origin, git):
    """Another clone, for what others push."""
    path = home / "colleague"
    git("clone", str(origin), str(path), cwd=home)
    return path
