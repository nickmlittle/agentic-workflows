"""What the panel shows: who needs the owner and why, and how each project is doing."""

from __future__ import annotations

import os
import re
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

from ae import agents, settings, worktrees
from ae.agents import LEAD, LEAD_DEV, REVIEWER, TASK, Agent
from ae.errors import AeError
from ae.plain import cut, plain, width
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING

DAY = 86400
QUESTION = re.compile(r"[^.!?]*\?+")


@dataclass(frozen=True)
class Project:
    name: str
    folder: Path  # the main checkout
    used: float  # when, in seconds since 1970
    taken_on: bool  # the owner has answered for it
    here: bool  # in the projects folder, so that work can be started
    agents: tuple[Agent, ...] = ()  # also those that have stopped

    @property
    def open(self) -> list[Agent]:
        return [agent for agent in self.agents if agent.doing != STOPPED]

    @property
    def stopped(self) -> list[Agent]:
        return [agent for agent in self.agents if agent.doing == STOPPED and agent.role != LEAD]

    @property
    def lead(self) -> Agent | None:
        return next((agent for agent in self.open if agent.role == LEAD), None)

    @property
    def last_lead(self) -> Agent | None:
        return next((agent for agent in self.agents if agent.role == LEAD), None)

    @property
    def needing(self) -> list[Agent]:
        return in_order(agent for agent in self.open if _needs_owner(agent, bool(self.lead)))


@dataclass(frozen=True)
class Overview:
    projects: tuple[Project, ...] = ()  # in use: the open ones, then the one used last
    repos: tuple[Project, ...] = ()  # that ae hasn't worked on, in the same order
    problem: str = ""  # what couldn't be read
    others: tuple[Agent, ...] = ()  # of no project: Tidy up's lead dev, if it's open

    @property
    def open(self) -> list[Agent]:
        return [*(agent for project in self.projects for agent in project.open), *self.others]

    @property
    def needing(self) -> list[Agent]:
        return in_order([
            *(agent for project in self.projects for agent in project.needing),
            # Once it has answered it only waits for the next question.
            *(agent for agent in self.others if agent.doing != DONE and _needs_owner(agent, False)),
        ])


def look(ask_terminals: bool = True) -> Overview:
    """Everything as it is now. Asking the terminals who is still open takes a little longer."""
    problems: list[str] = []
    of_project: dict[str, list[Agent]] = {}
    others: list[Agent] = []
    for name in agents.names():
        try:
            agent = agents.get(name)
            agent = agents.refresh(agent) if ask_terminals else agent
        except agents.NoAgent:
            continue  # tidied up just now
        except (AeError, OSError) as error:
            problems.append(str(error))
            continue
        if agent.role != LEAD_DEV:
            of_project.setdefault(_key(agent.project), []).append(agent)
        elif agent.doing != STOPPED:
            others.append(agent)

    projects, repos, mains = [], [], []
    try:
        mains = worktrees.main_checkouts()
    except (AeError, OSError) as error:  # such as a folder that macOS keeps from the terminal
        problems.append(str(error))
    for main in mains:
        there = of_project.pop(_key(main), [])
        try:
            taken_on = settings.load_project(main.name) is not None
        except AeError as error:
            taken_on = True
            problems.append(str(error))
        used = max([worktrees.last_changed(main), *(agent.since for agent in there)])
        project = Project(main.name, main, used, taken_on, True, tuple(there))
        (projects if taken_on or project.open else repos).append(project)
    for there in of_project.values():
        main = Path(there[0].project)
        used = max(agent.since for agent in there)
        project = Project(main.name, main, used, False, False, tuple(there))
        if project.open:
            projects.append(project)
    for found in (projects, repos):
        found.sort(key=lambda project: (bool(project.open), project.used), reverse=True)
    return Overview(tuple(projects), tuple(repos), " ".join(problems), tuple(others))


def mark() -> object:
    """Another one whenever an agent's record has changed. Quick, as it reads none of them."""
    found = []
    with suppress(OSError), os.scandir(agents.folder()) as entries:
        for entry in entries:
            if entry.name.endswith(".json"):
                with suppress(OSError):
                    # Not entry.stat(), which on Windows can be behind.
                    seen = os.stat(entry.path)
                    found.append((entry.name, seen.st_mtime_ns, seen.st_size, seen.st_ino))
    return sorted(found)


