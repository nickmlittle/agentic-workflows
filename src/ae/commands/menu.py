"""What typing `ae` opens: the control panel, for someone who hasn't learned the commands."""

from __future__ import annotations

import os
import sys
from contextlib import suppress
from pathlib import Path

import typer

from ae import files, owner, pages, panel, settings, terminals, tickets, tools
from ae.commands import setup
from ae.errors import AeError
from ae.overview import look


def menu(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand:
        return
    if not owner.can_be_asked():
        typer.echo(ctx.get_help())
        return
    if not settings.load_settings().is_set_up:
        setup.setup(None, False)
        if not settings.load_settings().is_set_up:
            return
    _load_everything()
    os.chdir(Path.home())  # or Windows couldn't remove the folder `ae` was started in
    with _known_to_be_open():
        here = pages.new(look(ask_terminals=False))
        panel.run(here)
    if here.message:
        typer.echo(here.message)
    typer.echo(pages.goodbye(here))


def _known_to_be_open():
    """For the installers: Windows can't replace `ae` while a panel runs."""
    folder = settings.data_dir() / "panels"
    for note in folder.glob("*.txt"):
        with suppress(OSError, ValueError):
            if not _may_be_open(note):
                note.unlink()
    return files.noted(folder / f"{os.getpid()}.txt", "An open ae panel.\n")


def _may_be_open(note: Path) -> bool:
    """A panel whose window was closed leaves its note behind."""
    if sys.platform == "win32":
        return False  # an open one can't be removed. Asking as below would stop it.
    try:
        os.kill(int(note.stem), 0)
    except ProcessLookupError:
        return False
    return True


def _load_everything() -> None:
    """Now, as an upgrade may replace the files while the panel is open."""
    for kind in (tools, terminals, tickets):
        for name in kind.NAMES:
            with suppress(AeError):
                kind.load(kind.__name__, kind.NAMES, name, "")
