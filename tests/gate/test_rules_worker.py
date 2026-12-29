"""What a worker may do, and what it has to report."""

import pytest

from ae.rules import commands, designs, worker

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
        {"summary": "Beans count once.", "finished": True, "unchecked": ["Peas"], "seen": "", "left": [], "answers": []}, ())
    assert worker.read("reviewer", {"summary": "Fine", "unchecked": [], "findings": [FINDING, {**FINDING, "more": 1}]}) == (
        {"summary": "Fine", "unchecked": [], "together": [], "seen": "", "findings": [FINDING, FINDING]}, ())
    without = {key: FINDING[key] for key in ("weight", "place", "text")}
    assert worker.read("reviewer", {"summary": "Fine", "unchecked": [], "findings": [without]})[0]["findings"] == [{**without, "fix": ""}]


def drawn(count=3, change=lambda one: None, **more):
    designs = [{"name": f"{key}: By aisle", "line": "In the order of the shop.", "good": "Quick.", "bad": "Long.", "look": ["Tick one."]}
               for key in "ABC"[:count]]
    change(designs)
    return {"summary": "Drawn.", "finished": True, "designs": designs, "pick": "A", "why": "I'd take the first.", "unchecked": [], **more}


@pytest.mark.parametrize("given, count, wrong", [
    (drawn(), 3, ""), (drawn(1, pick=""), 1, ""),
    (drawn(finished=False, designs=[], pick="", why=""), 3, ""),  # it says what's in the way instead
    (drawn(1), 3, "designs has 1, and 3 were asked for"), (drawn(), 1, "designs has 3, and 1 was asked for"),
    (drawn(pick=""), 3, "pick is missing: say which of them you'd take"), (drawn(why=""), 3, "why is empty"),
    (drawn(1, pick="C"), 1, "the pick isn't one of these designs."),
    (drawn(change=lambda all: all[1].update(name="x" * 81)), 3, "what B has as `name` is one line of up to 80 letters."),
    (drawn(change=lambda all: all[1].update(good="Two\nlines")), 3, "what B has as `good` is one line of up to 300 letters."),
    (drawn(change=lambda all: all[2].update(look=[])), 3, "give one to 5 things to look at first in C."),
])
def test_what_a_designer_hands_over_is_whole_or_it_hears_what_is_missing(given, count, wrong):
    found, said = worker.read("designer", given, count)
    assert said == ((wrong,) if wrong else ()) and bool(found) is not bool(wrong)


def test_the_file_and_the_letter_of_a_design_are_up_to_ae():
    made = drawn(change=lambda all: all[2].update(file="../../x.html", key="A", name="Clear"))["designs"]
    kept = designs.of_report(made, "docs/drawings/7-list")
    assert [(one["key"], one["name"], one["file"]) for one in kept] == [
        ("A", "By aisle", "docs/drawings/7-list/v1a.html"), ("B", "By aisle", "docs/drawings/7-list/v1b.html"),
        ("C", "Clear", "docs/drawings/7-list/v1c.html")]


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


def test_only_a_builder_that_is_told_to_merges_and_only_into_its_own_branch():
    def refused(command, *given):
        return commands.is_one_of(command, worker.never(*given))

    for command in ("git merge main", "git merge --no-edit 1a2b3c", "git -c a.b=c merge main"):
        assert refused(command, "builder") and refused(command, "reviewer") and refused(command, "reviewer", True)
        assert not refused(command, "builder", True)
    for command in ("gh pr merge 3", "gh -R a/b pr merge 3", "git pull origin main", "git push", "ae ticket status 1 done"):
        assert refused(command, "builder", True), command
    assert "`git merge`" in worker.told("builder", False, True) and "`git merge`" not in worker.told("builder", False)
    assert not worker.needs_no_yes("builder", "git merge main")  # without a sandbox it's asked about


@pytest.mark.parametrize("role", worker.ROLES)
def test_a_no_stands_but_for_the_plain_command_that_it_names(role):
    told = worker.told(role, False)
    assert "Don't look for a way around it, but if ae's answer says to run a plain command by itself, do that, once." in told


def test_a_builder_that_merges_is_told_to_run_that_by_itself():
    assert "Run it by itself, with nothing before or after it" in worker.told("builder", False, True)


# Without a sandbox

