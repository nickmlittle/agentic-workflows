"""Commands: which ones an agent can't run by itself, and which one more yes covers."""

from __future__ import annotations

import re
import shlex
from fnmatch import fnmatchcase
from typing import Iterable, Iterator, Sequence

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


def may_stand(command: str) -> str:
    """The beginning that a standing yes would be for, such as `npm test`. Empty if there's none."""
    words = _words(command)
    start = _checking(words)
    rest = words[start:]
    if not start or not all(word in HARMLESS if word.startswith("-") else _inside(word) for word in rest):
        return ""
    if TARGETS & set(words[:start]) and rest:
        return ""
    return " ".join(words[:start])


def stands(command: str, standing: Sequence[str]) -> bool:
    """Whether the owner has said yes to every command that starts like this one, and only checks."""
    start = may_stand(command)
    return bool(start) and start in standing


def runs_tests(command: str, agreed: str = "") -> bool:
    """Whether this surely runs a project's tests. `agreed` is the command that checks the work.

    What it isn't sure of, such as one command after another, is only a command.
    """
    start = may_stand(command)
    if not start:
        return bool(command.strip()) and command.strip() == agreed.strip()
    return start == may_stand(agreed) or start.split()[-1].split(":")[0] in TESTS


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
