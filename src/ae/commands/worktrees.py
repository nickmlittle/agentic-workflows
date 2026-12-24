"""Tidying up."""

import json
import os
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Tuple

import typer

from ae import agents, commands, owner, settings, worktrees
from ae.errors import AeError
from ae.status import NEEDS_YOU, STARTING, UNKNOWN, WORKING


def finish(name: str, as_json: bool = commands.JSON) -> None:
    """Tidy up after a task has merged."""
    said: list[str] = []
    try:
        tree = worktrees.find(name)
    except AeError as error:
        lead = _lead_called(name)
        if not lead:
            raise
        raise AeError(
            f"{error} A lead works in the main checkout, which ae never removes.",
            f"The owner can close it with `ae close {lead}`.",
        ) from error
    finish_tree(tree, said.append if as_json else typer.echo)
    if as_json:
        typer.echo(json.dumps({"finished": name, "notes": said}, ensure_ascii=False))


@dataclass(frozen=True)
class Finished:
    """A worktree that may go. `question` is what the owner must confirm first, by typing `answer`."""

    tree: worktrees.Worktree
    question: str = ""
    answer: str = ""

    @property
    def name(self) -> str:
        return self.tree.folder.name


def look_for_finished(
    projects: Iterable[str], tell: worktrees.Tell
) -> Tuple[List[Finished], List[Tuple[str, str]]]:
    """The worktrees that may go, and the name of each other one with why it stays."""
    ready, left = [], []
    for project in projects:
        try:
            some_ready, some_left = _look_at(project, tell)
        except (AeError, OSError) as error:  # it shouldn't stop the others
            left.append((project, str(error)))
            continue
        ready += some_ready
        left += some_left
    return ready, left


def _look_at(
    project: str, tell: worktrees.Tell
) -> Tuple[List[Finished], List[Tuple[str, str]]]:
    # In a project ae hasn't asked about, its work may have to stay here, so don't fetch.
    trees = worktrees.made_for(project) if settings.load_project(project) else []
    if not trees:
        return [], []
    tell(f"Looking at {project}...")
    base = worktrees.base_of(project)
    ready, left = [], []
    for tree in trees:
        asks: List[Tuple[str, str]] = []
        try:
            why = may_be_in_use(tree) or worktrees.why_not_finished(
                tree, base, lambda question, answer: asks.append((question, answer))
            )
        except (AeError, OSError) as error:
            why = str(error)
        if why:
            left.append((tree.folder.name, why.replace(f"{tree.folder} ", "")))
        else:
            ready.append(Finished(tree, *(asks[0] if asks else ())))
    return ready, left


def tidy(chosen: Iterable[Finished], tell: worktrees.Tell) -> Tuple[int, List[str]]:
    """Remove those, and give back how many went and what went wrong.

    The owner has confirmed what needed it: anything else that would have to be is refused.
    """
    removed, problems = 0, []
    for one in chosen:

        def check() -> None:
            """It may have been given work since the list was made."""
            why = may_be_in_use(one.tree)
            if why:
                raise AeError(f"{one.name} stays: {why}.")

        def confirm(question: str, answer: str) -> None:
            if (question, answer) != (one.question, one.answer):
                raise AeError(f"{one.name} has changed since you looked, so it stays.")

        def tell_or_keep(line: str) -> None:
            worked = line.startswith(("Removed ", "Deleted "))
            (tell if worked else problems.append)(line)

        tell(f"Removing {one.name}...")
        try:
            check()
            finish_tree(one.tree, tell_or_keep, check, confirm)
            removed += 1
        except (AeError, OSError) as error:
            problems.append(f"{error} {getattr(error, 'next_step', '')}".strip())
    return removed, problems


def finish_tree(
    tree: worktrees.Worktree,
    tell: worktrees.Tell,
    check: Callable[[], None] = lambda: None,
    confirm: Optional[worktrees.Confirm] = None,
) -> None:
    """`check` can still refuse just before the agent is closed, as getting there can take a while."""
    closed: list[str] = []

    def close_agents() -> None:
        check()
        for agent in _agents_in(tree.folder):
            agents.close(agent)
            closed.append(agent)

    worktrees.finish(tree, tell, confirm or owner.confirm, close_agent=close_agents)
    for agent in closed:  # or the next task of the same name would seem to be this one
        agents.forget(agent)


def may_be_in_use(tree: worktrees.Worktree) -> str:
    """Why this shouldn't be offered to the owner. Empty if its agent is known to be idle.

    git can't tell: a task that has only begun has no commits, so nothing to lose.
    """
    names = _agents_in(tree.folder)
    if not names:
        return "ae has no agent there, so it can't tell whether it's in use"
    why = {
        STARTING: "its agent is starting",
        WORKING: "its agent is working",
        NEEDS_YOU: "its agent needs you",
        UNKNOWN: "ae can't tell what its agent is doing",
    }
    doing = [agents.refresh(agents.get(name)).doing for name in names]
    return next((why[one] for one in doing if one in why), "")


def _lead_called(name: str) -> str:
    """The whole name of the lead that's meant. Empty if none is."""
    if name.casefold() == agents.LEAD:
        with suppress(AeError):
            return agents.find(agents.LEAD).name
        return ""
    leads = (agent.name for agent in agents.everyone() if agent.role == agents.LEAD)
    return next((lead for lead in leads if lead.casefold() == name.casefold()), "")


def _agents_in(folder: Path) -> list[str]:
    """By folder, as an agent somewhere else may have this worktree's name."""
    found = []
    for agent in agents.everyone():
        # Not by comparing paths: capitals don't count in most folder names, but do in those.
        with suppress(OSError):
            if os.path.samefile(agent.folder, folder):
                found.append(agent.name)
    return found
