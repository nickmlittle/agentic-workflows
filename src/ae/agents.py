"""One record per agent: what it's doing, and the messages waiting for it.

`ae list`, `ae wait`, `ae send` and the terminals all go by this record, a JSON file in
the data folder. It has two locks:
- `changing`, for as long as it takes to read, change and save the record.
- `typing`, while a message is typed. Hooks wait for it after they report, so that a
  question can't come up under the typing. Take it before `changing`, never after.

One more lock is for all of them, `_places_locked`: only one at a time takes a place among those
that may be open. Take it before `changing` too.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import time
from contextlib import contextmanager, suppress
from dataclasses import asdict, dataclass, field, fields, replace
from pathlib import Path
from typing import Any, Callable, ContextManager, Iterator, Sequence

from ae import files, installed, owner, settings, terminals, tickets, tools, worktrees
from ae.clock import tick
from ae.errors import AeError
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING

STARTS_WITHIN = 8  # seconds. After that it's probably asking something, such as trust.
ENDS_WITHIN = 5  # seconds, for one that was opened and can't begin
OPENS_WITHIN = 30  # seconds. After that, whoever was opening it has given up.
PATIENCE = 10  # seconds to wait for someone else to finish with an agent
HOOK_PATIENCE = terminals.TYPES_WITHIN + 1  # for typing to end, as an agent is waiting
LOOK_EVERY = 0.5
LOOK_AGAIN_EVERY = 5
SETTLES_IN = 1  # seconds. A message typed as a turn ends starts the next one at once.

LONGEST = 4000  # characters. Typing more takes too long, and pastes can lose their end.
LONGEST_WHY = 300  # characters
MOST_KEPT = 1500  # characters of each end of what an agent said last

SENT, HELD, ON_TICKET = "sent", "held", "on the ticket"

FROM = "[message from "  # how each message from an agent starts, and none from the owner
ITSELF = "ae"  # as the sender of what ae itself tells an agent
# What the owner says to a lead by taking a break in the panel. It has to be clear by itself, as a
# lead that was opened with an older skill doesn't know that ae does the rest.
BREAK = (
    "break. (The owner chose this in ae's panel.) Write your handover now, as your instructions "
    "say, then end your turn. ae sees that you have, closes you and opens the fresh lead: nobody "
    "has to run `ae break`."
)
BREAK_AGAIN = (
    "break. (The owner chose this in ae's panel.) Something came in after you wrote your handover. "
    "Write the file again, with that in it, then end your turn. ae does the rest."
)

LEAD = "lead"  # its role, and the end of its name: the project, a dash, and this
REVIEWER, TASK = "reviewer", "task"  # roles too. TASK is a quick task, with no lead.
# The one that reads worktrees for Tidy up. It's on no ticket and changes nothing, so it isn't
# one of the developers and designers that may be open at once.
LEAD_DEV = "lead dev"
LIMITED = ("developer", "designer")  # roles of which a project may only have so many open

clock = time.time


class NoAgent(AeError):
    """No agent of that name was opened here."""


class NoRoom(AeError):
    """As many developers and designers are open in the project as the owner allows."""


@dataclass
class Agent:
    name: str  # as its worktree: the project, a dash, and the task. A lead has no worktree.
    project: str  # the main checkout
    folder: str
    tool: str
    terminal: str
    role: str = ""
    ticket: str = ""
    level: str = ""  # of the work, which decides the model. Empty if none was asked for.
    worktree: str = ""  # which one, as another may since have been made in the same folder
    window: str = ""  # the terminal's own id for it
    run: str = ""  # a new one each time it's opened
    session: str = ""  # the AI tool's own id for the conversation
    reports: bool = True  # whether its tool can say what it's doing
    # What its tool runs to report. Empty in records from before ae noted it.
    hooks: str = ""
    # Whether the message it was opened with is still on its way in. The tool clears what it
    # finds typed as that goes in, so a message typed before then would be lost.
    expects_first: bool = False
    status: str = STARTING  # as last reported. `doing` is what to go by.
    since: float = 0  # seconds since 1970
    needs_you_after: float = 0  # the same, while starting
    at: int = 0  # when `status` was reported, on the clock that orders events
    # For itself ("") and each subagent, when it last had a question open, had one that
    # may come, and had none. Kept apart, so it doesn't matter which is heard first.
    threads: dict[str, dict[str, int]] = field(default_factory=dict)
    held: list[dict[str, str]] = field(default_factory=list)  # messages: id and text
    before_typing: list[Any] = field(default_factory=list)  # while typing, to undo it
    typed_at: int = 0  # when the last message was, on the same clock as `at`
    # For the panel. Records from before it don't have these.
    why: str = ""  # what it needs the owner for, if its tool says
    said: str = ""  # the last thing it said, if its tool gives it. Only for the owner to see.
    visited: bool = False  # whether the owner has gone to it since it last reported a status
    # For a lead that takes over: messages wait until the owner has answered it.
    waits_for_owner: bool = False
    # For a lead: how its handover's file was when something last came in, in this conversation
    # or an earlier one. Not when that was, as files can go by another clock. None if not known.
    handover_then: str | None = None
    in_turn: bool = False
    to_take_in: bool = False  # something came in during a turn, and waits for the step to end

    @property
    def project_name(self) -> str:
        return Path(self.project).name

    @property
    def questions(self) -> dict[str, str]:
        """OPEN, MAY_COME or NONE for each thread."""
        found = {}
        for name, last in self.threads.items():
            over = last.get(tools.NONE, 0)
            since = [kind for kind in (tools.OPEN, tools.MAY_COME) if last.get(kind, -1) >= over]
            found[name] = since[0] if since else tools.NONE
        return found

    @property
    def doing(self) -> str:
        if self.status == STOPPED:
            return STOPPED
        if tools.OPEN in self.questions.values():
            return NEEDS_YOU
        slow = self.status == STARTING or self.is_missing_first
        if slow and clock() > self.needs_you_after:
            return NEEDS_YOU
        return self.status

    @property
    def is_missing_first(self) -> bool:
        return self.expects_first and self.status == READY

    @property
    def may_be_cut_off(self) -> bool:
        """Whether it was opened by an ae that was removed since, or will be. ae hears it no more then, and it has
        to be opened again: a tool that's open doesn't take in new hooks."""
        opened = self.status != STOPPED and self.reports
        return opened and not (self.hooks and Path(self.hooks).exists())

    @property
    def why_not_type(self) -> str:
        """Why typing now could get lost, or answer a question for the owner. Empty if it's safe."""
        if self.is_missing_first:
            return "hasn't taken in its first message yet"
        why = {
            STARTING: "is still starting",
            NEEDS_YOU: "needs the owner",
            STOPPED: "has stopped",
            UNKNOWN: "may be asking something: ae can't tell what it's doing",
        }.get(self.doing, "")
        if why:
            return why
        if set(self.questions.values()) - {tools.NONE}:
            return "is in the middle of a step that may ask the owner something"
        if self.waits_for_owner:
            return "is waiting for the owner's answer first"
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
    level: str = "",
    last_run: str = "",
    waits_for_owner: bool = False,
) -> Agent:
    """Open an agent and begin its record. Every agent is opened through here.

    `last_run` is the one whose conversation `resume` was decided for. With `waits_for_owner`
    no message is typed to it until the owner has said something there.
    """
    name = start.name
    before = _load(name)
    if has_name(name, role):
        raise AeError(f"There's already another agent called {name}.", "See it with `ae list`.")
    if before:
        _must_be_closed(before)
    if resume and last_run and (before is None or before.run != last_run):
        raise AeError(f"{name} was opened again meanwhile.", "Try again.")
    session = before.session if before and resume else ""
    begin = tool.resume(start, session) if resume else tool.start(start)
    saw_it = before is not None and before.reports and before.role == role
    agent = Agent(
        name=name,
        project=str(project),
        folder=str(start.folder),
        tool=tool.name,
        terminal=terminal.name,
        role=role,
        ticket=ticket,
        level=level,
        worktree=worktrees.identity(start.folder),
        run=secrets.token_hex(8),
        session=session,
        said=before.said if before and resume else "",
        reports=tool.reports_status(start.folder),
        hooks=str(installed.called()),
        expects_first=bool(start.message),
        since=clock(),
        needs_you_after=clock() + STARTS_WITHIN,
        waits_for_owner=waits_for_owner,
        handover_then=before.handover_then if saw_it else None,
    )
    if not agent.reports or (tool.silent_until_message and not start.message):
        agent.status = UNKNOWN
    with _places_locked(role), _record_locked(name):
        now = _load(name)
        if now and now.status != STOPPED and (before is None or now.run != before.run):
            raise AeError(f"{name} is already being opened.", "See it with `ae list`.")
        must_have_room(project, name, role)
        # Not what was meant for a removed task whose name this lead has, or the other way round.
        agent.held = now.held if now and (now.role == LEAD) == (role == LEAD) else []
        _save(agent)
    env = {**begin.env, **_kept_elsewhere(), "AE_AGENT": name, "AE_RUN": agent.run}
    try:
        window = terminal.open(terminals.Opening(name, project, replace(begin, env=env)))
    except BaseException:
        _put_back(agent, before)
        raise
    with changing(name) as now:
        if now.run != agent.run:
            raise AeError(f"{name} was opened twice.", "Close the window that has no messages.")
        now.window = window
        now.needs_you_after = clock() + STARTS_WITHIN
    return now


