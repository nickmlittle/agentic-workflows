"""What a pull request has to pass, by what it changes.

    python scripts/checks/needs.py [main]

With a main branch, such as `origin/main`, it looks at what was committed here since. Without,
at the merge that GitHub made to try the pull request: what that adds to main. It prints each file with what it needs and why. On GitHub it also tells the workflow,
and `ready.py` goes by that. If it can't tell what changed it fails, and then nothing can merge.

A file goes by the first rule here that names it. What no rule names needs everything, and
`tests/test_needs.py` fails until it has one. Then the changed lines are read for words that
differ between systems. That's meant to find too much rather than too little. In Python only what
runs is read, not comments and the like: see `reading.py`.
"""

import json
import os
import re
import subprocess
import sys
from fnmatch import fnmatchcase

from reading import marks_of, what_runs

# The jobs in checks.yml. `checks` is always needed. `everything` is everything.yml, with the tests
# that `checks` and `windows` leave out. None is on a Mac: the owner's own stands in for GitHub's.
WINDOWS, INSTALL, EVERYTHING = "windows", "install", "everything"
JOBS = ("checks", WINDOWS, INSTALL, EVERYTHING)
DOCUMENT = "a document"
NO_RULE = "no rule names it"

# (files, what they need besides `checks`, why). `*` also matches folders inside folders.
RULES = [
    (("docs/*", "README.md", "CONTRIBUTING.md", "PRODUCT.md"), (), DOCUMENT),
    ((".github/*", "scripts/checks/*"), (EVERYTHING,), "decides what is checked"),
    (
        ("install.sh", "install.ps1", "bin/ae", "pyproject.toml", ".gitignore"),
        (WINDOWS, INSTALL), "installing, or what gets installed",
    ),
    (("scripts/try_sessions.py",), (WINDOWS, INSTALL), "tried where ae is installed"),
    (
        ("src/ae/process.py", "tests/test_process.py", "tests/test_session_programs.py"),
        (WINDOWS,), "starting and stopping programs",
    ),
    # Stages, decisions and permissions. A test holds them to plain code, with nothing from outside.
    (("src/ae/rules/*",), (), "the new engine's rules"),
    # Of the new engine, these go by their words. What they do outside is in the files after them.
    (
        (
            "src/ae/sessions/__init__.py", "src/ae/sessions/claude.py", "src/ae/sessions/codex.py",
            "src/ae/service/known.py", "src/ae/service/store.py",
        ),
        (), "the new engine",
    ),
    (("src/ae/sessions/*",), (WINDOWS,), "runs programs"),
    (("src/ae/service/*",), (WINDOWS,), "files, locks and the local web server"),
    (("src/ae/files.py", "src/ae/tickets/files.py"), (WINDOWS,), "files and locks"),
    (("src/ae/clock.py",), (WINDOWS,), "time"),
    (("src/ae/cli.py",), (WINDOWS,), "how ae starts, and text encoding"),
    (("src/ae/owner.py", "src/ae/settings.py"), (WINDOWS,), "the terminal, and the environment"),
    # Some of the rules that keep work from being lost are only tested with the old Tidy up, some
    # of those on what agents may do with how Claude Code is opened in a terminal, and some of
    # those on what the owner has to agree to with the old Setup.
    (
        (
            "src/ae/worktrees.py", "src/ae/commands/worktrees.py", "src/ae/tools/*",
            "src/ae/projects.py",
        ),
        (EVERYTHING,), "the terminal ae's tests guard it too",
    ),
    (
        (
            "src/ae/__init__.py", "src/ae/briefing.py", "src/ae/commands/__init__.py",
            "src/ae/commands/tickets.py", "src/ae/errors.py", "src/ae/modules.py",
            "src/ae/plain.py", "src/ae/skill/*", "src/ae/tickets/__init__.py",
            "src/ae/tickets/github.py", "scripts/privacy_check.py",
        ),
        (), "meant to last",
    ),
    (
        (
            "src/ae/agents.py", "src/ae/break_pages.py", "src/ae/checks.py",
            "src/ae/commands/agents.py", "src/ae/commands/menu.py", "src/ae/commands/setup.py",
            "src/ae/commands/terminals.py", "src/ae/hook.py", "src/ae/lead_break.py",
            "src/ae/lead_dev.py", "src/ae/overview.py", "src/ae/pages.py", "src/ae/panel.py",
            "src/ae/screen.py", "src/ae/setup.py", "src/ae/setup_pages.py", "src/ae/status.py",
            "src/ae/terminals/*", "src/ae/tidy_lead.py", "src/ae/tidy_pages.py",
            "src/ae/vscode_extension/*", "src/ae/window.py", "scripts/a_terminal.py",
            "scripts/panel_in_a_terminal.py", "scripts/setup_in_a_terminal.py",
            "scripts/try_vscode.py", "tests/standin_vscode.js",
        ),
        (EVERYTHING,), "the terminal ae",
    ),
    # A test file has marks of its own: see `by_its_marks`.
    (("tests/conftest.py", "tests/own_home.py", "tests/contracts.py"), (WINDOWS,), "every test"),
    (("tests/standins.py",), (EVERYTHING,), "mostly the terminal ae's tests"),
    (
        ("tests/standin_sessions.py", "tests/session_contract.py", "tests/fake_github.py"),
        (), "for tests",
    ),
]

