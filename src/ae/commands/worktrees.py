"""Tidying up."""

import json
import os

import typer

from ae import agents, commands, owner, worktrees


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    said: list[str] = []
    tree = worktrees.find(name)
    worktrees.finish(
        tree,
        said.append if as_json else typer.echo,
        owner.confirm,
        close_agent=lambda: _agent_in(tree) and agents.close(tree.folder.name),
    )
    if _agent_in(tree):  # or the next task of the same name would seem to be this one
        agents.forget(tree.folder.name)
    if as_json:
        typer.echo(json.dumps({"finished": name, "notes": said}, ensure_ascii=False))


def _agent_in(tree: worktrees.Worktree) -> bool:
    """Whether `ae` opened an agent there, rather than somewhere else under the same name."""
    agent = next((a for a in agents.everyone() if a.name == tree.folder.name), None)
    if agent is None:
        return False
    return os.path.realpath(agent.folder) == os.path.realpath(tree.folder)

