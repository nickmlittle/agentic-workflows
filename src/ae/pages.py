"""What the control panel's pages show, and what each choice does.

Each choice calls the function of a command, so both do the same. A page is a function of the
panel that gives a function of a frame, its width and its height, as in `panel.Frame.make`.
"""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Callable

from ae import (
    agents,
    break_pages,
    checks,
    overview,
    projects,
    settings,
    setup_pages,
    terminals,
    tickets,
    tidy_pages,
    tools,
    worktrees,
)
from ae.agents import Agent
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.overview import Overview, Project
from ae.panel import (
    BACK,
    COLUMNS,
    LEAST_COLUMNS,
    LEAST_LINES,
    LINES,
    Frame,
    Make,
    Page,
    Panel,
    Row,
    Text,
    back,
    fits_a_phone,
    in_words,
    paged,
    say,
)
from ae.plain import both, column, cut, plain, width, wrap
from ae.status import NEEDS_YOU, STARTING, UNKNOWN, WORKING

LAST_ROWS = 4  # below the projects on the first page. One is for what's still to be built.
FIRST_WORDS = "Write a few words first, or press esc."


def new(seen: Overview = Overview(), first_time: bool = False) -> Panel:
    panel = Panel(home, small, seen, setup_pages.first_run if first_time else None)
    panel.offer = partial(setup_pages.offer_anywhere, panel)
    return panel


# Lines


def _mark(agent: Agent) -> str:
    return {NEEDS_YOU: "!", UNKNOWN: "?"}.get(agent.doing, " ")


def _short(agent: Agent) -> str:
    """Its name without its project's."""
    return plain(agent.name[len(agent.project_name) + 1 :])


def _full(agent: Agent) -> str:
    return f"{plain(agent.project_name)} {_short(agent)}"


def _agent_columns(agent: Agent, wide: int) -> str:
    """The task's name matters more than the project's, so that's cut first."""
    task = _short(agent)
    project = cut(plain(agent.project_name), max(12, wide - width(task) - 2))
    return column(f"{project} {task}", wide)


def _count(number: int, one: str, many: str = "") -> str:
    return f"{number} {one if number == 1 else many or f'{one}s'}"


# Going somewhere


def go_to(panel: Panel, agent: Agent, who: str = "", stay: bool = False) -> None:
    """Show its window. `stay` is for a page that the owner comes back to."""

    def work(tell) -> str:
        agents.focus(agent.name)
        return ""  # its window says it

    def done(_: str) -> None:
        if panel.is_compact:  # the owner may be on a phone, which stays where it is
            panel.message = _on_a_phone(agent)
        elif not stay:
            panel.home()

    panel.do(f"Going to {who or _full(agent)}.", work, done)


def _on_a_phone(agent: Agent) -> str:
    try:
        return plain(terminals.get(agent.terminal).on_a_phone(agent.name))
    except AeError:
        return ""


def _visit(panel: Panel, agent: Agent) -> Callable[[], None]:
    return lambda: go_to(panel, agent)


def _find(panel: Panel, folder: Path) -> Project | None:
    """The project as it is now."""
    return next((one for one in panel.seen.projects if one.folder == folder), None)


# The first page


def small(panel: Panel) -> Make:
    """Instead of a page that there's no room for."""

    def make(frame: Frame, wide: int, high: int) -> Page:
        waiting, (columns, lines) = panel.seen.needing, panel.size
        if not panel.is_too_small:
            needs = f"This page needs a window of {COLUMNS} by {LINES}. This one is {columns} by {lines}."
            leave = [] if len(panel.stack) == 1 else [Text(), Row(BACK, "Back", panel.leave_hidden)]
            return Page(panel.hidden_page().title, [*say(needs, wide, bold=True), *leave])
        size = (f"This window is {columns} by {lines}. "
                f"Make it at least {LEAST_COLUMNS} by {LEAST_LINES}.")
        out = [*say(size, wide, bold=True), Text()]
        if not waiting:
            return Page("ae", [*out, Text("Nobody needs you.")])
        first = waiting[0]
        need = "agent needs" if len(waiting) == 1 else "agents need"
        name = f"{_short(first)}, {plain(first.project_name)}"
        row = Row(first.name, name, _visit(panel, first))
        return Page("ae", [*out, Text(f"{len(waiting)} {need} you. First:"), row], enter="go to it")

    return make