# In the changed lines of code. `(?<!a)b` is a b, but not after an a, and `b(?!c)` not before a c.
WORDS = [
    (WINDOWS, "programs", r"subprocess|popen|process\.|spawn|taskkill|\bkill|terminate|shlex"
     r"|setsid|getpgid|setpgid|start_new_session|[\"']git[\"']|\b_?git\("
     r"|_program\b|\bProgram\(|_command\(|\bcommand \+?="),
    # Not "thread/start" and threadId: Codex calls a conversation that.
    (WINDOWS, "shutting down", r"signal|\b(?-i:SIG[A-Z]+)\b|atexit|KeyboardInterrupt|shutdown"
     r"|threading|(?<![\"'])thread(?!Id)|asyncio|_loop\b|call_soon|\.wait(?:_for)?\(|\bnotify"),
    (
        WINDOWS, "files and locks",
        # Not `with self._lock:`, which is for threads. Making one is found as threading.
        r"\bos\.|(?<![bc])(?!(?<=self\._)lock\b)lock"
        # Not `open()`: a file has a name.
        r"|open\((?!\))|\.close\(|shutil|tempfile|(?:read|write)_(?:text|bytes)|unlink|rmtree|mkdir"
        r"|rename|symlink|readlink|\.resolve\(|as_posix|newline|worktree"
        r"|sqlite|\b(?-i:BEGIN|COMMIT|ROLLBACK|PRAGMA)\b"
        r"|\.exists\(|is_(?:file|dir)\(|iterdir|glob\(|touch\(|is_absolute|relative_to|samefile"
        r"|\.replace\([^,]*\)"  # with one, a path's
        r"|Path\(|\bstr\([\w.]*(?:path|folder)\)",  # Windows writes them in another way
    ),
    (WINDOWS, "file permissions", r"chmod|umask|\bstat\b|\.stat\(|\bS_I|getuid|icacls"),
    (WINDOWS, "the environment", r"environ|env\(|\benv\b|expanduser|\.home\(|USERPROFILE"),
    # Not `\n` before a letter: only a capital N names a character.
    (WINDOWS, "text encoding", r"encod|decod|\bcoding|locale|\\r|unicode|utf|ascii|codec"
     r"|\\(?-i:[uUxN])[0-9a-f{]|[^\x00-\x7f]"),
    (WINDOWS, "time", r"\btime\b|sleep|\bdate\.|datetime|perf_counter|timezone|zoneinfo|strftime|monotonic|\btz"),
    # Not a link to another site, nor Codex's "mcpServer/...", serverName and serverRequest.
    (WINDOWS, "networking", r"socket|http(?!s?://[a-z])|(?<!mcp)server(?!Name|Request)|serve_|\.bind\(|urllib"
     r"|localhost|127\.0\.0\.1|\bports?\b"),
    (WINDOWS, "the system", r"platform|win32|windows|darwin|macos|posix|linux|os\.name|msvcrt|ctypes|winreg"
     r"|fcntl|termios|\bpty\b|isatty|import (?:pwd|grp|resource)\b"),
]
WORDS = [(job, about, re.compile(words, re.IGNORECASE)) for job, about, words in WORDS]


def rule_for(name):
    """What the file needs and why, or None if no rule names it."""
    for patterns, needs, why in RULES:
        if any(fnmatchcase(name, pattern) for pattern in patterns):
            return needs, why
    return None


def is_a_test_file(name):
    return bool(re.fullmatch(r"tests/test_\w+\.py", name))


def by_its_marks(marks):
    """What a test needs and why, by where it runs."""
    if re.search(r"\bmark\.old\b", marks):
        return (EVERYTHING,), "tests of the terminal ae"
    if re.search(r"\bmark\.git\b", marks):
        return (EVERYTHING,), "tests with real git, which only that runs on Windows"
    skips, slow = re.search(r"\bmark\.skipif\b", marks), re.search(r"\bmark\.slow\b", marks)
    if skips and slow:  # only that runs the slow ones on Linux
        return (EVERYTHING,), "tests that Linux leaves out, and maybe Windows too"
    if skips or slow:
        return (WINDOWS,), "tests that Linux leaves out"
    return (), "tests"


