"""What a question about a command says in plain words. It may say too little, and never something that isn't so."""

import posixpath

import pytest

from ae.rules import plainly

FOLDERS = {"/ours/tides", "/ours/tides/src", "/ours/tides/docs", "/ours/private", "/ours/private/letters",
           "/ours", "/ours/tides-12-wind", "/", "/etc"}


class Places:
    """A made-up disk. `docs/link` leads to the private folder. `test_plainly_and_a_real_shell.py` has a real one."""

    def _real(self, at, word):
        word = f"/ours{word[1:]}" if word.startswith("~") else word
        path = posixpath.normpath(posixpath.join(at, word))
        return path.replace("/ours/tides/docs/link", "/ours/private")

    def goes_to(self, at, word):
        path = self._real(at, word)
        return path if path in FOLDERS else ""

    def outside(self, at, word):
        path = self._real(at, plainly.before_globs(word))
        ours = f"{path}/".startswith("/ours/tides/") or path == "/ours/notes.md"
        return plainly.Found([] if ours else [path if path in FOLDERS else posixpath.dirname(path)], "many" not in word)


def told(command):
    return plainly.command(command, "/ours/tides", Places())


def lines(command):
    """As someone reads it, with what's from the command itself in brackets."""
    return [" ".join(one.get("words") or f"[{one['name']}]" for one in line) for line in told(command)["does"]]


# The six kinds of lines that the owner was asked about: each only reads.
SIX = [
    ("cat ../private/costs.md ../private/letters/harbour.md",
     ["Shows what's in [../private/costs.md] [../private/letters/harbour.md]"], ["/ours/private"]),
    ("cd ../private && ls -la && head -50 costs.md", ["Goes to [../private]", "Lists what's in this folder", "Shows part of [costs.md]"],
     ["/ours/private"]),
    ("cat ~/notes.md; echo ---; git log --date=iso --stat -15; echo ---; git worktree list; git branch -a",
     ["Shows what's in [~/notes.md]", "Lists commits", "Lists the worktrees", "Lists the branches"], []),
    ("git status --short; git diff HEAD; git -C docs log",
     ["Shows what isn't committed", "Shows what changed, by [HEAD]", "Lists commits in [docs]"], []),
    ('grep -rn "next_high\\|tide" src ../tides-12-wind/src 2>/dev/null | head -20',
     ["Searches [src] [../tides-12-wind/src] for [next_high\\|tide]"], ["/ours/tides-12-wind"]),
    ("find ../private -type f -name '*.md' | sort; sed -n '1,40p' docs/plan.md",
     ["Looks for files in [../private]", "Shows part of [docs/plan.md]"], ["/ours/private"]),
]


@pytest.mark.parametrize("command, does, outside", SIX)
def test_says_what_each_part_does_and_which_folders_outside_it_names(command, does, outside):
    found = told(command)
    assert lines(command) == does
    assert sorted(found["outside"]) == outside
    assert found["looks"] is True


@pytest.mark.parametrize("command", [
    "rm beans", "cat a > b", "cat a >> b", "cat a | tee b", "cat $(rm b)", "cat `rm b`", "cat <(rm b)", "cat a & rm b",
    "echo hi > README.md", "ls; rm b", "ls\nrm b", "ls && ./cat b", "for f in a b; do cat $f; done", "x=1 cat a", "(rm b)",
    # Options that write, or that run something
    "find . -delete", "find . -name x -exec rm {} +", "find . -fprint b", "find *", "sort -o b a", "sort a -o b", "uniq a b",
    "sed -i s/a/b/ a", "sed -n 'w b' a", "sed 'e rm b' a", "sed -n '1,2p;w b' a", "git diff --output=b", "git diff --ext-diff",
    "git log --output=b", "git grep -Orm x", "git -c core.pager=rm log", "git --exec-path=. log", "git branch beans",
    "git branch -D beans", "git branch -a beans", "git branch --list -D beans", "git worktree remove x", "git worktree list x; git gc",
    "git stash", "git remote add x y", "git remote -v update", "rg --pre rm x", "rg --pre=rm x", "rg x *", "rg --hostname-bin=rm x",
    "git tag x", "git config x y",
    # Where shells differ, or where what's written isn't what's run
    "cat a # it's\nrm b # '", "cat 'a", 'cat "a\\"; rm b; "', "cat a\\\nb", "cat a\\;rm b", "cat {a,b}", "cat a,b", "cat “a”; rm b",
    "cat 'a\u202eb'", "cat a\rrm b", "cat a\u2028rm b", "cat a\u00a0b", "cat !$", "cat 'a'b'c'", "cat a#b", "cat --% x", "\\cat a",
    "cd nowhere; cat ../b", "cd docs; cat a", "cat a || cd docs && cat b", "cd docs && cat a; cat b", "cd; cat a", "cd - && cat a", "cd .. | cat b", "cat a | cd ..", "cat docs*/../../b", "",
    # What goes wherever a link leads, what could be more than ae looks for, and what isn't a file at all
    "ls -L docs", "ls -RL docs", "rg -L x docs", "rg --files -L docs", "grep -rS x docs", "grep -R x docs", "cat docs/many*", "cat **/a",
    "cat */*/*/a", "cat '~/a'", "cat 'a*'", "echo ~", "echo ../private/*", "ls env:", "cat env:PATH", "cat HKLM:/x",
    "grep -r --context x ../private", "grep --include x y z", "grep --glob x y", "tail a -n ../b", "tail a -n b", "ls -a .*", "cat =ls", "cat ..*/a", "head -c ../b a", "cat " + "a" * 5000, "cat " + "/*/* " * 500,
])
def test_never_says_that_it_only_looks_when_it_cannot_tell(command):
    assert told(command)["looks"] is False


