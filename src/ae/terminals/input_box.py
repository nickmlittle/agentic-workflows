"""What's half-typed in an AI tool's input box, by what its terminal shows, and what it can take.

The box is the last lines between two rules, where the first begins with a prompt mark:

    ──────────────────────
    ❯ half-typed
    ──────────────────────

A question, a menu or a list of what was said before takes its place, so then there's no box.
"""

from __future__ import annotations

import re
from typing import Iterator

MARKS = "❯>›"
RULE, SHORTEST_RULE = "─━═", 10  # a rule may have a name in it
PASTES = "\x1b[?2004h"  # the tool takes a paste as one, whatever is in it

# Titles and links, then keys and colours, then the other short codes.
CODES = re.compile(
    r"\x1b[\]PX^_].*?(?:\x07|\x1b\\)|\x1b\[([0-?]*)[ -/]*([@-~])|\x1b[ -/]*[0-~]", re.DOTALL
)

# From the root, perhaps in quotes, with nothing else on its line. U+FEFF can't be seen, and
# counts as a space for the tool.
_PICTURE = re.compile(
    r"""((?:\A|[\r\n])(?:[^\S\r\n]|\ufeff)*)(["']?(?:/|\\\\|[a-z]:\\)[^\r\n]*\.(?:png|jpe?g|gif|webp)["']?)"""
    r"(?=(?:[^\S\r\n]|\ufeff)*(?:[\r\n]|\Z))", re.IGNORECASE
)


def half_typed(screen: str) -> str | None:
    """What's typed there: empty when nothing is, and None when there's no box to type in.

    `screen` has its colours. A tool's own suggestion is dim, and doesn't count.
    """
    if PASTES not in screen:
        return None
    rows = list(_rows(screen))
    rules = [number for number, row in enumerate(rows) if _is_rule("".join(row))]
    if len(rules) < 2:
        return None
    top, bottom = rules[-2:]
    inside = rows[top + 1 : bottom]
    first = "".join(inside[0]) if inside else ""
    if not first.lstrip().startswith(tuple(MARKS)):
        return None
    after_mark = len(first) - len(first.lstrip()) + 1
    typed = [inside[0].typed[after_mark:], *(row.typed for row in inside[1:])]
    return " ".join("".join(letters).strip() for letters in typed).strip()


class _Row(list):
    """The letters of one row, and in `typed` those that aren't dim."""

    def __init__(self) -> None:
        super().__init__()
        self.typed: list[str] = []


def _rows(screen: str) -> Iterator[_Row]:
    dim = False
    for line in screen.split("\r\n"):
        row, at = _Row(), 0
        for code in [*CODES.finditer(line), None]:
            shown = line[at : code.start() if code else len(line)]
            if code and code[2] == "C":  # so many places to the right
                shown += " " * int(code[1] or 1)
            row.extend(shown)
            row.typed.extend(" " if dim else letter for letter in shown)
            if code is None:
                break
            at = code.end()
            if code[2] == "m":
                dim = _is_dim(code[1], dim)
        yield row


def _is_dim(codes: str, dim: bool) -> bool:
    numbers = iter(codes.split(";"))
    for number in numbers:
        if number in ("38", "48", "58"):  # a colour, and the numbers after it say which
            for _ in range({"5": 1, "2": 3}.get(next(numbers, ""), 0)):
                next(numbers, "")
        elif number == "2":
            dim = True
        elif number in ("", "0", "22"):
            dim = False
    return dim


def _is_rule(row: str) -> bool:
    row = row.strip()
    return row[:1] in tuple(RULE) and sum(letter in RULE for letter in row) >= SHORTEST_RULE


def no_pictures(text: str) -> str:
    """The text with each line that's only the path of a picture in backticks.

    Claude Code attaches such a picture, and takes the paste in a moment later for that. An Enter
    right behind it then does nothing, and the message stays in the box, where what the owner
    types next is added to it.
    """
    return _PICTURE.sub(r"\1`\2`", text)
