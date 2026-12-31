"""How a project's app is started for agents to look at, and in which folder it is.

It goes by the owner's yes that counts now, so a changed command or file isn't used before they've said yes to it. A
project that was given these in its settings before there was such a yes keeps them until a yes covers its app.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any, Mapping

from ae.rules import switch
from ae.service.known import with_folders
from ae.service.store import Store
from ae.settings import ProjectSettings, load_project, load_settings

Row = Mapping[str, Any]


def app(store: Store, project: Row, repo: str = "") -> tuple[ProjectSettings, Path | None]:
    """The project's settings with the app as the owner said yes to it, and the main folder that it's in. Give the
    `repo` that a piece of work is in, as it names it, so that it's never another folder's app."""
    folders = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"] if one["repository"]]
    for key, yes in store.switched(project["id"]).items():
        main = next((one for one in folders if key in (str(one), one.name)), None)
        if main and yes["about"].get("page_command") and repo in ("", str(main), main.name):
            here = load_project(main.name) or ProjectSettings()
            return replace(here, **{name: yes["about"].get(name, "") for name in switch.APP}), main
    named = project["settings"]
    if not named:
        return ProjectSettings(), None
    main = load_settings().projects_path / named
    return load_project(named) or ProjectSettings(), main
