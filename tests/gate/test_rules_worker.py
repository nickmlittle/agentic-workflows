"""What a worker may do, and what it has to report."""

import re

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


@pytest.mark.parametrize("role", worker.ROLES)
def test_is_told_to_read_only_what_it_needs_but_all_of_a_change_it_reviews(role):
    told = worker.told(role, False)
    assert "Search first, then read only the lines you need." in told
    assert "Don't print a whole large file or diff" in told and "names and sizes first" in told
    assert "Don't read again what you've seen and that hasn't changed." in told
    assert "every changed line of a change you review" in told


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


@pytest.mark.parametrize("count", [1, 3])
def test_a_design_that_is_there_is_not_called_unfinished_for_what_is_not_the_designers(count):
    """It's sent back while the designer is still there, so it's no failed try. Only the designer knows which of the two it is."""
    found, (wrong,) = worker.read("designer", drawn(count, finished=False, pick="A" if count > 1 else "", left=["index.html"]), count)
    assert not found and "`finished` as true" in wrong and "`left`" in wrong and "leave that one out of `designs`" in wrong
    fewer = drawn(count - 1, finished=False, left=["C has no empty state"])
    assert worker.read("designer", fewer, count) == ({**fewer}, ())


def test_a_designer_leaves_all_that_its_version_needs_as_the_lead_sees_only_what_the_last_one_left():
    told = worker.told("designer", False)
    assert "Those files are the whole job" in told and "not only what's new since the version before" in told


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


# 228: on Windows the owner was asked about each of these.
@pytest.mark.parametrize("command", [
    "sed -n 1,30p model.js", "sed -n '1,30p' model.js", "sed -n 7p model.js", 'grep -n -e "runs\\|today" model.js', 'sed -n "1,5p;9p" a.js src/b.js', "cat a.md | sed -n 1,30p",
    'grep -n "runs\\|today" model.js', "grep -n 'runs\\|to do' model.js src/a.js | head", 'git grep -n "runs\\|today"', 'git grep -n "a\\|b" -- src',
    'find docs -name "*.md"', "find . -maxdepth 2 -type f -iname 'read*.md'", "find src docs -type d", "find docs -mindepth 1 -name a.md", "find . -name '*test*'",
    'ls docs; cat a.md | head -20', "ls docs && wc -l a.md", 'grep -n "runs" model.js | head', 'git grep -n "star"',
    'sed -n 1,30p model.js && find docs -name "*.md" && grep -n "a\\|b" model.js',
])
def test_what_an_agent_reads_with_needs_no_yes(command):
    for role in (worker.BUILDER, worker.REVIEWER):
        assert worker.needs_no_yes(role, command), command


