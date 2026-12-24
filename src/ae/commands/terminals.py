"""Opening agents, going to them and closing them."""

import json
from enum import Enum
from typing import Optional

import typer

from ae import agents, briefing, commands, settings, terminals, tools, worktrees
from ae.errors import AeError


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
    chosen = settings.load_settings()
    if not chosen.is_set_up:
        raise AeError("ae isn't set up yet.", "Run `ae setup`.")
    tool, terminal = tools.get(chosen.tool), terminals.get(chosen.terminal)
    project = worktrees.project_here(chosen.projects_path)
    if not project:
        raise AeError(
            f"This folder isn't in a project in {chosen.projects_path}.",
            "Run this in the project's folder.",
        )
    ticket = ticket or ""
    kept = chosen.for_tool(tool.name)
    choice = kept.reviews if role is Role.reviewer else getattr(kept, level.value)
    # Before the worktree, so that a refusal leaves nothing behind.
    message = briefing.first_message(tool, project, role.value, ticket)
    said: list[str] = []
    tree = worktrees.make(project, name, said.append if as_json else typer.echo)
    start = tools.Start(
        name=tree.folder.name,
        folder=tree.folder,
        message=message,
        model=choice.model,
        effort=choice.effort,
        permissions=kept.permissions,
    )
    try:
        agent = agents.launch(tool, start, tree.main, terminal, role.value, ticket)
    except AeError as error:
        next_step = f"{error.next_step} {tree.folder} is there: the same command will use it."
        raise AeError(str(error), next_step.strip()) from error
    if as_json:
        _answer({"name": agent.name, "status": agent.doing, "folder": agent.folder, "notes": said})
    else:
        typer.echo(f"Opened {agent.name} in {terminal.label}.")


def focus(name: str, as_json: bool = commands.JSON) -> None:
    """Go to an agent."""
    agent = agents.focus(name)
    if as_json:
        _answer({"name": agent.name, "status": agent.doing})


def close(name: str, as_json: bool = commands.JSON) -> None:
    """Close an agent."""
    agent = agents.close(name)
    if as_json:
        _answer({"name": agent.name, "status": agent.doing})
    else:
        typer.echo(f"Closed {agent.name}. Its folder is still there.")


def _answer(answer: dict) -> None:
    typer.echo(json.dumps(answer, ensure_ascii=False))