@pytest.mark.parametrize("command", [
    "git status", "git diff main..HEAD", "git log --oneline -5", "git show HEAD~1", "git diff main...task/one -- src/till.py",
    "cat till.py", "ls src", "grep -n beans till.py", "head -20 src/till.py", "pwd", "git ls-files", "git show HEAD~1:src/till.py", "git log --oneline -3 && git status --short; echo \"exit=$?\"", "ls -la", "git branch --show-current", "git diff main..HEAD 2>&1 | head -50", "cat a 2>/dev/null; cat b 2>/dev/null",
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
    # What a shell reads in another way than it looks.
    "echo hi #'\ntouch x\n#'", 'echo "a”; New-Item x; echo “b"', "echo ‘a’", "cat a,.env", "cat a,~/.ssh/id", "ls env:",
    "echo hi\rrm a", "echo hi\u2028rm a", "echo hi\x00", "cat a > echo", "cat a 2>/dev/nullx", "cat a 2>b", "cat a >/dev/null/../x", "cat < a", "echo a >> pwd",
    "echo a\n2>&1 touch x", "cat till.py\n2>/dev/null touch x", "echo 'a'#'\nNew-Item x\n#'", "echo {}#'\nNew-Item x\n#'",
    "echo --% '\nNew-Item x\n#'", "echo @'\n' \"\n'@; New-Item x; #\"", "echo a'b'", "2>/dev/null cat x", "2>&1", "echo 'a''b'", "echo 'say \"hi\"'",
    "git diff C:/a C:/b", "git show HEAD:../x", "git diff /etc/hosts a",
])
def test_what_could_do_more_than_look_does(command):
    for role in worker.ROLES:
        assert not worker.needs_no_yes(role, command)


@pytest.mark.parametrize("command", [
    "git add till.py", "git add -A", "git add .", 'git commit -m "Count beans; once & for all"', 'git commit -m "Fix #12; it\'s ok"', "git commit -am x",
    "git add till.py && git commit -m 'It works'", 'git add a.py && git commit -q -m "One\n\nTwo; three" && git log --oneline -2',
])
def test_only_a_builder_commits_without_a_yes(command):
    assert worker.needs_no_yes("builder", command)
    assert not worker.needs_no_yes("reviewer", command)


@pytest.mark.parametrize("command", [
    'git commit -m "$(rm a)"', 'git commit -m "`rm a`"', "git commit -m x > a", "git commit -m x; rm a", "git commit -m x | sh",
    "git -c core.hooksPath=x commit -m x", "git commit -m x && rm a", "git commit -m 'x", 'git commit -m "$HOME"', "git add ../x",
    "git commit -F /etc/hosts", "git commit --template=/etc/hosts", "git commit -m x &", "git commit -m 'a'#'\nNew-Item x\n#'", "git commit -m x\nrm a",
])
def test_a_commit_with_more_to_it_needs_one(command):
    assert not worker.needs_no_yes("builder", command)


@pytest.mark.parametrize("name, value, is_one", [
    ("GITHUB_TOKEN", "x", True), ("AWS_SECRET_ACCESS_KEY", "x", True), ("AWS_ACCESS_KEY_ID", "x", True),
    ("PGPASSWORD", "x", True), ("MYSQL_PWD", "x", True), ("SSHPASS", "x", True), ("DB_PASS", "x", True), ("COMPASS", "x", False), ("OPENAI_APIKEY", "x", True),
    ("NPM_CONFIG__AUTH", "x", True), ("PWD", "/a", False), ("OLDPWD", "/a", False), ("GIT_AUTHOR_NAME", "x", False),
    ("npm_token", "x", True), ("DB_PASSWORD", "x", True), ("TOKEN", "x", True), ("GITHUB_PAT", "x", True),
    ("DATABASE_URL", "postgres://shop:made-up@db/shop", True), ("DATABASE_URL", "postgres://db:5432/shop", False),
    ("HTTPS_PROXY", "http://me:made-up@proxy:8080", False), ("PATH", "/bin", False), ("KEYBOARD", "x", False),
    ("PATTERN", "x", False), ("GIT_CONFIG_KEY_0", "gc.auto", False),
])
def test_knows_a_key_by_its_name_or_a_password_in_it(name, value, is_one):
    assert worker.is_a_key(name, value) == is_one


@pytest.mark.parametrize("name", ["HTTPS_PROXY", "http_proxy", "ALL_PROXY", "npm_config_https_proxy"])
def test_the_owners_proxy_is_only_for_work_with_the_network(name):
    """One on this laptop would be a way out."""
    assert worker.is_kept_back(name, "http://127.0.0.1:3128", network=False)
    assert not worker.is_kept_back(name, "http://127.0.0.1:3128", network=True)


@pytest.mark.parametrize("network", [False, True])
def test_a_key_is_kept_back_with_the_network_too(network):
    assert worker.is_kept_back("SHOP_TOKEN", "x", network) and not worker.is_kept_back("PATH", "/bin", network)
    assert not worker.is_kept_back("GIT_CONFIG_KEY_0", "x", network)  # git counts these, so they're replaced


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
