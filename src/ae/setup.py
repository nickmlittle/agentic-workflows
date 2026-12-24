"""Setting up a laptop: what to suggest, what to add to other tools, and saving it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Callable

from ae import tools
from ae.checks import Laptop, Look, named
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
    chosen = settings.tools.get(look.name) or _usual(look.module)
    return replace(settings, tool=look.name, tools={**settings.tools, look.name: chosen})


def add(
    settings: Settings, laptop: Laptop, agree: Callable[[str], bool] | None, tell: Tell
) -> None:
    """Add what the chosen tool and terminal need, such as an extension, if the owner agrees.

    Without `agree` there's nobody to ask, so nothing is added. `missing` says what wasn't.
    """
    agreed = []
    for look in _chosen(settings, laptop):
        question = look.module.setup_question() if look.usable else ""
        if question and agree and agree(question):
            agreed.append(look)
    # Only once every question is answered, so that stopping at one adds nothing.
    for look in agreed:
        look.module.set_up()
        tell(f"Added {look.module.adds or 'what it needs'} to {look.label}.")


def missing(settings: Settings, laptop: Laptop) -> list[str]:
    """What still stands between these settings and opening an agent."""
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
            problems.append(f"No {kind} is chosen. Install one, then run `ae setup` again.")
        elif not look.usable:
            problems.append(f"{look.label}: {look.says}. {look.help}".strip())
        elif look.signed_out:
            problems.append(f"{look.label} isn't signed in. Open it once and sign in.")
        elif look.module.setup_question():
            what = look.module.adds or "something added"
            problems.append(f"{look.label} still needs {what}. Run `ae setup` to add it.")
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


def _usual(tool: tools.Tool) -> ToolSettings:
    def fit(choice: Choice) -> Choice:
        return choice if choice.effort in tool.efforts else replace(choice, effort=AUTO)

    usual = ToolSettings()
    return replace(usual, risky=fit(usual.risky), reviews=fit(usual.reviews))
