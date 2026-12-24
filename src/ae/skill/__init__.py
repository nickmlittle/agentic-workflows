"""The ae-lead skill: what a lead, developer, designer and reviewer are told to do.

It's copied into an AI tool's own skill folder once the owner agrees, and brought up to
date by itself after that. A copy the owner has changed is left as it is.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from ae import files
from ae.errors import AeError
from ae.settings import data_dir

if TYPE_CHECKING:
    from ae.tools import Tool

NAME = "ae-lead"
SOURCE = Path(__file__).with_name(NAME)
# In the copy: what ae put in each file, to tell when the owner changes one. More than one
# thing when an upgrade stopped half-way.
MARK = ".ae.json"


def question(tool: Tool) -> str:
    """What to ask the owner before `install`. Empty when it's already there."""
    folder = tool.skill_folder / NAME
    if _is_ours(folder):
        return ""
    if replaces(tool):
        return f"Replace {folder}, which ae didn't make? It's kept in {_place_to_keep_it()}."
    return f"Add ae's instructions for agents to {folder}? They're used only when ae opens an agent."


def replaces(tool: Tool) -> bool:
    """Whether a skill that ae didn't make is in its place."""
    folder = tool.skill_folder / NAME
    return not _is_ours(folder) and bool(_digests(folder))


def install(tool: Tool) -> None:
    folder = tool.skill_folder / NAME
    try:
        if _digests(folder) and not _is_ours(folder):
            kept = _place_to_keep_it()
            kept.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(folder), str(kept))
        folder.mkdir(parents=True, exist_ok=True)
        if not _is_ours(folder):
            _mark(folder, {})  # first, so that stopping half-way shows
        _bring_up_to_date(folder)
    except OSError as error:
        raise AeError(f"Can't add the {NAME} skill to {folder}: {error}") from error


def path(tool: Tool, role: str) -> Path:
    """The instructions for a role, as new as this `ae` unless the owner changed them."""
    folder = tool.skill_folder / NAME
    if not _is_ours(folder):
        raise AeError(f"{tool.label} doesn't have the {NAME} skill yet.", "Run `ae setup`.")
    try:
        _bring_up_to_date(folder)
    except OSError as error:
        raise AeError(f"Can't update {folder}: {error}") from error
    found = folder / ("SKILL.md" if role == "lead" else f"{role}.md")
    if not found.is_file():
        raise AeError(f"{found} is missing.", f"Delete {folder} and run `ae setup`.")
    return found


def _bring_up_to_date(folder: Path) -> None:
    left, there, new = _as_left(folder), _digests(folder), _digests(SOURCE)
    if any(digest not in (*left.get(name, []), new.get(name)) for name, digest in there.items()):
        return
    done = {name: [digest] for name, digest in new.items()}
    if there == new and left == done:
        return
    names = {**left, **new}
    _mark(folder, {name: [*left.get(name, []), *done.get(name, [])] for name in names})
    for name in new:
        if there.get(name) != new[name]:
            files.write(folder / name, files.read(SOURCE / name))
    for name in there.keys() - new.keys():
        files.remove(folder / name)
    _mark(folder, done)


def _is_ours(folder: Path) -> bool:
    return (folder / MARK).is_file()


def _mark(folder: Path, left: dict[str, list[str]]) -> None:
    files.write(folder / MARK, json.dumps(left, indent=2) + "\n")


def _as_left(folder: Path) -> dict[str, list[str]]:
    try:
        left = json.loads(files.read(folder / MARK))
    except ValueError:
        return {}
    return left if isinstance(left, dict) else {}


def _digests(folder: Path) -> dict[str, str]:
    """Each file's contents, in short.

    Hidden files, such as macOS's .DS_Store, and what `files.write` leaves when it's stopped
    don't count.
    Line endings don't count: git on Windows changes them in ae's own files.
    """
    return {
        path.relative_to(folder).as_posix(): hashlib.sha256(
            path.read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        for path in folder.rglob("*")
        if path.is_file() and not path.name.startswith(".") and path.suffix != ".tmp"
    }


def _place_to_keep_it() -> Path:
    first = place = data_dir() / "replaced" / NAME
    count = 1
    while place.exists():
        count += 1
        place = first.with_name(f"{NAME}-{count}")
    return place