def home(panel: Panel) -> Make:
    """One list: who needs the owner, then projects, then everything else."""
    begun: dict = {}  # something new that isn't done yet, kept for as long as the panel is open

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        seen, compact = panel.seen, panel.is_compact
        more = Row("more", "Something else", lambda: panel.push(something_else(panel)),
                   "Quick task, tidy up, setup, close ae")
        new = Row("new", "Start something new", lambda: panel.push(
            something_new(panel, begun), typed=begun.get("name", "")),
                  "Give it a name and say what the idea is. ae makes the project")
        problem = [*say(seen.problem, wide)[: 1 if compact else 3], Text()] if seen.problem else []
        if not seen.projects:
            repo = Row("repo", "Start on a repo I already have", lambda: panel.push(repos(panel)),
                       "Pick it, and talk to a lead about it")
            nothing = Text("Nothing here yet. What do you have?", True)
            waiting = _who_needs_you(panel, frame, wide, high) if seen.needing else []
            return Page("ae", [*problem, *waiting, nothing, Text(), new, repo, more])

        out = [*problem, *_who_needs_you(panel, frame, wide, high)]
        room = max(3, high - 1 - len(out) - LAST_ROWS - 2)
        if compact:  # nine numbers: three are for what's below, and the others for these two lists
            room = 6 - sum(isinstance(line, Row) for line in out)
        shown = seen.projects if len(seen.projects) <= room else seen.projects[: room - 1]
        out.append(Text("Projects", True))
        for project in shown:
            go = partial(panel.push, project_page(panel, project.folder))
            out.append(_project_row(panel, project, wide, go))
        if len(shown) < len(seen.projects):
            every = pick(panel, "All projects",
                         lambda one: panel.push(project_page(panel, one.folder)))
            rest = f"{'' if compact else '  '}and {len(seen.projects) - len(shown)} more"
            out.append(Row("all projects", rest, lambda: panel.push(every)))
        repo = Row("repo", "Start on a repo I already have", lambda: panel.push(repos(panel)))
        return Page("ae", [*out, Text(), new, repo, more], overview.summary(seen))

    return make


def _project_row(panel: Panel, project: Project, wide: int, go: Callable[[], None]) -> Row:
    names = 15 if panel.is_compact else min(44, int(wide * 0.42))
    start = "" if panel.is_compact else "  "
    says = break_pages.status(panel, project, wide - names - 5 if panel.is_compact else 200)
    return Row(f"p/{project.folder}", f"{start}{column(plain(project.name), names)}{says}", go,
               "Its agents, and what you can do there")


def _agent_row(panel: Panel, agent: Agent, wide: int) -> Row:
    """One that needs the owner. In a small window its reason gets a line of its own."""
    go, since = _visit(panel, agent), overview.ago(agent.since)
    if panel.is_compact:
        room = wide - 5 - 3 - width(since)
        who = both(plain(agent.project_name), _short(agent), room)
        text = f"{_mark(agent)} {column(who, room + 1)}{since}"
        return Row(agent.name, text, go, sub=f"  {overview.why(agent, wide - 8)}")
    names = min(44, int(wide * 0.42))
    reasons = wide - names - 15
    reason = column(overview.why(agent, reasons - 1), reasons)
    text = f"{_mark(agent)} {_agent_columns(agent, names)}{reason}{since:>9}"
    return Row(agent.name, text, go, f"Go to {_full(agent)}")


def _who_needs_you(panel: Panel, frame: Frame, wide: int, high: int) -> list:
    waiting = panel.seen.needing
    if not waiting:
        return [Text("Nobody needs you.", True), Text()]
    out: list = [Text("Needs you", True)]
    if panel.is_compact:
        most = 3 if len(waiting) <= 3 else 2
        out += [_agent_row(panel, agent, wide) for agent in waiting[:most]]
        if len(waiting) > most:
            out.append(Row("all", f"and {len(waiting) - most} more",
                           lambda: panel.push(everyone_waiting(panel))))
        return [*out, Text()]
    most = len(waiting) if frame.kept.get("all") else max(3, high - 15)
    out += [_agent_row(panel, agent, wide) for agent in waiting[:most]]
    if len(waiting) > most:

        def show_all() -> None:
            frame.kept["all"] = True
            frame.here = waiting[most].name

        out.append(Row("all", f"  and {len(waiting) - most} more", show_all))
    return [*out, Text()]


def everyone_waiting(panel: Panel) -> Make:
    """In a small window, where they don't all fit on the first page."""

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        rows = [_agent_row(panel, agent, wide) for agent in panel.seen.needing]
        if panel.is_compact:
            rows = paged(frame, rows, high - 2, each=2)
        none = [] if rows else [Text("Nobody needs you.")]
        return Page("Needs you", [*rows, *none, Text(), back(panel)])

    return make


# A project


def project_page(panel: Panel, folder: Path) -> Make:
    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        frame.kept["project"] = folder  # by which the pages after it find their way back
        project, compact = _find(panel, folder), panel.is_compact
        if project is None:
            return Page(folder.name, [Text("There's nothing open here any more."), Text(), back(panel)])
        lead = project.lead
        left = _where_it_was_left(panel, frame, project, wide) if project.here and not lead else []
        rows = _agents_there(panel, frame, project, wide)
        out = [] if compact and rows else left
        if compact and len(rows) > 4:  # or there wouldn't be a number for every choice
            rest = partial(panel.push, all_its_agents(panel, folder))
            rows = [*rows[:3], Row("agents", f"and {len(rows) - 3} more", rest)]
        if rows:
            out += [Text("Agents", True), *rows, Text()]
        breaks = break_pages.is_under_way(panel, project)
        if project.here and (lead or breaks):
            out.append(break_pages.row(panel, project, go_to))
        if lead and not breaks:
            out.append(Row("close lead", "Close its lead",
                           lambda: panel.push(close_lead(panel, folder)),
                           "Its conversation can be picked up again"))
        if project.here:
            if not lead and not breaks:
                out += _open_lead_rows(panel, project)
            if project.taken_on:
                out.append(Row("ticket", "Start an agent on a ticket",
                               partial(_pick_ticket, panel, folder),
                               "A developer or designer, in a worktree of its own"))
            quick = Row("quick", "Quick task", lambda: panel.push(quick_task(panel, project)),
                        "One agent, without a ticket or a review")
            out.append(quick)
        if _others(project):
            out.append(Row("close", "Close one of its other agents",
                           lambda: panel.push(close_one(panel, folder)),
                           "Its work stays, and it can be opened again"))
        room = wide - width(plain(project.name)) - 5 if compact else 200
        return Page(project.name, [*out, *([Text()] if compact else []), back(panel)],
                    break_pages.status(panel, project, room))

    return make


