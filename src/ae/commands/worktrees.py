"""Tidying up."""

import json
import os
from contextlib import suppress
from pathlib import Path

import typer

from ae import agents, commands, owner, worktrees


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    said: list[str] = []
    tree = worktrees.find(name)
    closed: list[str] = []

    def close_agents() -> None:
        for agent in _agents_in(tree.folder):
            agents.close(agent)
            closed.append(agent)

    worktrees.finish(
        tree,
        said.append if as_json else typer.echo,
        owner.confirm,
        close_agent=close_agents,
    )
    for agent in closed:  # or the next task of the same name would seem to be this one
        agents.forget(agent)
    if as_json:
        typer.echo(json.dumps({"finished": name, "notes": said}, ensure_ascii=False))


def _agents_in(folder: Path) -> list[str]:
    """By folder, as an agent somewhere else may have this worktree's name."""
    found = []
    for agent in agents.everyone():
        # Not by comparing paths: capitals don't count in most folder names, but do in those.
        with suppress(OSError):
            if os.path.samefile(agent.folder, folder):
                found.append(agent.name)
    return found
