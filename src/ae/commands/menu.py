"""What typing `ae` opens. Each item does what a command does, for someone who hasn't learned them."""

from __future__ import annotations

from pathlib import Path

import typer

from ae import agents, commands, owner, projects, settings, worktrees
from ae.commands import setup, terminals
from ae.commands import worktrees as tidying
from ae.errors import AeError
from ae.status import NEEDS_YOU, STOPPED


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
        ("What's running", "jump to one, close it, open it again", _whats_running),
        ("Tidy up", "remove finished worktrees", _tidy_up),
        ("Setup", "AI tools, terminal, defaults", lambda: setup.setup(None, False)),
    )
    projects.pick("ae", [(f"{name:<18}{about}", do) for name, about, do in items])()


def _start_work() -> None:
    terminals.start(_pick_project())


def _quick_task() -> None:
    project = _pick_project()
    name = projects.text(
        "Name the task:",
        qmark="",
        validate=lambda typed: worktrees.can_be_named(terminals.dashed(typed))
        or "Use letters, digits and dashes, such as fix-login.",
    )
    terminals.task(name.unsafe_ask(), project)


def _whats_running() -> None:
    projects_folder = settings.load_settings().projects_path
    shown = [
        agent
        for agent in map(agents.refresh, agents.everyone())
        # A lead has no worktree: Start work opens it again.
        if agent.doing != STOPPED or agents.is_in(agent, projects_folder / agent.name)
    ]
    if not shown:
        typer.echo("Nothing is running.")
        return
    shown.sort(key=lambda agent: (agent.doing == STOPPED, agent.doing != NEEDS_YOU))
    # What it's doing comes first, as a long name may be cut off.
    choices = [(f"{agent.doing:{len(NEEDS_YOU)}}  {agent.name}", agent) for agent in shown]
    if all(agent.doing == STOPPED for agent in shown):
        typer.echo("Nothing is running. These have stopped, and can be opened again.")
    agent = projects.pick("Which one?", choices)
    if agent.doing == STOPPED:
        terminals.open_again(agent)
        return
    do = projects.pick(agent.name, [("Go to it", terminals.focus), ("Close it", terminals.close)])
    do(agent.name, False)


def _tidy_up() -> None:
    ready, left = [], []
    for project in _projects():
        try:
            some_ready, some_left = _look_at(project)
        except (AeError, OSError) as error:  # it shouldn't stop the others
            left.append((project, str(error)))
            continue
        ready += some_ready
        left += some_left
    if left:
        typer.echo("\nThese stay:")
        for name, why in left:
            typer.echo(f"  {name}: {why.splitlines()[0].rstrip(':')}")
        typer.echo("To remove one anyway, run `ae finish <name>` in its project's folder. It closes")
        typer.echo("the agent there, and refuses if git has something to lose.\n")
    if not ready:
        typer.echo("There's nothing to tidy up.")
        return
    chosen = projects.checkbox(
        "Which may go?",
        choices=[projects.questionary.Choice(title, tree) for title, tree in ready],
        qmark="",
        pointer=owner.POINTER,
        instruction="(space to tick, enter to remove, ctrl-c to leave)",
    ).unsafe_ask()
    if not chosen:
        typer.echo("None was ticked, so nothing was removed.")
    failed = False
    for tree in chosen:

        def check() -> None:
            """It may have been given work since the list was made."""
            why = tidying.may_be_in_use(tree)
            if why:
                raise AeError(f"{tree.folder.name} stays: {why}.")

        try:
            check()
            tidying.finish_tree(tree, typer.echo, check)
        except AeError as error:
            failed = True
            commands.complain(error)
    if failed:
        raise typer.Exit(1)


def _look_at(project: str) -> tuple[list, list]:
    """A project's worktrees: how each that may go reads, and why each other one stays."""
    # In a project ae hasn't asked about, its work may have to stay here, so don't fetch.
    trees = worktrees.made_for(project) if settings.load_project(project) else []
    if not trees:
        return [], []
    typer.echo(f"Looking at {project}...")
    base = worktrees.base_of(project)
    ready, left = [], []
    for tree in trees:
        name, asks = tree.folder.name, []
        try:
            why = tidying.may_be_in_use(tree) or worktrees.why_not_finished(
                tree, base, lambda question, answer: asks.append(answer)
            )
        except (AeError, OSError) as error:
            why = str(error)
        if why:
            left.append((name, why.replace(f"{tree.folder} ", "")))
        else:
            unsure = "   GitHub can't say whether it's merged" if asks else ""
            ready.append((name + unsure, tree))
    return ready, left


def _pick_project() -> str:
    folder = settings.load_settings().projects_path
    names = _projects()
    if not names:
        raise AeError(
            f"There's no repo in {folder}.",
            "Put one there, or choose another projects folder in Setup.",
        )
    return projects.pick("Which project?", [(name, name) for name in names])


def _projects() -> list[str]:
    """Every repo in the projects folder, the one used last first."""
    used: dict[str, float] = {}
    for agent in agents.everyone():
        used[agent.project] = max(agent.since, used.get(agent.project, 0))

    def last_used(main: Path) -> float:
        return max(worktrees.last_changed(main), used.get(str(main), 0))

    mains = worktrees.main_checkouts()
    return [main.name for main in sorted(mains, key=last_used, reverse=True)]