def _agents_there(panel: Panel, frame: Frame, project: Project, wide: int) -> list[Row]:
    """Its open agents, those that need the owner first, and then those that can be opened again."""
    waiting, compact = project.needing, panel.is_compact
    there = [*waiting, *(agent for agent in project.open if agent not in waiting)]
    stopped = _can_open_again(panel, frame, project)
    names = min(24, int(wide * 0.36))
    if compact:
        names = min(17, max([width(_short(one)) for one in (*there, *stopped)], default=0) + 1)
    room, rows = wide - names - (8 if compact else 6), []
    for agent in there:
        words = cut(overview.doing_words(agent, project, room), room)
        text = f"{_mark(agent)} {column(_short(agent), names)}{words}"
        rows.append(Row(agent.name, text, _visit(panel, agent), f"Go to {_full(agent)}"))
    for agent in stopped:
        text = f"  {column(_short(agent), names)}stopped"
        go = partial(panel.push, open_again(panel, agent))
        rows.append(Row(agent.name, text, go, f"Open {_short(agent)} again"))
    return rows


def all_its_agents(panel: Panel, folder: Path) -> Make:
    """In a small window, where they don't all fit on the project's page."""

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        rows = _agents_there(panel, frame, project, wide) if project else []
        if panel.is_compact:
            rows = paged(frame, rows, high - 2)
        none = [] if rows else [Text("No agent is open.")]
        return Page(f"{folder.name}: its agents", [*rows, *none, Text(), back(panel)])

    return make


def _others(project: Project) -> list[Agent]:
    """Its open agents but for the lead."""
    return [agent for agent in project.open if agent.role != agents.LEAD]


def _to_project(panel: Panel, folder: Path, message: str = "") -> None:
    """Back to its page, from a page that was opened there."""
    panel.back_to(lambda frame: frame.kept.get("project") == folder, message)


def _where_it_was_left(panel: Panel, frame: Frame, project: Project, wide: int) -> list:
    out, last = [], project.last_lead
    said = overview.quote(last.said, 3 * (wide - (8 if panel.is_compact else 16))) if last else ""
    if said:
        out += [Text(f"Where you left it, {overview.day(project.used)}", True)]
        out += [*say(f"The lead said: {said}", wide), Text()]
    if project.taken_on and not panel.is_compact:  # there's no room for it there
        # Once for each time the page is opened, as tickets on GitHub take a while.
        counted = panel.find(f"tickets/{project.folder}", frame.number, lambda: _tickets(project.name))
        if counted:
            out += [*say(counted, wide), Text()]
    return out


def _tickets(project: str) -> str:
    """How many can start or wait for the owner. Empty if none do."""
    try:
        there = tickets.open_store(project, settings.load_project(project)).open_tickets()
    except (AeError, OSError):
        return "Its tickets can't be read just now."
    ready = len(_that_can_start(there))
    waiting = sum(ticket.status == "needs decision" for ticket in there)
    said = [f"{_count(ready, 'ticket')} can start"] if ready else []
    if waiting:
        noun = "" if ready else " ticket" if waiting == 1 else " tickets"
        said.append(f"{waiting}{noun} {'waits' if waiting == 1 else 'wait'} for a decision from you")
    return f"{', '.join(said)}." if said else ""


def _that_can_start(there: list[tickets.Ticket]) -> list[tickets.Ticket]:
    """Of a project's open tickets: those that are ready, and that wait for no other."""
    still_open = {ticket.id for ticket in there}
    return [ticket for ticket in there
            if ticket.status == "ready" and not still_open.intersection(ticket.blocked_by)]


def _can_open_again(panel: Panel, frame: Frame, project: Project) -> list[Agent]:
    """Those that have stopped and whose worktree is still there, which git is asked about."""
    if not project.here or not project.stopped:
        return []
    stopped = project.stopped
    parent = project.folder.parent
    version = (frame.number, tuple((agent.name, agent.run) for agent in stopped))
    found = panel.find(
        f"stopped/{project.folder}",
        version,
        lambda: {agent.run for agent in stopped if agents.is_in(agent, parent / agent.name)},
    )
    return [agent for agent in stopped if agent.run in (found or ())]


def _open_lead_rows(panel: Panel, project: Project) -> list[Row]:
    if not project.taken_on:
        hint = "First, one question about where its work may go"
        return [Row("lead", "Open its lead", lambda: _look_at_repo(panel, project.name), hint)]
    last = project.last_lead
    if not last or not last.session:
        first = partial(panel.push, open_lead(panel, project, pick_up=False))
        return [Row("lead", "Open its lead", first, "Opens in its own window")]
    on = partial(panel.push, open_lead(panel, project, pick_up=True))
    afresh = partial(panel.push, open_lead(panel, project, pick_up=False))
    handover = opening.handover_of(project.name, last)
    reads = "It reads the tickets instead of the old conversation"
    if handover:
        reads = f"It reads the tickets, and the handover from {overview.day(handover.written)}"
    short = f"With a handover from {overview.day(handover.written)}" if handover else "It reads the tickets"
    return [
        Row("lead", "Carry on with its lead", on, "Its conversation goes on where it stopped",
            sub="Its conversation goes on"),
        Row("fresh", "Start with a fresh lead", afresh, reads, sub=short),
    ]


