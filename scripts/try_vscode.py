"""Tries ae's VS Code module in the real VS Code, in a profile of its own.

    uv run python scripts/try_vscode.py

It opens a window for half a minute. The agents are a small program that notes what
reaches it. Your own VS Code, its extensions and ae's files aren't used or changed.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

HEARS = r"""
const fs = require('fs');
const [file, ...args] = process.argv.slice(2);
const note = (what) => fs.appendFileSync(file, JSON.stringify(what) + '\n');
process.stdin.on('data', (typed) => note({ typed: typed.toString() }));
process.stdin.setRawMode(true);
process.stdout.write('\x1b[?2004h');  // as AI tools do: say when something is pasted
// Only now, as Windows drops the marks around a paste until a program is in raw mode.
note({ args, folder: process.cwd(), agent: process.env.AE_AGENT, pid: process.pid });
"""
AWKWARD = "Fix \"it\", 'please' & don't\n  touch $HOME, 100% or `this` — ok? \\\"end\\"


def main(folder: Path) -> None:
    for name in ("shop", "shop-login", "data"):
        (folder / name).mkdir()
    os.environ["AE_DATA_DIR"] = str(folder / "data")
    use_own_profile(folder)
    (folder / "hears.js").write_text(HEARS, encoding="utf-8")

    from ae import terminals, tools
    from ae.errors import AeError
    from ae.terminals.vscode import _is_running

    code = terminals.get("vscode")
    check("VS Code is found", bool(code.find()))
    check("setup offers the extension", bool(code.setup_question()))
    code.set_up()
    check("the extension is added", code.setup_question() == "")

    def open_agent(name: str) -> tuple[str, Path]:
        heard = folder / f"{name}.jsonl"
        command = ("node", str(folder / "hears.js"), str(heard), AWKWARD)
        launch = tools.Launch(command, folder / "shop-login", {"AE_AGENT": name})
        return code.open(terminals.Opening(name, folder / "shop", launch)), heard

    begun = time.monotonic()
    one, heard = open_agent("shop-one")
    print(f"      a window and an agent in {time.monotonic() - begun:.1f}s")
    two, other = open_agent("shop-two")
    until("both start", lambda: heard.exists() and other.exists())
    first = next(note for note in notes(heard) if "pid" in note)
    check("the command arrives whole", first["args"] == [AWKWARD], first["args"])
    check("in its folder", os.path.samefile(first["folder"], folder / "shop-login"))
    check("knowing who it is", first["agent"] == "shop-one")

    for text in ("hello", AWKWARD, "long " * 799 + "end"):
        before = typed(heard)
        send(code, one, text)
        wanted = f"\x1b[200~{text}\x1b[201~\r".replace("\n", "\r")
        got = until(f"a message of {len(text)} arrives", lambda: typed(heard)[len(before) :] == wanted)
        if not got:
            print("     ", repr(typed(heard)[len(before) :])[:500])
    check("and only where it was sent", typed(other) == "")

    code.focus(one)
    check("going to it works", code.is_open(one))
    code.close(one)
    check("closing ends the program", not _is_running(first["pid"]) and not code.is_open(one))
    check("and leaves the other", code.is_open(two))
    try:
        code.send(one, "hello")
        check("a closed agent can't be messaged", False)
    except AeError:
        check("a closed agent can't be messaged", True)
    shutil.rmtree(folder / "shop-login") if sys.platform != "win32" else None
    code.close(two)


def use_own_profile(folder: Path) -> None:
    from ae.terminals import vscode

    real = vscode._program() or sys.exit("VS Code isn't installed.")
    profile = folder / "profile"
    (profile / "User").mkdir(parents=True)
    settings = {
        "security.workspace.trust.enabled": False,  # nobody is there to answer
        "telemetry.telemetryLevel": "off",
        "update.mode": "none",
        "workbench.startupEditor": "none",
    }
    (profile / "User" / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
    own = f'--user-data-dir "{profile}" --extensions-dir "{folder / "extensions"}"'
    programs = folder / "programs"
    programs.mkdir()
    if sys.platform == "win32":
        (programs / "code.cmd").write_text(f'@call "{real}" {own} %*\n', encoding="utf-8")
    else:
        script = programs / "code"
        script.write_text(f'#!/bin/sh\nexec "{real}" {own} "$@"\n', encoding="utf-8")
        script.chmod(0o755)
    os.environ["PATH"] = f"{programs}{os.pathsep}{os.environ['PATH']}"


def send(code, window: str, text: str) -> None:
    """The window is in front, so it may say that its owner is using it."""
    from ae.errors import AeError

    end = time.monotonic() + 100
    while True:
        try:
            return code.send(window, text)
        except AeError as error:
            if "owner is using" not in str(error) or time.monotonic() > end:
                raise
            time.sleep(1)


def notes(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def typed(path: Path) -> str:
    return "".join(note.get("typed", "") for note in notes(path))


def until(what: str, so, seconds: float = 10) -> bool:
    end = time.monotonic() + seconds
    while not so() and time.monotonic() < end:
        time.sleep(0.05)
    check(what, so())
    return so()


def check(what: str, so: bool, but: object = "") -> None:
    print("ok   " if so else "WRONG", what, "" if so else but, flush=True)
    wrong.extend([] if so else [what])


wrong: list[str] = []

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        main(Path(place).resolve())
    sys.exit(f"{len(wrong)} wrong" if wrong else 0)
