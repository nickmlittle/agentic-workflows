"""What a lead runs as it is, with the owner's sign-in."""

import pytest

from ae.rules import rip


# What runs as it is, with the owner's sign-in: what only looks, and nothing that could be more than that.


@pytest.mark.parametrize("command", [
    "gh run list", "gh run list --branch main --limit 5", "gh run list --limit 5 2>&1 | head -20", "gh pr view 102 --json state,title",
    "gh pr checks 102", "gh pr diff 102 --name-only", "gh run view 123 --log-failed | tail -n 40", "gh issue list --state open",
    "ae ticket list", "ae ticket show 203",
])
def test_what_only_looks_and_needs_the_sign_in_runs_as_it_is(command):
    assert rip.as_it_is(command) == command


@pytest.mark.parametrize("command", ["git fetch", "git fetch origin", "git fetch --tags origin main", "git fetch -q origin 14-the-gate"])
def test_git_fetches_without_running_anything_of_the_projects(command):
    assert rip.as_it_is(command) == command.replace("git ", f"git -c core.hooksPath={rip.NOWHERE} ", 1)


@pytest.mark.parametrize("command", [
    "gh pr merge 1", "gh pr create --fill", "gh pr close 1", "gh api repos/a/b", "gh run rerun 1", "gh run cancel 1", "gh run download 1",
    "gh pr view 1 --web", "gh pr view 1 -w", "gh auth token", "gh auth status --show-token", "gh run list --jq env", "gh pr list -q env",
    "gh pr list --template x", "gh run list; rm -rf ~", "gh run list && rm x", "gh run list | sh", "gh run list | tee x", "gh run list > x",
    "gh run list $(rm x)", "gh run list `rm x`", "gh run list\nrm x", "gh run list | head -20 | sh", "gh run list & rm x", "GH_TOKEN=x gh run list",
    "gh run list --limit '5'", "gh secret list", "gh extension install x", "ghx run list", "./gh run list", "gh repo delete a/b",
    "git fetch --upload-pack=x origin", "git fetch origin +a:b", "git fetch origin a:b", "git fetch ext::sh", "git fetch ../other",
    "git fetch ssh://x/y", "git -c x=y fetch", "git push", "git pull", "git fetch --prune", "ae list", "gh pr diff 102", "gh pr diff 102 --color never", "git fetch other", "git fetch -f", "git fetch --multiple origin x",
    "ae ticket edit 1", "ae send lead x", "ae ticket show 1 --x", "ae app", "ae", "", "echo hi", "gh run list ", "gh\trun list",
])
def test_nothing_else_does(command):
    assert not rip.as_it_is(command)