# Closing. It asks first, as a wrong number is easily pressed.


def close_lead(panel: Panel, folder: Path) -> Make:
    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        lead, title = project.lead if project else None, f"Close {plain(folder.name)}'s lead?"
        if lead is None:
            return Page(title, [Text("It isn't open any more."), Text(), back(panel)])

        def take_a_break() -> None:
            panel.pop()
            panel.push(break_pages.take_a_break(panel, folder, go_to))

        out = [*_what_it_is_on(lead, wide), *say("You can pick up its conversation again later.", wide),
               Text()]
        many = len(_others(project))
        if many:
            keeps, has = ("agent keeps", "it has") if many == 1 else (f"{many} agents keep", "they have")
            out += [*say(f"Its other {keeps} working. What {has} to say comes to you.", wide), Text()]
        out.append(Row("go", "Close it", partial(_close, panel, lead, folder)))
        if project.here:
            out.append(Row("break", "Take a break instead", take_a_break, break_pages.FRESH,
                           sub=break_pages.FRESH))
        return Page(title, [*out, back(panel, "Keep it open")])

    return make


def _what_it_is_on(agent: Agent, wide: int) -> list:
    if agent.doing in (WORKING, STARTING):
        return [*say(break_pages.is_busy_with_it(agent), wide, bold=True), Text()]
    if agent.doing == NEEDS_YOU:
        return [Text("It's asking you something.", True), Text()]
    return []


def close_one(panel: Panel, folder: Path) -> Make:
    """Which of its agents, but for the lead."""

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        there, names, rows = _others(project) if project else [], 26, []
        if panel.is_compact:
            names = min(18, max([width(_short(one)) for one in there], default=0) + 1)
        for agent in there:
            room = wide - names - (7 if panel.is_compact else 5)
            words = cut(overview.doing_words(agent, project, room), room)
            go = partial(panel.push, close_it(panel, folder, agent))
            rows.append(Row(agent.name, f"{column(_short(agent), names)}{words}", go))
        if panel.is_compact:
            rows = paged(frame, rows, high - 2)
        none = [] if rows else [Text("No other agent is open.")]
        return Page("Close which one?", [*rows, *none, Text(), back(panel)], folder.name)

    return make


def close_it(panel: Panel, folder: Path, agent: Agent) -> Make:
    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project, title = _find(panel, folder), f"Close {_short(agent)}?"
        now = next((one for one in _others(project) if one.name == agent.name), None) if project else None
        if now is None:
            return Page(title, [Text("It has stopped already."), Text(), back(panel)])
        about = "Its work stays where it is, and it can be opened again."
        return Page(title, [
            *_what_it_is_on(now, wide), *say(about, wide), Text(),
            Row("go", "Close it", partial(_close, panel, now, folder)), back(panel, "Keep it open"),
        ], folder.name)

    return make


def _close(panel: Panel, agent: Agent, folder: Path) -> None:
    def work(tell) -> str:
        agents.close(agent.name)
        return f"Closed {_full(agent)}."

    panel.do(f"Closing {_full(agent)}.", work, partial(_to_project, panel, folder))


# Starting an agent on a ticket. The owner stays here, to start the next.


def _in_the_places(project: Project) -> list[Agent]:
    """Those that count for how many may be open at once."""
    return [agent for agent in project.open if agent.role in agents.LIMITED]


def _pick_ticket(panel: Panel, folder: Path) -> None:
    project, name, found = _find(panel, folder), folder.name, []
    if project and len(_in_the_places(project)) >= settings.load_settings().agents_at_once:
        panel.push(no_room(panel, folder))
        return

    def work(tell) -> str:
        there = tickets.open_store(name, settings.load_project(name)).open_tickets()
        can = [one for one in _that_can_start(there)
               if one.type != "epic" and not agents.on_ticket(folder, one.id)]
        first = {priority: at for at, priority in enumerate(tickets.PRIORITIES)}
        can.sort(key=lambda one: first.get(one.priority, len(first)))
        ready = sum(one.status == "ready" and one.type != "epic" for one in there)
        waits = ready - sum(one.type != "epic" for one in _that_can_start(there))
        found.extend([can, waits])
        return ""

    def failed(error: Exception) -> None:
        panel.message = f"Its tickets can't be read just now. {in_words(error)}"

    panel.do(f"Reading {plain(name)}'s tickets.", work,
             lambda _: panel.push(which_ticket(panel, folder, *found)), failed)


