"""The control panel's pages for settings: the first run, Setup, and one project's answers.

Each works on a copy that its frame keeps, and nothing is saved before the owner says so.
"""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from typing import Any, Callable, Sequence

from ae import checks, projects, settings, terminals, tickets, tools
from ae import setup as laptop_setup
from ae.checks import Laptop, Look, named
from ae.errors import AeError
from ae.panel import Frame, Make, Page, Panel, Row, Text, back, in_words, say
from ae.plain import column, plain, width
from ae.projects import Answers, Repo
from ae.screen import PERMISSIONS, WORK
from ae.settings import AUTO, Choice, ProjectSettings, Settings, load_project, save_settings
from ae.setup import Addition

LOOKING = "Looking at what's on this laptop."
NOTHING_CHANGED = "Nothing was changed."
NUMBERS = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten")
PROJECT_SAVED = "project saved"  # kept by Setup's page, once a project's answers were saved there
# Whether new worktrees get dependencies, and .env files.
WORKTREES = {
    (True, False): "dependencies",
    (True, True): "dependencies and .env files",
    (False, False): "nothing extra",
    (False, True): ".env files",
}


# Choosing an answer


def _row(id: str, label: str, value: str, wide: int, go: Callable[[], None], hint: str) -> Row:
    names = min(26, int(wide * 0.46))
    return Row(id, f"{column(label, names)}{plain(value)}", go, hint)


def _next(values: Sequence[Any], now: Any) -> Any:
    return values[(values.index(now) + 1) % len(values)] if now in values else values[0]


def _leave(panel: Panel, words: str = NOTHING_CHANGED) -> None:
    panel.pop()
    panel.message = words


def _open_list(
    panel: Panel, title: str, options: Sequence[tuple[str, str]], now: str,
    done: Callable[[str], None], stays: bool = False,
) -> None:
    """A page to choose one of several from, with the pointer on what's chosen now.

    With `stays` it's still there below the page that `done` opens, to go back to.
    """

    def choose(value: str) -> None:
        if not stays:
            panel.pop()
        done(value)

    def make(frame: Frame, wide: int, high: int) -> Page:
        rows = [Row(f"o/{value}", plain(words), partial(choose, value)) for value, words in options]
        return Page(title, [*rows, Text(), back(panel)])

    panel.push(make, here=f"o/{now}")


def _open_line(
    panel: Panel, title: str, question: str, about: str, now: str, take: Callable[[str], None]
) -> None:
    """A page to type an answer on. `take` refuses by raising `AeError`."""

    def done(typed: str) -> None:
        take(typed)
        panel.pop()

    def make(frame: Frame, wide: int, high: int) -> Page:
        lines = [Text(question, True), *say(about, wide), Text()]
        return Page(title, lines, ask=done, enter="accept", exact=True)

    panel.push(make, typed=now)


def open_question(
    panel: Panel, title: str, question: str, yes: tuple[str, str], no: tuple[str, str],
    answer: Callable[[bool], None],
) -> None:
    """A page for a yes or no. Esc is neither: it goes back to the page before."""

    def choose(agreed: bool) -> None:
        panel.pop()
        answer(agreed)

    def make(frame: Frame, wide: int, high: int) -> Page:
        lines = [text for line in question.splitlines()
                 for text in say(line, wide, bold=line.endswith("?"))]
        return Page(title, [
            *lines, Text(),
            Row("no", no[0], lambda: choose(False), no[1]),
            Row("yes", yes[0], lambda: choose(True), yes[1]),
        ])

    panel.push(make)
    if panel.closing:  # it was closed while this was being found out
        panel.message = "ae closed before you could answer a question, so nothing was saved."


# Starting ae outside the terminal that agents open in


def _ask_anywhere(
    panel: Panel, question: str, yes: tuple[str, str], no: str, answer: Callable[[bool], None],
    title: str = "Where ae can be started",
) -> None:
    open_question(panel, title, question, yes, ("No, leave it as it is", no), answer)


