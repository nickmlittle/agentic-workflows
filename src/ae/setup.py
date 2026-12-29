"""Setting up a laptop: what to suggest, what to add to other tools, and saving it."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

from ae import tools
from ae.checks import Laptop, Look, named
from ae.errors import AeError
from ae.settings import AUTO, Choice, Settings, ToolSettings

Tell = Callable[[str], None]


def suggest(settings: Settings, laptop: Laptop) -> Settings:
    """What was chosen before, with every gap filled in."""
    tool = _choose(settings.tool, laptop.tools)
    terminal = _choose(settings.terminal, laptop.terminals)
    return with_tool(replace(settings, terminal=terminal), named(laptop.tools, tool))


def with_tool(settings: Settings, look: Look | None) -> Settings:
    """Make it the default, keeping what was chosen for it before."""
    if look is None:
        return replace(settings, tool="")
    chosen = settings.tools.get(look.name) or usual(look.module)
    return replace(settings, tool=look.name, tools={**settings.tools, look.name: chosen})


def add(
    settings: Settings, laptop: Laptop, agree: Callable[[str], bool] | None, tell: Tell
) -> None:
    """Add what the chosen tool and terminal need, such as an extension, if the owner agrees.

    Without `agree` there's nobody to ask, so nothing is added. `missing` says what wasn't.
    """
    if agree is None:
        return
    # Only once every question is answered, so that stopping at one adds nothing.
    add_agreed([one for one in additions(settings, laptop) if agree(one.question)], tell)


@dataclass(frozen=True)
class Addition:
    """Something to add to another program, and what the owner is asked first."""

    look: Look
    question: str
    replaces: bool

    @property
    def words(self) -> str:
        return f"{self.look.module.adds or 'what it needs'} to {self.look.label}"


def additions(settings: Settings, laptop: Laptop) -> list[Addition]:
    """What the chosen tool and terminal still need."""
    looks = [look for look in _chosen(settings, laptop) if look.usable]
    asked = [(look, look.module.setup_question()) for look in looks]
    return [Addition(look, asks, look.module.replaces()) for look, asks in asked if asks]


def add_agreed(agreed: list[Addition], tell: Tell) -> None:
    """Add what the owner said yes to, and only that."""
    for one in agreed:
        now = one.look.module.setup_question()
        if now and now != one.question:
            raise AeError(f"What {one.look.label} needs has changed.", "Save again to see it.")
        if now:
            one.look.module.set_up()
            tell(f"Added {one.words}.")


def missing(
    settings: Settings, laptop: Laptop, adding: bool = False, in_panel: bool = False
) -> list[str]:
    """What still stands between these settings and opening an agent.

    With `adding`, what `additions` gives is left out.
    """
    again = "choose it in Setup" if in_panel else "run `ae setup` again"
    add = "Save again in Setup" if in_panel else "Run `ae setup`"
    problems = []
    if not laptop.git.runs:
        problems.append(f"ae needs git: {laptop.git.says}.")
    for kind, name, looks in (
        ("AI tool", settings.tool, laptop.tools),
        ("terminal", settings.terminal, laptop.terminals),
    ):
        look = named(looks, name)
        if not looks:
            problems.append(f"This version of ae doesn't support any {kind} yet.")
        elif look is None:
            problems.append(f"No {kind} is chosen. Install one, then {again}.")
        elif not look.usable:
            problems.append(f"{look.label}: {look.says}. {look.help}".strip())
        elif look.signed_out:
            problems.append(f"{look.label} isn't signed in. Open it once and sign in.")
        elif not adding and look.module.setup_question():
            what = look.module.adds or "something added"
            problems.append(f"{look.label} still needs {what}. {add} to add it.")
    return problems


def folder_problem(folder: str) -> str:
    """Why this can't be the projects folder. Empty when it can."""
    try:
        path = Path(folder).expanduser()
        if not folder or not path.is_absolute():
            return "Give the whole path, or start it with ~."
        if path.exists() and not path.is_dir():
            return "That's a file, not a folder."
    except RuntimeError:  # ~someone who isn't on this laptop
        return "There's no such user on this laptop."
    except OSError:
        return "This laptop doesn't let ae open that folder."
    return ""


def folder_note(folder: str) -> str:
    """What to say about the projects folder. Empty when it's there."""
    problem = folder_problem(folder)
    if problem:
        return problem
    return "" if Path(folder).expanduser().is_dir() else "It isn't there yet."


def _choose(name: str, looks: tuple[Look, ...]) -> str:
    # One chosen before stays, even if it can't be found just now.
    if named(looks, name):
        return name
    usable = sorted((look for look in looks if look.usable), key=lambda look: look.signed_out)
    return usable[0].name if usable else ""


def _chosen(settings: Settings, laptop: Laptop) -> list[Look]:
    found = (named(laptop.tools, settings.tool), named(laptop.terminals, settings.terminal))
    return [look for look in found if look]


def usual(tool: tools.Tool) -> ToolSettings:
    """What a tool begins with, until the owner chooses."""

    def fit(choice: Choice) -> Choice:
        return choice if choice.effort in tool.efforts else replace(choice, effort=AUTO)

    begins = ToolSettings()
    return replace(begins, risky=fit(begins.risky), reviews=fit(begins.reviews))
