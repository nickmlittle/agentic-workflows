"""Commands: which ones an agent can't run by itself, and which one more yes covers."""

from __future__ import annotations

import re
import shlex
from fnmatch import fnmatchcase
from typing import Iterable, Sequence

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

# Where one command ends and another begins.
BETWEEN = re.compile(r"&&|\|\||[;|&\n(){}`]")
# Nothing that a shell does more with than pass it on.
PLAIN = re.compile(r"[\w@%+=:,./ -]+")
# A yes can stand for these alone: they check. For those that also build and run things, it goes with
# what comes after them. For no other, as a yes to `rm build` would be one to `rm build ~`.
CHECKERS = frozenset("pytest ruff mypy tox jest vitest tsc eslint".split())
RUNNERS = frozenset(
    "npm pnpm yarn bun deno uv make cargo go dotnet gradle mvn swift rake node python python3 py".split()
)
SAYS_LITTLE = ("run", "-m")  # it's the word after it that says something
NOT_FOR_GOOD = frozenset("publish deploy release login install add remove exec x dlx pip".split())


def is_one_of(command: str, never: Iterable[str]) -> bool:
    """Whether some part of the command is one of these. It finds too much rather than too little."""
    parts = [" ".join(part.split()) for part in BETWEEN.split(command)]
    starts = [
        " ".join(words[number:])
        for words in (part.split(" ") for part in parts)
        for number in range(len(words))
    ]
    return any(
        fnmatchcase(start, pattern) or pattern.endswith(" *") and fnmatchcase(start, pattern[:-2])
        for pattern in never
        for start in starts
    )


def may_stand(command: str) -> str:
    """The beginning that a standing yes would be for, such as `npm test`. Empty if there's none."""
    words = _words(command)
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
    return any(words[: len(start)] == start for start in map(str.split, standing) if start)


def _words(command: str) -> list[str]:
    """Empty if a shell could make anything else of it than one program and its words."""
    if not PLAIN.fullmatch(command):
        return []
    try:
        return shlex.split(command)
    except ValueError:
        return []