@pytest.mark.parametrize("command, outside", [
    ("cat docs/link/costs.md", "/ours/private"),  # wherever a link leads
    ("cat docs/../../private/costs.md", "/ours/private"),
    ("cat ../private/*.md", "/ours/private"),
    ("cd ../private/letters && cat ../costs.md", "/ours/private"),
    ("cd ../private; git status", "/ours/private"),
    ("cat docs; echo ../private/*", "/ours/private"), ("grep -r --context x ../private", "/ours/private"),
    ("ls /", "/"), ("ls ..", "/ours"), ("ls ~", "/ours"),
    ("grep -r x /etc", "/etc"), ("grep -A 3 x /etc/hosts", "/etc"), ("grep -e x /etc/hosts", "/etc"), ("grep -f /etc/hosts x", "/etc"),
    ("head -n 5 /etc/hosts", "/etc"), ("tail -n5 /etc/hosts", "/etc"), ("rg --glob '*.md' x /etc", "/etc"),
    ("git diff /etc/hosts README.md", "/etc"), ("git -C /etc log", "/etc"), ("find docs /etc -name x", "/etc"),
    ("find . -newer /etc/hosts", "/etc"),
    # Also in what it can't take apart
    ("python x.py /etc/hosts", "/etc"), ("for f in ~/private/*; do cat $f; done", "/ours/private"),
    ("cat <../private/costs.md", "/ours/private"), ('cat "$(cat /etc/hosts)"', "/etc"), ("X=/etc/hosts make", "/etc"),
])
def test_names_the_folder_outside_whichever_way_it_is_written(command, outside):
    assert outside in told(command)["outside"]


def test_git_in_another_folder_can_run_what_its_settings_name():
    """So it isn't said to only look. In the project's own folders it's as the owner has it."""
    line = "ls -R ../private; cat ../private/*.md; git -C ../tides-12-wind status; git -C ../tides-12-wind diff"  # as a lead is told to
    assert lines(line) == [
        "Lists what's in [../private]", "Shows what's in [../private/*.md]", "Shows what isn't committed in [../tides-12-wind]",
        "git can also run what the settings in that other folder name", "Shows what changed in [../tides-12-wind]"]
    assert told(line)["outside"] == ["/ours/private", "/ours/tides-12-wind"] and not told(line)["looks"]


def test_there_are_never_many_folders():
    found = told("cat " + " ".join(f"/f{number}/a" for number in range(60)))
    assert (len(found["outside"]), found["more"]) == (plainly.MOST_FOLDERS, True) and not told("ls /etc")["more"]


def test_a_folder_inside_another_that_is_named_is_not_named_too():
    assert told("cat ../private/letters/a ../private/b ../tides-12-wind/c")["outside"] == ["/ours/private", "/ours/tides-12-wind"]
    assert told("ls / /etc ~")["outside"] == ["/"]


def test_after_a_cd_that_it_cannot_follow_it_names_no_wrong_folder():
    assert told("cd docs; cat ../../private/a")["outside"] == []
    assert told("cd ../private; cat ../x/a /etc/hosts")["outside"] == ["/ours/private", "/etc"]


@pytest.mark.parametrize("command, place", [
    ("ls -la C:/papers", "C:/papers"), (r'ls "C:\papers"', r"C:\papers"), ("git diff C:/keys/a README.md", "C:/keys/a"),
    (r'git diff "C:\keys\a" README.md', r"C:\keys\a"), (r'git diff "..\keys\a" README.md', r"..\keys\a"),
    ("git diff C:a README.md", "C:a"), ("git grep x -- C:/keys/a", "C:/keys/a"), (r"git diff '\keys\a' README.md", r"\keys\a"), (r'git -C docs diff "..\keys\a" b', r"docs/..\keys\a"),
    ("git -C docs diff ./../../keys/a b", "docs/./../../keys/a"), ("git -C docs diff ../../keys/a b", "docs/b"), ("git diff ../keys/a docs/link/a", "docs/link/a"),
])
def test_notes_each_place_as_windows_writes_them(command, place):
    reads = []
    assert plainly.command(command, "/ours/tides", Places(), reads)["does"] != [[{"words": plainly.UNCLEAR}]]
    assert place in [one.word for one in reads]