@pytest.mark.parametrize("command", [
    # It writes, or runs something.
    "sed -i 1,3p a", "sed -n -i 1,3p a", "sed -n 1,3p -i a", "sed -n 1,3p a -i", "sed -n 1,3p a --in-place", "sed -ni 1,3p a", "sed -n 1,3p -- a",
    "sed -n 'w b' a", "sed -n '1,3w b' a", "sed -n '1,3p;w b' a", "sed -n '1,3p\nw b' a", "sed -n 1e a", "sed -n '1e rm a' a", "sed -n 's/a/b/e' a",
    "sed -n -f a b", "sed -n 1,3p -e 'w b' a", "sed -n '1r .env' a", "sed 1,3p a", "sed -n", "sed -n a.js", "sed -n 1,3p a > b", "sed -n 1,3p @a",
    "find . -exec rm a", "find . -delete", "find docs -name '*.md' -delete", "find docs -name '*.md' -exec cat {} +", "find . -ok rm a", "find . -fprint a",
    "find . -fls a", "find . -name -delete", "find . -name '*' ", "find . -name '*e'", "find . -name '*.md' -print0", "find -L . -name a", "find . -name",
    "find . -maxdepth a", "find . -type f,d", "find . -name '*.md' docs", "find . -newer a", "find @a -name b", "find . -name @a", "find 'a b' -name c",
    "find . -name 'a b'", "find . -name *.md", "find '' -name a", "find",
    # Elsewhere.
    "sed -n 1,3p ../a", "sed -n 1,3p a/../../b", "sed -n 1,3p /etc/hosts", "sed -n 1,3p ~/a", "sed -n 1,3p C:/a", "find .. -name a", "find a/../.. -name b",
    "find / -name a", "find ~ -name a", "find C:/ -name a", "find . -name ../a", "cd docs && ls", "cd docs", 'grep -n "a\\|b" ../a',
    # All in a folder, also what's shut.
    'grep -rn "star" .', 'grep -rn "a\\|b" src', "grep -n --include=*.py star .", "grep -R a .", 'grep -n "--include=*.py" star .',
    # A backslash that isn't only a letter of what's looked for, and one that shells differ on.
    'echo "a\\" "; rm b #"', "grep a\\|sh b", "cat a \\| sh", 'grep "a\\" b', 'grep "a\\\\|b" c', 'grep "a\\"; rm b; "c" d', 'grep "a\\$|b" c', 'cat "a\\|b"', 'grep a "b\\|c"',
    'grep -e a "b\\|c"', 'cat "docs\\a.md"', "ls 1,3p", "cat a 1,3p", "sed -n 1,3p 4,5p", "sed -n a,3p b",
])
def test_what_looks_like_reading_and_is_more_does(command):
    for role in worker.ROLES:
        assert not worker.needs_no_yes(role, command), command


def test_a_file_that_stays_shut_is_asked_about_in_each_of_these_ways():
    def may_read(place):
        return not place.endswith(".env")

    for command in ("sed -n 1,3p .env", "sed -n 1,3p a deep/.env", 'grep -n "a\\|b" .env', 'grep -n "a\\|b" a deep/.env', 'git grep "a\\|b" -- .env',
                    "find .env", "find . -name .env", "ls; sed -n 1p .env", "cat a | sed -n 1p .env"):
        assert not worker.needs_no_yes("builder", command, may_read=may_read), command


def test_a_backslash_never_gets_to_a_command_of_the_owners():
    """`npm` is a script of `cmd` on Windows, which would take what's after the `|` for a command."""
    assert not worker.needs_no_yes("builder", 'npm test "a\\|b"', ("npm test",))


@pytest.mark.parametrize("file", ["C:\\Temp\\Me You\\ae-worker-x1\\design.html", "/tmp/ae-worker-x1/design.html"])
def test_a_file_that_ae_handed_over_is_read_by_its_whole_path(file):
    for command in (f'cat "{file}"', f"head -20 '{file}'", f'sed -n 1,30p "{file}"', f'grep -n "a\\|b" "{file}"', f'wc -l "{file}" && ls'):
        for role in (worker.BUILDER, worker.REVIEWER):
            assert worker.needs_no_yes(role, command, handed=(file,)), command
            assert not worker.needs_no_yes(role, command), command
            assert not worker.needs_no_yes(role, command, handed=(file,), may_read=lambda place: place != file), command
    beside = file[:-len("design.html")]
    for command in (f'cat "{beside}other.html"', f'cat "{beside}"', f'ls "{beside}"', f'sed -i 1p "{file}"', f'cat a > "{file}"', f'sh "{file}"',
                    f'git diff "{file}" a', f'find "{file}"', f'cat "{file}/../a"', f'"{file}"'):
        assert not worker.needs_no_yes("builder", command, handed=(file,)), command


def test_one_with_slashes_needs_no_quotes_on_windows():
    file = "C:\\Temp\\design.html"
    assert worker.needs_no_yes("builder", "cat C:/Temp/design.html", handed=(file, "C:/Temp/design.html"))
    assert not worker.needs_no_yes("builder", "cat C:\\Temp\\design.html", handed=(file, "C:/Temp/design.html"))  # bash drops them


