"""Setting up a laptop, and checking it."""

from __future__ import annotations

from typing import Optional

import typer

from ae import checks, owner, projects, screen
from ae import setup as laptop_setup
from ae.checks import Laptop, Look, tick
from ae.errors import AeError
from ae.settings import Settings, data_dir, load_project, load_settings, save_settings, settings_path
from ae.terminals import vscode_gone

LOOKING = "Looking at what's on this laptop..."


def setup(
    project: Optional[str] = typer.Argument(
        None, help="Answer the questions about this project instead."
    ),
    defaults: bool = typer.Option(False, "--defaults", help="Accept every suggestion."),
) -> None:
    """Choose AI tools, terminal and defaults."""
    if project is not None:
        if defaults:
            raise AeError(
                "--defaults doesn't answer the questions about a project.",
                f"The owner can run `ae setup {project}`.",
            )
        projects.ask(project)
        return
    if not defaults:
        owner.must_be_here(
            "The setup screen needs the owner, at a terminal.",
            "`ae setup --defaults` accepts the suggestions without a screen.",
        )
    saved = load_settings()
    typer.echo(LOOKING)
    laptop = checks.look()
    chosen = laptop_setup.suggest(saved, laptop)
    if defaults:
        laptop_setup.add(chosen, laptop, owner.agree if owner.can_be_asked() else None, typer.echo)
        if _save(chosen, laptop):
            raise typer.Exit(1)
        return
    message = "" if saved.is_set_up else "These are suggestions. Press s to accept them."
    start = "tool"
    while True:
        answer = screen.ask(laptop, chosen, message, start)
        if answer is None:
            typer.echo("No settings were saved.")
            return
        chosen = answer
        try:
            laptop_setup.add(chosen, laptop, owner.agree, typer.echo)
            break
        except AeError as error:
            # Such as a policy that blocks what's added: another terminal can be chosen.
            message = f"Not saved yet. {error} {error.next_step}".strip()
            start = "terminal"
    _save(chosen, laptop)


def doctor() -> None:
    """Check what's on this laptop."""
    settings = load_settings()
    laptop = checks.look()
    typer.echo(f"ae doctor, on {laptop.system}")
    _list("AI tools", laptop.tools, settings.tool)
    _list("Where agents open", laptop.terminals, settings.terminal)
    typer.echo("\nAlso needed")
    for program in (laptop.git, laptop.gh):
        typer.echo(f"  {tick(program.runs)} {program.name:<17}{program.says}")
    if not laptop.gh.runs:
        typer.echo(f"    Without gh: {checks.WITHOUT_GH}")
    typer.echo("\nSettings")
    done = "" if settings.is_set_up else "   (not set up yet: run `ae setup`)"
    typer.echo(f"  {settings_path()}{done}")
    note = laptop_setup.folder_note(settings.projects_folder)
    typer.echo(f"  Projects folder: {settings.projects_folder}{note and f'   ({note})'}")
    if laptop.system == "macOS":
        from ae.service import looking  # the service is slow to load, and a hook never needs it

        typer.echo("\nLooking at screens")
        why = looking.why_not()
        typer.echo(f"  {tick(not why)} {why or 'ae can take pictures.'}")


def remove_vscode() -> None:
    """Take ae's old extension out of VS Code. The installer runs this."""
    vscode_gone.remove(typer.echo)


def screens_set_up() -> None:
    """Make what ae looks at a screen with, on a Mac with Docker. It fetches from the internet."""
    owner.must_be_here(
        "Only the owner makes this, at a terminal, as it fetches from the internet.",
        "Ask them to run `ae screens set-up`.",
    )
    from ae.service import app_of, known, looking

    projects_folder = load_settings().projects_path
    found = {}
    for name in known.names():
        here = load_project(name)
        if here and here.page_setup.strip():
            found[name] = (projects_folder / name, here.page_setup)
    found.update(app_of.said_yes_to(data_dir()))
    wanted = []
    for name, (main, command) in found.items():
        typer.echo(f"{name}: its page is made ready with `{command}`.")
        wanted.append((name, main, command))
    if failed := looking.set_up(wanted, say=typer.echo):
        typer.echo("\nNot all of it could be made:\n" + "\n".join(f"- {one}" for one in failed))
        raise typer.Exit(1)
    typer.echo("\nMade.")


def _list(title: str, looks: tuple[Look, ...], chosen: str) -> None:
    typer.echo(f"\n{title}")
    if not looks:
        typer.echo("  none that this version of ae supports yet")
    for look in looks:
        says = " · ".join(filter(None, (look.version, look.says)))
        mine = "   (your choice)" if look.name == chosen else ""
        typer.echo(f"  {tick(look.usable)} {look.label:<17}{says}{mine}")
        by_hand = look.module.cannot.items() if look.usable else ()
        for line in (look.help, *look.notes, *(f"It can't {what}. {how}" for what, how in by_hand)):
            if line:
                typer.echo(f"    {line}")


def _save(settings: Settings, laptop: Laptop) -> list[str]:
    save_settings(settings)
    tool = checks.named(laptop.tools, settings.tool)
    terminal = checks.named(laptop.terminals, settings.terminal)
    typer.echo(f"Saved: {tool.label}, opening in {terminal.label}." if tool and terminal else "Saved.")
    if not laptop.gh.runs:
        typer.echo(f"Without gh: {checks.WITHOUT_GH}.")
    problems = laptop_setup.missing(settings, laptop)
    if problems:
        typer.echo("\n".join(["Still to do:", *(f"- {p}" for p in problems)]))
    return problems