def must_have_room(project: Path, name: str, role: str) -> None:
    """Refuse one more developer or designer than the owner allows in each project.

    One counts until its window is closed, also when it's done, or when ae can't see its window.
    """
    if role not in LIMITED:
        return
    most = settings.load_settings().agents_at_once
    others = [
        agent
        for agent in everyone()
        if agent.role in LIMITED
        and agent.status != STOPPED
        and agent.name != name
        and _same(agent.project, project)
    ]
    if len(others) < most:
        return
    # Asking a terminal takes a moment, so only now.
    others = [agent for agent in others if _is_open(agent) is not False]
    if len(others) < most:
        return
    who = "developer or designer" if len(others) == 1 else "developers and designers"
    names = ", ".join(f"{agent.name} ({agent.doing})" for agent in others)
    # The names come last, as the panel leaves out the end of a long message.
    raise NoRoom(
        f"{project.name} has {len(others)} {who} open, and Setup allows {most} for each project.",
        "First run `ae finish <name>` or `ae close <name>`, or the owner can allow more in Setup. "
        f"Open now: {names}.",
    )


def has_name(name: str, role: str) -> Agent | None:
    """A lead that has the name wanted for a task, or a task that has a lead's.

    Such as the lead of shop-new, and the task new-lead of shop.
    """
    agent = _load(name)
    if agent and (agent.role == LEAD) != (role == LEAD) and Path(agent.folder).exists():
        return agent
    return None


