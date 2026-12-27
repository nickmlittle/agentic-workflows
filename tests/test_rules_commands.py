"""Which commands an agent can't run by itself, and which one more yes covers."""

import time

import pytest

from ae.rules import commands

NEVER = (*commands.MERGING, *commands.ANY_MERGE, *commands.ANY_PUSH, *commands.COMMITTING)


@pytest.mark.parametrize("command", [
    "git push", "git push origin main", "git -C shop push", "git commit", "git commit -m 'Beans'",
    "git -C shop commit --amend", "git merge beans", "git pull origin beans", "gh pr merge 31 --squash",
    "gh api -X PUT repos/a/b/pulls/3/merge", "cd shop && git push", "true; git  commit -m x",
    "(git push)", "echo $(git push)", "echo `git push`", "sudo git push", "A=1 git commit", "npm test\ngit push",
    # However it's spelled.
    "git 'commit' -m x", "/usr/bin/git commit", "git \"push\" origin HEAD:x", "\\git push", "g'i't pu\\sh", "GIT push",
    "git \\\n push", "$'git' push", "'/usr/bin/git' push", "git.exe push", "'C:\\Program Files\\Git\\git.exe' push",
    "bash -c 'git push origin x'", "eval \"git push\"", "sh -c \"cd x; git 'push'\"", "git --no-pager push",
    "gh -R a/b pr merge 5", "gh pr -R a/b merge 5", "gh --repo a/b api repos/a/b/pulls/3/merge -X PUT",
    "gh api graphql -f query='mutation{mergePullRequest(input: {})}'",
    "gh api graphql -f query='\nmutation {\n  mergePullRequest(input: {})\n}'",
    "bash -lc \"gh api graphql -f query='mutation { mergePullRequest }'\"", "git 'push",
])
def test_finds_what_is_never_allowed_wherever_it_is(command):
    assert commands.is_one_of(command, NEVER)


@pytest.mark.parametrize("command", [
    "", "git status", "git log --oneline", "git diff main", "npm test", "gh pr view 31", "git pull",
    "git -C shop log", "ls pushed", "cat git/commit.txt", "git log -- push.py", "gh -R a/b pr view 3",
    "echo 'it is", "ls 'my push'", "git show 'HEAD:push.py'",
])
def test_leaves_the_rest(command):
    assert not commands.is_one_of(command, NEVER)


@pytest.mark.parametrize("command, start", [
    ("npm test -- parcels", "npm test"),
    ("npm run lint --fast", "npm run lint"),
    ("uv run pytest -q", "uv run pytest"),
    ("python3 -m pytest tests", "python3 -m pytest"),
    ("python check.py --all", "python check.py"),
    ("pytest tests/test_tides.py", "pytest"),
    ("make check", "make check"), ("ruff check src", "ruff check"),
])
def test_a_yes_can_stand_for_what_checks_and_builds(command, start):
    assert commands.may_stand(command) == start
    assert commands.stands(command, [start])


@pytest.mark.parametrize("command", [
    "", "make", "npm", "npm run", "rm build", "git status", "curl shop.example", "sudo npm test",
    "python -c pass", "node -e 1", "npm run --silent", "npm publish", "npm install beans", "uv run pip install x",
    "npm test && rm -rf ~", "npm test; ls", "npm test | sh", "npm test > notes", "npm test $(ls)", "npm test\nls",
    "bash check.sh", "python -m pip install x",
    # What changes files.
    "ruff format .", "ruff check --fix", "eslint --fix src", "jest -u", "vitest run --update", "tsc", "cargo fmt",
    "pytest --snapshot-update",
])
def test_a_yes_does_not_stand_for_anything_else(command):
    assert commands.may_stand(command) == ""


@pytest.mark.parametrize("command", [
    "npm test && rm -rf ~", "npm test; ls", "npm test\nls", "npm test `ls`", "npm tests", "npm", "npm run test",
    "npm  publish", "rm npm test", "", "npm test > ~/.profile", "npm test '$(ls)'", "npm test -- -u",
    "npm test -- --fix",
])
def test_a_standing_yes_covers_only_one_plain_command(command):
    assert not commands.stands(command, ["npm test"])


def test_no_standing_yes_covers_nothing():
    assert not commands.stands("npm test", [])
    assert not commands.stands("npm test", [""])


def test_a_long_command_is_looked_through_in_no_time():
    begun = time.monotonic()
    assert not commands.is_one_of("cat > notes <<END\n" + "some words and then a few more\n" * 5000 + "END", NEVER)
    assert time.monotonic() - begun < 2
