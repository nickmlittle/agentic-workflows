"""One file per group of commands, so tickets built at once rarely share a file.

`ae.cli` registers them. A command refuses by raising `AeError`.
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Iterator

import typer
from typer.core import TyperCommand, TyperGroup

from ae.errors import AeError

JSON = typer.Option(False, "--json", help="Answer in JSON, for agents.")


class Command(TyperCommand):
    """Turns an `AeError` into plain words, or JSON when the command was given --json."""

    def invoke(self, ctx: typer.Context) -> object:
        with _refusals(ctx):
            return super().invoke(ctx)


class Group(TyperGroup):
    """The same for `ae` with no command, which is the control panel."""

    def invoke(self, ctx: typer.Context) -> object:
        with _refusals(ctx):
            return super().invoke(ctx)


def complain(error: AeError) -> None:
    typer.echo(str(error), err=True)
    if error.next_step:
        typer.echo(error.next_step, err=True)


@contextmanager
def _refusals(ctx: typer.Context) -> Iterator[None]:
    try:
        yield
    except AeError as error:
        if ctx.params.get("as_json"):
            answer = {"error": str(error), "next_step": error.next_step}
            typer.echo(json.dumps(answer, ensure_ascii=False))
        else:
            complain(error)
        raise typer.Exit(1) from error

