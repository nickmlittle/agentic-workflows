"""Text for a screen: safe to show, and cut to fit."""

from __future__ import annotations

import re
import unicodedata
from typing import Sequence

from prompt_toolkit.utils import get_cwidth

# What a terminal takes as a command, such as to move the cursor or name the window.
COMMANDS = re.compile(
    r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\|$)"  # ends with a bell or a backslash
    r"|\x1b[P^_X][^\x1b]*(?:\x1b\\|$)"
    r"|(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]?"
    r"|\x1b[ -/]*[0-~]?"
)


def plain(text: str) -> str:
    """On one line, with nothing in it that a terminal obeys or that isn't seen."""
    return safe(" ".join(COMMANDS.sub("", text).split()))


def safe(text: str) -> str:
    """The same for a line whose spaces are meant."""
    if text.isascii() and text.isprintable():
        return text
    # Control characters, and the hidden ones that can turn text around.
    kept = (one for one in COMMANDS.sub("", text) if unicodedata.category(one)[0] != "C")
    return "".join(kept)


def count(number: int, one: str) -> str:
    return f"{number} {one if number == 1 else f'{one}s'}"


def joined(words: Sequence[str]) -> str:
    """Such as "a, b and c"."""
    return " and ".join(filter(None, [", ".join(words[:-1]), *words[-1:]]))


def width(text: str) -> int:
    """How many columns it takes: some characters take two."""
    return get_cwidth(text)


def cut(text: str, room: int) -> str:
    if width(text) <= room:
        return text
    dots = "..." if room > 3 else ""
    kept, used = [], len(dots)
    for one in text:
        used += width(one)
        if used > room:
            break
        kept.append(one)
    return "".join(kept) + dots


def both(project: str, name: str, room: int) -> str:
    """The two beside each other. If they don't fit, the project is cut first: names differ more."""
    return cut(f"{cut(project, max(8, room - width(name) - 1))} {name}", room)


def column(text: str, room: int) -> str:
    """Cut or filled up to exactly this wide, with at least one space at the end."""
    text = cut(text, room - 1)
    return text + " " * (room - width(text))


def wrap(text: str, room: int) -> list[str]:
    room = max(2, room)  # as wide as one character can be
    lines = [""]
    for word in text.split():
        while width(word) > room:
            if lines[-1]:
                lines.append("")
            taken = ""
            for one in word:
                if width(taken + one) > room:
                    break
                taken += one
            lines[-1], word = taken, word[len(taken) :]
            lines.append("")
        if lines[-1] and width(lines[-1]) + 1 + width(word) > room:
            lines.append(word)
        else:
            lines[-1] = f"{lines[-1]} {word}".strip()
    return lines