@pytest.mark.parametrize("role", [worker.BUILDER, worker.REVIEWER])
def test_without_a_sandbox_it_is_told_what_goes_by_itself(role):
    told = worker.told(role, False, held=False)
    said = re.findall(r"`([^`]+)`", told.split(worker.UNHELD_STARTS)[1])
    goes = [one for one in said if " " in one and worker.needs_no_yes(role, one)]
    stops = [one for one in said if " " in one and not worker.needs_no_yes(role, one)]
    assert {"sed -n '1,30p' model.js", 'grep -n "runs\\|today" model.js', 'find docs -name "*.md"', 'git grep -n "star"'} <= set(goes)
    assert stops == ['grep -n "load(" model.js', 'grep -nE "runs|today" model.js', 'git grep -n "a.*b"', 'grep -C 3 "runs" model.js',
                     "git log --since=yesterday", "cd docs && ls", 'grep -rn "star" .']  # so nothing is named as fine that isn't
    assert "stops the owner" not in told and worker.IS_REFUSED in told
    assert worker.UNHELD_STARTS not in worker.told(role, False)


TESTS = "PYTHONPATH=src C:/Tools/py/python.exe -m pytest"


@pytest.mark.parametrize("begins", [
    "PYTHONPATH=src C:/Tools/py/python.exe", '$env:PYTHONPATH="src"; C:\\Tools\\py\\python.exe', '$env:PYTHONPATH="src"; & "C:\\Tools\\py\\python.exe"'])
def test_a_standing_yes_to_tests_by_a_python_somewhere_else(begins):
    for command in ("-m pytest", "-m pytest tests/test_till.py -q", "-m pytest tests 2>&1 | tail -20", "-m pytest tests; git status"):
        assert worker.needs_no_yes("builder", f"{begins} {command}", (TESTS,)), command
        assert worker.needs_no_yes("builder", f"{begins} {command}"), command  # a builder's tests go by themselves
        assert not worker.needs_no_yes("reviewer", f"{begins} {command}", (TESTS,))
    for command in ("-m pytest | sh", "-m pytest; rm a", "-m pytest > a", "-c pass", "x.py", "-m pip install x", "-m pytest ../x", "; -m pytest", "-m pytest && npm test",
                    '-m pytest "a b"', "-m pytest $(ls)", "-m pytest\nrm a", ""):
        assert not worker.needs_no_yes("builder", f"{begins} {command}", (TESTS, "npm test")), command


def test_what_only_looks_is_no_reason_for_a_variable_in_front():
    for command in ("PYTHONPATH=src git status", '$env:PYTHONPATH="src"; git status', "PYTHONPATH=src git commit -m x"):
        assert not worker.needs_no_yes("builder", command, (TESTS,))


def test_a_python_in_the_worktree_is_looked_at_each_time():
    command, yes = ".venv/Scripts/python.exe -m mypy src | tail -5", (".venv/Scripts/python.exe -m mypy (made from C:\\Python312)",)
    assert worker.needs_no_yes("builder", command, yes, made_from=lambda python: "C:\\Python312")
    assert not worker.needs_no_yes("builder", command, yes, made_from=lambda python: "C:\\Other")
    assert not worker.needs_no_yes("builder", command, yes)


def test_a_builder_without_a_sandbox_is_told_how_to_write_what_is_agreed():
    standing = (TESTS, "npm test", '".venv/a b/python" -m pytest (made from C:\\Python312)', "npm test")
    told = worker.told("builder", False, held=False, standing=standing)
    said = re.findall(r"`([^`]+)`", told.split(worker.AGREED)[1])
    assert said[:5] == [TESTS, '$env:PYTHONPATH="src"; & "C:/Tools/py/python.exe" -m pytest', "npm test",
                        '".venv/a b/python" -m pytest', '& ".venv/a b/python" -m pytest']
    for one in said[:3]:
        assert worker.needs_no_yes("builder", one, standing), one
    for role, more in (("builder", {"held": True, "standing": standing}), ("builder", {"held": False}), ("reviewer", {"held": False, "standing": standing})):
        assert worker.AGREED not in worker.told(role, False, **more)


