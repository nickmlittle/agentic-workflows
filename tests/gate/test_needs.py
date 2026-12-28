"""What a pull request has to pass, by what it changes (`scripts/checks/needs.py`)."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "checks" / "needs.py"
needed = runpy.run_path(str(SCRIPT))["needed"]
BOTH, INSTALLING = ["checks", "windows"], ["checks", "windows", "install"]


@pytest.mark.parametrize("names, jobs, tests", [
    (["README.md", "docs/a/b.html"], BOTH, "no"),
    (["README.md", "src/ae/errors.py"], BOTH, "yes"),
    (["src/ae/skill/ae-lead/SKILL.md"], BOTH, "yes"),  # agents follow it, and tests go by it
    (["src/ae/docs/a.py"], BOTH, "yes"),
    (["something.new"], BOTH, "yes"),
    ([".github/workflows/checks.yml"], BOTH, "yes"),
    (["install.ps1", "README.md"], INSTALLING, "yes"),
    (["pyproject.toml"], INSTALLING, "yes"),
])
def test_only_documents_go_without_tests_and_only_installing_needs_more(names, jobs, tests):
    told = needed(names)
    assert (json.loads(told["needed"]), told["tests"]) == (jobs, tests)


@pytest.mark.parametrize("name, may_be", [("pyproject.toml", "yes"), (".github/workflows/checks.yml", "yes"), ("a.py", "no")])
def test_says_whether_the_change_may_be_why_getting_ready_fails(name, may_be):
    assert needed([name])["getting_ready"] == may_be


# With a repo of its own, as GitHub makes it: main, with the pull request merged into it.


@pytest.fixture
def pull_request(repo, git, tmp_path):
    """Changes files on a branch, merges it as GitHub does, and says what the script told."""

    def make(files, main_too=None):
        git("switch", "-c", "change", cwd=repo)
        for name, text in files.items():
            path = repo / name
            if text is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        git("add", "-A", cwd=repo)
        git("commit", "--allow-empty", "-m", "Change", cwd=repo)
        git("switch", "main", cwd=repo)
        if main_too:
            (repo / main_too).write_text("Someone else's\n", encoding="utf-8")
            git("add", "-A", cwd=repo)
            git("commit", "-m", "Main moved on", cwd=repo)
        git("merge", "--no-ff", "-m", "Merge", "change", cwd=repo)
        return run(repo)

    def run(folder, *args):
        output = tmp_path / "output"
        output.write_text("", encoding="utf-8")
        env = {**os.environ, "GITHUB_OUTPUT": str(output)}
        env.pop("GITHUB_STEP_SUMMARY", None)
        done = subprocess.run(
            [sys.executable, str(SCRIPT), *args], cwd=folder, env=env, capture_output=True, encoding="utf-8"
        )
        told = dict(line.split("=", 1) for line in output.read_text(encoding="utf-8").splitlines())
        return done, told

    make.run = run
    return make


def test_it_goes_by_what_the_pull_request_adds_and_not_by_what_main_changed_meanwhile(pull_request):
    _, told = pull_request({"README.md": "Hello\n"}, main_too="something.new")
    assert told["tests"] == "no"


def test_a_file_that_moved_counts_where_it_was_too(pull_request, repo, git):
    (repo / "install.sh").write_text("x = 1\n" * 50, encoding="utf-8")
    git("add", "-A", cwd=repo)
    git("commit", "-m", "Before", cwd=repo)
    _, told = pull_request({"install.sh": None, "docs/install.sh": "x = 1\n" * 50})
    assert told["tests"] == "yes" and "install" in told["needed"]


def test_on_main_it_goes_by_all_that_came_since(pull_request, repo, git):
    before = git("rev-parse", "HEAD", cwd=repo)
    pull_request({"README.md": "Hello\n"}, main_too="something.new")
    done, told = pull_request.run(repo, before)
    assert not done.returncode and told["tests"] == "yes"


def test_it_fails_and_says_nothing_if_nothing_changed(pull_request):
    done, told = pull_request({})
    assert done.returncode and told == {} and "Can't tell what changed" in done.stderr


def test_it_fails_and_says_nothing_without_the_merge_that_github_makes(pull_request, repo):
    for given in ([], ["0" * 40]):
        done, told = pull_request.run(repo, *given)
        assert done.returncode and told == {} and "Can't tell what changed" in done.stderr
