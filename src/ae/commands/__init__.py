"""One file per group of commands, so tickets built at once rarely share a file.

`ae.cli` registers them. A command refuses by raising `AeError`.
"""

from __future__ import annotations

import json

import typer
from typer.core import TyperCommand

from ae.errors import AeError

JSON = typer.Option(False, "--json", help="Answer in JSON, for agents.")


class Command(TyperCommand):
    """Turns an `AeError` into plain words, or JSON when the command was given --json."""

    def invoke(self, ctx: typer.Context) -> object:
        try:
            return super().invoke(ctx)
        except AeError as error:
            if ctx.params.get("as_json"):
                answer = {"error": str(error), "next_step": error.next_step}
                typer.echo(json.dumps(answer, ensure_ascii=False))
            else:
                typer.echo(str(error), err=True)
                if error.next_step:
                    typer.echo(error.next_step, err=True)
            raise typer.Exit(1) from error


def not_built(name: str) -> None:
    raise AeError(f"`ae {name}` isn't built yet.")
