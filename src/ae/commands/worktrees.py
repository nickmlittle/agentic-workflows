"""Tidying up."""

import json
import os
from contextlib import suppress
from pathlib import Path
from typing import Callable

import typer

from ae import agents, commands, owner, worktrees
from ae.errors import AeError
from ae.status import NEEDS_YOU, STARTING, UNKNOWN, WORKING


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    said: list[str] = []
    try:
        tree = worktrees.find(name)
    except AeError as error:
        lead = _lead_called(name)
        if not lead:
            raise
        raise AeError(
            f"{error} A lead works in the main checkout, which ae never removes.",
            f"The owner can close it with `ae close {lead}`.",
        ) from error
    finish_tree(tree, said.append if as_json else typer.echo)
    if as_json:
        typer.echo(json.dumps({"finished": name, "notes": said}, ensure_ascii=False))


def finish_tree(
    tree: worktrees.Worktree, tell: worktrees.Tell, check: Callable[[], None] = lambda: None
) -> None:
    """`check` can still refuse just before the agent is closed, as getting there can take a while."""
    closed: list[str] = []

    def close_agents() -> None:
        check()
        for agent in _agents_in(tree.folder):
            agents.close(agent)
            closed.append(agent)

    worktrees.finish(tree, tell, owner.confirm, close_agent=close_agents)
    for agent in closed:  # or the next task of the same name would seem to be this one
        agents.forget(agent)


def may_be_in_use(tree: worktrees.Worktree) -> str:
    """Why this shouldn't be offered to the owner. Empty if its agent is known to be idle.

    git can't tell: a task that has only begun has no commits, so nothing to lose.
    """
    names = _agents_in(tree.folder)
    if not names:
        return "ae has no agent there, so it can't tell whether it's in use"
    why = {
        STARTING: "its agent is starting",
        WORKING: "its agent is working",
        NEEDS_YOU: "its agent needs you",
        UNKNOWN: "ae can't tell what its agent is doing",
    }
    doing = [agents.refresh(agents.get(name)).doing for name in names]
    return next((why[one] for one in doing if one in why), "")


def _lead_called(name: str) -> str:
    """The whole name of the lead that's meant. Empty if none is."""
    if name.casefold() == agents.LEAD:
        with suppress(AeError):
            return agents.find(agents.LEAD).name
        return ""
    leads = (agent.name for agent in agents.everyone() if agent.role == agents.LEAD)
    return next((lead for lead in leads if lead.casefold() == name.casefold()), "")


def _agents_in(folder: Path) -> list[str]:
    """By folder, as an agent somewhere else may have this worktree's name."""
    found = []
    for agent in agents.everyone():
        # Not by comparing paths: capitals don't count in most folder names, but do in those.
        with suppress(OSError):
            if os.path.samefile(agent.folder, folder):
                found.append(agent.name)
    return found
