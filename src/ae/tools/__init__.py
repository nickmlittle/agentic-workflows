"""AI tools: finding one, and the command that starts or resumes it."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

from ae.errors import AeError
from ae.modules import Module, load
from ae.settings import ALLOWED, AUTO

NAMES = ("claude", "copilot", "codex")

# What a tool may say it `cannot` do.
AUTO_PERMISSIONS = "run with auto permissions"
STATUS = "report its status"
OWN_REVIEWER = "start its own reviewer"
ABILITIES = (AUTO_PERMISSIONS, STATUS, OWN_REVIEWER)


@dataclass(frozen=True)
class Start:
    """An agent to start. `AUTO` leaves the model or effort to the tool."""

    name: str
    folder: Path
    message: str = ""
    model: str = AUTO
    effort: str = AUTO
    permissions: str = "ask"

    def __post_init__(self) -> None:
        if self.permissions not in ALLOWED["permissions"]:
            raise AeError(f"ae has no permissions called {self.permissions!r}.")


@dataclass(frozen=True)
class Launch:
    """A command for a terminal to run. The terminal does any quoting."""

    command: tuple[str, ...]
    folder: Path
    env: Mapping[str, str] = field(default_factory=dict)  # added to the usual ones


class Tool(Module):
    models: tuple[str, ...] = (AUTO,)  # to offer in setup, AUTO first
    efforts: tuple[str, ...] = (AUTO,)
    skill_folder: Path

    def signed_in(self) -> bool | None:
        """None when it can't be told."""
        return None

    @abstractmethod
    def start(self, start: Start) -> Launch:
        """The command for a new conversation, with status reporting switched on."""

    @abstractmethod
    def resume(self, start: Start, session: str = "") -> Launch:
        """The same for one that stopped.

        `session` is the tool's own id for it. Without one, the latest in the folder.
        """


def get(name: str) -> Tool:
    return load(__name__, NAMES, name, "an AI tool")()
