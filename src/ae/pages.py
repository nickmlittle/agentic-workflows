"""What the control panel's pages show, and what each choice does.

Each choice calls the function of a command, so both do the same. A page is a function of the
panel that gives a function of a frame, its width and its height, as in `panel.Frame.make`.
"""

from __future__ import annotations

from contextlib import suppress
from functools import partial
from pathlib import Path
from typing import Callable

from ae import agents, overview, projects, settings, tickets, tools, worktrees
from ae.agents import Agent
from ae.commands import setup
from ae.commands import terminals as opening
from ae.commands import worktrees as tidying
from ae.commands.worktrees import Finished
from ae.errors import AeError
from ae.overview import Overview, Project
from ae.panel import Frame, Page, Panel, Row, Text, in_words
from ae.plain import column, cut, plain, width, wrap
from ae.status import NEEDS_YOU, UNKNOWN, WORKING

LAST_ROWS = 4  # below the projects on the first page. Two are for what's still to be built.
FIRST_WORDS = "Write a few words first, or press esc."

Make = Callable[[Frame, int, int], Page]


def new(seen: Overview = Overview()) -> Panel:
    return Panel(home, small, seen)


# Lines


def _say(text: str, wide: int, bold: bool = False) -> list[Text]:
    return [Text(line, bold) for line in wrap(plain(text), wide - 2)]


def _back(panel: Panel) -> Row:
    return Row("back", "Back", panel.pop)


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


def _go_to(panel: Panel, agent: Agent) -> None:
    def work(tell) -> str:
        agents.focus(agent.name)
        return ""  # its window says it

    panel.do(f"Going to {_full(agent)}.", work)


def _visit(panel: Panel, agent: Agent) -> Callable[[], None]:
    return lambda: _go_to(panel, agent)


def _find(panel: Panel, folder: Path) -> Project | None:
    """The project as it is now."""
    return next((one for one in panel.seen.projects if one.folder == folder), None)


# The first page


def small(panel: Panel) -> Make:
    def make(frame: Frame, wide: int, high: int) -> Page:
        waiting, (columns, lines) = panel.seen.needing, panel.size
        size = f"This window is {columns} by {lines}. Make it at least 80 by 20."
        out = [*_say(size, wide, bold=True), Text()]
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

    def make(frame: Frame, wide: int, high: int) -> Page:
        seen = panel.seen
        more = Row("more", "Something else", lambda: panel.push(something_else(panel)),
                   "Quick task, tidy up, setup, close ae")
        problem = [*_say(seen.problem, wide)[:3], Text()] if seen.problem else []
        if not seen.projects:
            repo = Row("repo", "A repo", lambda: panel.push(repos(panel)),
                       "Pick it, and talk to a lead about it")
            nothing = Text("Nothing here yet. What do you have?", True)
            return Page("ae", [*problem, nothing, Text(), repo, more])

        out = [*problem, *_who_needs_you(panel, frame, wide, high)]
        room = max(3, high - 1 - len(out) - LAST_ROWS - 2)
        shown = seen.projects if len(seen.projects) <= room else seen.projects[: room - 1]
        names = min(44, int(wide * 0.42))
        out.append(Text("Projects", True))
        for project in shown:
            text = f"  {column(plain(project.name), names)}{overview.status(project)}"
            go = partial(panel.push, project_page(panel, project.folder))
            out.append(Row(f"p/{project.folder}", text, go, "Its agents, and what you can do there"))
        if len(shown) < len(seen.projects):
            every = pick(panel, "All projects",
                         lambda one: panel.push(project_page(panel, one.folder)))
            rest = f"  and {len(seen.projects) - len(shown)} more"
            out.append(Row("all projects", rest, lambda: panel.push(every)))
        repo = Row("repo", "Start on a repo I already have", lambda: panel.push(repos(panel)))
        return Page("ae", [*out, Text(), repo, more], overview.summary(seen))

    return make


