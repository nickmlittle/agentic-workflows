"""Opening agents, going to them and closing them."""

import json
import os
from contextlib import suppress
from enum import Enum
from typing import Optional, Tuple

import typer

from ae import (
    agents,
    briefing,
    commands,
    owner,
    projects,
    settings,
    terminals,
    tools,
    worktrees,
)
from ae.errors import AeError
from ae.status import STOPPED


class Role(str, Enum):
    developer = "developer"
    designer = "designer"
    reviewer = "reviewer"


class Level(str, Enum):
    everyday = "everyday"
    risky = "risky"


def start(
    project: Optional[str] = typer.Argument(None, help="Leave it out for the one you're in."),
) -> None:
    """Open the project's lead, or go to it."""
    owner.must_be_here(
        "Only the owner can open a lead, at a terminal.",
        "The owner can run `ae start` in a terminal of their own.",
    )
    chosen, tool, terminal = _choices()
    project = worktrees.as_on_disk(project) if project else _project_here(chosen)
    name = f"{project}-{agents.LEAD}"
    task = agents.has_name(name, agents.LEAD)
    if task:
        short = name[len(task.project_name) + 1 :]
        raise AeError(
            f"A task of {task.project_name} is called {name}, as this lead would be.",
            f"First finish it, with `ae finish {short}` in the folder of {task.project_name}.",
        )
    lead = agents.lead_of(project)
    if lead and lead.status != STOPPED and lead.window:
        agents.focus(lead.name)
        typer.echo(f"{lead.name} is already open.")
        return
    projects.settings_for(project)
    folder = worktrees.main_checkout(project)
    kept = chosen.for_tool(tool.name)
    begin = tools.Start(
        name=name,
        folder=folder,
        # Also when it picks up its conversation, as the settings may have changed since.
        message=briefing.first_message(tool, project, agents.LEAD),
        model=kept.everyday.model,
        effort=kept.everyday.effort,
        permissions=kept.permissions,
    )
    resume = bool(lead) and _can_resume(lead, begin, tool) and _wants_to_resume(project)
    if not lead:
        typer.echo(f"If you've opened a lead for {project} by hand, close it: ae can't see that one.")
    agent = agents.launch(tool, begin, folder, terminal, agents.LEAD, resume=resume)
    with suppress(AeError):  # it's open, which is what matters
        agents.focus(agent.name)
    if resume and agents.ended_at_once(agent.name):
        raise AeError(
            f"{tool.label} couldn't pick up that conversation. It may have deleted it.",
            "Run `ae start` again and choose a new one.",
        )
    typer.echo(f"Opened {agent.name} in {terminal.label}.")


def _can_resume(lead: agents.Agent, begin: tools.Start, tool: tools.Tool) -> bool:
    """Only a conversation known to be the lead's: the latest in the folder may be the owner's."""
    if not lead.session or lead.tool != tool.name:
        return False
    with suppress(OSError):
        return os.path.samefile(lead.folder, begin.folder)
    return False


def _wants_to_resume(project: str) -> bool:
    choices = [
        projects.questionary.Choice("Pick up its conversation where it stopped", True),
        projects.questionary.Choice("Start a new conversation: it reads the tickets", False),
    ]
    return projects.select(f"The lead of {project} was open before.", choices).unsafe_ask()


def _choices() -> Tuple[settings.Settings, tools.Tool, terminals.Terminal]:
    chosen = settings.load_settings()
    if not chosen.is_set_up:
        raise AeError("ae isn't set up yet.", "Run `ae setup`.")
    return chosen, tools.get(chosen.tool), terminals.get(chosen.terminal)


def _project_here(chosen: settings.Settings) -> str:
    project = worktrees.project_here(chosen.projects_path)
    if not project:
        raise AeError(
            f"This folder isn't in a project in {chosen.projects_path}.",
            "Run this in the project's folder.",
        )
    return project


def open_agent(
    name: str,
    ticket: Optional[str] = typer.Option(None, "--ticket"),
    role: Role = typer.Option(Role.developer, "--role"),
    level: Level = typer.Option(Level.everyday, "--level"),
    as_json: bool = commands.JSON,
) -> None:
    """Make a worktree and open an agent there."""
    chosen, tool, terminal = _choices()
    project = _project_here(chosen)
    full_name = worktrees.folder_for(project, name)
    if name.casefold() == agents.LEAD or agents.has_name(full_name, role.value):
        raise AeError(f"{full_name} is what a lead is called.", "Choose another name.")
    ticket = ticket or ""
    kept = chosen.for_tool(tool.name)
    choice = kept.reviews if role is Role.reviewer else getattr(kept, level.value)
    # Before the worktree, so that a refusal leaves nothing behind.
    message = briefing.first_message(tool, project, role.value, ticket)
    said: list[str] = []
    tree = worktrees.make(project, name, said.append if as_json else typer.echo)
    start = tools.Start(
        name=tree.folder.name,
        folder=tree.folder,
        message=message,
        model=choice.model,
        effort=choice.effort,
        permissions=kept.permissions,
    )
    try:
        agent = agents.launch(tool, start, tree.main, terminal, role.value, ticket)
    except AeError as error:
        next_step = f"{error.next_step} {tree.folder} is there: the same command will use it."
        raise AeError(str(error), next_step.strip()) from error
    if as_json:
        _answer({"name": agent.name, "status": agent.doing, "folder": agent.folder, "notes": said})
    else:
        typer.echo(f"Opened {agent.name} in {terminal.label}.")


def focus(name: str, as_json: bool = commands.JSON) -> None:
    """Go to an agent."""
    agent = agents.focus(name)
    if as_json:
        _answer({"name": agent.name, "status": agent.doing})


def close(name: str, as_json: bool = commands.JSON) -> None:
    """Close an agent."""
    agent = agents.find(name)
    is_lead = agent.role == agents.LEAD
    if is_lead and os.environ.get("AE_AGENT"):
        raise AeError(
            f"Only the owner can close {agent.name}, as only they can open it again.",
            "Ask the owner to run the same command.",
        )
    agent = agents.close(agent.name)
    if as_json:
        _answer({"name": agent.name, "status": agent.doing})
    elif is_lead:
        typer.echo(f"Closed {agent.name}. `ae start` opens it again.")
    else:
        typer.echo(f"Closed {agent.name}. Its folder is still there.")


def _answer(answer: dict) -> None:
    typer.echo(json.dumps(answer, ensure_ascii=False))