def which_ticket(panel: Panel, folder: Path, there: list[tickets.Ticket], waits: int) -> Make:
    """`waits` is how many are ready, but wait for others."""
    title = f"{plain(folder.name)}: which ticket?"
    more = f"{waits} more" if there else str(waits)
    later = [Text(f"{more} {'waits' if waits == 1 else 'wait'} for other tickets.")] if waits else []

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        if not there:
            ask = "Ask its lead for something new, or choose Quick task."
            return Page(title, [Text("No ticket can start now.", True), *later, Text(),
                                *say(ask, wide), Text(), back(panel)])
        rows = [Row(f"t/{one.id}", plain(f"{one.id} {one.title}"),
                    partial(panel.push, start_ticket(panel, folder, one))) for one in there]
        if panel.is_compact:
            rows = paged(frame, rows, high - 2 - 2 * len(later))
        return Page(title, [*rows, Text(), *later, *([Text()] if later else []), back(panel)])

    return make


def start_ticket(panel: Panel, folder: Path, ticket: tickets.Ticket) -> Make:
    name = folder.name

    def go(role: str) -> None:
        panel.do(
            f"Starting a {role} on ticket {plain(ticket.id)}.",
            lambda tell: opening.start_on_ticket(name, ticket.id, role, tell), started, failed)

    def started(agent: str) -> None:
        _to_project(panel, folder, f"Started {plain(agent[len(name) + 1 :])}. It's at work.")

    def failed(error: Exception) -> None:
        cause: BaseException | None = error
        while cause and not isinstance(cause, agents.NoRoom):
            cause = cause.__cause__
        if cause:  # someone else has just taken the last place
            _to_project(panel, folder)
            panel.push(no_room(panel, folder))
        else:
            panel.explain(error)

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        told = "No lead is open, so it comes to you when it's done."
        if project and project.lead:
            told = "ae tells the lead that you started it."
        builds, draws = "It builds it", "It makes a drawing to try first"
        return Page(f"Start ticket {plain(ticket.id)}?", [
            *say(ticket.title, wide, bold=True)[:4], Text(),
            *say(f"It gets a worktree of its own. {told}", wide), Text(),
            Row("developer", "Start a developer", partial(go, "developer"), builds, sub=builds),
            Row("designer", "Start a designer instead", partial(go, "designer"), draws),
            back(panel)])

    return make


def no_room(panel: Panel, folder: Path) -> Make:
    """As many are open as the owner allows: who they are, and closing one."""

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        project, most = _find(panel, folder), settings.load_settings().agents_at_once
        there = _in_the_places(project) if project else []

        def close() -> None:
            panel.pop()
            panel.push(close_one(panel, folder))

        who = []
        for agent in there:
            words = overview.doing_words(agent, project, wide - 22)
            who.append(Text(f"  {column(_short(agent), 18)}{cut(words, wide - 22)}"))
        fit = max(3, high - 9)
        if len(who) > fit:
            who = [*who[: fit - 1], Text(f"  and {len(who) - fit + 1} more")]
        is_are = "agent is" if len(there) == 1 else "agents are"
        full = f"{len(there)} {is_are} open there, the most at once."
        if len(there) < most:  # one has stopped meanwhile
            full = f"{len(there)} {is_are} open there, so there's room again."
        return Page(f"{plain(folder.name)}: no room", [
            *say(full, wide, bold=True), Text(), *who, Text(),
            *say("Setup can change how many.", wide), Text(),
            Row("close", "Close one first", close, "Its work stays", sub="Its work stays"),
            back(panel)])

    return make


def open_again(panel: Panel, agent: Agent) -> Make:
    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        name = f"goes on/{agent.name}/{frame.number}"
        goes_on = panel.find(name, 0, lambda: _why_not_go_on(agent))
        title = f"Open {_full(agent)} again"
        if goes_on is None:  # without choices, or the pointer would be on one before the rest
            return Page(title, [Text("Looking for its conversation...")])
        rows = []
        if not goes_on:
            rows.append(Row("on", "Carry on where it stopped", partial(_open_again, panel, agent),
                            "Its conversation goes on"))
        rows.append(Row("new", "Start a new conversation", partial(_open_again, panel, agent, True),
                        "Its work is still there"))
        about = [*say(f"It starts a new conversation: {goes_on}.", wide), Text()] if goes_on else []
        return Page(title, [*about, *rows, back(panel)])

    return make


def _why_not_go_on(agent: Agent) -> str:
    try:
        tool = tools.get(settings.load_settings().tool)
        return agents.why_not_pick_up(agent, tool, Path(agent.folder), agent.role, agent.ticket)
    except (AeError, OSError) as error:
        return in_words(error).rstrip(".")


def _open_again(panel: Panel, agent: Agent, new: bool = False) -> None:
    panel.do(
        f"Opening {_full(agent)}.",
        lambda tell: opening.open_again(agent, tell, new=new),
        failed=partial(_explain_opening, panel),
    )


def _explain_opening(panel: Panel, error: Exception) -> None:
    if isinstance(error, opening.NoConversation):
        panel.message = f"{error} Start a new one instead."
    else:
        panel.explain(error)


# Leads


