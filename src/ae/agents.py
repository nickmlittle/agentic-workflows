"""One record per agent: what it's doing, and the messages waiting for it.

`ae list`, `ae wait`, `ae send` and the terminals all go by this record. It is a JSON
file in the data folder, which only its lock's holder changes.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, fields, replace
from pathlib import Path
from typing import Any, Iterator, Sequence

from ae import files, settings, terminals, tickets, tools
from ae.clock import tick
from ae.errors import AeError
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING

STARTS_WITHIN = 8  # seconds. After that it's probably asking something, such as trust.
PATIENCE = 10  # seconds to wait for someone else to finish with a record
HOOK_PATIENCE = 2  # the same for a hook, which an agent is waiting for
LOOK_EVERY = 0.5
LOOK_AT_WINDOWS_EVERY = 5
SETTLES_IN = 1  # seconds. A message typed as a turn ends starts the next one at once.

SENT, HELD, ON_TICKET = "sent", "held", "on the ticket"

clock = time.time


@dataclass
class Agent:
    name: str  # as its worktree: the project, a dash, and the task
    project: str  # the main checkout
    folder: str
    tool: str
    terminal: str
    role: str = ""
    ticket: str = ""
    window: str = ""  # the terminal's own id for it
    run: str = ""  # a new one each time it's opened
    session: str = ""  # the AI tool's own id for the conversation
    reports: bool = True  # whether its tool can say what it's doing
    status: str = STARTING  # as last reported. `doing` is what to go by.
    since: float = 0  # seconds since 1970
    needs_you_after: float = 0  # the same, while starting
    at: int = 0  # when `status` was reported, on the clock that orders events
    # Its own and its subagents' questions: {id: {"question": ..., "at": ...}}
    threads: dict[str, dict[str, Any]] = field(default_factory=dict)
    held: list[dict[str, str]] = field(default_factory=list)  # messages: id and text

    @property
    def project_name(self) -> str:
        return Path(self.project).name

    @property
    def doing(self) -> str:
        if self.status == STOPPED:
            return STOPPED
        if any(thread["question"] == tools.OPEN for thread in self.threads.values()):
            return NEEDS_YOU
        if self.status == STARTING and clock() > self.needs_you_after:
            return NEEDS_YOU
        return self.status

    @property
    def why_not_type(self) -> str:
        """Why typing now could answer a question meant for the owner. Empty if it's safe."""
        why = {
            STARTING: "is still starting",
            NEEDS_YOU: "needs the owner",
            STOPPED: "has stopped",
            UNKNOWN: "may be asking something: ae can't tell what it's doing",
        }.get(self.doing, "")
        if why:
            return why
        if any(thread["question"] != tools.NONE for thread in self.threads.values()):
            return "is in the middle of a step that may ask the owner something"
        return "" if self.window else "is still opening"


@dataclass(frozen=True)
class Sent:
    agent: Agent
    outcome: str  # SENT, HELD or ON_TICKET
    reason: str = ""


def launch(
    tool: tools.Tool,
    start: tools.Start,
    project: Path,
    terminal: terminals.Terminal,
    role: str = "",
    ticket: str = "",
    resume: bool = False,
) -> Agent:
    """Open an agent and begin its record. Every agent is opened through here."""
    name = _check_name(start.name)
    with locked(name):
        before = _load(name)
        if before and before.status != STOPPED and _is_open(before):
            raise AeError(f"{name} is already open.", f"Go to it with `ae focus {name}`.")
        session = before.session if before and resume else ""
        begin = tool.resume(start, session) if resume else tool.start(start)
        agent = Agent(
            name=name,
            project=str(project),
            folder=str(start.folder),
            tool=tool.name,
            terminal=terminal.name,
            role=role,
            ticket=ticket,
            run=secrets.token_hex(8),
            session=session,
            reports=tool.reports_status(start.folder),
            since=clock(),
            needs_you_after=clock() + STARTS_WITHIN,
            held=before.held if before else [],
        )
        if not agent.reports or (tool.silent_until_message and not start.message):
            agent.status = UNKNOWN
        _save(agent)
    env = {**begin.env, **_kept_elsewhere(), "AE_AGENT": name, "AE_RUN": agent.run}
    try:
        window = terminal.open(terminals.Opening(name, project, replace(begin, env=env)))
    except BaseException:
        with locked(name):
            _save(before) if before else files.remove(record_path(name))
        raise
    with locked(name):
        agent = get(name)
        agent.window = window
        agent.needs_you_after = clock() + STARTS_WITHIN
        _save(agent)
    return agent


