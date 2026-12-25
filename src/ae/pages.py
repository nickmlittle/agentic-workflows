"""What the control panel's pages show, and what each choice does.

Each choice calls the function of a command, so both do the same. A page is a function of the
panel that gives a function of a frame, its width and its height, as in `panel.Frame.make`.
"""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Callable

from ae import agents, checks, overview, projects, settings, setup_pages, tickets, tools, worktrees
from ae.agents import Agent
from ae.commands import terminals as opening
from ae.commands import worktrees as tidying
from ae.commands.worktrees import Finished
from ae.errors import AeError
from ae.overview import Overview, Project
from ae.panel import Frame, Make, Page, Panel, Row, Text, back, in_words, say
from ae.plain import column, cut, plain, width, wrap
from ae.status import NEEDS_YOU, UNKNOWN, WORKING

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

    def make(frame: Frame, wide: int, high: int) -> Page:
        seen = panel.seen
        more = Row("more", "Something else", lambda: panel.push(something_else(panel)),
                   "Quick task, tidy up, setup, close ae")
        new = Row("new", "Start something new", lambda: panel.push(
            something_new(panel, begun), typed=begun.get("name", "")),
                  "Give it a name and say what the idea is. ae makes the project")
        problem = [*say(seen.problem, wide)[:3], Text()] if seen.problem else []
        if not seen.projects:
            repo = Row("repo", "Start on a repo I already have", lambda: panel.push(repos(panel)),
                       "Pick it, and talk to a lead about it")
            nothing = Text("Nothing here yet. What do you have?", True)
            return Page("ae", [*problem, nothing, Text(), new, repo, more])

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
        return Page("ae", [*out, Text(), new, repo, more], overview.summary(seen))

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
            return Page(folder.name, [Text("There's nothing open here any more."), Text(), back(panel)])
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
        return Page(project.name, [*out, back(panel)], overview.status(project))

    return make


def _where_it_was_left(panel: Panel, frame: Frame, project: Project, wide: int) -> list:
    out, last = [], project.last_lead
    said = overview.quote(last.said, 3 * (wide - 16)) if last else ""
    if said:
        out += [Text(f"Where you left it, {overview.day(project.used)}", True)]
        out += [*say(f"The lead said: {said}", wide), Text()]
    if project.taken_on:
        # Once for each time the page is opened, as tickets on GitHub take a while.
        counted = panel.find(f"tickets/{project.folder}", frame.number, lambda: _tickets(project.name))
        if counted:
            out += [*say(counted, wide), Text()]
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
    handover = opening.handover_of(project.name, last)
    reads = "It reads the tickets instead of the old conversation"
    if handover:
        reads = f"It reads the tickets, and the handover from {overview.day(handover.written)}"
    return [
        Row("lead", "Carry on with its lead", on, "Its conversation goes on where it stopped"),
        Row("fresh", "Start with a fresh lead", afresh, reads),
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
        about = say("Its work stays where it is, and it can be opened again.", wide)
        return Page(f"Close which of {name}'s agents?", [*about, Text(), *rows, Text(), back(panel)])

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
        lines = [Text("What should it start with?", True), *say(about, wide), Text()]
        return Page(f"Open {project.name}'s lead", lines, ask=begin, enter="open its window")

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

        failed = _ask_who_signs(panel, begun.setdefault("who", {}), lambda: begin(idea))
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


def _ask_who_signs(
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

            failed = _ask_who_signs(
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

    def make(frame: Frame, wide: int, high: int) -> Page:
        names = min(44, int(wide * 0.42))
        found = [one for one in panel.seen.projects
                 if frame.typed in one.name.lower() and (every or one.here and one.taken_on)]
        rows = [Row(f"p/{one.folder}", f"{column(plain(one.name), names)}{overview.status(one)}",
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

    def make(frame: Frame, wide: int, high: int) -> Page:
        about = "One agent does it in a worktree of its own. No ticket, no review."
        lines = [Text("What should be done?", True), *say(about, wide), Text()]
        if not project.taken_on:
            lines = say("First open its lead once, and say where its work may go.", wide)
            return Page(f"Quick task in {project.name}", [*lines, Text(), back(panel)])
        return Page(f"Quick task in {project.name}", lines, ask=begin, enter="open its window")

    return make


def something_else(panel: Panel) -> Make:
    which = pick(panel, "Quick task: in which project?",
                 lambda one: panel.push(quick_task(panel, one)), every=False)
    which_project = pick(panel, "Which project?",
                         lambda one: setup_pages.open_answers(panel, one.name), every=False)

    def make(frame: Frame, wide: int, high: int) -> Page:
        return Page("Something else", [
            Row("quick", "Quick task", lambda: panel.push(which),
                "One agent, without a ticket or a review"),
            Row("tidy", "Tidy up", lambda: panel.push(tidy_up(panel)),
                "Remove worktrees that are finished with"),
            Row("setup", "Setup", lambda: setup_pages.open_setup(panel, which_project),
                "AI tool, terminal, defaults"),
            Row("close", "Close ae, and leave everyone running", panel.close,
                "Agents go on working"),
            back(panel),
        ])

    return make


def goodbye(panel: Panel) -> str:
    if setup_pages.is_first_run(panel):
        return setup_pages.goodbye(panel)
    there = len(panel.seen.open)
    if not there:
        return "ae is closed. Nothing is running. Type ae to come back."
    running = _count(there, "agent is", "agents are")
    return (f"ae is closed. {running} still running, while the laptop is awake. "
            "Type ae to come back.")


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
        out.append(back(panel))
        if left:
            out += [Text(), Text("These stay", True)]
            out += say("To remove one anyway, run ae finish and its name in its project's folder. "
                        "It refuses if git has something to lose.", wide)
            out += _that_fit(left, wide, high - len(out))
        return Page("Tidy up", out)

    return make


def _that_fit(left: list[tuple[str, str]], wide: int, room: int) -> list[Text]:
    """Why each stays, as there's nothing to scroll with. Those at work last: that's no surprise."""
    left = sorted(left, key=lambda one: one[1].startswith("its agent"))
    each = [say(f"{name}: {why.splitlines()[0].rstrip(':')}", wide) for name, why in left]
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
            out += say(line, wide)
        out += [Text(), Text(f"Type {one.answer} to remove it.", True), Text()]
        return Page(f"Remove {one.name}?", out, ask=answer, enter="remove it")

    return make


def _remove(panel: Panel, chosen: list[Finished]) -> None:
    def work(tell) -> str:
        removed, problems = tidying.tidy(chosen, tell)
        said = f"Removed {_count(removed, 'worktree')}." if removed else "Nothing was removed."
        return " ".join([said, *problems])

    panel.do("Tidying up.", work)
