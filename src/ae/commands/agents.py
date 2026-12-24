"""What each agent is doing, and messages between them."""

from typing import Optional

import typer

from ae import commands


def list_agents(as_json: bool = commands.JSON) -> None:
    """Show agents and their status."""
    commands.not_built("list")


def send(name: str, message: str, as_json: bool = commands.JSON) -> None:
    """Message an agent."""
    commands.not_built("send")


def wait(
    names: list[str] = typer.Argument(..., metavar="NAME..."),
    timeout: Optional[int] = typer.Option(None, "--timeout", min=1, help="Seconds."),
    as_json: bool = commands.JSON,
) -> None:
    """Return when an agent is done, stopped or needs the owner."""
    commands.not_built("wait")


def hook(event: str) -> None:
    """Record what an agent is doing. AI tools call this themselves."""
    commands.not_built("hook")