def offer_anywhere(
    panel: Panel, error: Exception, again: Callable[[], None], otherwise: Callable[[], None]
) -> bool:
    """When the terminal doesn't listen to this `ae`: ask to change that, and then try again."""
    refused = terminals.shut_out(error)
    if not (refused and refused.question) or panel.closing:
        return False

    module = terminals.get(refused.terminal)

    def answer(yes: bool) -> None:
        if not yes:
            otherwise()
            return
        panel.do(f"Changing {module.label}'s setting.", lambda tell: module.start_anywhere(),
                 lambda _: again())

    _ask_anywhere(panel, refused.question, ("Yes, from any terminal", "Then it tries again"),
                  "Goes back", answer, title=f"{module.label} didn't let ae in")
    return True


def _anywhere_row(
    panel: Panel, look: Look, wanted: bool | None, wide: int, put: Callable[[bool | None], None]
) -> Row:
    """`wanted` is what saving will change it to. None leaves it."""
    now = look.anywhere

    def ask() -> None:
        _ask_anywhere(panel, now.question, ("Yes, once I save", ""), "",
                      lambda yes: put(True) if yes else None)

    if wanted is not None:
        value = f"{'any terminal' if wanted else now.was}, once you save"
        go, hint = (lambda: put(None)), "enter leaves it as it is now"
    elif now.question:
        value, go, hint = now.says, ask, "enter lets it start from any terminal, and asks first"
    elif now.by_ae:
        value, go, hint = now.says, lambda: put(False), "You let ae do this. enter turns it off once you save"
    else:
        value, go = now.says, lambda: setattr(panel, "message", now.why_not)
        fits = width(now.why_not) < wide
        hint = now.why_not if fits else "enter says why ae leaves this as it is"
    return _row(f"anywhere/{look.name}", "Start ae from", value, wide, go, hint)


# This laptop's settings


def _ask_each(
    panel: Panel, left: list[Addition], agreed: list[Addition],
    then: Callable[[list[Addition]], None],
) -> None:
    if not left:
        then(agreed)
        return
    one, *rest = left

    def answer(yes: bool) -> None:
        _ask_each(panel, rest, [*agreed, one] if yes else agreed, then)

    title, yes = f"{one.look.label} needs something added", "Yes, add it"
    if one.replaces:
        title, yes = f"{one.look.label} already has something there", "Yes, replace it"
    no = ("No, save without it", "ae may not be able to open agents until it's there")
    open_question(panel, title, one.question, (yes, "Then it saves"), no, answer)


def _save(
    panel: Panel, before: Settings, now: Settings, laptop: Laptop, agreed: list[Addition],
    saved: Callable[[str], None], again: Callable[[], None] = lambda: None,
    anywhere: Sequence[tuple[Look, bool]] = (),
) -> None:
    """Add what the owner agreed to, then save. If that can't be added, nothing is saved.

    `anywhere` is the terminals where they turned starting ae from any terminal on or off.

    `before` is what was saved when the page opened, and `again` is called if this fails.
    """

    def work(tell) -> str:
        if settings.load_settings() != before:
            raise AeError("The settings were changed elsewhere meanwhile.",
                          "Leave this page and open it again to see them.")
        laptop_setup.add_agreed(agreed, tell)
        said = [look.module.start_anywhere() if on else look.module.stop_anywhere()
                for look, on in anywhere]
        save_settings(now)
        problems = laptop_setup.missing(now, laptop, in_panel=True)
        return " ".join([*said, *(["Still to do:", *problems] if problems else [])])

    def failed(error: Exception) -> None:
        again()
        panel.message = f"Not saved yet. {in_words(error)}"

    panel.do("Saving.", work, saved, failed)


def open_setup(panel: Panel, which_project: Make) -> None:
    found: list = []

    def look(tell) -> str:
        found.extend([checks.look(), settings.load_settings()])
        return ""

    def saved(problems: str) -> None:
        panel.pop()
        panel.message = f"Saved. {problems}".strip()

    panel.do(LOOKING, look, lambda _: panel.push(setup(panel, *found, saved, which_project)))


