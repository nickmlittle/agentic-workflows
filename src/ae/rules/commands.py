"""Commands: which ones an agent can't run by itself, and which one more yes covers."""

from __future__ import annotations

import re
import shlex
from fnmatch import fnmatchcase
from typing import Callable, Iterable, Iterator, NamedTuple, Sequence

# As Claude Code's rules write them: `*` stands for anything.
MERGING = (
    "gh pr merge *",
    "gh api *pulls/*/merge",
    "gh api *pulls/*/merge *",
    "gh api */merges",
    "gh api */merges *",
    "gh api *mergePullRequest*",
    "gh api *PullRequestAutoMerge*",
)
# Options can come before the command too, as in `git -C folder push`. `-*` can also stand for
# another command and what it's given, as in `git -C folder commit -m "Mend push"`. Asking once
# too often does no harm, but refusing does. So a refusal looks for the name of the remote too.
ANY_MERGE = ("gh pr -* merge *", "git merge *", "git -* merge *", "git pull * *", "git -* pull * *")
ANY_PUSH = ("git push *", "git -* push", "git -* push *")
COMMITTING = ("git commit *", "git -* commit", "git -* commit *")

# What else git has that changes files or what was committed.
CHANGING = (
    *(f"git {does} *" for does in (
        "add am apply checkout cherry-pick clean mv rebase reset restore revert rm switch update-ref send-pack"
    ).split()),
    "git commit-tree *", "git subtree *", "git stash", "git stash -*",
    *(f"git stash {does} *" for does in "push save pop apply drop clear".split()),
    *(f"git worktree {does} *" for does in "add move remove prune".split()),
    *(f"git branch {does} *" for does in "-d -m -f --delete --move --force".split()),
    "git -c alias.*", "git -* alias.*", "git -*config-env=alias.*",  # a name of its own for any of these
    # What `gh api` sends with these isn't a question.
    *(f"gh api *{sends}{how}*" for sends in ("-X ", "-X", "--method ", "--method=") for how in ("P", "D")),
    "gh api *pulls/*/merge*", "gh api */git/refs* -*", "gh api graphql *mutation*",
)

# Where one command ends and another begins.
BETWEEN = re.compile(r"&&|\|\||[;|&\n(){}`]")
# What looks for the words it's given.
SEARCHES = ("rg", "grep", "egrep", "fgrep", ("git", "grep"), ("git", "log"), ("git", "show"), ("git", "diff"))
GOES_ON = re.compile(r"\\\r?\n")  # a line that isn't over
QUOTES = re.compile(r"\$?['\"]")
PROGRAM = re.compile(r"\.(exe|cmd|bat|ps1)$")
# How many words say what these do, and which of the options before those take another word.
GIVEN = {
    "git": (1, ("-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--attr-source")),
    "gh": (2, ("-r", "--repo", "--hostname")),
    "ae": (2, ()),
}
# Nothing that a shell does more with than pass it on.
PLAIN = re.compile(r"[\w@%+=:,./ -]+")
# A yes can stand for what only checks. What isn't known here is asked about each time, which does no
# harm. Some of these are a program, for others it's the word after it that says that it checks.
CHECKERS = frozenset("pytest mypy pyright jest vitest eslint".split())
CHECKING = {
    "ruff": ("check",), "cargo": ("test", "check", "clippy"), "go": ("test", "vet"), "dotnet": ("test",),
    "swift": ("test",), "deno": ("test", "check", "lint"),
}
SCRIPTS = frozenset("npm pnpm yarn bun".split())  # `npm test`, or a name of the project's own after `run`
TARGETS = frozenset("make just rake gradle mvn".split())  # each further word is one more thing to do
TESTS = frozenset("pytest jest vitest test tests unit".split())  # of those that check, the ones that run tests
LANGUAGES = frozenset("python python3 py node".split())
CHECKS = frozenset("test tests check checks lint typecheck types unit".split())  # as a project calls them
RUNS_ANOTHER = (("uv", "run"), ("poetry", "run"), ("python", "-m"), ("python3", "-m"), ("py", "-m"))
# What can come after it and changes nothing.
HARMLESS = frozenset((
    "-- -q -v -vv -x -s -k -m -n --all --bail --exitfirst --failed-first --ff --last-failed --lf --quiet --run "
    "--silent --verbose --workspace"
).split())

