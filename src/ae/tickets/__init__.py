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
    "dropped",
)
LEVELS = ("everyday", "risky")  # how much harm a mistake could do
EVERYDAY, RISKY = LEVELS
CLOSED = ("done", "dropped")  # delivered, or never to be. The others are open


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
    level: str = EVERYDAY
    why: str = ""  # why it's risky, in a line

    def check(self) -> None:
        check_level(self.level, self.why)
        _check_details(self.title, self.type, self.priority, self.touches)
        check_status(self.status)
        check_not_dropped(self.status)


@dataclass
class Ticket(Draft):
    """Not checked when read: people edit tickets by hand too."""

    id: str = ""
    comments: list[Comment] = field(default_factory=list)


@dataclass
class Epic(Ticket):
    """With the tickets directly beneath it, also those that are closed. Of these only what they're called, what they are
    and how far they are is there for sure."""

    tickets: list[Ticket] = field(default_factory=list)


@dataclass(frozen=True)
class Kept:
    """A ticket with when it was written and closed. Either is empty where the store doesn't say."""

    ticket: Ticket
    made: str = ""  # as 2030-01-31T09:30:00Z
    closed: str = ""


@dataclass(frozen=True)
class Changes:
    """What to change in a ticket. What's None stays as it is."""

    title: str | None = None
    text: str | None = None
    type: str | None = None
    priority: str | None = None
    touches: str | None = None
    no_parent: bool = False
    not_blocked_by: tuple[str, ...] = ()
    level: str | None = None
    why: str | None = None

    def check(self) -> None:
        if self == Changes():
            raise AeError("Change what?", "See what can change with `ae ticket edit --help`.")
        _check_details(self.title, self.type, self.priority, self.touches)

    def new_level(self, now: Ticket) -> tuple[str, str] | None:
        """The ticket's level and why, once this is changed. None if neither changes."""
        if self.level is None and self.why is None:
            return None
        level = self.level or now.level
        why = self.why if self.why is not None else now.why if level == RISKY else ""
        check_level(level, why)
        return level, why.strip()

    def still_blocked_by(self, now: Ticket) -> tuple[str, ...]:
        """What the ticket goes on waiting for."""
        for other in self.not_blocked_by:
            if other not in now.blocked_by:
                raise AeError(
                    f"Ticket {now.id} doesn't wait for {other}, so nothing was changed.",
                    f"See what it waits for with `ae ticket show {now.id}`.",
                )
        return tuple(other for other in now.blocked_by if other not in self.not_blocked_by)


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
        """Every ticket that isn't done or dropped. Comments may be left out."""

    def open_with_comments(self) -> list[Ticket]:
        """The same, each with its comments."""
        return self.open_tickets()

    @abstractmethod
    def every_ticket(self) -> list[Kept]:
        """All of them, done and dropped too, with their comments, oldest first."""

    @abstractmethod
    def epics(self) -> list[Epic]:
        """Every epic that's open, oldest first, and then those that were closed lately. It gives up rather than wait long."""

    @abstractmethod
    def show(self, ticket: str) -> Ticket: ...

    def glance(self, ticket: str) -> Ticket:
        """The same, but its comments may be left out. It gives up rather than wait long."""
        return self.show(ticket)

    @abstractmethod
    def new(self, draft: Draft) -> Ticket: ...

    @abstractmethod
    def comment(self, ticket: str, text: str) -> None: ...

    @abstractmethod
    def set_status(self, ticket: str, status: str) -> None:
        """Any but dropped, which needs a reason: see `drop`."""

    @abstractmethod
    def drop(self, ticket: str, reason: str, replaced_by: tuple[str, ...] = ()) -> None:
        """Close it as not delivered. Why, and what replaces it, become a comment."""

    @abstractmethod
    def edit(self, ticket: str, changes: Changes) -> None:
        """Change only what `changes` names, and keep changes others make at the same time."""

    @abstractmethod
    def link(self, ticket: str, parent: str = "", blocked_by: tuple[str, ...] = ()) -> None:
        """Set the parent if given, and add to what the ticket waits for."""


def check_level(level: str, why: str) -> None:
    _check("level", level, LEVELS)
    if "\n" in why.strip() or "\r" in why.strip():
        raise AeError("Why it's risky has to fit on one line.")
    if level == RISKY and not why.strip():
        raise AeError(
            "A risky ticket says why, in a line, so nothing was changed.",
            'Add --why "...", or leave it everyday.',
        )
    if level != RISKY and why.strip():
        raise AeError("Only a risky ticket says why.", "Add --level risky, or leave out --why.")


def check_status(status: str) -> None:
    _check("status", status, STATUSES)


def check_not_dropped(status: str) -> None:
    if status == "dropped":
        raise AeError(
            "A ticket is only dropped with a reason.",
            'Use `ae ticket status <ticket> dropped --reason "..."`.',
        )


def why_dropped(ticket: str, reason: str, replaced_by: tuple[str, ...]) -> str:
    """The comment that says so, the same in every store."""
    if not reason.strip():
        check_not_dropped("dropped")
    if ticket in replaced_by:
        raise AeError(f"Ticket {ticket} can't replace itself.")
    others = ", ".join(f"#{other}" for other in dict.fromkeys(replaced_by))
    return f"Dropped: {reason.strip()}" + (f"\n\nReplaced by: {others}" if others else "")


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


def _check_details(
    title: str | None, type: str | None, priority: str | None, touches: str | None
) -> None:
    if title is not None and not title.strip():
        raise AeError("A ticket needs a title.")
    for what, value in (("title", title), ("touches", touches)):
        if value and len(value.splitlines()) > 1:
            raise AeError(f"A ticket's {what} must fit on one line.", "Put the rest in its text.")
    if type is not None:
        _check("type", type, TYPES)
    if priority is not None:
        _check("priority", priority, PRIORITIES)


def _check(what: str, value: str, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        raise AeError(f"{value!r} isn't a ticket {what}.", f"Choose from: {', '.join(allowed)}.")
