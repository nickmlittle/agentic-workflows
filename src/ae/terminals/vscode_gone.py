"""What's left of VS Code support, for a laptop that had it.

`remove` takes ae's extension off it, as the installer does at each update. `VSCodeGone` stands in where a saved
setting or an agent's record still says VS Code.
"""

from __future__ import annotations

import os
import shutil
import sys
from typing import Callable

from ae import agents, process, settings
from ae.errors import AeError
from ae.terminals import CLOSE, FOCUS, SEE, SEND, Opening, Terminal

EXTENSION = "agentic-workflows.ae"
ANSWERS_WITHIN = 30  # seconds
BY_HAND = "ae no longer uses VS Code. If its extension is still there, remove `ae` under Extensions in VS Code."
# Where it is when `code` isn't on the PATH.
USUAL_PLACES = {
    "darwin": (
        "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
        "~/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
    ),
    "win32": (
        r"%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd",
        r"%ProgramFiles%\Microsoft VS Code\bin\code.cmd",
    ),
}.get(sys.platform, ())


class VSCodeGone(Terminal):
    name = "vscode"
    label = "VS Code"
    how_to_install = ""
    cannot = {
        SEND: "ae no longer types in VS Code.",
        FOCUS: "Go to its tab there yourself.",
    }

    def find(self) -> None:
        return None

    def get_ready(self) -> None:
        raise AeError("ae no longer opens agents in VS Code.", "Choose another terminal with `ae setup`, or use `ae app`.")

    def open(self, opening: Opening) -> str:
        self.get_ready()
        raise AssertionError  # get_ready always raises

    def is_open(self, window: str) -> bool:
        _, _, pid, began = window.split("/")
        if not process.is_running(int(pid)) or began and process.began(int(pid)) not in ("", began):
            return False  # it has ended
        # It still runs there. So ae doesn't open another in its place until the owner closes it.
        raise AeError("It was opened in VS Code, which ae no longer works with.",
                      f"Close its tab there (process {pid}), then run `ae close` with its name.")

    def close(self, window: str) -> None:
        """Only for one that has ended: ae can't end it, so it refuses while it runs."""
        self.is_open(window)


def remove(say: Callable[[str], None]) -> None:
    """Take the extension out of VS Code, if this laptop had it. It never fails: an update goes on whatever happens."""
    try:
        _say_who_is_left(say)
        _uninstall(say)
        if settings.load_settings().terminal == "vscode":
            say("VS Code was your terminal. Choose another with `ae setup`, or use `ae app`.")
    except Exception as error:
        say(f"{BY_HAND} ({error})")


def _say_who_is_left(say: Callable[[str], None]) -> None:
    left = [one.name for one in agents.everyone() if one.terminal == "vscode" and one.status != agents.STOPPED]
    if left:
        say(f"ae no longer works with agents in VS Code. Close their tabs there, then run `ae close <name>`: {', '.join(left)}")


def _uninstall(say: Callable[[str], None]) -> None:
    # The extension made this folder. Without it, and with another terminal chosen, VS Code isn't even started.
    folder = settings.data_dir() / "vscode"
    if not folder.is_dir() and settings.load_settings().terminal != "vscode":
        return
    program = _program()
    if program is None:
        say(BY_HAND)
        return
    if _is_there(program):
        _code(program, "--uninstall-extension", EXTENSION)
        if _is_there(program):
            say(BY_HAND)
            return
        say("Took the ae extension out of VS Code.")
    shutil.rmtree(folder, ignore_errors=True)


def _is_there(program: str) -> bool:
    return EXTENSION in _code(program, "--list-extensions").casefold().split()


def _code(program: str, *args: str) -> str:
    done = process.run([program, *args], timeout=ANSWERS_WITHIN)
    if done.returncode:
        raise AeError(f"VS Code said: {(done.stderr or done.stdout).strip()}")
    return done.stdout


def _program() -> str | None:
    usual = (os.path.expanduser(os.path.expandvars(place)) for place in USUAL_PLACES)
    return shutil.which("code") or next(filter(None, map(shutil.which, usual)), None)