def hear(name: str, run: str, report: tools.Report, began: int) -> bool:
    """Take in what an agent's tool reported, and say whether held messages can go now."""
    # Without the lock after a while: a question must be noted, and the agent is waiting.
    with locked(name, HOOK_PATIENCE, insist=False):
        agent = _load(name)
        if agent is None or agent.run != run:
            return False
        before = agent.doing
        _take_in(agent, report, began)
        if agent.doing != before:
            agent.since = clock()
        _save(agent)
        return bool(agent.held) and not agent.why_not_type


def _take_in(agent: Agent, report: tools.Report, began: int) -> None:
    """`began` is when the event's hook started. Events can arrive in another order."""
    if report.session:
        agent.session = report.session
    if report.question:
        _note_question(agent.threads, report, began)
    if report.alone:
        for name in [name for name in agent.threads if name]:
            if agent.threads[name]["at"] <= began:
                del agent.threads[name]
    if not report.status or began < agent.at:
        return
    if report.first:
        if agent.status not in (STARTING, UNKNOWN, STOPPED):
            return
        agent.threads.clear()
    agent.status, agent.at = report.status, began


def _note_question(threads: dict[str, dict[str, Any]], report: tools.Report, began: int) -> None:
    names = [report.thread]
    if report.thread is None:
        if any(thread["question"] == tools.OPEN for thread in threads.values()):
            return
        busy = [name for name in threads if threads[name]["question"] != tools.NONE]
        names = busy or [""]
    for name in names:
        thread = threads.setdefault(name, {"question": tools.NONE, "at": 0})
        if began < thread["at"]:
            continue
        thread["at"] = began
        # Steps can run side by side, so another one starting answers nothing.
        if not (report.question == tools.MAY_COME and thread["question"] == tools.OPEN):
            thread["question"] = report.question


def send(name: str, text: str) -> Sent:
    """Type a message into an agent's terminal, or hold it until that's safe."""
    agent = refresh(find(name))
    if not text.strip():
        raise AeError("There's nothing in the message.")
    text = f"[message from {os.environ.get('AE_AGENT') or 'an unnamed sender'}] {text}"
    terminal = terminals.get(agent.terminal)
    if not terminal.can(terminals.SEND):
        return _put_on_ticket(agent, text, terminal)
    message = {"id": secrets.token_hex(8), "text": _without_keys(text)}
    with locked(agent.name):
        agent = get(agent.name)
        agent.held.append(message)
        _save(agent)
    problem = ""
    try:
        deliver(agent.name)
    except AeError as error:
        problem = f"couldn't be reached: {error}"
    agent = get(agent.name)
    if message not in agent.held:
        return Sent(agent, SENT)
    return Sent(agent, HELD, problem or agent.why_not_type or "has other messages first")


def deliver(name: str) -> None:
    """Type held messages, oldest first, for as long as it's safe.

    The lock is held while typing. Hooks wait for it, so no question can come up under
    the typing. It's let go between messages, to hear whether one has.
    """
    while True:
        with locked(name):
            agent = get(name)
            if not agent.held or agent.why_not_type:
                return
            message = agent.held[0]
            before = agent.status, agent.since, agent.at
            # First, or `wait` would return the previous `done`.
            agent.status, agent.since, agent.at = WORKING, clock(), tick()
            marked = agent.at
            _save(agent)
            try:
                terminals.get(agent.terminal).send(agent.window, message["text"])
            except BaseException:
                agent = get(name)
                if agent.at == marked:
                    agent.status, agent.since, agent.at = before
                    _save(agent)
                raise
            # Read again: a hook that gave up waiting may have changed it.
            agent = get(name)
            agent.held = [held for held in agent.held if held["id"] != message["id"]]
            _save(agent)


def wait(names: Sequence[str], timeout: float | None = None) -> list[Agent]:
    """The agents that are done, stopped or need the owner, once there is one."""
    waiting = [refresh(find(name)) for name in names]
    for agent in waiting:
        if not agent.reports and agent.doing == UNKNOWN:
            raise AeError(f"ae can't tell what {agent.name} is doing.", "Look at its window.")
    begun = looked = time.monotonic()
    while True:
        finished = [agent for agent in waiting if _has_finished(agent)]
        if finished:
            return finished
        now = time.monotonic()
        if timeout is not None and now - begun >= timeout:
            states = ", ".join(f"{agent.name} is {agent.doing}" for agent in waiting)
            seconds = "1 second" if timeout == 1 else f"{timeout:g} seconds"
            raise AeError(f"Nothing to report after {seconds}: {states}.", "Wait again.")
        time.sleep(LOOK_EVERY)
        waiting = [get(agent.name) for agent in waiting]
        if now - looked >= LOOK_AT_WINDOWS_EVERY:
            waiting, looked = [refresh(agent) for agent in waiting], now


