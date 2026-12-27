"""What a worker may do, and what it has to report."""

import pytest

from ae.rules import commands, worker

FINDING = {"weight": "must fix", "place": "till.py:3", "text": "It counts twice", "fix": "Count once"}


@pytest.mark.parametrize("role", worker.ROLES)
@pytest.mark.parametrize("command", [
    "git push", "git -C ../shop push origin HEAD", "cd .. && git push --force", "git send-pack origin", "git merge main",
    "gh pr merge 3", "gh pr create --fill", "gh api repos/a/b/pulls/3/merge", "ae ticket status 3 done", "ae send lead hi",
    "ae ticket comment 3 hi",
])
def test_no_worker_pushes_merges_or_changes_a_ticket(role, command):
    assert commands.is_one_of(command, worker.NEVER[role])


@pytest.mark.parametrize("command", ["git commit -m x", "git add .", "git restore a.py", "git switch -", "rm -r build"])
def test_only_a_builder_changes_things(command):
    assert not commands.is_one_of(command, worker.NEVER["builder"])
    if command.startswith("git"):
        assert commands.is_one_of(command, worker.NEVER["reviewer"])


@pytest.mark.parametrize("role", worker.ROLES)
def test_is_told_whether_there_is_network(role):
    assert "no network" in worker.told(role, False) and "no network" not in worker.told(role, True)
    assert "{" not in worker.told(role, False)


def test_a_whole_report_is_read():
    assert worker.read("builder", {"summary": " Beans count once. ", "finished": True, "unchecked": ["Peas"]}) == (
        {"summary": "Beans count once.", "finished": True, "unchecked": ["Peas"], "left": [], "answers": []}, ())
    assert worker.read("reviewer", {"summary": "Fine", "unchecked": [], "findings": [FINDING, {**FINDING, "more": 1}]}) == (
        {"summary": "Fine", "unchecked": [], "findings": [FINDING, FINDING]}, ())
    without = {key: FINDING[key] for key in ("weight", "place", "text")}
    assert worker.read("reviewer", {"summary": "Fine", "unchecked": [], "findings": [without]})[0]["findings"] == [{**without, "fix": ""}]


@pytest.mark.parametrize("role, given, wrong", [
    ("builder", {}, ("summary is missing", "finished is missing", "unchecked is missing")),
    ("builder", None, ("the report should be an object",)),
    ("builder", {"summary": " ", "finished": True, "unchecked": []}, ("summary is empty",)),
    ("builder", {"summary": "x", "finished": "yes", "unchecked": []}, ("finished should be a boolean",)),
    ("builder", {"summary": "x", "finished": True, "unchecked": [], "left": "tests"}, ("left should be an array",)),
    ("builder", {"summary": "x" * 10_001, "finished": True, "unchecked": []}, ("summary is longer than 10,000 letters",)),
    ("builder", {"summary": "x", "finished": True, "unchecked": [], "answers": [{"finding": "1", "state": "done", "came": ""}]},
     ("state of answers 1 should be one of: fixed, left",)),
    ("reviewer", {"summary": "No problems", "findings": []}, ("unchecked is missing",)),
    ("reviewer", {"summary": "x", "unchecked": [], "findings": [FINDING, {"weight": "bad", "place": 3}]},
     ("weight of findings 2 should be one of: must fix, should fix, note", "place of findings 2 should be a string",
      "text of findings 2 is missing")),
])
def test_one_that_cannot_be_read_says_what_is_wrong(role, given, wrong):
    assert worker.read(role, given) == ({}, wrong)


# Without a sandbox

@pytest.mark.parametrize("command", [
    "git status", "git diff main..HEAD", "git log --oneline -5", "git show HEAD~1", "git diff main...task/one -- src/till.py",
    "cat till.py", "ls src", "grep -n beans till.py", "head -20 src/till.py", "pwd", "git ls-files", "git show HEAD~1:src/till.py", "git log --oneline -3 && git status --short; echo \"exit=$?\"", "ls -la", "git branch --show-current", "git diff main..HEAD 2>&1 | head -50",
    'grep -n "two words" till.py', "git status\ngit diff", "Get-Content till.py",
])
def test_what_only_looks_needs_no_yes(command):
    for role in worker.ROLES:
        assert worker.needs_no_yes(role, command)


@pytest.mark.parametrize("command", [
    "git diff --output=x", "git diff --output x", "git log --ext-diff", "git show --textconv HEAD", "git grep -Oless x",
    "git grep --open-files-in-pager=sh x", "git -c core.pager=x log", "git config x.y z", "git branch new", "rg --pre sh x",
    "cat /etc/hosts", "cat ../shop/x", "cat a/../../x", "cat C:/secret", "ls ~", "cat ~/.ssh/id", "cat a > b", "cat a | sh", "git grep x\nsh a", "echo x > a", "echo $(rm a)", "grep -r SECRET .", "ls -la & rm a", "(rm a)", "git status && rm a",
    "cat a; rm a", "cat $(rm a)", "cat `rm a`", "cat $HOME", "find . -delete", "git log\nrm a", "git branch", "tail -f x", "./cat a", "",
    "git diff --no-index /etc/hosts a", "git diff --o=x", "git log --outpu=x", "sort -o a b", "git blame --contents=/etc/hosts a",
    "git diff C:/a C:/b", "git show HEAD:../x", "git diff /etc/hosts a",
])
def test_what_could_do_more_than_look_does(command):
    for role in worker.ROLES:
        assert not worker.needs_no_yes(role, command)


@pytest.mark.parametrize("command", [
    "git add till.py", "git add -A", "git add .", 'git commit -m "Count beans; once & for all"', "git commit -am x",
    "git add till.py && git commit -m 'It works'", 'git add a.py && git commit -q -m "One\n\nTwo; three" && git log --oneline -2',
])
def test_only_a_builder_commits_without_a_yes(command):
    assert worker.needs_no_yes("builder", command)
    assert not worker.needs_no_yes("reviewer", command)


@pytest.mark.parametrize("command", [
    'git commit -m "$(rm a)"', 'git commit -m "`rm a`"', "git commit -m x > a", "git commit -m x; rm a", "git commit -m x | sh",
    "git -c core.hooksPath=x commit -m x", "git commit -m x && rm a", "git commit -m 'x", 'git commit -m "$HOME"', "git add ../x",
    "git commit -F /etc/hosts", "git commit --template=/etc/hosts", "git commit -m x &", "git commit -m x\nrm a",
])
def test_a_commit_with_more_to_it_needs_one(command):
    assert not worker.needs_no_yes("builder", command)


def test_what_cannot_be_read_is_asked_about():
    def may_read(place):
        return not place.endswith(".env")

    for command in ("cat .env", 'cat ".env"', "head -5 deep/.env", "git diff -- .env", "ls; cat .env"):
        assert not worker.needs_no_yes("builder", command, may_read=may_read)
    assert worker.needs_no_yes("builder", "cat till.py", may_read=may_read)


def test_a_standing_yes_counts_for_a_builder():
    assert worker.needs_no_yes("builder", "npm test -- --silent", ("npm test",))
    assert worker.needs_no_yes("builder", 'npm test 2>&1 | tail -20; echo "exit=$?"', ("npm test",))
    assert not worker.needs_no_yes("builder", "npm test")
    assert not worker.needs_no_yes("reviewer", "npm test", ("npm test",))
