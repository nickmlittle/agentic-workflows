"""Opening agents, going to them and closing them."""

import json
import os
import re
import unicodedata
from contextlib import suppress
from dataclasses import replace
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
    tickets,
    tools,
    worktrees,
)
from ae.errors import AeError
from ae.status import NEEDS_YOU, STARTING, STOPPED, UNKNOWN, WORKING


PICKED_UP, NEW = "picked up", "new"  # an agent's conversation
AFTERWARDS = {PICKED_UP: ", and picked up its conversation", NEW: ", with a new conversation"}

# What a task's name says nothing with. Its first two other words make the name.
SMALL_WORDS = frozenset(
    "a an the of for to and or in on with my me i we it its that this is are be can could should "
    "would so when where which who how what please make let".split()
)
LONGEST_NAME = 30
# What a lead is called, and what Windows won't call a file, which a branch is.
NOT_NAMES = (agents.LEAD, "con", "prn", "aux", "nul")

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


class NoConversation(AeError):
    """Its AI tool no longer has the conversation it should have gone on with."""


def start(
    project: Optional[str] = typer.Argument(None, help="Leave it out for the one you're in."),
) -> None:
    """Open the project's lead, or go to it."""
    owner.must_be_here(
        "Only the owner can open a lead, at a terminal.",
        "The owner can run `ae start` in a terminal of their own.",
    )
    chosen, _, _ = _choices()
    project = worktrees.as_on_disk(project) if project else _project_here(chosen)
    typer.echo(open_lead(project, typer.echo))


def take_a_break(
    project: Optional[str] = typer.Argument(None, help="Leave it out for the one you're in."),
) -> None:
    """Close the lead and open a fresh one, which carries on from its handover."""
    owner.must_be_here(
        "Only the owner can change leads, at a terminal.",
        "The owner can run `ae break` in a terminal of their own.",
    )
    chosen, _, _ = _choices()
    project = worktrees.as_on_disk(project) if project else _project_here(chosen)
    typer.echo(change_lead(project, typer.echo))


class NotHandedOver(AeError):
    """The lead is still open, and hasn't written down all that it knows."""


def change_lead(
    project: str, tell: worktrees.Tell, go_there: bool = True, handed_over: bool = True
) -> str:
    """Give a project a fresh lead that knows what the last one did, and say what was done.

    Without `handed_over` the owner lets go of what the last one didn't write down.
    """
    lead = agents.lead_of(project)
    if lead is None:
        raise AeError(f"{project} has no lead yet.", f"Open one with `ae start {project}`.")
    check = _must_have_handed_over if handed_over else _must_not_be_busy
    check(lead)
    _choices()[2].get_ready()  # or the last lead would be closed for nothing
    if lead.status != STOPPED:  # it is when a break got no further than closing it
        agents.close_unless(lead.name, check)
        tell(f"Closed the last lead of {project}.")
    try:
        opened = open_lead(project, tell, pick_up=False, go_there=go_there)
        return f"{opened} It sums up, then waits for you."
    except AeError as error:
        again = f"The last lead is closed, and its handover kept: run `ae break {project}` again."
        raise AeError(str(error), f"{error.next_step} {again}".strip()) from error


def _must_not_be_busy(lead: agents.Agent) -> None:
    """For when the owner goes on without a handover. One with an error may be closed like that."""
    if lead.doing in (WORKING, STARTING):
        raise NotHandedOver(f"{lead.name} is in the middle of something.", "Wait until it's done.")
    if lead.doing == NEEDS_YOU and lead.status != NEEDS_YOU:
        raise NotHandedOver(f"{lead.name} is asking you something.", "Answer it first.")


def _must_have_handed_over(lead: agents.Agent) -> None:
    project = lead.project_name
    by_hand = f"`ae start {project}` opens one anyway: it reads the tickets."
    if lead.status != STOPPED:
        again = f"then run `ae break {project}` again."
        yourself = (
            f'Say "break" to it. Once it has written its handover, run `ae close {lead.name}`, '
            f"then `ae start {project}` for a new conversation."
        )
        # What it was heard to do last may be long over. An error has a way on of its own, below.
        unsure = lead.doing in (WORKING, STARTING, NEEDS_YOU) and lead.status != NEEDS_YOU
        if unsure and lead.may_be_cut_off:
            raise NotHandedOver(
                f"{lead.name} was opened before ae was updated, so ae may not hear it any more.",
                yourself,
            )
        if lead.doing in (WORKING, STARTING):
            raise NotHandedOver(
                f"{lead.name} is in the middle of something.", f"Wait until it's done, {again}"
            )
        if lead.status == NEEDS_YOU:  # with nothing to answer, and it may keep happening
            raise NotHandedOver(
                f"{lead.name} stopped with an error.",
                f"Run `ae close {lead.name}`, {again}",
            )
        if lead.doing == NEEDS_YOU:
            raise NotHandedOver(
                f"{lead.name} is asking you something.",
                f"Go to it with `ae focus {lead.name}` and answer it, {again}",
            )
        if lead.doing == UNKNOWN:
            raise NotHandedOver(
                f"ae can't tell what {lead.name} is doing.", yourself
            )
        path = settings.handover_path(project)
        by_hand = f'Say "break" to it. Once it has written {path}, run `ae break {project}` again.'
    handover = handover_of(project, lead)
    if handover is None:
        raise NotHandedOver(f"{lead.name} hasn't written a handover.", by_hand)
    if not handover.is_latest:
        came = "came" if lead.reports else "may have come"
        raise NotHandedOver(f"Something {came} in after {lead.name} wrote its handover.", by_hand)