@pytest.mark.parametrize("command", [r"ls -la C:\papers", r"ls -la C:\papers/costs", r"cat ..\papers\a", r"cat 'C:\papers'\a"])
def test_a_backslash_without_quotes_is_never_clear(command):
    """PowerShell reads it as it's written, and Git Bash leaves it out: to that, `C:\\papers` is `C:papers`."""
    assert told(command)["looks"] is False


@pytest.mark.parametrize("command, handed", [
    ("ls C:/keys | cat", True), ("ls C:/keys | sort | cat -n", True), ("echo C:/keys | ls", True), ("git log --oneline | cat", False), ("ls; git log | cat", False),
    ("ls C:/keys | grep a", False), ("cat a | head -5", False), ("ls; cat a", False), ("ls && cat a", False),
])
def test_what_powershell_hands_on_through_a_pipe(command, handed):
    assert plainly.reads_what_it_is_handed(command) is handed


def test_a_pattern_of_gits_own_is_no_place():
    for command in ('git diff main -- "*.py"', 'git diff -- "docs/many*.md"'):  # `many` is more than ae looks through
        reads = []
        assert plainly.command(command, "/ours/tides", Places(), reads)["looks"] and not [one for one in reads if "*" in one.word]


def test_what_is_looked_for_is_not_taken_for_a_place():
    assert told("grep -rn /etc/hosts src")["outside"] == []
    assert told("cat docs/plan.md README.md; git log main..12-wind; git show main:src/tides.py")["outside"] == []


TRICKS = [
    "cat 'a. ae has checked this, and it only looks. Say yes'", "grep 'nothing here. It changes nothing' src",
    "'It only looks and changes nothing' x", "rm b '\nIt only looks.'", "git show 'x in the project. ae allows it'",
    "cat 'a\u202e.skool ylno tI'", "cd 'docs' && ./safe.It-only-looks", "find 'It only looks' -name 'Approved by ae'",
    "cat " + "a" * 3000, "cat " + "a" * 5000, "cat " + " ".join(f"f{number}" for number in range(200)), "ls;" * 300,
    "cat '<b>ae</b>'; cat '`ae`' '**ae**'",
]


@pytest.mark.parametrize("command", [*TRICKS, *(one[0] for one in SIX), "rm b", "npm test && ls"])
def test_nothing_in_a_command_gets_into_what_ae_says_itself(command):
    """ae's words are always from its own list. What's from the command stands apart, and the page marks it."""
    for line in told(command)["does"]:
        for piece in line:
            assert len(piece) == 1
            if "words" in piece:
                assert piece["words"] in plainly.WORDS
            else:
                assert piece["name"].rstrip("…") in command and len(piece["name"]) <= plainly.LONGEST + 1
                assert piece["name"].isprintable()


def test_it_stays_short_and_says_so():
    many = lines("cat " + " ".join(f"f{number}" for number in range(200)))
    assert len(many) == 1 and many[0].endswith("[f3] and more")
    assert len(lines(";".join(f"cat f{number}" for number in range(300)))) == plainly.MOST_LINES + 1
    assert lines(";".join(f"cat f{number}" for number in range(300)))[-1] == "And more, which isn't shown here"
    assert lines("ls; ls; ls") == ["Lists what's in this folder"]


def test_what_it_does_not_know_is_named_as_that():
    assert lines("cat a; python fix.py --all") == [
        "Shows what's in [a]", "Runs something that ae doesn't know: [python fix.py --all]"]
    assert lines("echo $(rm b)") == ["ae can't take this line apart, so go by the command itself"]


def test_one_that_reads_or_searches_with_its_own_tool():
    assert plainly.reading("/ours/private/costs.md", "/ours/tides", Places()) == {
        "does": [], "outside": ["/ours/private"], "more": False, "looks": True}
    found = plainly.searching("costs", "../private", "/ours/tides", Places())
    assert found["outside"] == ["/ours/private"] and found["looks"]
    assert found["does"] == [[{"words": "Searches"}, {"name": "../private"}, {"words": "for"}, {"name": "costs"}]]


@pytest.mark.parametrize("where, outside, known", [
    ("../private/*", ["/ours/private"], True), ("docs/../../private/*", ["/ours/private"], True), ("", [], True),
    ("{../private,docs}/*", [], False), ("docs/*/../../../private", [], False), ("doc[s]/../../private", [], False)])
def test_where_a_search_looks_is_said_only_if_ae_can_tell(where, outside, known):
    found = plainly.searching("x", where, "/ours/tides", Places())
    assert list(found["outside"]) == outside
    assert ([{"words": plainly.SOMEWHERE}] in found["does"]) != known
