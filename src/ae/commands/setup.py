"""Setting up a laptop."""

import typer

from ae import commands


def setup(
    defaults: bool = typer.Option(False, "--defaults", help="Accept every suggestion."),
) -> None:
    """Choose AI tools, terminal and defaults."""
    commands.not_built("setup")