def in_order(waiting) -> list[Agent]:
    """Those that can't go on, then those ae can't read, then those that ended their turn.

    Of those last, a lead that has just taken over comes first: the owner is waiting for it.
    """
    order = (NEEDS_YOU, UNKNOWN, DONE)
    return sorted(waiting, key=lambda agent: (
        order.index(agent.doing), not agent.waits_for_owner, agent.since, agent.name))


def _needs_owner(agent: Agent, has_lead: bool) -> bool:
    doing = agent.doing
    if doing == UNKNOWN:
        return agent.reports  # one that never can would be there all day
    if doing == DONE:
        return not agent.visited and (_works_with_owner(agent) or not has_lead)
    return doing == NEEDS_YOU


def _works_with_owner(agent: Agent) -> bool:
    """Rather than for a lead."""
    if agent.role == REVIEWER:
        return agents.pull_request_of(agent) is not None
    return agent.role in (LEAD, TASK)


def why(agent: Agent, room: int = 200) -> str:
    """Why it needs the owner."""
    if agent.doing == UNKNOWN:
        return "ae can't tell. Go and look"
    if agent.doing == DONE:
        return quote(agent.said, room) or "has finished its turn"
    if agent.why:
        return plain(agent.why)
    if agent.status == STARTING or agent.is_missing_first:
        return "hasn't started. Look at its window"
    return "has a question for you"


def _without_marks(said: str) -> str:
    """Of Markdown."""
    return plain(re.sub(r"(?m)^\s*(?:[-*>]|#+)\s+|[*`]+", "", said))


def said_and_asked(said: str) -> tuple[str, str]:
    """What it said last, and apart from that its last question. Either can be empty."""
    sentences = re.split(r"(?<=[.!?:])\s+", _without_marks(said))
    asked = [at for at, one in enumerate(sentences) if one.endswith("?")]
    if not asked:
        return " ".join(sentences), ""
    question = sentences.pop(asked[-1])
    return " ".join(sentences), question


def quote(said: str, room: int) -> str:
    """The last thing it said, or only its question if there's no room for more."""
    said = _without_marks(said)
    if not said:
        return ""
    if width(said) + 2 > room:
        asked = QUESTION.findall(said)
        said = cut(asked[-1].strip() if asked else said, room - 2)
    return f'"{said}"'


def doing_words(agent: Agent, project: Project, room: int = 200) -> str:
    """What it's doing, on its project's page."""
    if agent in project.needing:
        return why(agent, room)
    if agent.doing == UNKNOWN:
        return "ae can't tell"
    if agent.doing in (WORKING, STARTING):
        return f"{agent.doing}, {ago(agent.since)}"
    if agent.doing == READY:
        return "open, waiting to be told what to do"
    return "waiting for your answer" if _works_with_owner(agent) else "finished, for its lead"


def status(project: Project, room: int = 200) -> str:
    """In a few words, and in fewer if there's no room for them."""
    said = _status(project)
    if width(said) <= room:
        return said
    return said.split(",")[0] if project.open else f"closed, {day(project.used)}"


def _status(project: Project) -> str:
    count = _count(project.needing, project.open)
    if count:
        return count
    if project.open:
        unknown = any(agent.doing == UNKNOWN for agent in project.open)
        return "open, ae can't tell" if unknown else "open, nothing under way"
    return f"closed, last used {day(project.used)}"


def summary(seen: Overview) -> str:
    if not seen.open:
        return "nothing running"
    return _count(seen.needing, seen.open, "nobody needs you")


def _count(needing: list[Agent], there: list[Agent], nobody: str = "") -> str:
    working = sum(agent.doing in (WORKING, STARTING) for agent in there)
    need = f"{len(needing)} need{'s' if len(needing) == 1 else ''} you" if needing else nobody
    return ", ".join(filter(None, (need, f"{working} working" if working else "")))


def ago(since: float) -> str:
    seconds = max(0, agents.clock() - since)
    if seconds < 60:
        return "now"
    if seconds < 3600:
        return f"{int(seconds // 60)} min"
    if seconds < DAY:
        return f"{int(seconds // 3600)} h"
    return "yesterday" if seconds < 2 * DAY else f"{int(seconds // DAY)} days"


def day(since: float) -> str:
    days = int(max(0, agents.clock() - since) // DAY)
    return {0: "today", 1: "yesterday"}.get(days, f"{days} days ago")


def _key(folder: str | Path) -> str:
    return os.path.normcase(str(folder))