def _who_needs_you(panel: Panel, frame: Frame, wide: int, high: int) -> list:
    waiting = panel.seen.needing
    if not waiting:
        return [Text("Nobody needs you.", True), Text()]
    most = len(waiting) if frame.kept.get("all") else max(3, high - 15)
    names = min(44, int(wide * 0.42))
    reasons = wide - names - 15
    out = [Text("Needs you", True)]
    for agent in waiting[:most]:
        reason = column(overview.why(agent, reasons - 1), reasons)
        text = f"{_mark(agent)} {_agent_columns(agent, names)}{reason}{overview.ago(agent.since):>9}"
        out.append(Row(agent.name, text, _visit(panel, agent), f"Go to {_full(agent)}"))
    if len(waiting) > most:

        def show_all() -> None:
            frame.kept["all"] = True
            frame.here = waiting[most].name

        out.append(Row("all", f"  and {len(waiting) - most} more", show_all))
    return [*out, Text()]


# A project


def project_page(panel: Panel, folder: Path) -> Make:
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        if project is None:
            return Page(folder.name, [Text("There's nothing open here any more."), Text(), _back(panel)])
        out: list = []
        lead, names = project.lead, min(24, int(wide * 0.36))
        room = wide - names - 6
        if not lead and project.here:
            out += _where_it_was_left(panel, frame, project, wide)
        waiting = project.needing
        there = [*waiting, *(agent for agent in project.open if agent not in waiting)]
        stopped = _can_open_again(panel, frame, project)
        if there or stopped:
            out.append(Text("Agents", True))
        for agent in there:
            words = cut(overview.doing_words(agent, project, room), room)
            text = f"{_mark(agent)} {column(_short(agent), names)}{words}"
            out.append(Row(agent.name, text, _visit(panel, agent), f"Go to {_full(agent)}"))
        for agent in stopped:
            text = f"  {column(_short(agent), names)}stopped"
            go = partial(panel.push, open_again(panel, agent))
            out.append(Row(agent.name, text, go, f"Open {_short(agent)} again"))
        if there or stopped:
            out.append(Text())
        if project.here:
            if not lead:
                out += _open_lead_rows(panel, project)
            quick = Row("quick", "Quick task", lambda: panel.push(quick_task(panel, project)),
                        "One agent, without a ticket or a review")
            out.append(quick)
        if there:
            out.append(Row("close", "Close one of its agents",
                           lambda: panel.push(close_one(panel, folder)),
                           "Its work stays, and it can be opened again"))
        return Page(project.name, [*out, _back(panel)], overview.status(project))

    return make


def _where_it_was_left(panel: Panel, frame: Frame, project: Project, wide: int) -> list:
    out, last = [], project.last_lead
    said = overview.quote(last.said, 3 * (wide - 16)) if last else ""
    if said:
        out += [Text(f"Where you left it, {overview.day(project.used)}", True)]
        out += [*_say(f"The lead said: {said}", wide), Text()]
    if project.taken_on:
        # Once for each time the page is opened, as tickets on GitHub take a while.
        counted = panel.find(f"tickets/{project.folder}", frame.number, lambda: _tickets(project.name))
        if counted:
            out += [*_say(counted, wide), Text()]
    return out


def _tickets(project: str) -> str:
    """How many can start or wait for the owner. Empty if none do."""
    try:
        store = tickets.open_store(project, settings.load_project(project))
        there = store.open_tickets()
    except (AeError, OSError):
        return "Its tickets can't be read just now."
    still_open = {ticket.id for ticket in there}
    ready = sum(
        ticket.status == "ready" and not still_open.intersection(ticket.blocked_by)
        for ticket in there
    )
    waiting = sum(ticket.status == "needs decision" for ticket in there)
    said = [f"{_count(ready, 'ticket')} can start"] if ready else []
    if waiting:
        noun = "" if ready else " ticket" if waiting == 1 else " tickets"
        said.append(f"{waiting}{noun} {'waits' if waiting == 1 else 'wait'} for a decision from you")
    return f"{', '.join(said)}." if said else ""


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
    return [
        Row("lead", "Carry on with its lead", on, "Its conversation goes on where it stopped"),
        Row("fresh", "Start with a fresh lead", afresh,
            "It reads the tickets instead of the old conversation"),
    ]