# What may stand before such a command: `PYTHONPATH` with folders of the project, and a Python by its path. bash and
# PowerShell each write it in their own way, and what's right in one of them runs nothing in the other. Any other
# variable is asked about, as some decide which programs or files are loaded.
PYTHON = r"[/\\]python(?:\d+(?:\.\d+)*)?(?:\.exe)?"
FOLDER = r"[\w.][\w.-]*(?:/[\w.-]+)*/?"
IN_FRONT = re.compile(rf"""
    (?:
        PYTHONPATH=(?:(?P<bare>{FOLDER}(?::{FOLDER})*)|(?P<q>["'])(?P<bash>{FOLDER}(?:[:;]{FOLDER})*)(?P=q))[ \t]+
        | \$(?i:env:PYTHONPATH)[ ]*=[ ]*(?P<p>["'])(?P<powershell>{FOLDER}(?:[:;]{FOLDER})*)(?P=p)[ ]*(?:;|\r?\n)[ ]*
    )?
    (?:(?P<call>&[ ]*)?(?:(?P<quote>["'])(?P<quoted>[\w./\\:+@,() -]*{PYTHON})(?P=quote)|(?P<path>[\w./\\:+-]*{PYTHON}))[ \t]+(?=-|[\w.]))?
""", re.VERBOSE)
# What isn't one place on this laptop for sure, or not the project's own.
UNSURE_FOLDER = re.compile(r"(?:^|;)[A-Za-z]:|(?:^|[/:;])\.\.(?:[/:;]|$)")
UNSURE_PATH = re.compile(r"^[ -]|^[A-Za-z]:(?![/\\])|^(?![A-Za-z]:).*:|^..+:|[/\\]{2}|(?:^|[/\\])\.\.[/\\]")
MADE_FROM = " (made from "
# A `cd` in front of the rest. There's nothing in the folder's name that a shell would make more of.
GOES_INTO = re.compile(r"""
    \s*(?:cd|(?P<powershell>(?i:set-location)(?:[ \t]+-(?i:literalpath|path))?))[ \t]+
    (?:(?P<quote>["'])(?P<quoted>[\w./](?:[\w ./:@%+=,()-]|\\(?=[\w.]))*)(?P=quote)|(?P<bare>[\w./](?:[\w./:@%+=-]|\\(?=[\w.]))*))
    [ \t]*(?:(?:&&|;|\n)\s*(?P<rest>.*)|$)
""", re.VERBOSE | re.DOTALL)
# What brings in a program or a package. There's no other way to write that.
INSTALLS = re.compile(
    r"(?:(?:npm|pnpm|yarn|bun) (?:install|i|ci|add|update|upgrade)|(?:(?:python3?|py) -m |uv )?pip3? install|uv (?:sync|add|lock|tool install)"
    r"|poetry (?:install|add|update)|pipx install|cargo (?:install|add|fetch)|go (?:install|get|mod download)|gem install|bundle install"
    r"|dotnet (?:restore|add|tool install)|(?:brew|winget|choco|scoop|apt|apt-get) install)(?: .*)?")


class Front(NamedTuple):
    folders: str = ""  # what `PYTHONPATH` is set to
    python: str = ""  # its path, if it's named by that

    def __str__(self) -> str:
        """The same however it was written, and as bash takes it."""
        said = [f"PYTHONPATH={_quoted(self.folders)}"] if self.folders else []
        return " ".join([*said, *([_quoted(self.python)] if self.python else [])])

    def in_powershell(self) -> str:
        said = f'$env:PYTHONPATH="{self.folders}"; ' if self.folders else ""
        return said + (f'& "{self.python}"' if self.python else "")


def _quoted(word: str) -> str:
    return word if re.fullmatch(r"[\w./:+-]+", word) else f'"{word}"'


def _where_it_is(python: str) -> str | None:
    """For when nobody looked: a Python that begins in the project could be anything by now."""
    return "" if re.match(r"/|[A-Za-z]:", python) else None