def on_ticket(project: Path, ticket: str) -> Agent | None:
    """The developer or designer that has it: open, or stopped with its worktree still there."""
    for agent in everyone():
        if agent.role in LIMITED and agent.ticket == ticket and _same(agent.project, project):
            if agent.status != STOPPED or is_in(agent, Path(agent.folder)):
                return agent
    return None


def lead_of(project: str) -> Agent | None:
    """The project's lead, open or stopped. None if it never had one."""
    agent = _load(f"{project}-{LEAD}")
    return refresh(agent) if agent and agent.role == LEAD else None


@contextmanager
def only_lead(project: str, patience: float = 1) -> Iterator[bool]:
    """Holds a project's one place for a lead: `ae app` while it has one, `ae start` as it opens one.

    Gives False if another has it.
    """
    path = settings.data_dir() / "service" / "leads" / f"{settings.project_path(project).stem}.lock"
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with files.lock(path, patience) as free:
        yield free


def last(name: str) -> Agent | None:
    """The task's agent, which has stopped. None if there was none. Refuses if it's still open."""
    agent = _load(name)
    if agent is None or agent.role == LEAD:
        return None
    agent = refresh(agent)
    _must_be_closed(agent)
    return agent


def is_in(agent: Agent, folder: Path) -> bool:
    """Whether it worked in this folder, and the same worktree is still there."""
    with suppress(OSError):
        if os.path.samefile(agent.folder, folder):
            # Older records don't say which worktree it was.
            return not agent.worktree or agent.worktree == worktrees.identity(folder)
    return False


def why_not_pick_up(before: Agent, tool: tools.Tool, folder: Path, role: str, ticket: str) -> str:
    """Why an agent can't go on with its last conversation. Empty if it can.

    Only with one known to be its own: the latest in the folder may be the owner's.
    """
    if role == REVIEWER:
        return "a reviewer must be new to the work"
    if not is_in(before, folder):
        return "the last one was in a worktree that isn't there any more"
    if before.role != role:
        was, now = ("quick task" if one == TASK else one for one in (before.role, role))
        return f"the last one was with a {was}, and this is a {now}"
    if before.ticket != ticket:
        return f"the last one was about {f'ticket {before.ticket}' if before.ticket else 'no ticket'}"
    if before.tool != tool.name:
        return "the last one was with another AI tool"
    if not before.session:
        return "ae doesn't know which was its last one"
    if before.window and before.status != STOPPED:
        return "ae can't tell whether the last one is still open"
    return ""


