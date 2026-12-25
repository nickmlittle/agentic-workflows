"""One file per group of commands, so tickets built at once rarely share a file.

`ae.cli` registers them. A command refuses by raising `AeError`.
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Iterator

import typer
from typer.core import TyperCommand, TyperGroup

from ae import owner
from ae.errors import AeError
from ae.terminals import get as terminal_called  # `terminals` here is the commands
from ae.terminals import shut_out

JSON = typer.Option(False, "--json", help="Answer in JSON, for agents.")


class Command(TyperCommand):
    """Turns an `AeError` into plain words, or JSON when the command was given --json."""

    def invoke(self, ctx: typer.Context) -> object:
        with _refusals(ctx):
            try:
                return super().invoke(ctx)
            except AeError as error:
                if ctx.params.get("as_json") or not _let_in(error):
                    raise
            return super().invoke(ctx)


class Group(TyperGroup):
    """The same for `ae` with no command, which is the control panel."""

    def invoke(self, ctx: typer.Context) -> object:
        with _refusals(ctx):
            return super().invoke(ctx)


def _let_in(error: AeError) -> bool:
    """When the terminal doesn't listen to this `ae`, offer the owner to change that."""
    refused = shut_out(error)
    if not (refused and refused.question and owner.can_be_asked()):
        return False
    if not owner.agree(refused.question):
        return False
    typer.echo(terminal_called(refused.terminal).start_anywhere())
    return True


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

