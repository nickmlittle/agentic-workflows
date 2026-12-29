"""Which of the installed ae's is the one in use: what `ae` on the PATH starts. `scripts/update.py` uses this too, so
it only uses what comes with Python.
"""

from __future__ import annotations

import filecmp
import json
import os
import shutil
import sys
from pathlib import Path

from ae import settings
from ae.errors import AeError

WINDOWS = sys.platform == "win32"
STARTERS = ("ae.exe", "ae.cmd") if WINDOWS else ("ae",)


def starter(program: Path) -> Path:
    """Its own `ae`. The one on the PATH is a link to this, or on Windows a copy: that has the whole path of its
    Python in it."""
    folder = program / ("Scripts" if WINDOWS else "bin")
    for name in STARTERS:
        if (folder / name).is_file():
            return folder / name
    raise AeError(f"There's no ae in {program}.")


def is_in_use(program: Path, bin: Path) -> bool:
    try:
        own = starter(program)
    except AeError:
        return False
    there = bin / own.name
    if not there.is_file():
        return False
    return filecmp.cmp(own, there, shallow=False) if WINDOWS else os.path.samefile(own, there)


def called() -> Path:
    """What the hooks of an agent call to report. It may stay open for longer than the ae that opened it is there.

    So that's `ae` on the PATH, if it starts this ae: each update puts the new one in its place. Otherwise, such as in
    a worktree, it's the file for it in this one."""
    program = Path(sys.prefix)
    for found in (shutil.which("ae"), sys.argv[0]):
        bin = Path(os.path.abspath(found or "")).parent
        if is_in_use(program, bin) and _spelled(bin) != _spelled(starter(program).parent):
            return bin / starter(program).name
    return Path(__file__).resolve().with_name("hook.py")


def state_path() -> Path:
    """What an update and going back keep."""
    return settings.data_dir().absolute() / "updates" / "state.json"


def leaving(program: Path, bin: Path) -> dict[str, object]:
    """What going back notes in there about the newer ae, before it switches to the older one."""
    return {"program": str(program), "bin": str(bin), "made": starter(program).stat().st_mtime_ns}


def was_left() -> bool:
    """Whether the owner went back from the very ae that runs this. It may have started just before that, and must not
    open the older data then: it would change its form, and the older ae couldn't open it any more.

    It's sure only for one that holds the app's lock, as going back does all of its work with that."""
    try:
        left = json.loads(state_path().read_text(encoding="utf-8"))["left"]
        program, bin, made = Path(left["program"]), Path(left["bin"]), left["made"]
    except (OSError, ValueError, KeyError, TypeError):
        return False  # nobody ever went back
    if _spelled(program) != _spelled(Path(sys.prefix)) or is_in_use(program, bin):
        return False
    try:
        return starter(program).stat().st_mtime_ns == made  # otherwise it was installed again since
    except (OSError, AeError):
        return True  # it was removed


def _spelled(path: Path) -> str:
    return os.path.normcase(os.path.realpath(path))
