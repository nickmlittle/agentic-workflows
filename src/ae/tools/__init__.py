"""AI tools: finding one, and the command that starts or resumes it."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from ae import skill
from ae.errors import AeError
from ae.modules import Module, load
from ae.settings import ALLOWED, AUTO

NAMES = ("claude", "copilot", "codex")

# What a tool may say it `cannot` do.
AUTO_PERMISSIONS = "run with auto permissions"
STATUS = "report its status"
OWN_REVIEWER = "start its own reviewer"
LIMITS = "hold an agent to limits"
READ_ONLY = "hold an agent to reading"
ABILITIES = (AUTO_PERMISSIONS, STATUS, OWN_REVIEWER, LIMITS, READ_ONLY)


@dataclass(frozen=True)
class Limits:
    """What the tool itself asks the owner about or refuses, whatever the agent was told.

    They catch slips, and aren't a sandbox. A lead asks before it pushes, and before it merges
    unless it `merges`. It can't edit files in its folder. Those who work for it can't merge or
    push to main.
    """

    main: str = ""  # the main branch. Empty if it isn't known.
    stays: bool = False  # the work stays on this laptop, so they can't push at all
    lead: bool = False
    merges: bool = False  # a lead that the owner lets merge without asking. Nothing for the others.


@dataclass(frozen=True)
class Reads:
    """For an agent that only reads: the tool gives it nothing to change, run or send anything with.

    It never stops to ask the owner for more either. A tool that can't be held to this refuses.
    """

    folder: Path  # what it may read, besides its own folder
    never: tuple[str, ...] = ()  # names of files that it can't open there, whatever the capitals
    never_in: tuple[str, ...] = ()  # and of folders


@dataclass(frozen=True)
class Start:
    """An agent to start. `AUTO` leaves the model or effort to the tool."""

    name: str
    folder: Path
    message: str = ""
    model: str = AUTO
    effort: str = AUTO
    permissions: str = "ask"
    limits: Limits | None = None  # none for the owner's own quick task
    may_write: Path | None = None  # one file outside its folder, without asking the owner
    reads: Reads | None = None  # for one that only reads. `permissions` and `limits` don't count then

    def __post_init__(self) -> None:
        if self.permissions not in ALLOWED["permissions"]:
            raise AeError(f"ae has no permissions called {self.permissions!r}.")


@dataclass(frozen=True)
class Launch:
    """A command for a terminal to run. The terminal does any quoting."""

    command: tuple[str, ...]
    folder: Path
    env: Mapping[str, str] = field(default_factory=dict)  # added to the usual ones


# Whether part of an agent may be asking the owner something. Typing then could answer it.
MAY_COME = "may come"  # a step that could ask has begun
OPEN = "open"
NONE = "none"


@dataclass(frozen=True)
class Report:
    """What one of the tool's events says about the agent. Leave out what it doesn't say."""

    status: str = ""  # from ae.status, for the agent as a whole
    session: str = ""  # the tool's own id for the conversation
    first: bool = False  # the start of a session, which may arrive after newer events
    question: str = ""  # MAY_COME, OPEN or NONE, for the part of the agent below
    thread: str | None = ""  # a subagent's id, "" for the agent itself, None if not known
    alone: bool = False  # no subagent or anything like it is still at work
    prompted: bool = False  # something came in, whoever it's from: it begins a turn or adds to one
    # Someone has said something to it or answered it, rather than its own work reporting back.
    heard: bool = False
    in_turn: bool | None = None  # whether the agent itself is in a turn now. None if it doesn't say
    # For the owner to read, as the tool gave it: it's made safe to show where it's shown.
    why: str = ""  # with a question or an error: what it wants, such as "wants to run npm test"
    said: str = ""  # at the end of a turn: the last thing it said, if the tool gives it


class Tool(Module):
    models: tuple[str, ...] = (AUTO,)  # to offer in setup, AUTO first
    efforts: tuple[str, ...] = (AUTO,)
    skill_folder: Path
    adds = f"the {skill.NAME} skill"

    # Whether it reports nothing until its first message, rather than when it starts.
    silent_until_message = False

    def setup_question(self) -> str:
        return skill.question(self)

    def replaces(self) -> bool:
        return skill.replaces(self)

    def set_up(self) -> None:
        skill.install(self)

    def use_skill(self, text: str) -> str:
        """The message that starts the ae-lead skill, which the tool never does by itself."""
        return f"/{skill.NAME} {text}"

    def signed_in(self) -> bool | None:
        """None when it can't be told."""
        return None

    def reports_status(self, folder: Path) -> bool:
        """False too when something on this laptop, such as a policy, turns reports off."""
        return self.can(STATUS)

    def keeps_limits(self, folder: Path) -> bool:
        """False too when something on this laptop, such as a policy, makes it ignore them."""
        return self.can(LIMITS)

    def report(self, event: str, said: Mapping[str, Any]) -> Report | None:
        """What an event means, given what the tool sent with it. None if nothing."""
        return None

    @abstractmethod
    def start(self, start: Start) -> Launch:
        """The command for a new conversation, with status reporting switched on.

        Have the tool run `ae.hook.command(event)` for each event `report` knows.
        """

    @abstractmethod
    def resume(self, start: Start, session: str = "") -> Launch:
        """The same for one that stopped.

        `session` is the tool's own id for it. Without one, the latest in the folder.
        """


def get(name: str) -> Tool:
    return load(__name__, NAMES, name, "an AI tool")()
