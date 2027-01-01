"""The projects ae has settings for, and where each project's folders are. It only reads."""

from __future__ import annotations

from contextlib import suppress
from pathlib import Path
from typing import Any, Sequence

from ae import process, settings, tickets, worktrees
from ae.errors import AeError
from ae.rules import commands


def names() -> list[str]:
    try:
        found = (settings.config_dir() / "projects").glob("*.json")
        return sorted(file.stem for file in found if not file.name.startswith("."))
    except OSError as error:
        raise AeError(f"Can't look for ae's projects: {error}") from error


def in_terminal(folders: list[str]) -> str:
    """What the terminal ae calls a project with these folders: it knows the repos in the projects folder.

    So its tickets are the same in both, and it can't have a lead in each.
    """
    try:
        found = worktrees.main_checkouts() if folders else []
    except (AeError, OSError):
        return ""
    return next((path.name for path in found if _same(path, folders[0])), "")


def _same(path: Path, folder: str) -> bool:
    try:
        return path.samefile(folder)
    except OSError:
        return False


def with_folders(projects: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], str]:
    """The same projects with their folders as they are now, and what couldn't be read.

    One that ae has settings for is in the projects folder too, wherever that is by now.
    """
    place, problem = None, ""
    if any(project["settings"] for project in projects):
        try:
            place = settings.load_settings().projects_path
        except AeError as error:
            problem = f"{error} {error.next_step}".strip()
    told = []
    for project in projects:
        folders = [Path(folder) for folder in project["folders"]]
        if place and project["settings"]:
            main = place / project["settings"]
            folders = [main, *(folder for folder in folders if not _same(main, str(folder)))]
        told.append({**project, "folders": [_folder(folder) for folder in folders]})
    return told, problem


def _folder(path: Path) -> dict[str, Any]:
    return {"path": str(path), "repository": _is_there(path / ".git"), "there": _is_there(path)}


def _is_there(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:  # such as one that ae may not look in
        return False


def not_yet(projects: list[dict[str, Any]]) -> list[dict[str, str]]:
    """The repositories in the projects folder that aren't anyone's yet, to choose from."""
    taken = {Path(one["path"]) for project in with_folders(projects)[0] for one in project["folders"]}
    try:
        found = worktrees.main_checkouts()
    except (AeError, OSError):
        return []
    return [{"name": path.name, "path": str(path)} for path in sorted(found) if path not in taken]


def aliases(folder: Path, never: Sequence[str]) -> tuple[str, ...]:
    """What the owner's own git calls the things an agent never does."""
    with suppress(AeError, OSError):  # without git there are none
        told = process.run(["git", "config", "-z", "--get-regexp", "^alias\\."], folder, timeout=process.QUICK)
        return commands.aliases(told.stdout, never)
    return ()


def published(project: dict[str, Any]) -> bool:
    """Whether a ticket that's made for this project leaves the laptop."""
    name = project["settings"]
    return bool(name) and settings.load_project(name).tickets == "github"


def tickets_of(project: dict[str, Any]) -> tickets.Store:
    """A project that was made on the page has its tickets in files, under its own id."""
    name = project["settings"] or project["id"]
    chosen = settings.load_project(name) if project["settings"] else None
    return tickets.open_store(name, chosen or settings.ProjectSettings())
