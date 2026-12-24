"""Questions only the owner can answer."""

from __future__ import annotations

import os
import sys
import textwrap
from typing import TextIO

from ae.errors import AeError


# How questions look. Without colours, as questionary's own are hard to read on white.
LOOK = [
    (part, "noinherit bold")
    for part in ("qmark", "question", "answer", "pointer", "highlighted", "selected")
]
# Beside what's chosen. A classic PowerShell window's font has it, and shows a box for others.
POINTER = "»"


def is_here(*streams: TextIO) -> bool:
    """Whether the owner can be asked something through these."""
    return not os.environ.get("AE_AGENT") and all(stream.isatty() for stream in streams)


def can_be_asked() -> bool:
    """Whether a screen or a question can be drawn for the owner."""
    return is_here(sys.stdin, sys.stdout)


def must_be_here(what: str, next_step: str) -> None:
    if not can_be_asked():
        raise AeError(what, next_step)


def agree(question: str) -> bool:
    """A yes or no, where enter means no. Check with `must_be_here` or `can_be_asked` first."""
    import questionary  # slow to load, and agents' commands never need it

    # What questionary asks is cut off at the edge, so anything longer is printed above it.
    *above, last = question.split("\n")
    if len(last) > 65:
        above, last = [*above, last], "Do you agree?"
    for line in above:
        print(textwrap.fill(line, 79))
    return questionary.confirm(last, default=False, style=questionary.Style(LOOK)).unsafe_ask()


def confirm(question: str, answer: str) -> None:
    """Return only if the owner types `answer`.

    Some AI tools give an agent a real terminal, so having one isn't enough: every agent
    `ae` opens carries AE_AGENT, and is refused. An agent that takes the variable out, or
    that `ae` didn't open, isn't caught by this.
    """
    if not is_here(sys.stdin, sys.stderr):
        raise AeError(
            f"{question}\nOnly the owner can confirm this.",
            "The owner can run the same command in a terminal of their own.",
        )
    # Not on stdout, which may be JSON.
    print(f"{question}\nType {answer} to confirm: ", end="", file=sys.stderr, flush=True)
    if sys.stdin.readline().strip() != answer:
        raise AeError("Not confirmed. Nothing was changed.")
