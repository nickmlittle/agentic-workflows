"""Tickets: the lead's memory, the same whichever store holds them."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from ae.errors import AeError
from ae.modules import load
from ae.settings import ProjectSettings

NAMES = ("files", "github")

TYPES = ("bug", "feature", "improvement", "epic")
PRIORITIES = ("high", "medium", "low")
STATUSES = (
    "idea",
    "needs decision",
    "ready",
    "in progress",
    "in review",
    "later",
    "done",
)


@dataclass(frozen=True)
class Comment:
    text: str
    at: str  # when, as 2030-01-31T09:30:00Z


@dataclass
class Draft:
    title: str
    text: str = ""
    type: str = "feature"
    priority: str = "medium"
    status: str = "idea"
    touches: str = ""
    parent: str = ""
    blocked_by: tuple[str, ...] = ()

    def check(self) -> None:
        if not self.title.strip():
            raise AeError("A ticket needs a title.")
        _check("type", self.type, TYPES)
        _check("priority", self.priority, PRIORITIES)
        check_status(self.status)


@dataclass
class Ticket(Draft):
    """Not checked when read: people edit tickets by hand too."""

    id: str = ""
    comments: list[Comment] = field(default_factory=list)


class Store(ABC):
    """One project's tickets. Every method raises `AeError` rather than guess."""

    @abstractmethod
    def __init__(self, project: str, settings: ProjectSettings) -> None: ...

    @abstractmethod
    def check(self) -> None:
        """Raise if tickets can't be read right now. Writes nothing."""

    @abstractmethod
    def open_tickets(self) -> list[Ticket]:
        """Every ticket that isn't done. Comments may be left out."""

    @abstractmethod
    def show(self, ticket: str) -> Ticket: ...

    @abstractmethod
    def new(self, draft: Draft) -> Ticket: ...

    @abstractmethod
    def comment(self, ticket: str, text: str) -> None: ...

    @abstractmethod
    def set_status(self, ticket: str, status: str) -> None: ...

    @abstractmethod
    def link(self, ticket: str, parent: str = "", blocked_by: tuple[str, ...] = ()) -> None:
        """Set the parent if given, and add to what the ticket waits for."""


def check_status(status: str) -> None:
    _check("status", status, STATUSES)


def open_store(project: str, settings: ProjectSettings) -> Store:
    return load(__name__, NAMES, settings.tickets, "a ticket store")(project, settings)


def _check(what: str, value: str, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        raise AeError(f"{value!r} isn't a ticket {what}.", f"Choose from: {', '.join(allowed)}.")