def close_one(panel: Panel, folder: Path) -> Make:
    def make(frame: Frame, wide: int, high: int) -> Page:
        project = _find(panel, folder)
        there, name = (project.open if project else []), plain(folder.name)
        rows = []
        for agent in there:
            words = cut(overview.doing_words(agent, project, wide - 31), wide - 31)
            hint = "It's in the middle of something" if agent.doing == WORKING else ""
            go = partial(_close, panel, agent)
            rows.append(Row(agent.name, f"{column(_short(agent), 26)}{words}", go, hint))
        about = _say("Its work stays where it is, and it can be opened again.", wide)
        return Page(f"Close which of {name}'s agents?", [*about, Text(), *rows, Text(), _back(panel)])

    return make


def _close(panel: Panel, agent: Agent) -> None:
    def work(tell) -> str:
        agents.close(agent.name)
        return f"Closed {_full(agent)}."

    panel.do(f"Closing {_full(agent)}.", work)


def open_again(panel: Panel, agent: Agent) -> Make:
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
        about = [*_say(f"It starts a new conversation: {goes_on}.", wide), Text()] if goes_on else []
        return Page(title, [*about, *rows, _back(panel)])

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


def open_lead(panel: Panel, project: Project, pick_up: bool) -> Make:
    def begin(about: str) -> None:
        panel.do(
            f"Opening {plain(project.name)}'s lead.",
            lambda tell: opening.open_lead(project.name, tell, about, pick_up),
            failed=partial(failed, about),
        )

    def failed(about: str, error: Exception) -> None:
        if isinstance(error, opening.NoConversation):
            panel.pop()
            panel.push(open_lead(panel, project, pick_up=False), typed=about)
            panel.message = f"{error} Press enter to start a new one."
        else:
            panel.explain(error)

    def make(frame: Frame, wide: int, high: int) -> Page:
        about = "Leave it empty, and it tells you where things stand."
        lines = [Text("What should it start with?", True), *_say(about, wide), Text()]
        return Page(f"Open {project.name}'s lead", lines, ask=begin, enter="open its window")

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
        return Page("Start on a repo I already have", [*lines, _back(panel)], narrows=True)

    return make


def _look_at_repo(panel: Panel, name: str) -> None:
    found: list = []

    def work(tell) -> str:
        repo = projects.look_at(name)
        found.extend([repo, projects.suggest(repo, stays=True)])
        return ""

    panel.do(f"Looking at {plain(name)}.", work,
             lambda _: panel.push(first_time(panel, name, *found)))


def first_time(
    panel: Panel, name: str, repo: projects.Repo, suggested: settings.ProjectSettings
) -> Make:
    """The one question that can do harm if it's wrong."""

    def begin(stays: bool) -> None:
        def work(tell) -> str:
            projects.take_on(name, stays)
            return opening.open_lead(name, lambda line: None, pick_up=False)

        panel.do(f"Opening {plain(name)}'s lead.", work)

    def ask_everything() -> None:
        def ask() -> None:
            projects.ask(name)
            if repo.empty:
                worktrees.add_first_commit(repo.folder)

        _step_aside(panel, ask, lambda: _after_asking(panel, name))

    def make(frame: Frame, wide: int, high: int) -> Page:
        out: list = []
        if repo.empty:
            out += _say("It has no commits, and ae needs one to start from. It adds an empty one. "
                        "Your files aren't touched.", wide)
            out.append(Text())
        copy = "It has no copy anywhere else."
        if repo.shared:
            copy = "It has a copy on GitHub." if repo.on_github else "It has a copy somewhere else."
        out += [Text("May its work leave this laptop?", True), Text(copy), Text()]
        out.append(Row("stay", "No, keep everything here", lambda: begin(True),
                       "Nothing is ever pushed. Its lead opens next"))
        if repo.shared:
            how = "through pull requests on GitHub" if repo.on_github else "agents may push it"
            out.append(Row("push", f"Yes, {how}", lambda: begin(False),
                           "You still approve every merge. Its lead opens next"))
        out.append(Row("change", "Change what's below first", ask_everything,
                       "Asks each of these, then opens its lead"))
        out += [_back(panel), Text()]
        for what, answer in _suggested(suggested):
            out.append(Text(f"{column(what, 26)}{answer}"))
        return Page(f"{name}, for the first time", out)

    return make