def is_one_of(command: str, never: Iterable[str]) -> bool:
    """Whether some part of the command is one of these. It finds too much rather than too little.

    It looks through what a shell would, such as quotes and the program's whole path, and into what
    another shell is told to run. What only comes about as it runs, such as `git $1`, it can't see.
    """
    patterns = [pattern.lower() for pattern in never]
    programs = {pattern.split(" ")[0] for pattern in patterns}
    starts = {
        start
        for words in _parts(command.lower())
        for number, word in enumerate(words)
        if _program(word) in programs
        for start in _named(words[number:])
    }
    return any(
        fnmatchcase(start, pattern) or pattern.endswith(" *") and fnmatchcase(start, pattern[:-2])
        for pattern in patterns
        for start in starts
    )


def _parts(command: str) -> Iterator[list[str]]:
    """The words of each command in it, read in each way that could be meant."""
    command = GOES_ON.sub("", command)
    pieces = _pieces(command)
    looked_for = {word for words in pieces if _only_looks_for(words) for word in words}
    looked_for -= {word for words in pieces if not _only_looks_for(words) for word in words}
    for word in looked_for:  # it's in a file or it isn't. Nothing runs it
        if " " in word and "$(" not in word and "`" not in word:
            command = command.replace(f"'{word}'", " ").replace(f'"{word}"', " ")
    bare = QUOTES.sub("", command)
    # A backslash is nothing in one shell, and part of a path in another.
    for way in {command, bare.replace("\\", ""), bare.replace("\\", "/")}:
        yield from (part.split() for part in BETWEEN.split(way))
    # And with what's in quotes in one piece, as that can have all of the above in it.
    for words in pieces:
        if not _only_looks_for(words):
            yield " ".join(words).split()


def _pieces(command: str) -> list[list[str]]:
    """Each command's words, as a shell takes them apart."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";|&()<>\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    found: list[list[str]] = [[]]
    try:
        for word in lexer:
            if word.strip(";|&()<>\n"):
                found[-1].append(word)
            else:
                found.append([])
    except ValueError:  # a quote that doesn't end
        pass
    return found


def _only_looks_for(words: Sequence[str]) -> bool:
    """What it's given is looked for, and never run. `--pre` and `-O` name a program."""
    if any(word.startswith(("--pre", "--hostname-bin", "-o", "--open", "--ext")) for word in words):
        return False
    return bool(words) and (words[0] in SEARCHES or tuple(words[:2]) in SEARCHES)


def aliases(told: str, never: Sequence[str]) -> tuple[str, ...]:
    """The owner's own names in git for what's never allowed, from `git config -z --get-regexp ^alias`."""
    named = dict(one[len("alias."):].split("\n", 1) for one in told.split("\0") if "\n" in one)
    found: dict[str, str] = {}
    while more := {
        name: f"git {name} *" for name, does in named.items() if name not in found
        and is_one_of(does[1:] if does.startswith("!") else f"git {does}", (*never, *found.values()))
    }:
        found.update(more)
    return tuple(found.values())


def _program(word: str) -> str:
    return PROGRAM.sub("", word.rsplit("/", 1)[-1])


def _named(words: Sequence[str]) -> Iterator[str]:
    """The command by the program's own name, as it is and without the options before what it does."""
    program = _program(words[0])
    yield " ".join([program, *words[1:]])
    if program not in GIVEN:
        return
    deep, takes = GIVEN[program]
    does, rest = [program], list(words[1:])
    while rest and len(does) <= deep:
        word = rest.pop(0)
        if not word.startswith("-"):
            does.append(word)
        elif word in takes:
            del rest[:1]
    yield " ".join([*does, *rest])


def in_front(command: str) -> tuple[Front, str]:
    """What stands before it that a yes can be for too, and the rest."""
    found = IN_FRONT.match(command)
    folders = found["bare"] or found["bash"] or found["powershell"] or ""
    python, rest = found["quoted"] or found["path"] or "", command[found.end():]
    # Without quotes bash drops each backslash. With another slash in it too, that could be a file in the project.
    drops = found["path"] and "/" in python and "\\" in python
    mixed = found["call"] and (found["bare"] or found["bash"])  # the one of PowerShell and the other of bash
    if UNSURE_FOLDER.search(folders) or UNSURE_PATH.search(python) or drops or mixed:
        return Front(), command
    if folders and not re.match(r"[\w./-]", rest):  # nothing after it, or something else than a command
        return Front(), command
    if re.match(r"[A-Za-z]:\\", python):  # the same place, whichever way the slashes go
        python = python.replace("\\", "/")
    return Front(folders, python), rest