def setup(
    panel: Panel, laptop: Laptop, before: Settings, saved: Callable[[str], None],
    which_project: Make | None = None,
) -> Make:
    """`before` is what's saved now. `saved` is given what's still to do, in words."""
    begin = laptop_setup.suggest(before, laptop)
    note = laptop_setup.folder_note(begin.projects_folder)

    def make(frame: Frame, wide: int, high: int) -> Page:
        now: Settings = frame.kept.setdefault("now", begin)
        wanted: dict[str, bool | None] = frame.kept.setdefault("anywhere", {})
        # What ae turned on can also be turned off once agents open somewhere else.
        starts = [look for look in laptop.terminals if look.anywhere
                  and (look.name == now.terminal or look.anywhere.by_ae)]

        def put_folder(folder: str) -> None:
            put(replace(now, projects_folder=folder))
            frame.kept["note"] = laptop_setup.folder_note(folder)

        def put(changed: Settings) -> None:
            frame.kept["now"] = changed

        def save() -> None:
            found: list[Addition] = []

            def look(tell) -> str:
                found.extend(laptop_setup.additions(now, laptop))
                return ""

            def add_and_save(agreed: list[Addition]) -> None:
                changed = [(look, wanted[look.name]) for look in starts
                           if wanted.get(look.name) is not None]
                _save(panel, before, now, laptop, agreed, saved, anywhere=changed)

            panel.do("Looking at what this needs.", look,
                     lambda _: _ask_each(panel, found, [], add_and_save))

        rows = [
            _module_row(panel, "tool", "AI tool", laptop.tools, now.tool, wide,
                        lambda look: put(laptop_setup.with_tool(now, look))),
            _module_row(panel, "terminal", "Agents open in", laptop.terminals, now.terminal, wide,
                        lambda look: put(replace(now, terminal=look.name))),
        ]
        rows += [_anywhere_row(panel, look, wanted.get(look.name), wide,
                               partial(wanted.__setitem__, look.name)) for look in starts]
        tool = named(laptop.tools, now.tool)
        if tool:
            rows += _tool_rows(panel, tool, now, wide, put)
        rows += [
            _row("folder", "Projects folder", now.projects_folder, wide,
                 partial(_type_folder, panel, now, put_folder),
                 " ".join(filter(None, ("Where your repos are.", frame.kept.get("note", note),
                                        "enter changes it")))),
            _row("at once", "Agents at once", str(now.agents_at_once), wide,
                 partial(_type_number, panel, now, put),
                 "How many may be open in each project. enter changes it"),
        ]
        others = []
        if which_project and any(one.here and one.taken_on for one in panel.seen.projects):
            others.append(Row("project", "Change one project's answers",
                              lambda: panel.push(which_project),
                              "Whether its work may leave the laptop, its tickets, its checks"))
        words = "This laptop's settings weren't changed."
        leave = partial(_leave, panel, words if frame.kept.get(PROJECT_SAVED) else NOTHING_CHANGED)
        return Page("Setup", [
            *rows, Text(), *others, Row("save", "Save", save),
            Row("leave", "Leave without saving", leave),
        ], leave=leave)

    return make


def _module_row(
    panel: Panel, id: str, label: str, looks: tuple[Look, ...], now: str, wide: int,
    put: Callable[[Look], None],
) -> Row:
    """An AI tool or terminal. Enter goes round those that can be used here."""
    usable = [look.name for look in looks if look.usable]
    chosen = named(looks, now)

    def change() -> None:
        others = [name for name in usable if name != now]
        if others:
            put(named(looks, _next(usable, now)))
            return
        why = [f"{one.label}: {one.says}. {one.help}".strip() for one in looks if not one.usable]
        notes = chosen.notes if chosen else ()
        panel.message = " ".join(["The only one for now." if usable else "None was found.", *notes, *why])

    if chosen is None:
        return _row(id, label, now or "none found", wide, change, "enter says more")
    value = chosen.label if chosen.usable else f"{chosen.label}, {chosen.says}"
    # There's one line for it, so what matters most to know takes it.
    if chosen.usable and chosen.notes:
        hint = " ".join(chosen.notes)
    elif chosen.usable and chosen.module.cannot:
        hint = "Some steps are by hand: see ae doctor"
    else:
        does = "enter changes it" if set(usable) - {now} else "The only one for now"
        does = does if usable else "enter says more"
        hint = f"{chosen.says[:1].upper()}{chosen.says[1:]}. {does}"
    return _row(id, label, value, wide, change, hint)