def handover_of(project: str, lead: Optional[agents.Agent]) -> Optional[briefing.Handover]:
    """What the last lead left for the next one. None if it left nothing."""
    try:
        found = settings.handover_path(project).stat()
    except OSError:
        return None
    if not found.st_size:
        return None
    known = lead is not None and lead.reports and agents.handed_over_last(lead)
    return briefing.Handover(found.st_mtime, known)


def open_lead(
    project: str, tell: worktrees.Tell, about: str = "", pick_up: Optional[bool] = None,
    go_there: bool = True,
) -> str:
    """Open a project's lead, or go to it, and say what was done.

    `about` is what the owner wants it to start with. `pick_up` is whether to go on with its last
    conversation, if there is one. Without an answer, the owner is asked in the terminal. A new
    conversation takes over from the handover, if the last lead left one.
    """
    with agents.only_lead(project) as free:
        if not free:
            raise AeError(
                f"The lead of {project} is open on ae's page in the browser.",
                "Talk to it there. For one here, first stop `ae app` with Ctrl-C in its window.",
            )
        return _open_lead(project, tell, about, pick_up, go_there)


def _open_lead(
    project: str, tell: worktrees.Tell, about: str, pick_up: Optional[bool], go_there: bool
) -> str:
    chosen, tool, terminal = _choices()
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
        lost = f" It hasn't been told what you wrote: {about}" if about else ""
        return f"{lead.name} is already open.{lost}"
    terminal.get_ready()
    its = projects.settings_for(project)
    folder = worktrees.main_checkout(project)
    kept = chosen.for_tool(tool.name)
    begin = tools.Start(
        name=name,
        folder=folder,
        # Also when it picks up its conversation, as the settings may have changed since.
        message=briefing.first_message(tool, project, agents.LEAD, about=about),
        model=chosen.choice(tool.name, tickets.EVERYDAY).model,
        effort=chosen.choice(tool.name, tickets.EVERYDAY).effort,
        permissions=kept.permissions,
        # Where its work stays on this laptop, the owner approves every merge.
        limits=tools.Limits(lead=True, merges=its.lead_may_merge_small_fixes and not its.local_main),
        may_write=settings.handover_path(project),
    )
    handover = handover_of(project, lead)
    resume = lead is not None and not agents.why_not_pick_up(lead, tool, folder, agents.LEAD, "")
    if resume and pick_up is None:
        reads = "the handover and the tickets" if handover else "the tickets"
        resume = _wants_to_pick_up(f"The lead of {project}", f": it reads {reads}")
    elif resume:
        resume = pick_up
    if handover and not resume:
        message = briefing.first_message(
            tool, project, agents.LEAD, about=about, handover=handover
        )
        begin = replace(begin, message=message)
    # The owner has yet to answer one that takes over, also if it was closed before they did.
    takes_over = lead.waits_for_owner if resume else handover is not None
    if not lead:
        tell(f"If you've opened a lead for {project} by hand, close it: ae can't see that one.")
    agent = agents.launch(
        tool,
        begin,
        folder,
        terminal,
        agents.LEAD,
        resume=resume,
        last_run=lead.run if lead else "",
        waits_for_owner=takes_over and not about.strip(),
    )
    if go_there:
        with suppress(AeError):  # it's open, which is what matters
            agents.focus(agent.name)
    if resume and agents.ended_at_once(agent.name):
        raise NoConversation(
            f"{tool.label} couldn't pick up that conversation. It may have deleted it.",
            "Run `ae start` again and choose a new one.",
        )
    return f"Opened {agent.name} in {terminal.label}."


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
        None, "--level", help="Only without a ticket, which has its own. Unless said, as last time, or else everyday."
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
        typer.echo(_opened(agent, terminal, conversation))


