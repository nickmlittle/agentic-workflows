"""What's on this laptop. It says only what was tried: finding a program isn't signing in."""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, Union

from ae import process, terminals, tools
from ae.errors import AeError, NotBuilt

SYSTEMS = {"darwin": "macOS", "win32": "Windows", "linux": "Linux"}
WITHOUT_GH = "tickets in files; you open PRs and confirm squash merges by hand"


@dataclass(frozen=True)
class Look:
    """An AI tool or terminal, and what was found out about it."""

    module: Union[tools.Tool, terminals.Terminal]
    usable: bool
    says: str
    version: str = ""
    help: str = ""  # what to do when it isn't usable
    signed_out: bool = False
    notes: tuple[str, ...] = ()  # sentences there's no room for beside its name
    anywhere: Optional[terminals.Anywhere] = None  # whether `ae` works outside it too

    @property
    def name(self) -> str:
        return self.module.name

    @property
    def label(self) -> str:
        return self.module.label


@dataclass(frozen=True)
class Program:
    name: str
    runs: bool
    says: str


@dataclass(frozen=True)
class Laptop:
    system: str
    tools: tuple[Look, ...]  # only those this version of ae supports
    terminals: tuple[Look, ...]
    git: Program
    gh: Program


def look() -> Laptop:
    # Together, as some programs take a second to say their version.
    with ThreadPoolExecutor() as pool:
        some_tools = [pool.submit(_look, module) for module in _built(tools)]
        some_terminals = [pool.submit(_look, module) for module in _built(terminals)]
        git, gh = pool.submit(_program, "git"), pool.submit(_program, "gh")
        return Laptop(
            system_name(),
            tuple(found.result() for found in some_tools),
            tuple(found.result() for found in some_terminals),
            git.result(),
            gh.result(),
        )


def system_name() -> str:
    return SYSTEMS.get(sys.platform, sys.platform)


def named(looks: Sequence[Look], name: str) -> Look | None:
    return next((look for look in looks if look.name == name), None)


def tick(good: bool) -> str:
    return "✓" if good else "✗"


def has_gh() -> bool:
    return _program("gh").runs


def _built(kind) -> list:
    built = []
    for name in kind.NAMES:
        try:
            built.append(kind.get(name))
        except NotBuilt:
            pass
    return built


def _look(module) -> Look:
    if isinstance(module, terminals.Terminal) and sys.platform not in module.runs_on:
        others = " and ".join(SYSTEMS.get(system, system) for system in module.runs_on)
        says = f"not available on {system_name()}"
        return Look(module, False, says, help=f"It only runs on {others}.")
    try:
        found = module.find()
        if found is None:
            return Look(module, False, "not installed", help=module.how_to_install)
        notes = []
        signed_in = anywhere = None
        says = [] if found.version else ["found", "version unknown"]
        if isinstance(module, tools.Tool):
            signed_in = module.signed_in()
            if found.version:
                says = ["ready" if signed_in else "installed"]
            if signed_in is None:
                says.append("sign-in not checked")
            elif not signed_in:
                says.append("not signed in")
            if module.can(tools.STATUS) and not module.reports_status(Path.home()):
                notes.append("Its status reports are turned off, so ae can't see what it's doing.")
            if module.can(tools.LIMITS) and not module.keeps_limits(Path.home()):
                notes.append(
                    "A company policy makes it ignore ae's rules, so it may open agents and merge "
                    "without asking you."
                )
        else:
            says = ["found"]
            if module.cannot:
                says.append("some steps by hand")
            anywhere = module.anywhere()
        if module.setup_question():
            adds = module.adds or "something"
            if isinstance(module, tools.Tool):  # sign-in has taken the room
                notes.append(f"Adds {adds}, and asks first.")
            else:
                says.append(f"adds {adds}")
    except (AeError, OSError) as error:
        return Look(module, False, "couldn't be checked", help=_words(error))
    says = " · ".join(says)
    signed_out = signed_in is False
    return Look(module, True, says, found.version, "", signed_out, tuple(notes), anywhere)


def _program(name: str) -> Program:
    try:
        done = process.run([name, "--version"], timeout=process.QUICK)
    except process.NoAnswer:
        return Program(name, False, "didn't answer")
    except AeError:
        return Program(name, False, "not installed")
    except OSError as error:
        return Program(name, False, f"this laptop wouldn't run it: {error}")
    if done.returncode:
        # A new Mac has a `git` that only offers to install the real one.
        return Program(name, False, "found, but it doesn't run")
    words = done.stdout.split()
    return Program(name, True, words[2] if len(words) > 2 else "version unknown")


def _words(error: Exception) -> str:
    return " ".join(filter(None, (str(error), getattr(error, "next_step", ""))))
