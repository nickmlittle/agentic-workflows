"""Terminals: where agents open."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from pathlib import Path

from ae.errors import AeError
from ae.modules import Module, load
from ae.tools import Launch

NAMES = ("cmux", "plain")  # in the order setup suggests them

# What a terminal may say it `cannot` do.
SEND = "send a message"
FOCUS = "go to an agent"
CLOSE = "close an agent"
SEE = "see whether an agent is open"
ABILITIES = (SEND, FOCUS, CLOSE, SEE)

TYPES_WITHIN = 3  # seconds


@dataclass(frozen=True)
class Opening:
    agent: str
    project: Path  # the main checkout; its name groups a project's agents
    launch: Launch


class NotEntered(AeError):
    """A message was typed, or may be, and nobody knows if it was entered. So don't type it again."""


class Terminal(Module):
    runs_on: tuple[str, ...] = ("darwin", "win32")  # as in sys.platform

    def get_ready(self) -> None:
        """Before anything is asked or made for an agent: raise if it couldn't open.

        It may start the terminal's program for that.
        """

    @abstractmethod
    def open(self, opening: Opening) -> str:
        """Open an agent without moving the owner's cursor.

        Gives back the terminal's own id for it, which the methods below take.
        """

    # A terminal leaves out the ones it says it `cannot` do.

    def send(self, window: str, text: str) -> None:
        """Type `text` as one message, whatever is in it, and enter it.

        Whether it's safe to type now is for the caller to have checked. That holds for
        TYPES_WITHIN seconds, as the agent is kept waiting meanwhile. So give up by then,
        and make sure that nothing is typed later. If it may be typed by then, and
        it isn't known to be entered, raise NotEntered.
        """
        raise self.refuse(SEND)

    def focus(self, window: str) -> None:
        raise self.refuse(FOCUS)

    def close(self, window: str) -> None:
        """Close it if it's open."""
        raise self.refuse(CLOSE)

    def is_open(self, window: str) -> bool:
        raise self.refuse(SEE)

    def on_a_phone(self, agent: str) -> str:
        """Where to look for an agent in this terminal's app on a phone, once it was gone to.

        A short sentence. Empty if there's no such app.
        """
        return ""


def get(name: str) -> Terminal:
    if name == "vscode":  # gone, but settings and agents' records may still say it
        from ae.terminals.vscode_gone import VSCodeGone

        return VSCodeGone()
    return load(__name__, NAMES, name, "a terminal")()