def test_a_builder_without_a_sandbox_is_told_how_a_commit_goes_by_itself():
    told = worker.told("builder", False, held=False)
    said = [one for one in re.findall(r"`([^`]+)`", told) if one.startswith("git commit")]
    assert said and all(worker.needs_no_yes("builder", one) for one in said)
    assert "heredoc" in told and "`@'`" in told and "`C:/`" in told and "git commit -" not in worker.told("reviewer", False, held=False)


HERE = "git commit -m @'\nCount beans\n\nIt's `beans` for $5; & more | less\n'@"


@pytest.mark.parametrize("command", [HERE, HERE.replace("\n", "\r\n"), f"git add -A; {HERE}", f"{HERE}\ngit status", f"{HERE}; git log --oneline -1", f"{HERE} -q"])
def test_a_longer_message_between_powershells_own_quotes(command):
    assert worker.needs_no_yes("builder", command, powershell=True)
    assert not worker.needs_no_yes("builder", command)  # to bash it's something else
    assert not worker.needs_no_yes("reviewer", command, powershell=True)


@pytest.mark.parametrize("command", [
    f"{HERE}; rm a", f"{HERE}\nrm a", f"{HERE} | sh", f"{HERE}.Trim()", f"{HERE}+x", HERE.replace("'", '"'), "git commit -m @'x'@", "git commit -m @'\nx",
    "git commit -m @'\nx\n'@; rm a; echo @'\ny\n'@", "git commit -m @'\nx\n’@; rm a\n'@",  # which ends it too
    "git commit -m @'\nsay \" --template=/x \"\n'@", "git commit -m @'\nx\\\n'@",  # an older PowerShell hands these on as more than one word
    "cat @'\n.env\n'@", "echo -m @'\nx\n'@", "npm test -m @'\nx\n'@", "git commit @'\nx\n'@", "git commit -m x@'\nx\n'@", "git log -m @'\nx\n'@",
    "git commit -m @' x\ny\n'@",
    # It can end right away, with nothing in it.
    "git commit -m @'\n'@; rm a\n'@", "git commit -m @'\n'@; rm a\n'@ -m \"it' #\"", "git commit -m @'\n'@\nrm a\n'@",
])
def test_what_is_more_than_such_a_message_is_asked_about(command):
    assert not worker.needs_no_yes("builder", command, ("npm test",), powershell=True)


@pytest.mark.parametrize("command", [
    'git log -1 --format="%h %s"', "git log --format='%h | %an; %s' -5", "git log --pretty=format:'%h (%ar)' main..HEAD", "git show --format=%H HEAD", "git log --pretty=oneline",
    'git show --stat --format="" HEAD', 'git log -3 --format="%C(auto)%h%d %s" | head',
])
def test_what_git_shows_of_commits_needs_no_yes(command):
    for role in worker.ROLES:
        assert worker.needs_no_yes(role, command), command


@pytest.mark.parametrize("command", [
    # `%G?` has git start what it checks signatures with, and a name alone can stand for a format that has it.
    'git log --format="%G?"', "git log --format=%GS", 'git log --format="%h %+GK"', 'git log --format="%-G?"', 'git log --format="% GS"', "git log --pretty=mine", 'git log --format="mine"',
    'git log --format="$(rm a)"', 'git log --format="`rm a`"', 'git log --format="$HOME"', 'git log --format="%h\\"', "git log --format=\"%h\"x", "git log --format=%h > a",
    'git log --format="%h" --output=a', 'git log --format="%h"; rm a', 'git log --format="%h\nrm a"', "git log --format=\"it's\"", "git log --format='say \"%h\"'",
    'git diff --format="%h"', 'git for-each-ref --format="%(refname)"', 'git branch --format="%h"', "git log --format=%h;%s", 'cat --format="a b"', 'sort --format="a b" x', 'git log --form="%G?"',
])
def test_what_else_a_format_could_do_is_asked_about(command):
    for role in worker.ROLES:
        assert not worker.needs_no_yes(role, command), command


