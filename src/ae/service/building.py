"""What the owner should know of a project before agents build in it, as it is right now. It only reads."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ae import agents
from ae.errors import AeError
from ae.service import checks, workers
from ae.service.known import _same, with_folders


def seen(project: dict[str, Any]) -> dict[str, Any]:
    folders = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"] if one["repository"]]
    return {"secrets": sorted({path.name for folder in folders for path in _secrets(folder)}),
            "terminal": _in_a_terminal(folders), "not_held": checks.not_held()}


def _secrets(folder: Path) -> list[Path]:
    try:
        return workers.env_files(folder)
    except (AeError, OSError):
        return []


def _in_a_terminal(folders: list[Path]) -> list[dict[str, str]]:
    """The agents that the terminal ae opened there and hasn't heard the end of. They may be closed by now."""
    try:
        open_ones = [one for one in agents.everyone() if one.doing != agents.STOPPED]
    except (AeError, OSError):
        return []
    return [{"name": one.name, "role": one.role, "ticket": one.ticket} for one in open_ones
            if any(_same(Path(one.project), str(folder)) for folder in folders)]