def _suggested(chosen: settings.ProjectSettings) -> list[tuple[str, str]]:
    return [
        ("Its main branch", chosen.local_main or "ae can't tell"),
        ("Its tickets", "files on this laptop"),
        ("Command that checks it", chosen.check_command or "none: agents look for the repo's own"),
        ("New worktrees get", "dependencies" if chosen.install_dependencies else "nothing extra"),
        ("Merging", "you approve every merge"),
    ]


def _after_asking(panel: Panel, name: str) -> None:
    """Back from the questions, to open its lead if they were answered."""
    project = next((one for one in panel.seen.projects if one.name == name and one.taken_on), None)
    if project:
        panel.home()
        panel.push(open_lead(panel, project, pick_up=False))
    else:
        panel.message = "Nothing was saved."


# Everything else


def pick(panel: Panel, title: str, then: Callable[[Project], None], every: bool = True) -> Make:
    """`every` is false for what can only be done in the projects folder."""

    def make(frame: Frame, wide: int, high: int) -> Page:
        names = min(44, int(wide * 0.42))
        found = [one for one in panel.seen.projects
                 if frame.typed in one.name.lower() and (every or one.here and one.taken_on)]
        rows = [Row(f"p/{one.folder}", f"{column(plain(one.name), names)}{overview.status(one)}",
                    partial(then, one)) for one in found]
        top = Text(f'With "{frame.typed}"' if frame.typed else "Type to narrow the list.")
        none = Text("None is called that." if frame.typed else "There are none yet.")
        return Page(title, [top, Text(), *(rows or [none]), Text(), _back(panel)], narrows=True)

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

    def make(frame: Frame, wide: int, high: int) -> Page:
        about = "One agent does it in a worktree of its own. No ticket, no review."
        lines = [Text("What should be done?", True), *_say(about, wide), Text()]
        if not project.taken_on:
            lines = _say("First open its lead once, and say where its work may go.", wide)
            return Page(f"Quick task in {project.name}", [*lines, Text(), _back(panel)])
        return Page(f"Quick task in {project.name}", lines, ask=begin, enter="open its window")

    return make


def something_else(panel: Panel) -> Make:
    which = pick(panel, "Quick task: in which project?",
                 lambda one: panel.push(quick_task(panel, one)), every=False)

    def make(frame: Frame, wide: int, high: int) -> Page:
        return Page("Something else", [
            Row("quick", "Quick task", lambda: panel.push(which),
                "One agent, without a ticket or a review"),
            Row("tidy", "Tidy up", lambda: panel.push(tidy_up(panel)),
                "Remove worktrees that are finished with"),
            Row("setup", "Setup", lambda: _step_aside(panel, lambda: setup.setup(None, False)),
                "AI tool, terminal, defaults"),
            Row("close", "Close ae, and leave everyone running", panel.close,
                "Agents go on working"),
            _back(panel),
        ])

    return make


def goodbye(panel: Panel) -> str:
    there = len(panel.seen.open)
    if not there:
        return "ae is closed. Nothing is running. Type ae to come back."
    running = _count(there, "agent is", "agents are")
    return (f"ae is closed. {running} still running, while the laptop is awake. "
            "Type ae to come back.")


def _step_aside(
    panel: Panel, outside: Callable[[], None], then: Callable[[], None] = lambda: None
) -> None:
    """Do something that uses the terminal itself, and come back."""

    def do() -> None:
        try:
            outside()
        except (KeyboardInterrupt, EOFError):
            print("\nLeft without saving.")
        except SystemExit:  # it has said why
            pass
        except Exception as error:  # the panel comes back all the same
            print(in_words(error))
        try:
            input("\nPress enter to go back to ae. ")
        except (KeyboardInterrupt, EOFError):
            pass
        with suppress(Exception):  # it'll be looked at again in a moment
            panel.look()
        then()

    panel.leave(do)


