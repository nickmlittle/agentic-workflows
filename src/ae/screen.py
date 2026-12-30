"""The setup screen. It changes a copy of the settings, and saves nothing itself."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Sequence

from prompt_toolkit.application import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import (
    BufferControl,
    ConditionalContainer,
    FormattedTextControl,
    HSplit,
    Layout,
    VSplit,
    Window,
)
from prompt_toolkit.data_structures import Point
from prompt_toolkit.styles import Style

from ae import tools
from ae.checks import Laptop, Look, named, tick
from ae.owner import POINTER
from ae.settings import AUTO, Choice, Settings, ToolSettings
from ae.setup import folder_note, folder_problem, with_tool

WIDTH = 79  # what a line must fit in: Windows leaves the last of 80 columns empty
STYLE = Style.from_dict({"title": "bold", "here": "bold", "note": "bold"})  # colours fail on some themes

WORK = {
    "everyday": ("Everyday work", "Most tickets, and quick tasks."),
    "risky": ("Risky work", "Could expose secrets, lose work, or merge the wrong thing."),
    "reviews": ("Reviews", "Checking finished work before you see it."),
}
PERMISSIONS = {
    "ask": ("ask me", "it asks before it changes files or runs commands"),
    "auto": ("auto", "it decides what is safe, and asks about the rest"),
}

Line = Sequence["tuple[str, str]"]


@dataclass(frozen=True)
class Row:
    kind: str  # tool, terminal, or the name of a setting
    name: str = ""


@dataclass
class Picker:
    title: str
    options: list[tuple[str, str]]  # value, and how it reads
    at: int
    done: Callable[[str], None]


class Screen:
    """What's on it and what each key does. `ask` puts it in a terminal."""

    def __init__(
        self, laptop: Laptop, settings: Settings, message: str = "", start: str = "tool"
    ) -> None:
        self.laptop = laptop
        self.settings = settings
        self.message = message
        self.picker: Picker | None = None
        self.editing: Row | None = None
        self.typed = Buffer(multiline=False)
        rows = self.rows()
        chosen = Row(start, getattr(settings, start))
        self.at = rows.index(chosen) if chosen in rows else 0

    def rows(self) -> list[Row]:
        rows = [Row("tool", look.name) for look in self.laptop.tools]
        rows += [Row("terminal", look.name) for look in self.laptop.terminals]
        if self._tool():
            rows += [Row("work", name) for name in WORK] + [Row("permissions")]
        return [*rows, Row("projects_folder"), Row("agents_at_once")]

    # Keys

    def move(self, step: int) -> None:
        if self.picker:
            self.picker.at = (self.picker.at + step) % len(self.picker.options)
        else:
            self.message = ""
            self.at = (self.at + step) % len(self.rows())

    def enter(self) -> None:
        self.message = ""
        if self.picker:
            picker, self.picker = self.picker, None
            picker.done(picker.options[picker.at][0])
        elif self.editing:
            self._take_typed(self.editing)
        else:
            self._change(self.rows()[self.at])

    def back(self) -> None:
        self.picker = self.editing = None
        self.message = ""

    def how_to_install(self) -> None:
        look = self._look(self.rows()[self.at])
        self.message = "" if look is None else look.help or self._about(look)

    def _change(self, row: Row) -> None:
        look = self._look(row)
        if look and not look.usable:
            self.message = look.help
        elif row.kind == "tool":
            here = self.rows()[self.at]
            self.settings = with_tool(self.settings, look)
            self.at = self.rows().index(here)
        elif row.kind == "terminal":
            self.settings = replace(self.settings, terminal=row.name)
        elif row.kind == "work":
            self._pick_model(row.name)
        elif row.kind == "permissions":
            self._pick_permissions()
        else:
            self.editing = row
            self.typed.text = str(getattr(self.settings, row.kind))
            self.typed.cursor_position = len(self.typed.text)

    def _pick_model(self, work: str) -> None:
        tool, now = self._tool().module, getattr(self._for_tool(), work)
        self._pick(
            f"{WORK[work][0]}: which model?",
            tool.models,
            now.model,
            lambda model: self._pick_effort(work, replace(now, model=model)),
        )

    def _pick_effort(self, work: str, choice: Choice) -> None:
        self._pick(
            f"{WORK[work][0]}: how much effort?",
            self._tool().module.efforts,
            choice.effort,
            lambda effort: self._set_for_tool(**{work: replace(choice, effort=effort)}),
        )

    def _pick(
        self, title: str, offered: Sequence[str], now: str, done: Callable[[str], None]
    ) -> None:
        # One put in the settings by hand is offered too, so it isn't lost by looking.
        values = list(dict.fromkeys((*offered, now)))
        reads = {AUTO: f"auto   {self._tool().label} chooses"}
        options = [(value, reads.get(value, value)) for value in values]
        self.picker = Picker(title, options, values.index(now), done)

    def _pick_permissions(self) -> None:
        look = self._tool()
        if not look.module.can(tools.AUTO_PERMISSIONS):
            why = look.module.refuse(tools.AUTO_PERMISSIONS)
            self.message = f"{why} {why.next_step}"
            return
        options = [(value, f"{name:<8}{about}") for value, (name, about) in PERMISSIONS.items()]
        self.picker = Picker(
            "Permissions: what may it do without asking?",
            options,
            list(PERMISSIONS).index(self._for_tool().permissions),
            lambda chosen: self._set_for_tool(permissions=chosen),
        )

    def _take_typed(self, row: Row) -> None:
        typed = self.typed.text.strip()
        if row.kind == "projects_folder":
            typed = typed.strip("\"'")  # as Windows copies a path
            self.message = folder_problem(typed)
        elif not (typed.isascii() and typed.isdigit() and int(typed)):
            self.message = "Give a whole number, 1 or more."
        if not self.message:
            value = typed if row.kind == "projects_folder" else int(typed)
            self.settings = replace(self.settings, **{row.kind: value})
            self.editing = None

    # Looks

    def body(self) -> tuple[list[Line], int]:
        """The lines, and which one must be in view when they don't all fit."""
        if self.picker:
            lines = [[("class:title", f" {self.picker.title}")], []]
            for index, (_, reads) in enumerate(self.picker.options):
                lines.append(self._line(index == self.picker.at, reads))
            return lines, self.picker.at + 2

        lines, places = [], {}

        def put(row: Row, text: str) -> None:
            places[row] = len(lines)
            lines.append(self._line(row == self.rows()[self.at], text))

        system = self.laptop.system
        lines.append([("class:title", " ae setup"), ("", system.rjust(WIDTH - 10))])
        lines.append([])
        for title, kind, looks, chosen in (
            (" AI tools", "tool", self.laptop.tools, self.settings.tool),
            (" Where agents open", "terminal", self.laptop.terminals, self.settings.terminal),
        ):
            lines.append([("class:title", title)])
            for look in looks:
                mark = "●" if look.name == chosen else "○" if look.usable else " "
                end = "default" if kind == "tool" and look.name == chosen else ""
                end = end or ("" if look.usable else "i: why")
                if look.says == "not installed":
                    end = "i: how to install"
                put(Row(kind, look.name), f"{mark} {look.label:<17}{look.says:<39} {end}".rstrip())
            if not looks:
                lines.append([("", "   none that this version of ae supports yet")])
            lines.append([])

        tool = self._tool()
        lines.append([("class:title", f" Defaults ({tool.label})" if tool else " Defaults")])
        if tool:
            chosen = self._for_tool()
            for name, (label, _) in WORK.items():
                put(Row("work", name), f"{label:<17}{_reads(getattr(chosen, name))}")
            put(Row("permissions"), f"{'Permissions':<17}{PERMISSIONS[chosen.permissions][0]}")
        put(Row("projects_folder"), f"{'Projects folder':<17}{self.settings.projects_folder}")
        put(Row("agents_at_once"), f"{'Agents at once':<17}{self.settings.agents_at_once}")

        git, gh = self.laptop.git, self.laptop.gh
        only = "" if gh.runs else " (without it: tickets in files; you open PRs)"
        needed = f"   {tick(git.runs)} git   {tick(gh.runs)} gh{only}"
        lines += [[], [("class:title", " Also needed"), ("", needed)]]
        if not git.runs:
            lines.append([("class:note", f"   git: {git.says}")])
        view = places[self.rows()[self.at]]
        if self.at == 0:
            view = 0
        elif self.at == len(self.rows()) - 1:
            view = len(lines) - 1  # nothing below can be moved to, so show it now
        return lines, view

    def hint(self) -> Line:
        if self.message:
            return [("class:note", f" {self.message}")]
        if self.picker or self.editing:
            return []
        row = self.rows()[self.at]
        look = self._look(row)
        if look:
            return [("", f" {self._about(look)}")]
        about = {
            "permissions": "What it may do without asking you.",
            "projects_folder": f"Where your repos are. {folder_note(self.settings.projects_folder)}".strip(),
            "agents_at_once": "How many may be open: for each project in a terminal, and over all projects on the page.",
        }
        return [("", f" {WORK[row.name][1] if row.kind == 'work' else about[row.kind]}")]

    def keys(self) -> str:
        if self.picker:
            return " ↑↓ move   enter choose   esc back"
        if self.editing:
            return " enter accept   esc back"
        return " ↑↓ move   enter change   s save   q quit without saving"

    def _line(self, here: bool, text: str) -> Line:
        return [("class:here" if here else "", f" {POINTER if here else ' '} {text}")]

    def _about(self, look: Look) -> str:
        if not look.usable:
            return ""
        by_hand = ["Some steps are by hand. `ae doctor` lists them."] if look.module.cannot else []
        return " ".join((*look.notes, *by_hand))

    def _look(self, row: Row) -> Look | None:
        looks = {"tool": self.laptop.tools, "terminal": self.laptop.terminals}
        return named(looks.get(row.kind, ()), row.name)

    def _tool(self) -> Look | None:
        return named(self.laptop.tools, self.settings.tool)

    def _for_tool(self) -> ToolSettings:
        return self.settings.for_tool(self.settings.tool)

    def _set_for_tool(self, **changes: object) -> None:
        changed = {**self.settings.tools, self.settings.tool: replace(self._for_tool(), **changes)}
        self.settings = replace(self.settings, tools=changed)