def ended_at_once(name: str) -> bool:
    """Whether an agent that was just opened stops before it has begun."""
    end = time.monotonic() + ENDS_WITHIN
    while True:
        agent = refresh(get(name))
        if agent.status != STARTING or time.monotonic() >= end:
            return agent.status == STOPPED
        time.sleep(LOOK_EVERY)


def _must_be_closed(agent: Agent) -> None:
    """Or two agents would work in one folder, and maybe in one conversation."""
    if agent.status == STOPPED:
        return
    terminal = terminals.get(agent.terminal)
    if agent.window and terminal.can(terminals.SEE):
        try:
            is_open = terminal.is_open(agent.window)
        except AeError as error:
            problem = f"ae can't tell whether {agent.name} is still open. {error}"
            raise AeError(problem, error.next_step) from error
        if is_open:
            raise AeError(
                f"{agent.name} is already open.", f"Go to it with `ae focus {agent.name}`."
            )
    _refuse_if_being_opened(agent)


def _refuse_if_being_opened(agent: Agent) -> None:
    if not agent.window and agent.status != STOPPED and clock() - agent.since < OPENS_WITHIN:
        raise AeError(f"{agent.name} is already being opened.", "See it with `ae list`.")


def _put_back(opened: Agent, before: Agent | None) -> None:
    """After a failed start, as it was, with any message sent meanwhile."""
    with _record_locked(opened.name):
        now = _load(opened.name)
        if now is None or now.run != opened.run:
            return
        if before is None and not now.held:
            files.remove(record_path(opened.name))
            return
        _save(replace(before or replace(now, status=STOPPED), held=now.held))


def hear(name: str, run: str, report: tools.Report, began: int) -> bool:
    """Take in what an agent's tool reported, and say whether held messages can go now."""
    with changing(name) as agent:
        if agent.run != run:
            return False
        before = agent.doing
        _take_in(agent, report, began)
        if agent.doing != before:
            agent.since = clock()
        may_type = bool(agent.held) and not agent.why_not_type
    # Noted first, so that whoever is typing stops after this message.
    with typing(name, HOOK_PATIENCE, insist=False):
        return may_type


def _take_in(agent: Agent, report: tools.Report, began: int) -> None:
    """`began` is when the event's hook started. Events can arrive in another order."""
    agent.why = report.why[:LONGEST_WHY] or agent.why
    if report.heard and not agent.expects_first:  # the first one is from ae
        agent.waits_for_owner = False
    if report.prompted or report.heard:
        _note_handover(agent)
    if report.in_turn is not None and began >= agent.at:
        _note_turn(agent, report)
    _take_in_status(agent, report, began)
    if tools.OPEN not in agent.questions.values() and agent.status != NEEDS_YOU:
        agent.why = ""


def _take_in_status(agent: Agent, report: tools.Report, began: int) -> None:
    if report.session:
        agent.session = report.session
    if report.question:
        _note_question(agent, report, began)
    if report.alone:
        for name in agent.threads:
            if name:
                _note(agent, name, tools.NONE, began)
    if not report.status:
        return
    if not report.first:
        agent.expects_first = False  # even if this is heard late
    if began < agent.at:
        return
    if report.first:
        if agent.status not in (STARTING, UNKNOWN, STOPPED):
            return
        agent.threads.clear()
        agent.needs_you_after = clock() + STARTS_WITHIN  # for the first message to go in
    agent.status, agent.at = report.status, began
    agent.visited = False
    if report.said or report.status == DONE:
        agent.said = _both_ends(report.said)


def _note_turn(agent: Agent, report: tools.Report) -> None:
    """What comes in during a step is only taken in when that ends: what it wrote doesn't have it."""
    if report.prompted:
        agent.to_take_in = agent.in_turn
    elif report.question == tools.NONE:  # the step ended, or the turn
        if agent.to_take_in:
            _note_handover(agent)
        agent.to_take_in = False
    agent.in_turn = bool(report.in_turn)