def _tool_rows(
    panel: Panel, tool: Look, now: Settings, wide: int, put: Callable[[Settings], None]
) -> list[Row]:
    """What's kept for each AI tool by itself."""
    chosen = now.for_tool(tool.name)

    def change(**changed: object) -> None:
        put(replace(now, tools={**now.tools, tool.name: replace(chosen, **changed)}))

    def permissions() -> None:
        if tool.module.can(tools.AUTO_PERMISSIONS):
            change(permissions=_next(list(PERMISSIONS), chosen.permissions))
        else:
            panel.explain(tool.module.refuse(tools.AUTO_PERMISSIONS))

    rows = [
        _row(name, label, _reads(getattr(chosen, name)), wide,
             partial(_choose_model, panel, tool, label, getattr(chosen, name),
                     lambda choice, name=name: change(**{name: choice})), about)
        for name, (label, about) in WORK.items()
    ]
    words, about = PERMISSIONS[chosen.permissions]
    about = f"{about[:1].upper()}{about[1:]}. enter changes it"
    return [*rows, _row("permissions", "Permissions", words, wide, permissions, about)]


def _reads(choice: Choice) -> str:
    return choice.model if choice.effort == AUTO else f"{choice.model}, {choice.effort} effort"


def _choose_model(
    panel: Panel, tool: Look, label: str, now: Choice, put: Callable[[Choice], None]
) -> None:
    def options(offered: Sequence[str], chosen: str) -> list[tuple[str, str]]:
        # One put in the settings by hand is offered too, so it isn't lost by looking.
        values = dict.fromkeys((*offered, chosen))
        return [(one, f"auto: {tool.label} chooses" if one == AUTO else one) for one in values]

    def effort(model: str) -> None:
        def done(effort: str) -> None:
            panel.pop()  # the models
            put(Choice(model, effort))

        _open_list(panel, f"{label}: how much effort?", options(tool.module.efforts, now.effort),
                   now.effort, done)

    _open_list(panel, f"{label}: which model?", options(tool.module.models, now.model),
               now.model, effort, stays=True)


def _type_folder(panel: Panel, now: Settings, put: Callable[[str], None]) -> None:
    def take(typed: str) -> None:
        folder = typed.strip("\"'")  # as Windows copies a path
        problem = laptop_setup.folder_problem(folder)
        if problem:
            raise AeError(problem)
        put(folder)

    _open_line(panel, "Projects folder", "Where are your repos?",
               "The whole path, or one that starts with ~.", now.projects_folder, take)


def _type_number(panel: Panel, now: Settings, put: Callable[[Settings], None]) -> None:
    def take(typed: str) -> None:
        if not (typed.isascii() and typed.isdigit() and int(typed)):
            raise AeError("Give a whole number, 1 or more.")
        put(replace(now, agents_at_once=int(typed)))

    _open_line(panel, "Agents at once", "How many may be open at once in each project?",
               "Developers and designers. Leads, reviewers and quick tasks don't count.", str(now.agents_at_once), take)


# The first run


def first_run(panel: Panel) -> Make:
    """What was found and how it will start, with one thing to choose."""

    def look() -> dict[str, Any]:
        try:
            return _to_start_with(checks.look(), settings.load_settings())
        except Exception as error:  # printed, it would be over the panel
            return {"problem": in_words(error)}

    def make(frame: Frame, wide: int, high: int) -> Page:
        kept = frame.kept
        kept["first run"] = True
        if not kept.get("looked"):
            kept["looked"] = True

            def work() -> None:
                found = look()
                panel.post(lambda: kept.update(found))

            panel.apart(work, looks=True)
        close = Row("close", "Close ae" if kept.get("saved") else "Close ae without saving",
                    panel.close)
        title = "ae, for the first time"
        if "problem" in kept:
            return Page(title, [*say(kept["problem"], wide), Text(), close])
        if "now" not in kept:
            return Page(title, [Text("Looking at what's on this laptop...")])
        return Page(title, _first_lines(panel, kept, wide, close))

    return make


def _to_start_with(laptop: Laptop, before: Settings) -> dict[str, Any]:
    now = laptop_setup.suggest(before, laptop)
    return {
        "laptop": laptop,
        "before": before,
        "now": now,
        "adds": laptop_setup.additions(now, laptop),
        "missing": laptop_setup.missing(now, laptop, adding=True),
        "note": laptop_setup.folder_note(now.projects_folder),
    }