def test_a_standing_yes_counts_for_a_builder():
    assert worker.needs_no_yes("builder", "npm run lint -- --silent", ("npm run lint",))
    assert worker.needs_no_yes("builder", 'npm run lint 2>&1 | tail -20; echo "exit=$?"', ("npm run lint",))
    assert not worker.needs_no_yes("builder", "npm run lint")
    assert not worker.needs_no_yes("reviewer", "npm run lint", ("npm run lint",))


def test_a_builders_tests_and_the_agreed_checks_go_by_themselves():
    assert worker.needs_no_yes("builder", "npm test") and worker.needs_no_yes("builder", "uv run pytest tests/test_till.py -q")
    assert not worker.needs_no_yes("reviewer", "npm test")
    checks = "make check && node tools/look.js"
    assert worker.needs_no_yes("builder", checks, agreed=checks)
    assert not worker.needs_no_yes("builder", f"{checks} && rm a", agreed=checks)
    assert not worker.needs_no_yes("reviewer", checks, agreed=checks)
    assert checks in worker.told("builder", True, held=False, agreed=checks)


@pytest.mark.parametrize("role", worker.ROLES)
def test_all_who_can_run_something_are_told_that_no_command_is_a_question(role):
    told = worker.told(role, True)
    assert ("No command is ever a question" in told) == (role != worker.DESIGNER)
    assert ("once all that you could do is done" in told) == (role == worker.BUILDER)


def test_a_builder_is_finished_once_it_did_all_it_could():
    assert worker.form(worker.BUILDER)["properties"]["finished"]["description"] == worker.FINISHED_ALL_THE_SAME
    assert worker.form(worker.REVIEWER)["properties"].keys() == worker.REPORTS[worker.REVIEWER].keys()


READ = {"found": False, "summary": "It didn't happen here."}
NO_QUESTION = {"ask": "", "choices": [], "pick": ""}


def test_a_readers_report_has_one_shape_and_what_it_does_not_say_is_unsaid():
    assert worker.read("reader", READ) == ({**READ, "items": [], "question": NO_QUESTION, "sensitive": "unsaid", "changes_screen": "unsaid"}, ())
    whole = {"found": True, "summary": "A dry hinge.", "items": ["No oil"], "sensitive": "yes", "changes_screen": "no",
             "question": {"ask": "Which gate?", "choices": ["Front", "Back"], "pick": "Back"}}
    assert worker.read("reader", whole) == (whole, ())


@pytest.mark.parametrize("given, wrong", [
    ({"summary": "Hm."}, "found is missing"),
    ({**READ, "summary": " "}, "summary is empty"),
    ({**READ, "sensitive": "maybe"}, "sensitive should be one of"),
    ({**READ, "question": "When?"}, "question should be an object"),
    ({**READ, "question": {"ask": "When?", "choices": ["Now"], "pick": "Later"}}, "pick"),
    ({**READ, "question": {"ask": "", "choices": ["Now"], "pick": "Now"}}, "ask"),
])
def test_a_readers_report_that_is_not_that_is_sent_back(given, wrong):
    found, said = worker.read("reader", given)
    assert not found and any(wrong in one for one in said)


def test_a_reader_changes_nothing():
    assert worker.never("reader") == worker.never("designer")
    told = worker.told("reader", False)
    assert "Change nothing" in told and "commit" in told


@pytest.mark.parametrize("role", ["builder", "reviewer"])
def test_back_end_work_of_a_feature_has_to_say_whether_it_needs_a_screen(role):
    asked = worker.form(role, back_end=True)
    assert asked["properties"]["needs_screen"]["type"] == "boolean" and "needs_screen" in asked["required"]
    assert "needs_screen" not in worker.form(role)["properties"]
    assert "needs_screen" not in worker.form(role, fix=True)["properties"]
    given = {"summary": "A way to send it again is needed.", "unchecked": [], "finished": True, "findings": []}
    found, wrong = worker.read(role, given, back_end=True)
    assert not found and any("needs_screen is missing" in one for one in wrong)
    found, wrong = worker.read(role, {**given, "needs_screen": True}, back_end=True)
    assert not wrong and found["needs_screen"] is True
