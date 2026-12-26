"""Tidying up."""

import json
import os
from contextlib import suppress
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

import typer

from ae import agents, commands, owner, worktrees
from ae.errors import AeError
from ae.status import NEEDS_YOU, STARTING, UNKNOWN, WORKING

AT_WORK = (STARTING, WORKING, NEEDS_YOU)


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
class Listed:
    """A worktree in the panel's list, with the agents ae has there."""

    found: worktrees.Found
    agents: Tuple[Tuple[str, str, float], ...] = ()  # name, what it's doing, and since when
    let_go: str = ""  # what the owner lets go with the folder, in a few words

    @property
    def id(self) -> str:
        return str(self.found.tree.folder)

    @property
    def project(self) -> str:
        return self.found.tree.project

    @property
    def name(self) -> str:
        return self.found.state.branch or self.found.tree.folder.name

    @property
    def at_work(self) -> Optional[Tuple[str, str, float]]:
        """The agent that isn't done there."""
        return next((one for one in self.agents if one[1] in AT_WORK), None)

    @property
    def can_tell(self) -> bool:
        """Whether ae knows that nobody is at work, or that someone is. It only knows of agents."""
        return bool(self.agents) and all(doing != UNKNOWN for _, doing, _ in self.agents)

    @property
    def loses(self) -> bool:
        return self.found.loses and not self.let_go or self.at_work is not None

    @property
    def is_out_of_reach(self) -> bool:
        """GitHub was asked and didn't answer. Rather than a repo that's elsewhere, or kept here."""
        found = self.found
        asked = bool(found.around.base) and not found.around.only_here
        return found.kind == worktrees.UNSURE and asked and "known GitHub host" not in str(found.pulls)

    def is_like(self, other: "Listed") -> bool:
        """Whether what was said about the one still holds for the other."""
        mine, others = self.found, other.found
        same = (mine.kind, mine.state, bool(self.at_work)) == (
            others.kind, others.state, bool(other.at_work))
        return same and self.id == other.id


@dataclass
class Deleted:
    """What came of deleting some."""

    gone: List[Tuple[Listed, bool]] = field(default_factory=list)  # and whether its branch went
    stuck: List[Tuple[Listed, str]] = field(default_factory=list)  # as they are now, and why
    notes: List[str] = field(default_factory=list)  # what else didn't go as it should


def look_everywhere(tell: Callable[[worktrees.News, Optional[Listed]], None]) -> None:
    """Every worktree in the projects folder, set up in ae or not, each as soon as it's known."""
    worktrees.look_everywhere(
        lambda news: tell(news, Listed(news.found, _doing_in(news.found)) if news.found else None)
    )


def look_again(one: Listed) -> Listed:
    """As it is now, also whether an agent is at work there."""
    found = worktrees.look_again(one.found)
    return Listed(found, _doing_in(found))


def put_right(one: Listed, fix: worktrees.Fix) -> Listed:
    """Do what the lead dev suggested and the owner accepted, and give how it is now."""
    if any(doing in AT_WORK for _, doing, _ in _doing_in(one.found)):
        raise NotPutRight(_AtWork.WHY, look_again(one), changed=True)
    try:
        found = worktrees.put_right(one.found, fix)
    except (worktrees.Changed, worktrees.NotFixed) as error:
        now = Listed(error.now, _doing_in(error.now))
        changed = isinstance(error, worktrees.Changed)
        raise NotPutRight(f"{error} {error.next_step}".strip(), now, changed) from error
    now = Listed(found, _doing_in(found))
    if now.at_work or not worktrees.is_put_right(one.found, fix, found):
        # Such as a file that was saved during it, which the owner hasn't seen.
        raise NotPutRight("It changed meanwhile.", now, changed=True, was_done=True)
    return now


