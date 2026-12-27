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
    "git stash", *(f"git stash {does} *" for does in "push save pop apply drop clear".split()),
    *(f"git worktree {does} *" for does in "add move remove prune".split()),
    *(f"git branch {does} *" for does in "-d -m -f".split()),
)

# Where one command ends and another begins.
BETWEEN = re.compile(r"&&|\|\||[;|&\n(){}`]")
GOES_ON = re.compile(r"\\\r?\n")  # a line that isn't over
QUOTES = re.compile(r"\$?['\"]")
PROGRAM = re.compile(r"\.(exe|cmd|bat|ps1)$")
# How many words say what these do, and which of the options before those take another word.
GIVEN = {
    "git": (1, ("-c", "--git-dir", "--work-tree", "--namespace", "--config-env")),
    "gh": (2, ("-r", "--repo", "--hostname")),
    "ae": (2, ()),
}
# Nothing that a shell does more with than pass it on.
PLAIN = re.compile(r"[\w@%+=:,./ -]+")
# A yes can stand for these alone: they check. For those that also do other things, it goes with what
# comes after them. For no other, as a yes to `rm build` would be one to `rm build ~`.
CHECKERS = frozenset("pytest mypy tox jest vitest eslint".split())
RUNNERS = frozenset(
    "ruff npm pnpm yarn bun deno uv make cargo go dotnet gradle mvn swift rake node python python3 py".split()
)
SAYS_LITTLE = ("run", "-m")  # it's the word after it that says something
NOT_FOR_GOOD = frozenset("publish deploy release login install add remove exec x dlx pip format fmt".split())
# With one of these, something that checks also changes files.
CHANGES = ("--fix", "--unsafe-fixes", "--add-noqa", "--write", "--update", "--snapshot-update", "--ci=false")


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
    bare = QUOTES.sub("", command)
    # A backslash is nothing in one shell, and part of a path in another.
    for way in {command, bare.replace("\\", ""), bare.replace("\\", "/")}:
        yield from (part.split() for part in BETWEEN.split(way))
    # And with what's in quotes in one piece, as that can have all of the above in it.
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";|&()<>\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    words: list[str] = []
    try:
        for word in lexer:
            if word.strip(";|&()<>\n"):
                words += word.split()
            else:
                yield words
                words = []
    except ValueError:  # a quote that doesn't end
        pass
    yield words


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
    if _changes(words):
        return ""
    if words and words[0] in CHECKERS:
        return words[0]
    if len(words) < 2 or words[0] not in RUNNERS:
        return ""
    long = 3 if words[1] in SAYS_LITTLE else 2
    start = words[:long]
    # An option there says nothing yet, such as `python -c`, which runs anything.
    if len(start) < long or start[-1].startswith("-") or NOT_FOR_GOOD & set(start):
        return ""
    return " ".join(start)


def stands(command: str, standing: Sequence[str]) -> bool:
    """Whether the owner has said yes to every command that starts like this one."""
    words = _words(command)
    return not _changes(words) and any(words[: len(start)] == start for start in map(str.split, standing) if start)


def _changes(words: Sequence[str]) -> bool:
    return any(word == "-u" or word.lower().startswith(CHANGES) for word in words)


def _words(command: str) -> list[str]:
    """Empty if a shell could make anything else of it than one program and its words."""
    if not PLAIN.fullmatch(command):
        return []
    try:
        return shlex.split(command)
    except ValueError:
        return []
