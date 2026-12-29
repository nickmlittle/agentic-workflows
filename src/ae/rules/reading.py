"""What a project's lead may read outside its project without a question: what's in a folder that the owner opened for it.

This decides, unlike `plainly`. So it takes little, and whatever isn't surely fine is asked about as if nothing were
open. Where things really are is looked up in `ae.service.opened`.
"""

from __future__ import annotations

import re
from typing import Iterable, Sequence

from ae.rules import plainly, secrets

YES, ASK, SHUT = "yes", "ask", "shut"
GIT = ".git"  # it can have addresses with a password in them, and has all that was ever committed
KEPT_SHUT = "ae keeps what usually holds sign-ins and keys, by its name, shut, also in a folder that the owner opened"

# One command, and the options with which it only shows what's in the files it names. `ls` shows names alone, and with
# -R it goes into folders and follows no link.
OPTIONS = {
    "cat": re.compile(r"-[bns]+"), "head": re.compile(r"-\d+|-[nc]\d+|-[qv]"), "tail": re.compile(r"-\d+|-[nc]\d+|-[qv]"),
    "wc": re.compile(r"-[clmw]+"), "ls": re.compile(r"-[1AFRSadhlprt]+"),
}
COUNTS = ("head", "tail")  # these take a number as the next word too
# Nothing in it means more to bash or zsh than a letter, as each place begins with `/`.
PLAIN = re.compile(r"[\w@%+=:,./ -]+")
FAR = ("//", "\\\\")  # on another computer
# A place that's the same to Git Bash, to PowerShell and to ae: from a drive on with a slash, or from the folder it's in.
# PowerShell takes `[a]` for a letter, also in quotes.
ALIKE = re.compile(r"(?:[A-Za-z]:[\\/])?(?![\\/~])[^:\[\]]*")


def places(command: str) -> tuple[str, ...]:
    """What it shows, if it's surely one command that only does that. Empty if not.

    Each is a whole path, without `..`. An agent's shell may have gone to another folder since, so one that begins
    here could be another than ae takes it for.
    """
    words = command.split()
    if not PLAIN.fullmatch(command) or not words or words[0] not in OPTIONS:
        return ()
    program, rest = words[0], words[1:]
    while rest and rest[0].startswith("-"):
        option = rest.pop(0)
        if program in COUNTS and option in ("-n", "-c") and rest and rest[0].isdecimal() and rest[0].isascii():
            rest.pop(0)
        elif not OPTIONS[program].fullmatch(option):
            return ()
    return tuple(rest) if all(is_whole(one) and one.startswith("/") for one in rest) else ()


def is_alike_on_windows(place: str) -> bool:
    """Whether both shells there surely read it as ae does. To Git Bash `/c/papers` is `C:\\papers`, `/tmp` is a folder of
    its own, and `~` can be on another drive. What `C:papers` is, depends on where each was before."""
    return bool(ALIKE.fullmatch(place))


def is_whole(path: str) -> bool:
    """From the top on, on this computer, and by names alone."""
    parts = re.split(r"[/\\]", path)
    return (
        path.startswith("/") or bool(re.match(r"[A-Za-z]:[\\/]", path))
    ) and not path.startswith(FAR) and ".." not in parts and path.isprintable()


def searched(where: str) -> tuple[str, ...]:
    """The places that a search has to be allowed in. Empty if that's not sure. What it looks for can be at the end of
    `where`, as in `/papers/*.md`."""
    if not is_whole(where):
        return ()
    start = plainly.before_globs(where)
    rest = where[len(start):]
    if "{" in rest and re.search(r"[/\\]", rest):
        return ()
    return (start,)


def kind(names: Iterable[str]) -> str:
    """Whether something may be read by the names on the way to it, in a folder that's open."""
    return SHUT if shut(names) else YES


def shut(names: Iterable[str]) -> str:
    """The first of these that usually holds a secret, as a file or as a folder. Empty if none does.

    An example or code with such a name counts too: outside the project, git can't tell ae whether that's all it is.
    """
    return next((name for name in names if name.casefold() == GIT or secrets.usual(f"{name.casefold()}/")), "")


def may_open(folder: Sequence[str], holds: Iterable[Sequence[str]], apart: Iterable[Sequence[str]]) -> bool:
    """Whether the owner can be offered to open this one for good. All are the parts of a real path.

    It may not hold any of `holds`, such as the project itself. Of `apart`, with sign-ins and keys, it may neither
    hold one nor be in one.
    """
    if len(folder) < 2 or folder[0].startswith(FAR) or not all(part.isprintable() for part in folder):
        return False
    if kind(folder[1:]) != YES or any("\\" in part for part in folder[1:]):  # no tool's own rules can name such a one
        return False
    return not any(_is_in(one, folder) for one in holds) and not any(
        _is_in(one, folder) or _is_in(folder, one) for one in apart)


def _is_in(path: Sequence[str], folder: Sequence[str]) -> bool:
    """Or it's that. Capitals don't count, as they don't on a Mac and Windows."""
    return [part.casefold() for part in path[: len(folder)]] == [part.casefold() for part in folder]