def _note_handover(agent: Agent) -> None:
    """Something came in, so what's there doesn't have it. From now on only a newer one will do.

    Not before the owner has answered a lead that takes over: until then its handover still holds.
    """
    if not agent.waits_for_owner:
        agent.handover_then = handover_now(agent)


def handed_over_last(agent: Agent) -> bool:
    """Whether a lead wrote its handover after the last thing that came in."""
    return agent.handover_then is not None and handover_now(agent) != agent.handover_then


def handover_now(agent: Agent) -> str:
    """Something else each time it's written. Empty if there's none."""
    if agent.role == LEAD:
        with suppress(OSError):
            found = settings.handover_path(agent.project_name).stat()
            return f"{found.st_mtime_ns}/{found.st_size}"
    return ""


def _both_ends(said: str) -> str:
    if len(said) <= 2 * MOST_KEPT:
        return said
    return f"{said[:MOST_KEPT]} ... {said[-MOST_KEPT:]}"


def _note_question(agent: Agent, report: tools.Report, began: int) -> None:
    if report.thread is not None:
        _note(agent, report.thread, report.question, began)
        return
    questions = agent.questions
    if tools.OPEN not in questions.values():
        busy = [name for name in questions if questions[name] != tools.NONE]
        for name in busy or [""]:
            _note(agent, name, report.question, began)


def _note(agent: Agent, thread: str, question: str, began: int) -> None:
    last = agent.threads.setdefault(thread, {})
    last[question] = max(began, last.get(question, 0))


def send(name: str, text: str, sender: str = "") -> Sent:
    """Type a message into an agent's terminal, or hold it until that's safe.

    Unless said, it's from the agent this runs in.
    """
    try:
        agent = refresh(find(name))
    except NoAgent as error:
        raise NoAgent(
            f"{error} ae can only message agents it opened.",
            "Put it on your ticket instead, with `ae ticket comment`.",
        ) from None
    if not text.strip():
        raise AeError("There's nothing in the message.")
    if len(text) > LONGEST:
        raise AeError(
            f"That's {len(text)} characters. A message can have {LONGEST}.",
            "Put it on a ticket, and send a line that says so.",
        )
    if not sender:
        sender = _without_keys(os.environ.get("AE_AGENT", ""))  # as it'll be typed
        # No agent is called that, or has a name that would end the start of the message early.
        if sender.strip().casefold() in ("", ITSELF) or re.search(r"[\[\]\r\n]", sender):
            sender = "an unnamed sender"
    text = f"{FROM}{sender}] {text}"
    terminal = terminals.get(agent.terminal)
    if not terminal.can(terminals.SEND):
        return _put_on_ticket(agent, text, terminal)
    message = {"id": secrets.token_hex(8), "text": _without_keys(text)}
    with changing(agent.name) as agent:
        agent.held.append(message)
    problem = ""
    try:
        deliver(agent.name)
    except AeError as error:
        problem = f"couldn't be reached: {error}".rstrip(".")
    agent = get(agent.name)
    if message not in agent.held:
        return Sent(agent, SENT)
    return Sent(agent, HELD, problem or agent.why_not_type or "has other messages first")


def deliver(name: str) -> None:
    """Type held messages, oldest first, for as long as it's safe.

    `typing` is let go between messages, to hear whether a question has come up.
    """
    while True:
        with typing(name):
            with changing(name) as agent:
                # Whoever was typing died. The message may have arrived, but typing it
                # twice is better than never.
                _undo(agent)
                if not agent.held or agent.why_not_type:
                    return
                message = agent.held[0]
                _mark_working(agent)
            _type(agent, _from_an_agent(message["text"]))
            with changing(name) as agent:
                _note_typed(agent)
                agent.held = [held for held in agent.held if held["id"] != message["id"]]


