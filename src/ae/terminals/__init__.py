"""Terminals: where agents open."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from pathlib import Path

from ae.errors import AeError
from ae.modules import Module, load
from ae.tools import Launch

NAMES = ("cmux", "vscode", "plain")  # in the order setup suggests them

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
    """A message was typed, but is still in the agent's box. Typing it again would add to that."""


@dataclass(frozen=True)
class Anywhere:
    """Whether `ae` works from any terminal, for one that may only listen to what's started in it."""

    says: str  # where it works from, in a few words
    question: str = ""  # asked before `start_anywhere`. Empty when it's on, or ae can't do it
    was: str = ""  # if ae turned it on, where it worked from before. `stop_anywhere` does again
    why_not: str = ""  # why ae leaves it as it is

    @property
    def by_ae(self) -> bool:
        return bool(self.was)


class ShutOut(AeError):
    """The terminal doesn't listen to this `ae`. `question` is what would change that, if any."""

    def __init__(self, message: str, next_step: str, terminal: str, question: str = "") -> None:
        super().__init__(message, next_step)
        self.terminal = terminal
        self.question = question


def shut_out(error: BaseException | None) -> ShutOut | None:
    """The refusal behind an error, which may have been put in other words since."""
    while error is not None and not isinstance(error, ShutOut):
        error = error.__cause__
    return error


class Terminal(Module):
    runs_on: tuple[str, ...] = ("darwin", "win32")  # as in sys.platform

    def get_ready(self) -> None:
        """Before anything is asked or made for an agent: raise `ShutOut` if it couldn't open.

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
        and make sure that nothing is typed later.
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

    def anywhere(self) -> Anywhere | None:
        """None when there's nothing to say: `ae` works from any terminal. It never raises."""
        return None

    def start_anywhere(self) -> str:
        """Let `ae` work from any terminal, and say what was done.

        It widens who may control the owner's terminals, so only after they've said yes to
        `Anywhere.question`. It refuses an agent.
        """
        raise AeError(f"There's nothing to change in {self.label}.")

    def stop_anywhere(self) -> str:
        """Put back what was there before `start_anywhere`, and say what was done."""
        raise AeError(f"There's nothing to change in {self.label}.")


def get(name: str) -> Terminal:
    return load(__name__, NAMES, name, "a terminal")()