# Tidying up


def tidy_up(panel: Panel) -> Make:
    def look() -> tuple:
        here = [one.name for one in panel.seen.projects if one.here and one.taken_on]
        try:
            return tidying.look_for_finished(here, lambda line: None)
        except Exception as error:  # printed, it would be over the panel
            return [], [("ae", in_words(error))]

    def keep(frame: Frame, found: tuple) -> None:
        def change() -> None:
            # Not those GitHub can't be sure of.
            frame.kept.update(found=found, ticked={one.name for one in found[0] if not one.question})

        panel.post(change)

    def make(frame: Frame, wide: int, high: int) -> Page:
        if "found" not in frame.kept:
            if not frame.kept.get("looking"):
                frame.kept["looking"] = True
                panel.apart(lambda: keep(frame, look()), looks=True)
        if "found" not in frame.kept:
            return Page("Tidy up", [Text("Looking for worktrees that are finished with...")])
        found = frame.kept["found"]
        ready, left = found
        ticked = frame.kept["ticked"]
        out: list = []
        if ready:
            sure = all(not one.question for one in ready)
            about = "These are merged, and nothing would be lost." if sure else "These may go."
            out.append(Text(about, True))
        for one in ready:
            unsure = "   GitHub can't say whether it's merged" if one.question else ""
            text = f"[{'x' if one.name in ticked else ' '}] {plain(one.name)}{unsure}"
            out.append(Row(one.name, text, partial(ticked.symmetric_difference_update, {one.name}),
                           "enter ticks it or not"))
        chosen = [one for one in ready if one.name in ticked]
        if ready:
            words = f"Remove the {len(chosen)} ticked" if chosen else "Tick one first"
            out += [Text(), Row("go", words, partial(_confirm, panel, chosen, chosen))]
        else:
            out += [Text("There's nothing to tidy up."), Text()]
        out.append(_back(panel))
        if left:
            out += [Text(), Text("These stay", True)]
            out += _say("To remove one anyway, run ae finish and its name in its project's folder. "
                        "It refuses if git has something to lose.", wide)
            out += _that_fit(left, wide, high - len(out))
        return Page("Tidy up", out)

    return make


def _that_fit(left: list[tuple[str, str]], wide: int, room: int) -> list[Text]:
    """Why each stays, as there's nothing to scroll with. Those at work last: that's no surprise."""
    left = sorted(left, key=lambda one: one[1].startswith("its agent"))
    each = [_say(f"{name}: {why.splitlines()[0].rstrip(':')}", wide) for name, why in left]
    if sum(map(len, each)) <= room:
        return sum(each, [])
    out: list[Text] = []
    for at, lines in enumerate(each):
        if len(out) + len(lines) >= room:
            return [*out, Text(f"and {len(each) - at} more")]
        out += lines
    return out


def _confirm(panel: Panel, chosen: list[Finished], unsure: list[Finished]) -> None:
    """Ask about each that GitHub can't be sure of, then remove them all."""
    unsure = [one for one in unsure if one.question]
    if unsure:
        panel.push(confirm_one(panel, unsure[0], lambda: _confirm(panel, chosen, unsure[1:])))
    elif chosen:
        _remove(panel, chosen)


def confirm_one(panel: Panel, one: Finished, then: Callable[[], None]) -> Make:
    def answer(typed: str) -> None:
        if typed == one.answer:
            then()
        else:
            panel.message = f"That isn't {one.answer}. Nothing was removed."

    def make(frame: Frame, wide: int, high: int) -> Page:
        out: list = []
        for line in one.question.splitlines():
            out += _say(line, wide)
        out += [Text(), Text(f"Type {one.answer} to remove it.", True), Text()]
        return Page(f"Remove {one.name}?", out, ask=answer, enter="remove it")

    return make


def _remove(panel: Panel, chosen: list[Finished]) -> None:
    def work(tell) -> str:
        removed, problems = tidying.tidy(chosen, tell)
        said = f"Removed {_count(removed, 'worktree')}." if removed else "Nothing was removed."
        return " ".join([said, *problems])

    panel.do("Tidying up.", work)