def open_again(agent: agents.Agent, tell: worktrees.Tell, new: bool = False) -> str:
    """Open one that has stopped, for the owner in the panel, go to it, and say what was done.

    It goes on with its last conversation if it can, unless `new`.
    """
    _, _, terminal = _choices()
    project = agent.project_name
    pull_request = agents.pull_request_of(agent)
    if pull_request:
        return _review(project, pull_request, tell)
    name = worktrees.name_in(project, Path(agent.folder))
    last = {"ticket": agent.ticket, "role": agent.role, "level": agent.level}
    return _go_to(*_open(project, name, tell, new=new, may_ask=False, **last), terminal)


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
    opened = _open(project, name, typer.echo, role=agents.TASK, ticket="", new=new)
    typer.echo(_go_to(*opened, terminal))


def quick_task(project: str, about: str, tell: worktrees.Tell) -> str:
    """The same for the panel: `about` says what to do, and its name is made from that."""
    _, _, terminal = _choices()
    projects.settings_for(project)
    agents_there = {agent.name.casefold() for agent in agents.everyone()}
    name = worktrees.free_name(
        project,
        name_for(about),
        lambda name: worktrees.folder_for(project, name).casefold() in agents_there,
    )
    task = {"role": agents.TASK, "ticket": "", "new": True, "may_ask": False, "about": about}
    return _go_to(*_open(project, name, tell, **task), terminal)


def start_on_ticket(project: str, ticket: str, role: str, tell: worktrees.Tell) -> str:
    """Start an agent on a ticket, for the owner in the panel, who stays there. Gives its name.

    The lead is told, as it's the one that follows the work and changes the ticket's status.
    """
    _choices()
    found = tickets.open_store(project, projects.settings_for(project)).show(ticket)
    if found.status != "ready":
        raise AeError(f"Ticket {ticket} is {found.status} now.", "Choose another one.")
    main = worktrees.main_checkout(project)
    taken = agents.on_ticket(main, ticket)
    if taken:
        raise AeError(f"{taken.name} is on ticket {ticket} already.", "Choose another one.")
    agents_there = {agent.name.casefold() for agent in agents.everyone()}
    name = worktrees.free_name(
        project,
        f"{ticket}-{name_for(found.title, 'ticket')}",
        lambda name: worktrees.folder_for(project, name).casefold() in agents_there,
    )
    try:
        agent, _ = _open(project, name, tell, ticket=ticket, role=role, new=True, may_ask=False)
    except AeError as error:
        folder = worktrees.folder_of(project, name)
        if not folder.exists():  # it got no further than that
            raise
        # What to do is in the one before: this one says that a command will use the worktree.
        next_step = getattr(error.__cause__, "next_step", "")
        left = _what_is_left(folder)
        raise AeError(str(error), f"{next_step} {left}".strip()) from error
    lead = agents.lead_of(project)
    if lead and lead.status != STOPPED:
        said = (f"The owner started {agent.name} in ae's panel, a {role} for ticket {ticket}. Set "
                "the ticket to in progress, and follow its work as if you had opened it.")
        with suppress(AeError):  # it's at work, and `ae list` has it
            agents.send(lead.name, said, sender=agents.ITSELF)
    return agent.name


def _what_is_left(folder: Path) -> str:
    """After a start that failed: the new worktree goes, if that's safe."""
    def refuse(*_: object) -> None:
        raise AeError("ae can't tell if it's empty.")

    try:
        if any(Path(agent.folder) == folder for agent in agents.everyone()):
            raise AeError("An agent is there.")
        worktrees.finish(worktrees.find(folder.name), lambda _: None, refuse, lambda: None)
    except (AeError, OSError):
        return f"Its new worktree {folder.name} is still there: Tidy up can delete it."
    return "Nothing was made. Try again."


def name_for(about: str, otherwise: str = "quick-task") -> str:
    """A short name for a task, from what should be done."""
    plain = unicodedata.normalize("NFKD", about).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z0-9]+", plain.replace("'", ""))
    telling = [word for word in words if word not in SMALL_WORDS][:2]
    name = "-".join(telling)[:LONGEST_NAME].rstrip("-") or otherwise
    return f"{name}-task" if name in NOT_NAMES else name


def review(pr: int = typer.Argument(..., min=1, help="The pull request's number.")) -> None:
    """Open an agent to review a pull request."""
    chosen, _, _ = _choices()
    typer.echo(_review(_project_here(chosen), pr, typer.echo))


def _review(project: str, pr: int, tell: worktrees.Tell) -> str:
    chosen, tool, terminal = _choices()
    name = f"pr-{pr}"
    _must_not_be_a_lead(project, name)
    if projects.settings_for(project).local_main:
        raise AeError(
            f"The work of {project} stays on this laptop, so it has no pull requests.",
            "To have a branch reviewed, use `ae open <name> --role reviewer`.",
        )
    before = agents.last(worktrees.folder_for(project, name))
    terminal.get_ready()
    commit, base = worktrees.pull_request(project, pr)
    message = briefing.pull_request(project, pr, commit, base, name)
    choice = chosen.choice(tool.name, tickets.EVERYDAY, review=True)
    agent = _make_and_launch(project, name, agents.REVIEWER, message, choice, tell)
    return _go_to(agent, NEW if before else "", terminal)


