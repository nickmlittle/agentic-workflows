"""Tickets, whichever store is in use."""

from ae import commands


def list_tickets(as_json: bool = commands.JSON) -> None:
    """Show the tickets."""
    commands.not_built("ticket list")


def show(ticket: str, as_json: bool = commands.JSON) -> None:
    """Show one ticket and its comments."""
    commands.not_built("ticket show")


def new(title: str, as_json: bool = commands.JSON) -> None:
    """Write a ticket."""
    commands.not_built("ticket new")


def comment(ticket: str, text: str, as_json: bool = commands.JSON) -> None:
    """Add a comment to a ticket."""
    commands.not_built("ticket comment")


def status(ticket: str, status: str, as_json: bool = commands.JSON) -> None:
    """Change a ticket's status."""
    commands.not_built("ticket status")


def link(ticket: str, as_json: bool = commands.JSON) -> None:
    """Say which ticket this one belongs to or waits for."""
    commands.not_built("ticket link")
