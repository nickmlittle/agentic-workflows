"""What AI tools, terminals and ticket stores have in common.

Each choice is one file in `ae.tools`, `ae.terminals` or `ae.tickets`, named in that
package's `NAMES`, with its class in `MODULE`. The core asks for it by name and never
names a specific one itself.
"""

from __future__ import annotations

import importlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from ae.errors import AeError, CannotDo, NotBuilt


@dataclass(frozen=True)
class Found:
    path: Path
    version: str = ""  # empty when it can't be told


class TooOld(AeError):
    """`find` found a version that `ae` can't work with."""

    def __init__(self, message: str, next_step: str, version: str) -> None:
        super().__init__(message, next_step)
        self.version = version


class Module(ABC):
    """A program on the laptop that `ae` works with."""

    name: str  # in settings
    label: str  # on screen
    how_to_install: str
    adds: str = ""  # what `set_up` adds, in a few words, such as "the ae extension"

    # What it can't do, and what the owner does by hand instead.
    cannot: Mapping[str, str] = {}

    @abstractmethod
    def find(self) -> Found | None:
        """Look for it on this laptop. Run it only with `timeout=process.QUICK`.

        Raise `TooOld` for a version that's too old to work with.
        """

    def setup_question(self) -> str:
        """What to ask the owner before `set_up`. Empty when there is nothing to add."""
        return ""

    def replaces(self) -> bool:
        """Whether `set_up` moves something of the owner's aside, which is always asked by itself."""
        return False

    def set_up(self) -> None:
        """Add what `setup_question` asked about, such as hooks or an extension."""

    def can(self, ability: str) -> bool:
        return ability not in self.cannot

    def refuse(self, ability: str) -> CannotDo:
        return CannotDo(f"{self.label} can't {ability}.", self.cannot.get(ability, ""))


def load(package: str, names: Sequence[str], name: str, kind: str) -> Any:
    """The class for one choice, imported only when it's asked for."""
    if name not in names:
        raise AeError(f"{name!r} isn't {kind} ae knows.", f"Choose from: {', '.join(names)}.")
    wanted = f"{package}.{name}"
    try:
        return importlib.import_module(wanted).MODULE
    except ModuleNotFoundError as error:
        if error.name != wanted:
            raise
        raise NotBuilt(f"Support for {name} isn't built yet.") from error
