"""The screens that the owner tries at a merge question: the finished one, and the design that it was built from.

Both are an agent's code, so neither runs in the owner's browser. Each runs in the shut container that the agents'
pictures are taken in (`ae.service.looking`), which stays open. The page gets pictures of it, and sends it clicks, keys
and scrolling. See docs/agents-see-screens.md.
"""

from __future__ import annotations

import base64
import re
import secrets
import threading
from pathlib import Path
from typing import Any

from ae import settings
from ae.errors import AeError
from ae.service import designs, looking
from ae.service.store import Store

SIDES = ("built", "chosen")
MOST_OPEN = 4  # each is a browser of its own
SIZE = (1200, 800)
SHA = re.compile(r"[0-9a-f]{40,64}")
KEY = re.compile(r"[A-Za-z0-9]{1,20}")


class Screens:
    def __init__(self, store: Store) -> None:
        self.store = store
        self._open: dict[str, tuple[looking.Screen, threading.Lock]] = {}
        self._lock, self._closed = threading.Lock(), False

    def open(self, task: str, side: str, sha: str, name: str = "") -> dict[str, Any]:
        """Start one side. With `name`, at the size of that picture, and the finished screen in the state it shows."""
        if side not in SIDES or not SHA.fullmatch(sha):
            raise AeError("That isn't a screen of this work.")
        if why := _why_not(self._image(task, side)):
            return {"problem": why}
        shown = next((one for one in looking.records(settings.data_dir(), task)
                      if name and one.get("picture") == name and not one.get("why")), None)
        width, height = (shown["width"], shown["height"]) if shown else SIZE
        note = ""
        try:
            if side == "chosen":
                packed, command, address, path = self._chosen(task)
                screen = looking.Screen(packed, command, address, width, height, path, live=True)
            else:
                packed, command, address, path = self._built(task, sha)
                steps = (shown or {}).get("did") or []
                path = shown["path"] if shown else path
                image = self._image(task, side)
                try:
                    screen = looking.Screen(packed, command, address, width, height, path, steps, live=True, image=image)
                except AeError:
                    if not steps:
                        raise
                    screen = looking.Screen(packed, command, address, width, height, path, live=True, image=image)
                    note = "ae couldn't repeat what was done before that picture, so this is the page before it."
        except (AeError, OSError) as error:
            return {"problem": str(error)}
        return {**self._keep(screen), "width": width, "height": height, "note": note}

    def do(self, screen: str, act: dict[str, str]) -> dict[str, Any]:
        done = _act(act)
        with self._lock:
            found = self._open.get(screen)
        if not found:
            return {"problem": "It was closed. Start it again."}
        one, lock = found
        if why := _why_not():  # not by the project's image, as this one is running already
            self.close(screen)
            return {"problem": why}
        try:
            with lock:
                return {"url": _url(one.do(done))}
        except (AeError, OSError) as error:
            self.close(screen)
            return {"problem": f"It ended: {error}"}

    def close(self, screen: str) -> None:
        with self._lock:
            found = self._open.pop(screen, None)
        if found:
            found[0].close()

    def close_all(self) -> None:
        """ae is ending."""
        with self._lock:
            self._closed = True
            found, self._open = list(self._open.values()), {}
        for one, _ in found:
            one.close()

    def _keep(self, screen: looking.Screen) -> dict[str, Any]:
        word = secrets.token_hex(16)
        with self._lock:
            gone = [each for each, (one, _) in self._open.items() if one.ended()]
            kept = [each for each in self._open if each not in gone]
            gone += kept[:max(len(kept) + 1 - MOST_OPEN, 0)]  # the oldest
            old = [self._open.pop(each)[0] for each in gone]
            if self._closed:
                old.append(screen)
            else:
                self._open[word] = (screen, threading.Lock())
        for one in old:
            one.close()
        return {"screen": word, "url": _url(screen.picture)}

    def _project(self, task: str) -> tuple[str, settings.ProjectSettings]:
        work = self.store.work(task)
        named = self.store.project_of(work.task["conversation"])["settings"]
        return named, (settings.load_project(named) if named else None) or settings.ProjectSettings()

    def _image(self, task: str, side: str) -> str:
        """A design is a single file, so it needs none of the project's."""
        if side != "built":
            return looking.IMAGE
        named, here = self._project(task)
        return looking.project_image(named, here.page_setup)

    def _built(self, task: str, sha: str) -> tuple[bytes, str, str, str]:
        work = self.store.work(task)
        named, here = self._project(task)
        files = looking.declared(here.page_files)
        if not (here.page_command and here.page_address and files):
            raise AeError(looking.NO_PAGE)
        main = [settings.load_settings().projects_path / named] if named else []
        packed = looking.pack_of_commit(Path(work.task["worktree"]), sha, files, main)
        return packed, here.page_command, here.page_address, looking.path_of(here.page_address)

    def _chosen(self, task: str) -> tuple[bytes, str, str, str]:
        design = self.store.work(task).task["agreed"].get("design")
        if not design:
            raise AeError("This work isn't built from a design.")
        content = designs.read(self.store, design["set"], design["key"])
        return looking.one_file("design.html", content), looking.DRAWING_COMMAND, looking.DRAWING_ADDRESS, "/design.html"


def _why_not(image: str = looking.IMAGE) -> str:
    """As the owner has it set now."""
    if settings.load_settings().look_at_screens == looking.NONE:
        return looking.NOT_ALLOWED
    return looking.why_not(image=image)


def _url(picture: bytes) -> str:
    return f"data:image/png;base64,{base64.b64encode(picture).decode()}"


def _act(act: dict[str, str]) -> dict[str, Any]:
    """One click, some typing, a key or some scrolling, checked."""
    if len(act) == 1:
        (what, value), = act.items()
        try:
            if what == "click":
                x, y = (int(one) for one in value.split(","))
                if 0 <= x <= looking.LARGEST and 0 <= y <= looking.LARGEST:
                    return {"click": [x, y]}
            elif what == "scroll":
                return {"scroll": max(-looking.LARGEST, min(int(value), looking.LARGEST))}
            elif what == "type" and 0 < len(value) <= 200:
                return {"type": value}
            elif what == "press" and KEY.fullmatch(value):
                return {"press": value}
        except ValueError:
            pass
    raise AeError("That can't be done on a screen.")