class NotPutRight(AeError):
    """It didn't work, and nothing is lost. `now` is how it is.

    `changed` is whether it isn't as the lead dev saw it, so that its advice no longer holds, and
    `was_done` whether that came only after the fix.
    """

    def __init__(self, why: str, now: Listed, changed: bool, was_done: bool = False) -> None:
        super().__init__(why)
        self.now, self.changed, self.was_done = now, changed, was_done

    def is_needless(self, one: Listed) -> bool:
        """Whether nothing is in the way any more, such as after the same fix for another one."""
        mine, others = self.now.found, one.found
        bare = [replace(found.state, files=(), env=()) for found in (mine, others)]
        return self.changed and not self.now.loses and bare[0] == bare[1] and mine.kind == others.kind

    def main_has_another_now(self, one: Listed) -> bool:
        """Whether all is as it was there, and the main folder only got .env files that it didn't
        have. If one has gone from it or has changed, what was said about them may no longer be
        true."""
        mine, others = self.now.found, one.found
        same = [(replace(found.state, env=()), [(file.name, file.mark) for file in found.state.env])
                for found in (mine, others)]
        came = all(
            (now.how, now.main_mark) == (then.how, then.main_mark)
            or then.how.startswith("not in") and now.how.startswith("differs")
            for now, then in zip(mine.state.env, others.state.env))
        return (self.changed and not self.was_done and not self.now.at_work and came
                and same[0] == same[1] and mine.kind == others.kind)


def delete(chosen: Sequence[Listed], tell: worktrees.Tell) -> Deleted:
    """Delete those, which the owner has seen, and knows what they'd lose with them.

    Each is looked at again first. One that has changed stays, and so does one that can't go.
    """
    done = Deleted()
    for number, one in enumerate(chosen, start=1):
        tell(f"{number} of {len(chosen)}: {one.project} {one.name}")
        closed: List[str] = []

        def close_agents(one: Listed = one, closed: List[str] = closed) -> bool:
            now = replace(one, agents=_doing_in(one.found))

            def refuse(agent: agents.Agent) -> None:
                if agent.doing in AT_WORK and not one.at_work:
                    raise _AtWork(now)

            if now.at_work and not one.at_work:
                raise _AtWork(now)
            for name, _, _ in now.agents:
                agents.close_unless(name, refuse)
                closed.append(name)
            return bool(closed)

        try:
            went = worktrees.delete(one.found, done.notes.append, close_agents, bool(one.at_work))
        except _AtWork as error:
            done.stuck.append((error.now, str(error)))
        except worktrees.Changed as error:
            now = Listed(error.now, _doing_in(error.now))
            done.stuck.append((now, f"{error} {error.next_step}"))
        except (AeError, OSError) as error:
            why = f"{error} {getattr(error, 'next_step', '')}".strip()
            if isinstance(error, worktrees.InUse):
                why = "A program is using its folder. Close what's open in it, and try again."
            done.stuck.append((replace(one, agents=_doing_in(one.found)), why))
        else:
            done.gone.append((one, went))
            for name in closed:  # or the next task of the same name would seem to be this one
                agents.forget(name)
    return done


class _AtWork(AeError):
    """An agent has begun there since the owner looked."""

    WHY = "An agent has begun there since you looked."

    def __init__(self, now: Listed) -> None:
        super().__init__(self.WHY)
        self.now = now


def _doing_in(found: worktrees.Found) -> Tuple[Tuple[str, str, float], ...]:
    doing = []
    for name in _agents_in(found.tree.folder):
        try:
            agent = agents.refresh(agents.get(name))
            doing.append((name, agent.doing, agent.since))
        except agents.NoAgent:  # tidied up just now
            continue
        except (AeError, OSError):
            doing.append((name, UNKNOWN, 0.0))
    return tuple(doing)


def finish_tree(tree: worktrees.Worktree, tell: worktrees.Tell) -> None:
    closed: list[str] = []

    def close_agents() -> None:
        for agent in _agents_in(tree.folder):
            agents.close(agent)
            closed.append(agent)

    worktrees.finish(tree, tell, owner.confirm, close_agent=close_agents)
    for agent in closed:  # or the next task of the same name would seem to be this one
        agents.forget(agent)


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
