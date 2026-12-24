"""Questions only the owner can answer."""

from __future__ import annotations

import os
import sys

from ae.errors import AeError


def confirm(question: str, answer: str) -> None:
    """Return only if the owner types `answer`.

    Some AI tools give an agent a real terminal, so having one isn't enough: every agent
    `ae` opens carries AE_AGENT, and is refused. An agent that takes the variable out, or
    that `ae` didn't open, isn't caught by this.
    """
    if os.environ.get("AE_AGENT") or not (sys.stdin.isatty() and sys.stderr.isatty()):
        raise AeError(
            f"{question}\nOnly the owner can confirm this.",
            "The owner can run the same command in a terminal of their own.",
        )
    # Not on stdout, which may be JSON.
    print(f"{question}\nType {answer} to confirm: ", end="", file=sys.stderr, flush=True)
    if sys.stdin.readline().strip() != answer:
        raise AeError("Not confirmed. Nothing was changed.")