def ask_for_handover(name: str, run: str, again: bool = False) -> str:
    """Tell a lead that the owner takes a break, and give why not if that can't be typed now.

    It's typed as the owner would, without the start that `send` gives every message, which is
    how the lead knows that it isn't from an agent. So only for the owner, who chose it in the
    panel, and never put among the messages that wait, where an agent could leave one too.
    `again` is for when something came in after it wrote its handover.
    """
    owner.must_be_here(
        "Only the owner can take a break, at a terminal.",
        "The owner can do that in a terminal of their own.",
    )
    with typing(name):
        with changing(name) as agent:
            _undo(agent)
            if agent.run != run or agent.role != LEAD:
                raise AeError(f"{name} was opened again meanwhile.", "Try again.")
            # It's from the owner, so it's also the answer that a fresh lead waits for.
            why_not = replace(agent, waits_for_owner=False).why_not_type
            if not why_not and agent.status not in (READY, DONE):
                why_not = "is in the middle of something"
            if not why_not and agent.held and not agent.waits_for_owner:
                why_not = "has other messages first"
            if why_not:
                return why_not
            _mark_working(agent)
        _type(agent, BREAK_AGAIN if again else BREAK)
        with changing(name) as agent:
            agent.waits_for_owner = False
            _note_typed(agent)
    return ""


def _from_an_agent(text: str) -> str:
    """A message that waited, in a file that an agent may have changed. It never passes for the owner's."""
    return _without_keys(text if text.startswith(FROM) else f"{FROM}an unnamed sender] {text}")


def _mark_working(agent: Agent) -> None:
    """Before typing, or `wait` would return the previous `done`."""
    agent.before_typing = [agent.status, agent.since, agent.at, tick()]
    agent.status, agent.since, agent.at = WORKING, clock(), agent.before_typing[3]


def _type(agent: Agent, text: str) -> None:
    """The terminal refuses if it would get into what's half typed there."""
    try:
        terminals.get(agent.terminal).send(agent.window, text)
    except BaseException:
        with changing(agent.name) as now:
            _undo(now)
        raise


def _note_typed(agent: Agent) -> None:
    agent.before_typing = []
    agent.typed_at = tick()
    _note_handover(agent)  # its tool may be closed before it says so


def _undo(agent: Agent) -> None:
    """Back to how it was before typing, unless its tool has reported since."""
    if agent.before_typing:
        *before, marked = agent.before_typing
        if agent.at == marked:
            agent.status, agent.since, agent.at = before
        agent.before_typing = []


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
            raise AeError(f"Nothing to report after {seconds}: {states}.", "See how far the work has come.")
        time.sleep(LOOK_EVERY)
        waiting = [get(agent.name) for agent in waiting]
        if now - looked >= LOOK_AGAIN_EVERY:
            waiting, looked = [refresh(agent) for agent in waiting], now


def _has_finished(agent: Agent) -> bool:
    if agent.doing == DONE:
        if agent.before_typing:
            return False
        # Leave time for a held message to be typed, unless that isn't working.
        settles_in = SETTLES_IN + (LOOK_AGAIN_EVERY if agent.held else 0)
        # By the clock that only goes up. It starts afresh with the laptop.
        return not 0 <= tick() - max(agent.at, agent.typed_at) < settles_in * 1e9
    return agent.doing in (STOPPED, NEEDS_YOU)


def refresh(agent: Agent) -> Agent:
    """Catch up on what no hook reports: a closed window, or a message left behind."""
    if agent.status != STOPPED and _is_open(agent) is False:
        with changing(agent.name) as now:
            if now.run == agent.run and now.status != STOPPED:
                now.status, now.since = STOPPED, clock()
        return now
    if agent.held:
        with suppress(AeError):
            deliver(agent.name)
        return get(agent.name)
    return agent


def focus(name: str) -> Agent:
    agent = find(name)
    if not agent.window:
        _refuse_if_being_opened(agent)
        raise AeError(f"{agent.name} isn't open.", "See who is with `ae list`.")
    terminals.get(agent.terminal).focus(agent.window)
    if os.environ.get("AE_AGENT"):  # an agent brought it up, and the owner may be elsewhere
        return agent
    with suppress(AeError), changing(agent.name) as now:
        # Its turn may have ended just now, but then the owner is there to see it.
        now.visited = now.run == agent.run
    return agent


def close(name: str) -> Agent:
    """Close an agent's window. Its record stays, with any message still waiting."""
    agent = find(name)
    _refuse_if_being_opened(agent)
    terminal = terminals.get(agent.terminal)
    if agent.window and (agent.status != STOPPED or terminal.can(terminals.CLOSE)):
        terminal.close(agent.window)
    with changing(agent.name) as now:
        if now.run == agent.run and now.status != STOPPED:
            now.status, now.since = STOPPED, clock()
    return now


