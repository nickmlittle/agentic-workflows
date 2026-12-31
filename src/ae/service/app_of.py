"""How a project's app is started for agents to look at, and in which folder it is.

It goes by the owner's yes that counts now, so a changed command or file isn't used before they've said yes to it. A
project that was given these in its settings before there was such a yes keeps them until a yes covers its app.
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Mapping

from ae.rules import switch
from ae.service import looking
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
    if repo not in ("", str(main), named):  # those settings are another folder's
        return ProjectSettings(), None
    return load_project(named) or ProjectSettings(), main


def held(store: Store, project: Row, repo: str = "") -> Callable[[], tuple[str, str, list[str], str]]:
    """What an open `look` asks before each use: the command, address, files and image that count now."""
    def now() -> tuple[str, str, list[str], str]:
        here, main = app(store, project, repo)
        return (here.page_command, here.page_address, looking.declared(here.page_files),
                looking.project_image(main.name if main else "", here.page_setup))
    return now


def said_yes_to(data: Path) -> dict[str, tuple[Path, str]]:
    """Folder name -> where it is and what readies its app, for each app that a yes set up. Nothing is changed."""
    found: dict[str, tuple[Path, str]] = {}
    if not (data / "service" / "ae.db").exists():
        return found
    with closing(Store(data / "service" / "ae.db", settle=False)) as store:
        for project in store.state()["projects"]:
            for repo, yes in store.switched(project["id"]).items():
                here, main = app(store, project, repo) if yes["about"].get("page_command") else (None, None)
                if here and main and here.page_setup.strip():
                    found[main.name] = (main, here.page_setup)
    return found