def ask(
    laptop: Laptop, settings: Settings, message: str = "", start: str = "tool"
) -> Settings | None:
    """Show the screen, starting on the chosen tool or terminal.

    Gives back what to save, or None when the owner quits.
    """
    screen = Screen(laptop, settings, message, start)
    return _application(screen).run()


def _application(screen: Screen) -> Application:
    keys = KeyBindings()
    editing = Condition(lambda: screen.editing is not None)
    inside = Condition(lambda: bool(screen.editing or screen.picker))

    keys.add("up", filter=~editing)(lambda event: screen.move(-1))
    keys.add("down", filter=~editing)(lambda event: screen.move(1))

    # Eager, or it waits a second for a key that might follow.
    @keys.add("escape", filter=inside, eager=True)
    def back(event) -> None:
        screen.back()
        event.app.layout.focus(body)

    @keys.add("enter")
    def enter(event) -> None:
        screen.enter()
        event.app.layout.focus(typed if screen.editing else body)

    for key in "iI":
        keys.add(key, filter=~inside)(lambda event: screen.how_to_install())
    for key in "sS":
        keys.add(key, filter=~inside)(lambda event: event.app.exit(result=screen.settings))
    for key in "qQ":
        keys.add(key, filter=~inside)(lambda event: event.app.exit(result=None))
    keys.add("c-c")(lambda event: event.app.exit(result=None))

    def text() -> list[tuple[str, str]]:
        return [part for line in screen.body()[0] for part in (*line, ("", "\n"))]

    body = Window(
        FormattedTextControl(
            text,
            focusable=True,
            show_cursor=False,
            get_cursor_position=lambda: Point(0, screen.body()[1]),
        )
    )
    typed = Window(BufferControl(screen.typed), height=1)
    label = {"projects_folder": " Projects folder: ", "agents_at_once": " Agents at once: "}
    prompt = Window(
        FormattedTextControl(lambda: label[screen.editing.kind] if screen.editing else ""),
        dont_extend_width=True,
        height=1,
    )
    application = Application(
        Layout(
            HSplit(
                [
                    body,
                    ConditionalContainer(VSplit([prompt, typed]), editing),
                    Window(FormattedTextControl(screen.hint), wrap_lines=True, dont_extend_height=True),
                    Window(FormattedTextControl(screen.keys), height=1),
                ]
            ),
            focused_element=body,
        ),
        key_bindings=keys,
        style=STYLE,
        full_screen=True,
    )
    application.ttimeoutlen = 0.05  # or esc would seem not to work
    return application


def _reads(choice: Choice) -> str:
    return choice.model if choice.effort == AUTO else f"{choice.model} · {choice.effort}"
