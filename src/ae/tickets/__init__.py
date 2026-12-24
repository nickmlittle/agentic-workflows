"""Tickets: the lead's memory, the same whichever store holds them."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable

from ae.errors import AeError
from ae.modules import load
from ae.settings import ProjectSettings, project_path, save_project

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
        for what, value in (("title", self.title), ("touches", self.touches)):
            if len(value.splitlines()) > 1:
                raise AeError(f"A ticket's {what} must fit on one line.", "Put the rest in its text.")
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

    def setup_question(self) -> str:
        """What the owner must agree to before tickets are kept here. Empty for nothing."""
        return ""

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


def check_link(ticket: str, parent: str, blocked_by: tuple[str, ...]) -> None:
    if ticket in (parent, *blocked_by):
        raise AeError(f"Ticket {ticket} can't be linked to itself.")


def choose(project: str, settings: ProjectSettings, agree: Callable[[str], bool]) -> bool:
    """Save a project's settings once its ticket store is tested and the owner agrees.

    `agree` must put the question to the owner, at a prompt agents can't answer.
    Gives back False, with nothing saved, when they say no.
    """
    store = open_store(project, settings)
    store.check()
    question = store.setup_question()
    if question and not agree(question):
        return False
    save_project(project, settings)
    return True


def open_store(project: str, settings: ProjectSettings) -> Store:
    if settings.tickets == "files" and settings.tickets_repo:
        raise AeError(
            f"{project}'s settings name {settings.tickets_repo} for tickets, but say files.",
            f"In {project_path(project)}, set tickets to github or take out tickets_repo.",
        )
    return load(__name__, NAMES, settings.tickets, "a ticket store")(project, settings)


def _check(what: str, value: str, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        raise AeError(f"{value!r} isn't a ticket {what}.", f"Choose from: {', '.join(allowed)}.")