def _has_finished(agent: Agent) -> bool:
    if agent.doing == DONE:
        # A held message is about to start another turn, unless it can't be typed.
        settles_in = SETTLES_IN * 5 if agent.held else SETTLES_IN
        return clock() - agent.since >= settles_in
    return agent.doing in (STOPPED, NEEDS_YOU)


def refresh(agent: Agent) -> Agent:
    """Notice when an agent's window was closed without its tool saying so."""
    if agent.status == STOPPED or _is_open(agent) is not False:
        return agent
    with locked(agent.name):
        now = get(agent.name)
        if now.run == agent.run and now.status != STOPPED:
            now.status, now.since = STOPPED, clock()
            _save(now)
        return now


def everyone() -> list[Agent]:
    folder = _folder()
    names = sorted(path.stem for path in folder.glob("*.json")) if folder.is_dir() else []
    return [agent for agent in map(_load, names) if agent]


def get(name: str) -> Agent:
    agent = _load(name)
    if agent is None:
        raise AeError(f"There's no agent called {name}.", "See who there is with `ae list`.")
    return agent


def find(name: str) -> Agent:
    """By its whole name, or without the project if only one agent fits."""
    agents = everyone()
    for agent in agents:
        if agent.name == name:
            return agent
    fitting = [agent for agent in agents if agent.name == f"{agent.project_name}-{name}"]
    if len(fitting) > 1:
        me = next((a for a in agents if a.name == os.environ.get("AE_AGENT")), None)
        nearby = [agent for agent in fitting if me and agent.project == me.project]
        if len(nearby) != 1:
            choices = ", ".join(agent.name for agent in fitting)
            raise AeError(f"More than one agent is called {name}.", f"Choose from: {choices}.")
        fitting = nearby
    return fitting[0] if fitting else get(name)


def forget(name: str) -> None:
    """Drop the record of an agent that has been tidied up."""
    with locked(name):
        files.remove(record_path(name))


def record_path(name: str) -> Path:
    return _folder() / f"{_check_name(name)}.json"


@contextmanager
def locked(name: str, patience: float | None = None, insist: bool = True) -> Iterator[None]:
    path = record_path(name).with_suffix(".lock")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with files.lock(path, PATIENCE if patience is None else patience) as held:
        if insist and not held:
            raise AeError(f"{name} is busy with something else.", "Try again in a moment.")
        yield


def _put_on_ticket(agent: Agent, text: str, terminal: terminals.Terminal) -> Sent:
    if not agent.ticket:
        raise terminal.refuse(terminals.SEND)
    project = agent.project_name
    chosen = settings.load_project(project) or settings.ProjectSettings()
    tickets.open_store(project, chosen).comment(agent.ticket, text)
    return Sent(agent, ON_TICKET, f"can't be typed to in {terminal.label}")


def _without_keys(text: str) -> str:
    """Leave out what a terminal takes as a key, such as Escape or shift-tab."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    return re.sub(r"[\x00-\x09\x0b-\x1f\x7f-\x9f]", "", text)


def _is_open(agent: Agent) -> bool | None:
    """None when it can't be told."""
    try:
        terminal = terminals.get(agent.terminal)
        if agent.window and terminal.can(terminals.SEE):
            return terminal.is_open(agent.window)
    except AeError:
        pass
    return None


def _kept_elsewhere() -> dict[str, str]:
    """Where ae's files are, for the agent's hooks, when it isn't the usual place."""
    names = ("AE_CONFIG_DIR", "AE_DATA_DIR")
    return {name: os.environ[name] for name in names if os.environ.get(name)}


def _check_name(name: str) -> str:
    forbidden = r'[\x00-\x1f/\\:*?"<>|\[\]]'
    if not name.strip(". ") or name.startswith("-") or re.search(forbidden, name):
        raise AeError(
            f"{name!r} can't be an agent's name.", "Use letters, numbers, dashes and dots."
        )
    return name


def _folder() -> Path:
    return settings.data_dir() / "agents"


def _load(name: str) -> Agent | None:
    path = record_path(name)
    try:
        data = json.loads(files.read(path))
        known = {item.name for item in fields(Agent)}
        return Agent(**{key: value for key, value in data.items() if key in known})
    except FileNotFoundError:
        return None
    except (OSError, ValueError, TypeError, AttributeError) as error:
        raise AeError(f"Can't read {path}: {error}", "Move the file away.") from error


def _save(agent: Agent) -> None:
    path = record_path(agent.name)
    try:
        files.write(path, json.dumps(asdict(agent), indent=2, ensure_ascii=False) + "\n")
    except OSError as error:
        raise AeError(f"Can't save {path}: {error}") from error