def dashed(name: str) -> str:
    """What was typed as a name, such as "tidy the header", as one that a branch can have."""
    return "-".join(name.split())


def _must_not_be_a_lead(project: str, name: str) -> None:
    full_name = worktrees.folder_for(project, name)
    if name.casefold() == agents.LEAD or agents.has_name(full_name, ""):
        raise AeError(f"{full_name} is what a lead is called.", "Choose another name.")


def _ticket_level(project: str, ticket: str) -> Optional[str]:
    """The ticket's level, which is what counts. None if the ticket can't be read just now."""
    try:
        kept = settings.load_project(project) or settings.ProjectSettings()
        return tickets.open_store(project, kept).glance(ticket).level
    except AeError:
        return None


def _open(
    project: str,
    name: str,
    tell: worktrees.Tell,
    ticket: Optional[str] = None,
    role: Optional[str] = None,
    level: Optional[str] = None,
    new: bool = False,
    may_ask: bool = True,
    about: str = "",
) -> Tuple[agents.Agent, str]:
    """Open a task's agent, and say what became of its conversation. Empty if it never had one.

    An agent that has stopped picks up its last one if it can, unless the owner is here and
    chooses otherwise. What isn't said about it is as it was then, if this is the same work.
    """
    chosen, tool, terminal = _choices()
    folder = worktrees.folder_of(project, name)
    before = agents.last(folder.name)
    if before and agents.is_in(before, folder):
        ticket = before.ticket if ticket is None else ticket
        # Not a reviewer: whoever opens a branch by its name alone means the one who works on it.
        if role is None and ticket == before.ticket and before.role != agents.REVIEWER:
            role = before.role
        if (role, ticket) == (before.role, before.ticket):
            level = level or before.level
    said = _ticket_level(project, ticket) if ticket else None
    if ticket and not said:
        tell(f"Ticket {ticket} couldn't be read, so its level isn't known. This goes by {level or Level.everyday.value}.")
    if said:
        if level and level != said:
            tell(f"Ticket {ticket} is {said}, so that's what counts. `ae ticket edit {ticket}` changes it.")
        level = said
    role, ticket, level = role or Role.developer.value, ticket or "", level or Level.everyday.value
    # `launch` has the last word, but by then the owner was asked and the worktree is there.
    agents.must_have_room(worktrees.main_checkout(project), folder.name, role)

    terminal.get_ready()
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
        if may_ask and not pick_up:
            question = "What should it do? (or leave empty, and tell it there)"
            about = projects.text(question, qmark="").unsafe_ask()
        message = briefing.quick_task(project, name, about, pick_up)
    else:
        message = briefing.first_message(tool, project, role, ticket, pick_up, level=level)
    choice = chosen.choice(tool.name, level, review=role == agents.REVIEWER)
    last_run = before.run if before and pick_up else ""
    agent = _make_and_launch(project, name, role, message, choice, tell, ticket, level, last_run)
    if pick_up and agents.ended_at_once(agent.name):
        raise NoConversation(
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
    kept = settings.load_project(project)
    stays = bool(kept and kept.local_main)
    # Only the owner's own quick task goes without limits. A lead may open one without a question,
    # so it could otherwise have one merge. Taking AE_AGENT out isn't enough to pass for the owner.
    # An agent that also makes itself a terminal, such as with `script`, isn't caught by this.
    free = role == agents.TASK and owner.can_be_asked()
    start = tools.Start(
        name=tree.folder.name,
        folder=tree.folder,
        message=message,
        model=choice.model,
        effort=choice.effort,
        permissions=chosen.for_tool(tool.name).permissions,
        limits=None if free else tools.Limits(tree.main_branch, stays),
    )
    try:
        return agents.launch(
            tool, start, tree.main, terminal, role, ticket, bool(last_run), level, last_run
        )
    except AeError as error:
        next_step = f"{error.next_step} {tree.folder} is there: the same command will use it."
        raise AeError(str(error), next_step.strip()) from error


def _go_to(agent: agents.Agent, conversation: str, terminal: terminals.Terminal) -> str:
    if owner.can_be_asked():
        with suppress(AeError):  # it's open, which is what matters
            agents.focus(agent.name)
    return _opened(agent, terminal, conversation)


def _opened(agent: agents.Agent, terminal: terminals.Terminal, conversation: str) -> str:
    return f"Opened {agent.name} in {terminal.label}{AFTERWARDS.get(conversation, '')}."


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
