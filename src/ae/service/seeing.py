"""The first picture of a project's app, after the owner said yes to setting it up.

It's taken as an agent's is, in the shut container of `ae.service.looking`, from the project's main folder. What came of
it is kept with the yes. A laptop that can't take pictures at all says so, and holds nothing up.
"""

from __future__ import annotations

import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from ae import settings
from ae.errors import AeError
from ae.rules import decisions
from ae.service import looking

Row = Mapping[str, Any]

WIDE, HIGH = 1200, 800


def see(decision: str, about: Row, main: Path, step: Callable[[str], None], stop: threading.Event) -> dict[str, Any]:
    """What became of it. `step` is told which of its two steps it's at."""
    why = looking.why_not()
    if why in (looking.NOT_HERE, looking.NO_DOCKER):
        return _said(decisions.CANT, why=why)
    if why and why != looking.NO_IMAGE:
        return _said(decisions.FAILED, kind="nodocker", why=why)
    try:
        step("fetching")
        if said := looking.make_ready(main.name, main, about.get("page_setup", ""), stop):
            return _said(decisions.FAILED, kind="nofetch", why="Its packages couldn't be fetched.", said=said)
        step("picture")
        files = looking.declared(about["page_files"])
        packed, _ = looking.pack(main, (), files)
        screen = looking.Screen(
            packed, about["page_command"], about["page_address"], WIDE, HIGH, looking.path_of(about["page_address"]),
            image=looking.project_image(main.name, about.get("page_setup", "")), stop=stop)
        try:
            picture = screen.picture
        finally:
            screen.close()
    except (AeError, OSError) as error:
        why, _, said = str(error).partition(" It said: ")
        if not why.startswith("Its page didn't start"):
            return _said(decisions.FAILED, kind="other", why=f"{error} {getattr(error, 'next_step', '') or ''}".strip())
        port = re.search(r":(\d+)", about["page_address"])
        return _said(decisions.FAILED, kind="nostart", said=said,
                     why=f"The app didn't start: nothing answered on port {port.group(1) if port else '?'}.")
    task = f"setup-{decision}"
    looking.record(settings.data_dir(), task, {"width": WIDE, "height": HIGH, "by": "ae", "why": ""}, picture)
    name = looking.records(settings.data_dir(), task)[-1]["picture"]
    return _said(decisions.PASSED, task=task, picture=name, width=WIDE, height=HIGH)


def _said(state: str, **more: Any) -> dict[str, Any]:
    return {"state": state, "at": datetime.now(timezone.utc).isoformat(), **more}