def _first_lines(panel: Panel, kept: dict[str, Any], wide: int, close: Row) -> list:
    laptop, now = kept["laptop"], kept["now"]

    def started(problems: str) -> None:
        if now_saved().is_set_up:
            panel.home(f"Set up. You can change it under Something else. {problems}".strip())

    def saved_in_setup(problems: str) -> None:
        if now_saved().is_set_up:
            started(problems)
            return
        # There's still nothing to open agents with, so the panel would be of no use yet.
        panel.pop()
        kept.update(_to_start_with(laptop, now_saved()), saved=True)
        panel.message = "Saved."  # the page says what's still to do

    def now_saved() -> Settings:
        return settings.load_settings()

    def start() -> None:
        # The page says what's added. Moving something of the owner's aside is asked by itself.
        shown = [one for one in kept["adds"] if not one.replaces]
        asks = [one for one in kept["adds"] if one.replaces]

        def look_again() -> None:  # what it says may be why it failed
            kept.pop("now")
            kept["looked"] = False
            panel.stack[0].here = ""  # so that enter waits until what comes has been read

        def save(agreed: list[Addition], anywhere: Sequence[tuple[Look, bool]] = ()) -> None:
            _save(panel, kept["before"], now, laptop, agreed, started, look_again, anywhere)

        def ask_anywhere(agreed: list[Addition]) -> None:
            if not (terminal and terminal.anywhere and terminal.anywhere.question):
                save(agreed)
                return
            _ask_anywhere(
                panel, terminal.anywhere.question, ("Yes, from any terminal", "Then it saves"),
                "Then it saves. Setup can change it later",
                lambda yes: save(agreed, [(terminal, True)] if yes else []))

        _ask_each(panel, asks, shown, ask_anywhere)

    tool, terminal = named(laptop.tools, now.tool), named(laptop.terminals, now.terminal)
    found = [(tool.label, "does the work")] if tool and tool.usable else []
    found += [(terminal.label, "each agent opens in it")] if terminal and terminal.usable else []
    if laptop.git.runs:
        found.append(("git and gh", "keep and share the work") if laptop.gh.runs
                     else ("git", "keeps the work"))
    names = max([14, *(len(name) + 2 for name, _ in found)])
    out: list = [Text("Found on this laptop", True)]
    out += [Text(f"  {column(name, names)}{does}") for name, does in found] or [Text("  nothing yet")]
    if not laptop.gh.runs:
        out += say(f"Without gh: {checks.WITHOUT_GH}.", wide)
    out.append(Text())
    if now.is_set_up:
        out += [Text("How it will start", True), *say(_how_it_starts(now, kept["note"]), wide), Text()]
        adds = " and ".join(one.words for one in kept["adds"] if not one.replaces)
        if adds:
            out += [*say(f"It adds {adds}, used only by ae.", wide), Text()]
    if kept["missing"]:
        out.append(Text("Still to do", True))
        for problem in _what_to_do(now, laptop, kept["missing"]):
            out += say(problem, wide)
        out.append(Text())
    if now.is_set_up:
        out.append(Row("ok", "Use these and start", start, "Saves them, and takes you to the panel"))
    change = Row("change", "Change something first",
                 lambda: panel.push(setup(panel, laptop, now_saved(), saved_in_setup)))
    return [*out, change, close]


def _what_to_do(now: Settings, laptop: Laptop, missing: list[str]) -> list[str]:
    """How to install what isn't there, instead of only that it isn't."""
    out = missing
    if not now.is_set_up:
        out = [f"ae needs git: {laptop.git.says}."] if not laptop.git.runs else []
        for kind, name, looks in (("an AI tool", now.tool, laptop.tools),
                                  ("a terminal", now.terminal, laptop.terminals)):
            if not name:
                out += [f"ae needs {kind}. Install one, then type ae again.",
                        *(f"{look.label}: {look.says}. {look.help}".strip() for look in looks)]
    return out