def close_unless(name: str, refuse: Callable[[Agent], None]) -> Agent:
    """Close an agent, unless `refuse` raises. No message sets it working in between."""
    with changing(name) as agent:
        refuse(agent)
        before, agent.waits_for_owner = agent.waits_for_owner, True
    try:
        close(name)
    finally:
        with changing(name) as agent:
            agent.waits_for_owner = before
    return agent


def cut_off() -> list[Agent]:
    """Those that are open and may have to be opened again. This only looks."""
    return [agent for agent in everyone() if agent.may_be_cut_off and _is_open(agent) is not False]


def must_open_again(names: Sequence[str]) -> str:
    return ("Opened before ae was updated, so ae may not hear what they do any more. "
            f"Close each with `ae close <name>`, then open it again: {', '.join(names)}")


def everyone() -> list[Agent]:
    return [agent for agent in map(_load, names()) if agent]


def names() -> list[str]:
    return sorted(path.stem for path in folder().glob("*.json")) if folder().is_dir() else []


def pull_request_of(agent: Agent) -> int | None:
    """The one the owner had it opened to review, with `ae review`."""
    found = re.fullmatch(r"pr-([1-9]\d*)", agent.name[len(agent.project_name) + 1 :])
    if agent.role != REVIEWER or agent.ticket or not found:
        return None
    return int(found[1])


def get(name: str) -> Agent:
    agent = _load(name)
    if agent is None:
        raise NoAgent(f"There's no agent called {name}.", "See who there is with `ae list`.")
    return agent


def find(name: str) -> Agent:
    """By its whole name, or without the project if only one agent fits.

    From an agent, or in a project's folder, the short name only means one of that project's.
    """
    agents = everyone()
    for agent in agents:
        if agent.name == name:
            return agent
    fitting = [agent for agent in agents if agent.name == f"{agent.project_name}-{name}"]
    asking = os.environ.get("AE_AGENT")
    if fitting and asking:
        mine = [agent.project for agent in agents if agent.name == asking]
        fitting = [agent for agent in fitting if mine and _same(agent.project, mine[0])]
    elif fitting:
        projects = settings.load_settings().projects_path
        here = worktrees.project_here(projects)
        fitting = [agent for agent in fitting if not here or _same(agent.project, projects / here)]
    if len(fitting) > 1:
        choices = ", ".join(agent.name for agent in fitting)
        raise AeError(f"More than one agent is called {name}.", f"Choose from: {choices}.")
    return fitting[0] if fitting else get(name)


def _same(one: str | Path, other: str | Path) -> bool:
    with suppress(OSError):  # not by comparing names, as capitals may differ
        return os.path.samefile(one, other)
    return str(one) == str(other)


def forget(name: str) -> None:
    """Drop the record of an agent that has been tidied up."""
    with _record_locked(name):
        files.remove(record_path(name))


def record_path(name: str) -> Path:
    return folder() / f"{_check_name(name)}.json"


@contextmanager
def changing(name: str) -> Iterator[Agent]:
    """The record, saved at the end. Be quick: hooks wait for it."""
    with _record_locked(name):
        agent = get(name)
        yield agent
        _save(agent)


@contextmanager
def typing(name: str, patience: float | None = None, insist: bool = True) -> Iterator[None]:
    """Nobody else types to the agent, and what its hooks report waits."""
    with _locked(name, ".typing", patience, insist):
        yield


@contextmanager
def _places_locked(role: str) -> Iterator[None]:
    """From counting who is open until the new one counts, or two could get the last place."""
    if role not in LIMITED:
        yield
        return
    path = settings.data_dir() / "places.lock"  # not in `folder()`, where an agent could have it
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with files.lock(path, PATIENCE) as held:
        if not held:
            raise AeError("Other agents are being opened.", "Try again in a moment.")
        yield


def _record_locked(name: str) -> ContextManager[None]:
    return _locked(name, ".lock")


@contextmanager
def _locked(
    name: str, kind: str, patience: float | None = None, insist: bool = True
) -> Iterator[None]:
    path = record_path(name).with_suffix(kind)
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


def folder() -> Path:
    """Where the records are."""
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
        # `doing` is for the VS Code sidebar, which can't work it out.
        record = {**asdict(agent), "doing": agent.doing}
        files.write(path, json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    except OSError as error:
        raise AeError(f"Can't save {path}: {error}") from error
