"""Opening agents, going to them and closing them."""

import json
import os
import re
from contextlib import suppress
from enum import Enum
from pathlib import Path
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


PICKED_UP, NEW = "picked up", "new"  # an agent's conversation
AFTERWARDS = {PICKED_UP: ", and picked up its conversation", NEW: ", with a new conversation"}

NEW_OPTION = typer.Option(
    False, "--new", help="Start a new conversation, even if it could pick up its last one."
)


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
    resume = (
        lead is not None
        and not agents.why_not_pick_up(lead, tool, folder, agents.LEAD, "")
        and _wants_to_pick_up(f"The lead of {project}", ": it reads the tickets")
    )
    if not lead:
        typer.echo(f"If you've opened a lead for {project} by hand, close it: ae can't see that one.")
    agent = agents.launch(
        tool,
        begin,
        folder,
        terminal,
        agents.LEAD,
        resume=resume,
        last_run=lead.run if lead else "",
    )
    with suppress(AeError):  # it's open, which is what matters
        agents.focus(agent.name)
    if resume and agents.ended_at_once(agent.name):
        raise AeError(
            f"{tool.label} couldn't pick up that conversation. It may have deleted it.",
            "Run `ae start` again and choose a new one.",
        )
    typer.echo(f"Opened {agent.name} in {terminal.label}.")


def _wants_to_pick_up(who: str, instead: str = "") -> bool:
    choices = [
        ("Pick up its conversation where it stopped", True),
        (f"Start a new conversation{instead}", False),
    ]
    return projects.pick(f"{who} was open before.", choices)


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
    role: Optional[Role] = typer.Option(
        None, "--role", help="Unless said, as last time if it wasn't a reviewer, or else a developer."
    ),
    level: Optional[Level] = typer.Option(
        None, "--level", help="Unless said, as last time, or else everyday."
    ),
    new: bool = NEW_OPTION,
    as_json: bool = commands.JSON,
) -> None:
    """Make a worktree and open an agent there, or open one again that has stopped."""
    chosen, _, terminal = _choices()
    project = _project_here(chosen)
    _must_not_be_a_lead(project, name)
    said: list[str] = []
    tell = said.append if as_json else typer.echo
    asked = {"ticket": ticket, "role": role and role.value, "level": level and level.value}
    agent, conversation = _open(project, name, tell, new=new, may_ask=not as_json, **asked)
    if as_json:
        answer = {"name": agent.name, "status": agent.doing, "folder": agent.folder}
        _answer({**answer, "conversation": conversation or NEW, "notes": said})
    else:
        _say_opened(agent, terminal, conversation)


def open_again(agent: agents.Agent) -> None:
    """Open one that has stopped, for the owner in the menu, and go to it."""
    _, _, terminal = _choices()
    project = agent.project_name
    name = worktrees.name_in(project, Path(agent.folder))
    pull_request = re.fullmatch(r"pr-([1-9]\d*)", name)
    if agent.role == agents.REVIEWER and not agent.ticket and pull_request:
        _review(project, int(pull_request[1]))
    else:
        last = {"ticket": agent.ticket, "role": agent.role, "level": agent.level}
        _show(*_open(project, name, typer.echo, **last), terminal)


def task(
    name: str,
    project: Optional[str] = typer.Option(None, "--project", help="If you aren't in its folder."),
    new: bool = NEW_OPTION,
) -> None:
    """Open one agent for a quick task: no lead, no ticket."""
    chosen, _, terminal = _choices()
    project = worktrees.as_on_disk(project) if project else _project_here(chosen)
    name = dashed(name)
    if not worktrees.can_be_named(name):
        raise AeError(f"{name!r} can't be a task's name.", "Use letters, digits and dashes.")
    _must_not_be_a_lead(project, name)
    projects.settings_for(project)
    _show(*_open(project, name, typer.echo, role=agents.TASK, ticket="", new=new), terminal)


def review(pr: int = typer.Argument(..., min=1, help="The pull request's number.")) -> None:
    """Open an agent to review a pull request."""
    chosen, _, _ = _choices()
    _review(_project_here(chosen), pr)


def _review(project: str, pr: int) -> None:
    chosen, tool, terminal = _choices()
    name = f"pr-{pr}"
    _must_not_be_a_lead(project, name)
    if projects.settings_for(project).local_main:
        raise AeError(
            f"The work of {project} stays on this laptop, so it has no pull requests.",
            "To have a branch reviewed, use `ae open <name> --role reviewer`.",
        )
    before = agents.last(worktrees.folder_for(project, name))
    commit, base = worktrees.pull_request(project, pr)
    message = briefing.pull_request(project, pr, commit, base, name)
    choice = chosen.for_tool(tool.name).reviews
    agent = _make_and_launch(project, name, agents.REVIEWER, message, choice, typer.echo)
    _show(agent, NEW if before else "", terminal)


