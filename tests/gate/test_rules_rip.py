""""Let her rip": only the owner's own press turns it on, and it says exactly how far it goes."""

import pytest

from ae.rules import decisions, rip


def row(id, choice, *ends, **more):
    return {"id": id, "kind": decisions.RIPS, "state": "answered", "choices": [choice], "about": {"ends": list(ends)},
            "words": "", "replaces": None, "question": "", "answered": "2026-01-01", **more}


# What counts as on.


@pytest.mark.parametrize("made", [
    [], [row("a", "yes", state="open")], [row("a", "yes", state="withdrawn")], [row("a", "no")], [row("a", "yes", choices=[])],
    [row("a", "yes", kind="question")], [row("a", "yes", kind="permission")], [row("a", "yes", kind="switch", about={"repo": "x"})],
    [row("a", "yes"), row("b", "off", "a")], [row("b", "off", "a", answered="2020-01-01"), row("a", "yes")],
], ids=["never", "open", "withdrawn", "no", "nothing chosen", "a question", "a permission", "work", "off again", "the clock went back"])
def test_nothing_else_than_the_press_counts(made):
    assert decisions.ripping(made) is None


def test_the_last_press_counts():
    made = [row("a", "yes"), row("b", "off", "a"), row("c", "yes")]
    assert decisions.ripping(made)["id"] == "c"
    how = decisions.standing(made)
    assert (how["a"], how["c"]) == (decisions.REPLACED, decisions.COUNTS)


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


# What counts as refused, and why, for the owner.


@pytest.mark.parametrize("output, why", [
    ("touch: x: Operation not permitted", "touch: x: Operation not permitted"),
    (f"line one\nPermissionError: [Errno 1] x\n{rip.FAILED}", "PermissionError: [Errno 1] x"),
    (rip.NOT_HELD, "ae didn't run this, and it's the same the second time: nobody is asked."),
    ("You can't change that file.", "You can't change that file."), ("fatal: Authentication failed for 'x'", "fatal: Authentication failed for 'x'"),
    ("Permission to use Bash with command git push has been denied.", "Permission to use Bash with command git push has been denied."),
    (f"Permission denied {'x' * 900}", f"Permission denied {'x' * 900}"[:rip.LONGEST_WHY] + "…"),
])
def test_what_was_refused_says_why_in_a_line(output, why):
    assert rip.was_refused(output) and rip.why_refused(output) == why


@pytest.mark.parametrize("output", ["", "2 failed, 10 passed", f"expected 401, got 200\n{rip.FAILED}", rip.FAILED[5:]])
def test_what_just_failed_does_not_count(output):
    assert not rip.was_refused(output)


def test_tests_about_signing_in_that_fail_are_not_refused():
    for output in ("AssertionError: 'Authentication failed' != 'Wrong password'", "expected 'You are not logged in'", "PermissionError: made up"):
        assert rip.was_refused(output) and not rip.was_refused(output, tests=True)
    kept = "PermissionError: [Errno 1] Operation not permitted: '/x'\nFAILED test_login - Authentication failed"
    assert rip.was_refused(kept, tests=True) and rip.why_refused(kept) == kept.splitlines()[0]
    assert rip.was_refused(rip.NOT_BY_ITSELF, tests=True)


@pytest.mark.parametrize("no", [rip.NOT_HELD, rip.NOT_SURE, rip.NOT_THIS, rip.NOT_BY_ITSELF, rip.FAILED])
def test_each_no_says_what_to_do_and_that_nobody_is_asked(no):
    assert "nobody is asked" in no and "go on with the rest" in no and rip.was_refused(no) or no is rip.FAILED
