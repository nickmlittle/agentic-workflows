"""A project's own notes: read for its lead, and changed by it while the owner lets her rip.

It's always the one file that ae's settings have for that project, and never one that's named here. What was there
before each change is kept in ae's own data.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

from ae import settings
from ae.errors import AeError

LONGEST = 20_000  # letters, in one change
READ_AGAIN = "Read them again with `read_notes`, and then change what still has to be."


class Notes:
    """For one lead, from when it's opened. It knows what that one read last."""

    def __init__(self, project: Mapping[str, Any]) -> None:
        self.path = settings.project_notes_path(project["settings"]) if project["settings"] else None
        self._older = settings.data_dir() / "service" / "notes" / project["id"]
        self._read = ""  # what the file was then
        self._one_at_a_time = threading.Lock()  # a lead can use two tools at once

    def read(self) -> str | None:
        """All of it, or None if there's no such file."""
        with self._one_at_a_time:
            try:
                there = self.path.read_bytes() if self.path else None
            except FileNotFoundError:
                there = None
            self._read = _mark(there)
        return None if there is None else there.decode("utf-8-sig", errors="replace").replace("\r\n", "\n")

    def change(self, old: str, new: str) -> None:
        """Put `new` in the place of `old`, which has to be there once. Without `old`, add it at the end."""
        if self.path is None:
            raise AeError("This project has no notes.")
        if len(new) > LONGEST:
            raise AeError(f"That's more than {LONGEST:,} letters at once.", "Change it in parts, and keep the notes short.")
        with self._one_at_a_time:
            try:
                before = self.path.read_bytes() if self.path.exists() else None
                if _mark(before) != self._read:
                    raise AeError("Someone changed the notes since you read them, so nothing was changed.", READ_AGAIN)
                after = _changed(before, old, new)
                if before is not None:
                    self._keep(before)
                self._write(before, after)
            except OSError as error:
                raise AeError(f"The notes can't be changed: {error}", "Nothing was changed.") from error
            self._read = _mark(after)

    def _keep(self, before: bytes) -> None:
        """Named by the time, or the next one free: on Windows the clock can stand still between two changes."""
        self._older.mkdir(parents=True, exist_ok=True, mode=0o700)
        when = datetime.now(timezone.utc)
        while True:
            try:
                file = (self._older / f"{when:%Y-%m-%d %H%M%S}.{when.microsecond:06}.md").open("xb")
                break
            except FileExistsError:
                when += timedelta(microseconds=1)
        with file:
            file.write(before)

    def _write(self, before: bytes | None, after: bytes) -> None:
        """Beside the file and then in its place, so that there's never half of it. If it's a link, that stays one."""
        path = self.path.resolve()
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(after)
            if before is not None:
                shutil.copymode(path, temporary)
            if _mark(path.read_bytes() if path.exists() else None) != _mark(before):
                raise AeError("Someone changed the notes just now, so nothing was changed.", READ_AGAIN)
            os.replace(temporary, path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise


def _mark(there: bytes | None) -> str:
    return "none" if there is None else hashlib.sha256(there).hexdigest()


def _changed(before: bytes | None, old: str, new: str) -> bytes:
    """The file as it will be, with its line ends and the mark that some editors put first as they were."""
    try:
        text = (before or b"").decode("utf-8")
    except UnicodeDecodeError as error:
        raise AeError("The notes aren't written as UTF-8, so ae can't change them without losing something.",
                      "Tell the owner.") from error
    windows = "\r\n" in text and "\n" not in text.replace("\r\n", "")
    if windows:
        text = text.replace("\r\n", "\n")
    if old:
        count = text.count(old)
        if count != 1:
            raise AeError("That text is in the notes more than once." if count else "That text isn't in the notes.",
                          "Give more of what's around it, exactly as it's there." if count else READ_AGAIN)
        after = text.replace(old, new)
    else:
        if not new.strip():
            raise AeError("There's nothing to add in that.")
        begin = text.rstrip("\n")
        after = f"{begin}\n\n{new.strip()}\n" if begin.strip("\ufeff \t\n") else f"{begin}{new.strip()}\n"
    if after == text:
        raise AeError("That leaves the notes as they are.")
    return (after.replace("\n", "\r\n") if windows else after).encode("utf-8")
