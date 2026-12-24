"""Opening agents, going to them and closing them."""

from enum import Enum
from typing import Optional

import typer

from ae import commands


class Role(str, Enum):
    developer = "developer"
    designer = "designer"
    reviewer = "reviewer"


class Level(str, Enum):
    everyday = "everyday"
    risky = "risky"


def open_agent(
    name: str,
    ticket: Optional[str] = typer.Option(None, "--ticket"),
    role: Role = typer.Option(Role.developer, "--role"),
    level: Level = typer.Option(Level.everyday, "--level"),
    as_json: bool = commands.JSON,
) -> None:
    """Make a worktree and open an agent there."""
    commands.not_built("open")


def focus(name: str, as_json: bool = commands.JSON) -> None:
    """Go to an agent."""
    commands.not_built("focus")


def close(name: str, as_json: bool = commands.JSON) -> None:
    """Close an agent."""
    commands.not_built("close")