def _how_it_starts(now: Settings, note: str) -> str:
    asks = now.for_tool(now.tool).permissions == "ask"
    many = now.agents_at_once
    number = NUMBERS[many] if many < len(NUMBERS) else str(many)
    said = [
        "Agents ask before they change files or run commands." if asks
        else "Agents decide what is safe, and ask about the rest.",
        f"{number} may work at once in each project.",
        f"Projects are in {now.projects_folder}.",
        note,
    ]
    return " ".join(filter(None, said))


def is_first_run(panel: Panel) -> bool:
    return "first run" in panel.stack[0].kept


def goodbye(panel: Panel) -> str:
    if panel.stack[0].kept.get("saved"):
        return "ae isn't set up yet. Type ae to go on."
    return "Nothing was saved. Type ae to start again."


# One project's answers


def in_short(now: Answers) -> list[tuple[str, str]]:
    """Each answer but whether its work stays, as the page about it says it."""
    others = now.others
    return [
        ("Its main branch", now.main or "ae can't tell"),
        ("Its tickets", _where_tickets_are(now)),
        ("Command that checks it", others.check_command or "none: agents look for the repo's own"),
        ("New worktrees get", WORKTREES[others.install_dependencies, others.copy_env_files]),
        ("Merging", _who_merges(others.lead_may_merge_small_fixes)),
    ]


def _where_tickets_are(now: Answers) -> str:
    if now.suggests_github:
        return now.found.label
    if now.others.tickets == "github":
        return f"GitHub Issues in {now.others.tickets_repo}"
    return "files on this laptop"


def about_found(now: Answers) -> str:
    """What else to know about the tickets it already has. Empty if it has none."""
    if now.suggests_github:
        return "Files on this laptop, if its work stays here"
    return projects.why_not_suggested(now.found) if now.found else ""


def _who_merges(lead_may: bool) -> str:
    return "the lead may merge small fixes" if lead_may else "you approve every merge"


def open_answers(panel: Panel, name: str) -> None:
    """From the page that asks which project."""
    found: list = []

    def look(tell) -> str:
        repo, before, has_gh = projects.look_at(name), load_project(name), checks.has_gh()
        found.extend([repo, before, has_gh])
        return ""

    def show(_: str) -> None:
        repo, before, has_gh = found
        begin = projects.answers_for(repo, before, has_gh)

        def save(now: Answers) -> None:
            def work(tell) -> str:
                projects.change(name, before, now)
                return ""

            def failed(error: Exception) -> None:
                panel.message = f"Not saved. {in_words(error)}"

            def saved(_: str) -> None:
                panel.pop()
                panel.stack[-1].kept[PROJECT_SAVED] = True
                panel.message = f"Saved {plain(name)}'s answers."

            panel.do("Saving.", work, saved, failed)

        panel.pop()
        panel.push(answers(panel, name, repo, begin, has_gh, save))
        if before and before.local_main and before.local_main != begin.main:
            panel.message = (f"Its main branch was {before.local_main}, which isn't there any more. "
                             "Look at the one suggested.")

    panel.do(f"Looking at {plain(name)}.", look, show)