def look(name, *versions):
    """What one changed file needs, and why.

    `versions` has it before and after, or one of them if it's new or gone: all its text, and the
    numbers of the lines that changed.
    """
    lines, marks = [], set()
    for text, numbers in versions:
        read = text.split("\n")
        try:
            if name.endswith(".py"):
                read = what_runs(text)
            if is_a_test_file(name):
                # An `import` has no marks, and what it's for has words.
                marks |= marks_of(text, [
                    number for number in numbers if not re.match(r"\s*(import |from |$)", read[number - 1])
                ])
        except (SyntaxError, ValueError):
            marks.add(text)
        lines += [read[number - 1] for number in numbers]
    rule = rule_for(name)
    if rule:
        found = [rule]
    elif is_a_test_file(name):
        found = sorted({by_its_marks(some) for some in marks}) or [((), "tests")]
    else:
        found = [((EVERYTHING,), NO_RULE)]
    needs, whys = {job for jobs, _ in found for job in jobs}, [why for _, why in found]
    # What agents read is tested, but its words say nothing of how ae itself works.
    in_code = DOCUMENT not in whys and not fnmatchcase(name, "src/ae/skill/*.md")
    if in_code and EVERYTHING not in needs:
        for job, about, words in WORDS:
            if job not in needs and any(words.search(line) for line in lines):
                needs.add(job)
                whys.append(about)
    return needs, ", ".join(whys)


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True)
    if done.returncode:
        raise SystemExit("Can't tell what changed: " + done.stderr.decode("utf-8", "replace"))
    return done.stdout.decode("utf-8", "replace")


def merged():
    """Main as it was, and with the pull request in it."""
    parents = git("rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
    if len(parents) != 2:
        raise SystemExit("Can't tell what changed: this isn't the merge that GitHub makes.")
    return parents[0], "HEAD"


def changes(before, after):
    """Each changed file, with its versions as `look` wants them. A renamed one is two files."""
    plain = ("--no-renames", "--no-ext-diff", "--no-textconv")
    names = git("diff", *plain, "--name-only", "-z", before, after).split("\0")
    for name in filter(None, names):
        here = f":(literal,top){name}"
        diff = git("diff", *plain, "--text", "-U0", before, after, "--", here)
        parts = re.findall(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", diff, re.M)
        versions = []
        for commit, at in ((before, 0), (after, 2)):
            if git("ls-tree", "--name-only", "-z", commit, "--", here):
                numbers = [
                    number for part in parts
                    for number in range(int(part[at]), int(part[at]) + int(part[at + 1] or 1))
                ]
                versions.append((git("show", f"{commit}:{name}"), numbers))
        yield name, versions


def main(args):
    before, after = (git("merge-base", args[0], "HEAD").strip(), "HEAD") if args else merged()
    looked = [(name, *look(name, *versions)) for name, versions in changes(before, after)]
    if not looked:
        raise SystemExit("Can't tell what changed: there's no difference with main.")
    needs = {"checks"}.union(*(some for _, some, _ in looked))
    if EVERYTHING in needs:
        needs.add(WINDOWS)  # `everything` leaves out what that runs
        needs.discard(INSTALL)  # it's part of it
    documents = all(why == DOCUMENT for _, _, why in looked)
    told = {
        "needed": json.dumps([job for job in JOBS if job in needs]),
        "tests": "no" if documents else "yes",
        # If getting ready fails, that may be this change and not GitHub.
        "getting_ready": "yes" if any(
            name.startswith(".github/") or name == "pyproject.toml" for name, _, _ in looked
        ) else "no",
    }
    said = ["Needed: " + ", ".join(job for job in JOBS if job in needs), ""]
    if documents:
        said += ["Only documents, so just the privacy check.", ""]
    said += ["| File | Needs besides Checks | Why |", "| --- | --- | --- |"]
    said += [
        f"| `{name}` | {', '.join(job for job in JOBS if job in some) or 'nothing'} | {why} |"
        for name, some, why in looked
    ]
    print("\n".join(said))
    for variable, text in (
        ("GITHUB_OUTPUT", "\n".join(f"{name}={value}" for name, value in told.items())),
        ("GITHUB_STEP_SUMMARY", "\n".join(["### What this change needs", "", *said])),
    ):
        if os.environ.get(variable):
            with open(os.environ[variable], "a", encoding="utf-8") as file:
                file.write(text + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