def open_lead(panel: Panel, project: Project, pick_up: bool, types: bool = False) -> Make:
    """In a small window nothing has to be typed, and `types` is for when the owner wants to."""

    def begin(about: str) -> None:
        panel.do(
            f"Opening {plain(project.name)}'s lead.",
            lambda tell: opening.open_lead(project.name, tell, about, pick_up),
            done=_opened,
            failed=partial(failed, about),
        )

    def _opened(said: str) -> None:
        lead = agents.lead_of(project.name)
        panel.home(f"{said} {_on_a_phone(lead)}".strip() if panel.is_compact and lead else said)

    def failed(about: str, error: Exception) -> None:
        if isinstance(error, opening.NoConversation):
            panel.pop()
            panel.push(open_lead(panel, project, pick_up=False), typed=about)
            key = "1" if panel.is_compact and not about else "enter"
            panel.message = f"{error} Press {key} to start a new one."
        else:
            panel.explain(error)

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        title = f"Open {project.name}'s lead"
        if panel.is_compact and not types and not frame.typed:
            return Page(title, _without_typing(wide))
        about = "Leave it empty, and it tells you where things stand."
        lines = [Text("What should it start with?", True), *say(about, wide), Text()]
        return Page(title, lines, ask=begin,
                    enter="open it" if panel.is_compact else "open its window")

    def _without_typing(wide: int) -> list:
        handover = opening.handover_of(project.name, project.last_lead)
        about = "Its conversation goes on where it stopped."
        if not pick_up:
            about = "A new conversation. It reads the tickets."
            if handover:
                about = ("A new conversation. It reads the tickets, and the handover from "
                         f"{overview.day(handover.written)}.")
        tells, by_hand = "It tells you where things stand", "You type a sentence"
        return [
            *say(about, wide), Text(),
            Row("go", "Open it", partial(begin, ""), tells, sub=tells),
            Row("say", "First say what to start with",
                lambda: panel.push(open_lead(panel, project, pick_up, types=True)), by_hand, sub=by_hand),
            back(panel)]

    return make


# Something new


def something_new(panel: Panel, begun: dict) -> Make:
    """Its name, on this page, and then the idea. Nothing is made before that.

    `begun` remembers the name, the idea, and which folders ae has made. One of those is gone on
    with when something after that failed, until it has a lead.
    """

    def make(frame: Frame, wide: int, high: int) -> Page:
        def go_on(typed: str) -> None:
            if not typed:
                panel.message = FIRST_WORDS
                return
            begun["name"] = typed
            name = projects.name_for(typed)
            has_lead = agents.record_path(f"{name}-{agents.LEAD}").exists()
            folder = settings.load_settings().projects_path / name
            if has_lead or folder not in begun.get("made", ()):
                projects.must_be_new(name)
            panel.push(the_idea(panel, name, begun), typed=begun.get("idea", ""))

        folder = settings.load_settings().projects_folder
        about = f"You see the folder's name before ae makes it, in {folder}."
        lines = [Text("What do you want to call it?", True), *say(about, wide), Text()]
        return Page("Start something new", lines, ask=go_on, enter="go on")

    return make


def the_idea(panel: Panel, name: str, begun: dict) -> Make:
    def begin(idea: str) -> None:
        begun["idea"] = idea

        def work(tell) -> str:
            made = begun.setdefault("made", set())
            folder = settings.load_settings().projects_path / name
            if folder not in made:
                projects.make_folder(name)
                made.add(folder)
            projects.begin(name)
            about = f"Something new, to shape with them now: {idea}" if idea else ""
            return opening.open_lead(name, lambda line: None, about, pick_up=False)

        def done(message: str) -> None:
            begun.clear()
            panel.home(message)

        failed = ask_who_signs(panel, begun.setdefault("who", {}), lambda: begin(idea))
        panel.do(f"Making {name}, and opening its lead.", work, done, failed)

    def make(frame: Frame, wide: int, high: int) -> Page:
        def leave() -> None:
            begun["idea"] = frame.typed
            panel.pop()

        chosen = settings.load_settings()
        folder, whole = Path(chosen.projects_folder) / name, chosen.projects_path / name
        where = f"ae makes the folder {folder}. For another name, press esc."
        made = begun.get("made", set())
        if whole in made:
            where = f"ae has made the folder {folder}. Press enter to go on from there."
        others = " and ".join(sorted(one.name for one in made - {whole}))
        left = f"What ae made before stays where it is: {others}." if others else ""
        stays = f"Its work stays on this laptop. `ae setup {name}` can change that later."
        lines = [
            *say(where, wide), *say(stays, wide), *(say(left, wide) if left else []), Text(),
            Text("What's the idea, in a sentence?", True),
            *say("Its lead starts with that. You can also leave it empty, and tell the lead.", wide),
            Text(),
        ]
        return Page(f"Start {name}", lines, ask=begin, leave=leave,
                    enter="open its lead" if whole in made else "make it and open its lead")

    return make


# Who git says made the work


def ask_who_signs(
    panel: Panel, typed: dict, again: Callable[[], None]
) -> Callable[[Exception], None]:
    """For when something failed: if git only lacks a name or email, ask, and do it again.

    `typed` keeps what the owner typed, for when they leave those pages and come back.
    """

    def failed(error: Exception) -> None:
        if isinstance(error, worktrees.NoName):
            panel.push(who_signs(panel, error, typed, again), typed.get(error.missing[0], ""))
        else:
            panel.explain(error)

    return failed