def answers(
    panel: Panel, name: str, repo: Repo, begin: Answers, has_gh: bool,
    done: Callable[[Answers], None], new: bool = False,
) -> Make:
    """How a project's work is done. For a new one, whether it stays is asked on the page before."""
    title = f"{name}: how its work is done"
    out_words = "goes to GitHub" if repo.on_github else "may be pushed"
    may_leave = repo.shared or not begin.stays

    def make(frame: Frame, wide: int, high: int) -> Page:
        now: Answers = frame.kept.setdefault("now", begin)
        others = now.others

        def put(**changed: Any) -> None:
            frame.kept["now"] = replace(now, **changed)

        def change(**changed: Any) -> None:
            put(others=replace(others, **changed), agreed="")

        def tell(words: str) -> Callable[[], None]:
            return lambda: setattr(panel, "message", words)

        def let_it_go() -> None:
            open_question(
                panel, title, _may_push(repo.on_github, has_gh), ("Yes, once I save", ""),
                ("No, keep it here", ""), lambda yes: put(stays=False) if yes else None,
            )

        def branch() -> None:
            if not repo.branches:
                panel.message = "It has no commits yet. This is the branch it will start on."
                return
            _open_list(panel, "Which branch is the main one here?",
                       [(one, one) for one in repo.branches], now.main, lambda one: put(main=one))

        def where_tickets_live() -> None:
            if now.suggests_github:
                put(others=replace(others, tickets_repo=now.found.repo), agreed="", found=None)
            elif others.tickets == "github" and has_gh:
                change(tickets="files")
            elif has_gh:
                there = now.found.repo if now.found else projects.origin(repo.folder)
                _open_line(panel, "GitHub Issues", "Which repo, as owner/name?",
                           "Saving tries it, and asks you before agents use it.",
                           others.tickets_repo or there, take_repo)
            else:
                panel.message = "That needs gh, which isn't on this laptop or doesn't run."

        def take_repo(typed: str) -> None:
            try:
                tickets.open_store(name, replace(others, tickets="github", tickets_repo=typed))
            except AeError as error:
                raise AeError("Give it as owner/name, such as someone/shop.") from error
            put(others=replace(others, tickets="github", tickets_repo=typed), agreed="", found=None)

        def check() -> None:
            _open_line(panel, "Command that checks it", "Which command checks the work?",
                       "Such as its tests. Leave it empty if there's none.", others.check_command,
                       lambda typed: change(check_command=typed))

        def worktrees() -> None:
            now_get = others.install_dependencies, others.copy_env_files
            install, copy = _next(list(WORKTREES), now_get)
            change(install_dependencies=install, copy_env_files=copy)

        def save() -> None:
            asked: list[str] = []

            def look(tell) -> str:
                if not new:
                    now.as_settings(name)  # refuses if it can't be saved
                asked.append(projects.question_about_tickets(name, now))
                return ""

            def answer(yes: bool) -> None:
                if yes:
                    done(replace(now, agreed=asked[0]))
                else:
                    panel.message = "Nothing is saved yet. Choose where its tickets live."

            def ask(_: str) -> None:
                if asked[0]:
                    open_question(panel, title, asked[0], ("Yes, they may", ""),
                                   ("No", "Goes back, to choose again"), answer)
                else:
                    done(now)

            def failed(error: Exception) -> None:
                panel.message = f"Not saved yet. {in_words(error)}"

            panel.do("Looking at where its tickets live.", look, ask, failed)

        words = dict(in_short(now))
        changes = "enter changes it"

        def row(id: str, label: str, go: Callable[[], None], hint: str = changes) -> Row:
            return _row(id, label, words[label], wide, go, hint)

        rows = []
        if not new and not may_leave:
            only = "The only one, as it has no copy anywhere else"
            rows.append(_row("work", "Its work", "stays on this laptop", wide, tell(f"{only}."), only))
        elif not new:
            go = let_it_go if now.stays else lambda: put(stays=True)
            value = "stays on this laptop" if now.stays else out_words
            rows.append(_row("work", "Its work", value, wide, go, changes))
        if new or now.stays:
            only = "" if not new or not repo.shared else ", if it stays on this laptop"
            rows.append(row("branch", "Its main branch", branch, f"Finished work goes there{only}"))
        rows += [
            row("tickets", "Its tickets", where_tickets_live, about_found(now) or changes),
            row("check", "Command that checks it", check),
            row("worktrees", "New worktrees get", worktrees),
        ]
        why_only = "" if has_gh else "The lead can't merge without gh"
        if not repo.shared and new or now.stays and not new:
            why_only = "The only one while its work stays on this laptop"
        if why_only:
            only_you = _who_merges(False)
            rows.append(_row("merging", "Merging", only_you, wide, tell(f"{why_only}."), why_only))
        else:
            also = ". The lead may only if its work can leave" if new else ""
            rows.append(row("merging", "Merging", lambda: change(
                lead_may_merge_small_fixes=not others.lead_may_merge_small_fixes), changes + also))
        leave = partial(_leave, panel)
        return Page(title, [
            *rows, Text(), Row("save", "Save", save), Row("leave", "Leave without saving", leave),
        ], leave=leave)

    return make


def _may_push(on_github: bool, has_gh: bool) -> str:
    where = "go to GitHub" if on_github else "be pushed"
    opens = "open pull requests" if has_gh else "you open the pull requests"
    does = (f"Agents then push their branches and {opens}." if on_github
            else "Agents may then push it to where the repo came from.")
    return f"Let its work {where}?\n{does} What has been pushed can't be taken back."
