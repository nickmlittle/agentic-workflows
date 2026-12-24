"""Tidying up."""

import json

import typer

from ae import commands, owner, worktrees


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    said: list[str] = []
    # Closing the agent first comes with `ae close`: nothing opens one yet.
    worktrees.finish(
        worktrees.find(name),
        said.append if as_json else typer.echo,
        owner.confirm,
        close_agent=lambda: None,
    )
    if as_json:
        typer.echo(json.dumps({"finished": name, "notes": said}, ensure_ascii=False))