def dashed(name: str) -> str:
    """What was typed as a name, such as "tidy the header", as one that a branch can have."""
    return "-".join(name.split())


def _must_not_be_a_lead(project: str, name: str) -> None:
    full_name = worktrees.folder_for(project, name)
    if name.casefold() == agents.LEAD or agents.has_name(full_name, ""):
        raise AeError(f"{full_name} is what a lead is called.", "Choose another name.")


def _open(
    project: str,
    name: str,
    tell: worktrees.Tell,
    ticket: Optional[str] = None,
    role: Optional[str] = None,
    level: Optional[str] = None,
    new: bool = False,
    may_ask: bool = True,
) -> Tuple[agents.Agent, str]:
    """Open a task's agent, and say what became of its conversation. Empty if it never had one.

    An agent that has stopped picks up its last one if it can, unless the owner is here and
    chooses otherwise. What isn't said about it is as it was then, if this is the same work.
    """
    chosen, tool, _ = _choices()
    folder = worktrees.folder_of(project, name)
    before = agents.last(folder.name)
    if before and agents.is_in(before, folder):
        ticket = before.ticket if ticket is None else ticket
        # Not a reviewer: whoever opens a branch by its name alone means the one who works on it.
        if role is None and ticket == before.ticket and before.role != agents.REVIEWER:
            role = before.role
        if (role, ticket) == (before.role, before.ticket):
            level = level or before.level
    role, ticket, level = role or Role.developer.value, ticket or "", level or Level.everyday.value

    may_ask = may_ask and owner.can_be_asked()
    pick_up = False
    if before and not new:
        why_not = agents.why_not_pick_up(before, tool, folder, role, ticket)
        if why_not:
            tell(f"{before.name} starts a new conversation: {why_not}.")
        else:
            instead = ": it reads the ticket" if ticket else ""
            pick_up = not may_ask or _wants_to_pick_up(before.name, instead)

    # Before the worktree, so that a refusal leaves nothing behind.
    if role == agents.TASK:
        about = ""
        if may_ask and not pick_up:
            question = "What should it do? (or leave empty, and tell it there)"
            about = projects.text(question, qmark="").unsafe_ask()
        message = briefing.quick_task(project, name, about, pick_up)
    else:
        message = briefing.first_message(tool, project, role, ticket, pick_up)
    kept = chosen.for_tool(tool.name)
    choice = kept.reviews if role == agents.REVIEWER else getattr(kept, level)
    last_run = before.run if before and pick_up else ""
    agent = _make_and_launch(project, name, role, message, choice, tell, ticket, level, last_run)
    if pick_up and agents.ended_at_once(agent.name):
        raise AeError(
            f"{tool.label} couldn't pick up the conversation of {agent.name}. "
            "It may have deleted it.",
            f"To start a new one, run `ae open {name} --new` in the project's folder.",
        )
    if not before:
        return agent, ""
    return agents.get(agent.name), PICKED_UP if pick_up else NEW


def _make_and_launch(
    project: str,
    name: str,
    role: str,
    message: str,
    choice: settings.Choice,
    tell: worktrees.Tell,
    ticket: str = "",
    level: str = "",
    last_run: str = "",
) -> agents.Agent:
    """`last_run` is the one whose conversation it picks up."""
    chosen, tool, terminal = _choices()
    tree = worktrees.make(project, name, tell)
    start = tools.Start(
        name=tree.folder.name,
        folder=tree.folder,
        message=message,
        model=choice.model,
        effort=choice.effort,
        permissions=chosen.for_tool(tool.name).permissions,
    )
    try:
        return agents.launch(
            tool, start, tree.main, terminal, role, ticket, bool(last_run), level, last_run
        )
    except AeError as error:
        next_step = f"{error.next_step} {tree.folder} is there: the same command will use it."
        raise AeError(str(error), next_step.strip()) from error


def _show(agent: agents.Agent, conversation: str, terminal: terminals.Terminal) -> None:
    if owner.can_be_asked():
        with suppress(AeError):  # it's open, which is what matters
            agents.focus(agent.name)
    _say_opened(agent, terminal, conversation)


def _say_opened(agent: agents.Agent, terminal: terminals.Terminal, conversation: str) -> None:
    how = AFTERWARDS.get(conversation, "")
    typer.echo(f"Opened {agent.name} in {terminal.label}{how}.")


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