def who_signs(
    panel: Panel, lacks: worktrees.NoName, typed: dict, again: Callable[[], None], at: int = 0
) -> Make:
    """One page for each thing git lacks. Nothing is saved before the last."""
    one, last = lacks.missing[at], at == len(lacks.missing) - 1
    check = {"name": projects.name_for_git, "email": projects.email_for_git}[one]

    def go_on(answer: str) -> None:
        typed[one] = answer
        if not answer:
            panel.message = f"Type your {one} first, or press esc."
            return
        check(answer)
        if last:
            panel.do("Saving that in git's settings.", save, done, failed)
        else:
            after = typed.get(lacks.missing[at + 1], "")
            panel.push(who_signs(panel, lacks, typed, again, at + 1), after)

    def save(tell) -> str:
        worktrees.sign_as(lacks.folder, {what: typed[what] for what in lacks.missing})
        return ""

    def done(_: str) -> None:
        for _page in lacks.missing:
            panel.pop()
        again()

    def failed(error: Exception) -> None:
        panel.explain(error)
        if isinstance(error, worktrees.NoName):
            panel.message += " Put your own between the quotes. Then press enter here."

    def make(frame: Frame, wide: int, high: int) -> Page:
        def leave() -> None:
            typed[one] = frame.typed
            panel.pop()

        why = ("git keeps the history of your work, and signs each change with your name and "
               "email. Anyone you share the project with can see them.")
        where = ("This isn't a sign-in, and ae sends them nowhere. It asks once, and saves them in "
                 "git's own settings, for all your projects on this laptop.")
        if at:  # the page before said that
            why = ("This goes beside your name on each change, so use one you don't mind others "
                   "seeing.")
            where = "ae saves both in git's own settings, for all your projects on this laptop."
        lines = [*say(why, wide), Text(), *say(where, wide), Text(),
                 Text(f"What's your {one}?", True), Text()]
        return Page("Your name and email", lines, ask=go_on, leave=leave,
                    enter="save and go on" if last else "go on")

    return make


# A repo that ae hasn't worked on


def repos(panel: Panel) -> Make:
    folder = settings.load_settings().projects_folder

    def make(frame: Frame, wide: int, high: int) -> Page:
        found = [one for one in panel.seen.repos if frame.typed in one.name.lower()]
        where = f'With "{frame.typed}", in {folder}' if frame.typed else (
            f"Type to narrow the list. In {folder}")
        rows = [
            Row(f"r/{one.name}", f"{column(plain(one.name), 32)}changed {overview.day(one.used)}",
                partial(_look_at_repo, panel, one.name))
            for one in found
        ]
        none = Text("None is called that." if frame.typed else "There are no others.")

        def elsewhere() -> None:
            panel.message = f"Move it into {folder}, or change that folder under Setup."

        missing = Row("where", "It isn't in this list", elsewhere)
        lines = [Text("Which one?", True), Text(where), Text(), *(rows or [none]), Text(), missing]
        return Page("Start on a repo I already have", [*lines, back(panel)], narrows=True)

    return make


def _look_at_repo(panel: Panel, name: str) -> None:
    found: list = []

    def work(tell) -> str:
        repo = projects.look_at(name)
        there = projects.find_tickets(repo.folder)
        found.extend([repo, replace(projects.answers_for(repo, None), found=there)])
        return ""

    panel.do(f"Looking at {plain(name)}.", work,
             lambda _: panel.push(first_time(panel, name, *found)))


def first_time(
    panel: Panel, name: str, repo: projects.Repo, suggested: projects.Answers
) -> Make:
    """The one question that can do harm if it's wrong."""

    def make(frame: Frame, wide: int, high: int) -> Page:
        changed = frame.kept.get("changed")
        now = changed or suggested

        def begin(stays: bool) -> None:
            if now.suggests_github and not stays:
                ask_about_tickets()
            else:
                open_lead(stays, changed or (now if now.suggests_github else None))

        def ask_about_tickets() -> None:
            question: list[str] = []

            def look(tell) -> str:
                question.append(projects.question_about_tickets(name, now.settled(stays=False)))
                return ""

            def answer(yes: bool) -> None:
                if yes:
                    frame.kept["agreed"] = question[0]
                    open_lead(False, replace(now, agreed=question[0]))
                else:
                    open_lead(False, replace(now, found=None))

            def ask(_: str) -> None:
                if question[0] == frame.kept.get("agreed"):  # before its lead failed to open
                    answer(True)
                    return
                setup_pages.open_question(
                    panel, f"{name}: its tickets", question[0],
                    ("Yes, they may", "Its lead opens next"),
                    ("No, keep its tickets in files on this laptop", "Its lead opens next"), answer)

            def failed(error: Exception) -> None:
                panel.message = (f"Nothing is saved yet. {error} Try again, or for tickets in files "
                                 "choose Change what's below first, and Its tickets.")

            panel.do("Looking at where its tickets live.", look, ask, failed)

        def open_lead(stays: bool, answers: projects.Answers | None) -> None:
            def work(tell) -> str:
                # Kept, as its lead may fail to open, and the owner then choose again.
                frame.kept["saved"] = projects.take_on(
                    name, stays, answers, frame.kept.get("saved"))
                return opening.open_lead(name, lambda line: None, pick_up=False)

            failed = ask_who_signs(
                panel, frame.kept.setdefault("who", {}), lambda: open_lead(stays, answers))
            panel.do(f"Opening {plain(name)}'s lead.", work, failed=failed)

        def keep(answers: projects.Answers) -> None:
            frame.kept["changed"] = answers
            panel.pop()
            panel.message = "Kept. They're saved once you say whether its work may leave."

        def change() -> None:
            has_gh: list = []

            def look(tell) -> str:
                has_gh.append(checks.has_gh())
                return ""

            panel.do(f"Looking at {plain(name)}.", look, lambda _: panel.push(
                setup_pages.answers(panel, name, repo, now, has_gh[0], keep, new=True)))

        out: list = []
        if repo.empty:
            out += say("It has no commits, and ae needs one to start from. It adds an empty one. "
                        "Your files aren't touched.", wide)
            out.append(Text())
        copy = "It has no copy anywhere else."
        if repo.shared:
            copy = "It has a copy on GitHub." if repo.on_github else "It has a copy somewhere else."
        out += [Text("May its work leave this laptop?", True), Text(copy), Text()]
        lead_may = bool(changed and changed.others.lead_may_merge_small_fixes)
        merges = "Then you still approve every merge" if lead_may else "Its lead opens next"
        out.append(Row("stay", "No, keep everything here", lambda: begin(True),
                       f"Nothing is ever pushed. {merges}"))
        if repo.shared:
            how = "through pull requests on GitHub" if repo.on_github else "agents may push it"
            merges = ("The lead may merge small fixes, and you approve the rest" if lead_may
                      else "You still approve every merge")
            out.append(Row("push", f"Yes, {how}", lambda: begin(False),
                           f"{merges}. Its lead opens next"))
        out.append(Row("change", "Change what's below first", change,
                       "Then say whether its work may leave"))
        out += [back(panel), Text()]
        for what, answer in setup_pages.in_short(now):
            out.append(Text(f"{column(what, 26)}{answer}"))
            if what == "Its tickets":
                out += [Text(f"{'':26}{line}")
                        for line in wrap(plain(setup_pages.about_found(now)), wide - 28) if line]
        return Page(f"{name}, for the first time", out)

    return make