def goes_into(command: str, powershell: bool = False) -> tuple[str, str] | None:
    """The folder that a `cd` in front goes to, and what comes after it. None if there's none that's surely plain. If that
    folder is there, the `cd` doesn't fail, so the rest runs there."""
    found = GOES_INTO.match(command)
    # Without quotes bash drops each backslash.
    if not found or not powershell and (found["powershell"] or "\\" in (found["bare"] or "")):
        return None
    return found["quoted"] or found["bare"], found["rest"] or ""


def installs(command: str) -> bool:
    """Whether it's one plain command that does that and nothing else."""
    return bool(INSTALLS.fullmatch(command.strip())) and bool(_words(command.strip()))


def may_stand(command: str, made_from: Callable[[str], str | None] = _where_it_is) -> str:
    """The beginning that a standing yes would be for, such as `npm test`. Empty if there's none.

    With `PYTHONPATH` or a Python's path in front it names those too, however they were written. A Python in the
    project's own folder can be changed by whoever works there. `made_from` says for it which Python it's made from,
    and the yes is for that one only. It's empty for a Python elsewhere, and None if that can't be told.
    """
    front, rest = in_front(command)
    words = _words(rest)
    if front.python:
        words = ["python", *words] if words else []
    start = _checking(words)
    after = words[start:]
    if not start or not all(word in HARMLESS if word.startswith("-") else _inside(word) for word in after):
        return ""
    if TARGETS & set(words[:start]) and after:
        return ""
    named = " ".join(filter(None, [str(front), *words[1 if front.python else 0:start]]))
    base = made_from(front.python) if front.python else ""
    return "" if base is None else f"{named}{MADE_FROM}{base})" if base else named


def stands(command: str, standing: Sequence[str], made_from: Callable[[str], str | None] = _where_it_is) -> bool:
    """Whether the owner has said yes to every command that starts like this one, and only checks."""
    start = may_stand(command, made_from)
    return bool(start) and start in standing


def ways_to_write(start: str) -> tuple[str, ...]:
    """What `may_stand` gave, as a command: in bash, and in PowerShell if that's another."""
    start = start.partition(MADE_FROM)[0]
    front, rest = in_front(start)
    return (start, f"{front.in_powershell()} {rest}".replace("  ", " ")) if any(front) else (start,)


def runs_tests(command: str, agreed: str = "") -> bool:
    """Whether this surely runs a project's tests. `agreed` is the command that checks the work.

    What it isn't sure of, such as one command after another, is only a command.
    """
    start = may_stand(command, lambda python: "")
    if not start:
        return bool(command.strip()) and command.strip() == agreed.strip()
    return start == may_stand(agreed, lambda python: "") or start.split()[-1].split(":")[0] in TESTS


def _checking(words: Sequence[str]) -> int:
    """How many words say that it only checks. 0 if they don't."""
    if tuple(words[:2]) in RUNS_ANOTHER:
        there = _checking(words[2:])
        return there and there + 2
    program, does = words[0] if words else "", words[1] if len(words) > 1 else ""
    if program in CHECKERS:
        return 1
    if does in CHECKING.get(program, ()) or program in SCRIPTS and does == "test":
        return 2
    if program in SCRIPTS and does == "run" and len(words) > 2 and _is_check(words[2]):
        return 3
    if program in TARGETS and _is_check(does):
        return 2
    if program in LANGUAGES and _inside(does) and _is_check(does.rsplit("/", 1)[-1].split(".")[0]):
        return 2
    return 0


def _is_check(name: str) -> bool:
    """Also `test:unit` and `type-check`, and not `lint:fix`."""
    parts = re.split(r"[:_-]", name)
    return any(part in CHECKS for part in parts) and not {"fix", "write", "update", "deploy", "clean"} & set(parts)


def _inside(word: str) -> bool:
    """A name, or a place in the project."""
    return bool(word) and word[0] not in "-/" and ".." not in word and ":/" not in word


def _words(command: str) -> list[str]:
    """Empty if a shell could make anything else of it than one program and its words."""
    if not PLAIN.fullmatch(command):
        return []
    try:
        return shlex.split(command)
    except ValueError:
        return []
