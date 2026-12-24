"""What typing `ae` opens. Each item does what a command does, for someone who hasn't learned them."""

from __future__ import annotations

from pathlib import Path

import typer

from ae import agents, commands, owner, projects, settings, worktrees
from ae.commands import setup, terminals
from ae.commands import worktrees as tidying
from ae.errors import AeError
from ae.status import NEEDS_YOU, STOPPED

LEAVE = "(ctrl-c to leave)"


def menu(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand:
        return
    if not owner.can_be_asked():
        typer.echo(ctx.get_help())
        return
    if not settings.load_settings().is_set_up:
        setup.setup(None, False)
        if settings.load_settings().is_set_up:
            typer.echo("Type `ae` to start work.")
        return
    items = (
        ("Start work", "pick a project, open its lead", _start_work),
        ("Quick task", "one agent, no lead", _quick_task),
        ("What's running", "see it, jump to it, close it", _whats_running),
        ("Tidy up", "remove finished worktrees", _tidy_up),
        ("Setup", "AI tools, terminal, defaults", lambda: setup.setup(None, False)),
    )
    _pick("ae", [(f"{name:<18}{about}", do) for name, about, do in items])()


def _start_work() -> None:
    terminals.start(_pick_project())


def _quick_task() -> None:
    project = _pick_project()
    name = projects.text(
        "What's it called?",
        validate=lambda typed: worktrees.can_be_named(terminals.dashed(typed))
        or "Use letters, digits and dashes, such as fix-login.",
    )
    terminals.task(name.unsafe_ask(), project)


def _whats_running() -> None:
    everyone = [agents.refresh(agent) for agent in agents.everyone()]
    running = [agent for agent in everyone if agent.doing != STOPPED]
    if not running:
        typer.echo("Nothing is running.")
        return
    running.sort(key=lambda agent: agent.doing != NEEDS_YOU)
    width = max(len(agent.name) for agent in running)
    name = _pick(
        "Which one?", [(f"{agent.name:{width}}  {agent.doing}", agent.name) for agent in running]
    )
    do = _pick(name, [("Go to it", terminals.focus), ("Close it", terminals.close)])
    do(name, False)


def _tidy_up() -> None:
    ready, left = [], []
    for project in _projects():
        # In any other project a worktree isn't ae's, and its work may have to stay here.
        if settings.load_project(project) is None:
            continue
        trees = worktrees.made_for(project)
        if not trees:
            continue
        typer.echo(f"Looking at {project}...")
        try:
            base = worktrees.base_of(project)
        except AeError as error:
            left += [(tree, str(error)) for tree in trees]
            continue
        for tree in trees:
            try:
                why = tidying.busy(tree) or worktrees.why_not_finished(tree, base)
            except (AeError, OSError) as error:
                why = str(error)
            if why:
                left.append((tree, why))
            else:
                ready.append(tree)
    if left:
        typer.echo("\nThese stay:")
        for tree, why in left:
            reason = why.splitlines()[0].rstrip(":").replace(f"{tree.folder} ", "")
            typer.echo(f"  {tree.folder.name}: {reason}")
        typer.echo("`ae finish <name>`, in the project's folder, says more.\n")
    if not ready:
        typer.echo("There's nothing to tidy up.")
        return
    chosen = projects.checkbox(
        "Which may go?",
        choices=[projects.questionary.Choice(tree.folder.name, tree) for tree in ready],
        qmark="",
        pointer="❯",
        instruction="(space to tick, enter to remove, ctrl-c to leave)",
    ).unsafe_ask()
    if not chosen:
        typer.echo("None was ticked, so nothing was removed.")
    failed = False
    for tree in chosen:
        try:
            # It may have been given work since the list was made.
            why = tidying.busy(tree)
            if why:
                raise AeError(f"{tree.folder.name} stays: {why}")
            tidying.finish_tree(tree, typer.echo)
        except AeError as error:
            failed = True
            commands.complain(error)
    if failed:
        raise typer.Exit(1)


def _pick(question: str, choices: list) -> object:
    options = [projects.questionary.Choice(title, value) for title, value in choices]
    return projects.select(question, options, qmark="", pointer="❯", instruction=LEAVE).unsafe_ask()


def _pick_project() -> str:
    folder = settings.load_settings().projects_path
    names = _projects()
    if not names:
        raise AeError(
            f"There's no repo in {folder}.",
            "Put one there, or choose another projects folder in Setup.",
        )
    return _pick("Which project?", [(name, name) for name in names])


def _projects() -> list[str]:
    """Every repo in the projects folder, the one used last first."""
    used: dict[str, float] = {}
    for agent in agents.everyone():
        used[agent.project] = max(agent.since, used.get(agent.project, 0))

    def last_used(main: Path) -> float:
        return max(worktrees.last_changed(main), used.get(str(main), 0))

    mains = worktrees.main_checkouts()
    return [main.name for main in sorted(mains, key=last_used, reverse=True)]