# Everything else


def pick(panel: Panel, title: str, then: Callable[[Project], None], every: bool = True) -> Make:
    """`every` is false for what can only be done in the projects folder."""

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        some = [one for one in panel.seen.projects if every or one.here and one.taken_on]
        if panel.is_compact:  # letters may be hard to reach there, so its numbers lead to them all
            rows = [_project_row(panel, one, wide, partial(then, one)) for one in some]
            none = [] if rows else [Text("There are none yet.")]
            return Page(title, [*paged(frame, rows, high - 2), *none, Text(), back(panel)],
                        narrows=True)
        names = min(44, int(wide * 0.42))
        found = [one for one in some if frame.typed in one.name.lower()]
        rows = [Row(f"p/{one.folder}",
                    f"{column(plain(one.name), names)}{break_pages.status(panel, one)}",
                    partial(then, one)) for one in found]
        top = Text(f'With "{frame.typed}"' if frame.typed else "Type to narrow the list.")
        none = Text("None is called that." if frame.typed else "There are none yet.")
        return Page(title, [top, Text(), *(rows or [none]), Text(), back(panel)], narrows=True)

    return make


def quick_task(panel: Panel, project: Project) -> Make:
    def begin(about: str) -> None:
        if not about:
            panel.message = FIRST_WORDS
            return
        panel.do(
            f"Opening an agent in {plain(project.name)}.",
            lambda tell: opening.quick_task(project.name, about, tell),
        )

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        about = "One agent does it in a worktree of its own. No ticket, no review."
        lines = [Text("What should be done?", True), *say(about, wide), Text()]
        if not project.taken_on:
            lines = say("First open its lead once, and say where its work may go.", wide)
            return Page(f"Quick task in {project.name}", [*lines, Text(), back(panel)])
        return Page(f"Quick task in {project.name}", lines, ask=begin,
                    enter="start it" if panel.is_compact else "open its window")

    return make


def something_else(panel: Panel) -> Make:
    which = pick(panel, "Quick task: in which project?",
                 lambda one: panel.push(quick_task(panel, one)), every=False)
    which_project = pick(panel, "Which project?",
                         lambda one: setup_pages.open_answers(panel, one.name), every=False)

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        compact = panel.is_compact
        return Page("Something else", [
            Row("quick", "Quick task", lambda: panel.push(which),
                "One agent, without a ticket or a review",
                sub="One agent, without a ticket"),
            Row("tidy", "Tidy up", lambda: panel.push(tidy_pages.tidy_up(panel)),
                "See every worktree, and delete those that can go",
                sub="See every worktree, and delete some"),
            Row("setup", "Setup", lambda: setup_pages.open_setup(panel, which_project),
                "AI tool, terminal, defaults", sub="AI tool, terminal, defaults"),
            Row("close", "Close ae" if compact else "Close ae, and leave everyone running",
                panel.close, "Agents go on working", sub="Everyone goes on working"),
            *([Text()] if compact else []),
            back(panel),
        ])

    return make


def goodbye(panel: Panel) -> str:
    if setup_pages.is_first_run(panel):
        return setup_pages.goodbye(panel)
    breaks = break_pages.goodbye(panel)
    there = len(panel.seen.open)
    if not there:
        return f"ae is closed. Nothing is running. {breaks} Type ae to come back.".replace("  ", " ")
    running = _count(there, "agent is", "agents are")
    return (f"ae is closed. {running} still running, while the laptop is awake. "
            f"{f'{breaks} ' if breaks else ''}Type ae to come back.")
