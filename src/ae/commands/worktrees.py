"""Tidying up."""

from ae import commands


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    commands.not_built("finish")
