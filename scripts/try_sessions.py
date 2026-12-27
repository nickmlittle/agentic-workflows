"""Tries whether ae can run Claude Code and Codex by itself on this laptop, without a terminal.

It needs Claude Code or Codex, signed in. It has a short conversation with each, which takes
about a minute and a little of your allowance. What it prints has nothing personal in it.

On a Mac or Windows, in this folder:

    uv run --no-project python scripts/try_sessions.py

If programs may only run from one folder, use the Python of the ae that's installed there:

    & "D:\\Approved\\ae\\tools\\agentic-workflows\\Scripts\\python.exe" scripts\\try_sessions.py

What it needs goes in `try-sessions` in that folder, or in a temporary folder that's removed.
The ae that's installed stays as it is, and so do your settings.

    --only claude    Tries one of them. codex is the other
    --folder DIR     Where programs may run, if it isn't the folder ae was installed with
    --uv FILE        This uv, and --python FILE this Python, 3.10 or newer
    --model NAME     For Claude Code, instead of its smallest
"""

# This part runs on whatever Python there is. `--here` is the rest, once ae is there.
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WINDOWS = sys.platform == "win32"
TURN = 90  # seconds, before it gives up on one


def main() -> int:
    asked = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS
    )
    asked.add_argument("--only", choices=("claude", "codex"))
    asked.add_argument("--folder")
    asked.add_argument("--uv")
    asked.add_argument("--python")
    asked.add_argument("--model", default="haiku")
    asked.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    options = asked.parse_args()
    if options.here:
        return try_them([options.only] if options.only else ["claude", "codex"], options.model)
    return set_up(options)


# Getting ready


def set_up(options) -> int:
    told = remembered()
    folder = options.folder or told.get("folder")
    uv = options.uv or told.get("uv") or find_uv(folder)
    if not uv:
        print("There's no uv here. Say where it is with --uv.")
        return 1
    own = Path(folder, "try-sessions") if folder else Path(tempfile.mkdtemp(prefix="ae-try-"))
    env = {**os.environ, "UV_NO_CONFIG": "1"}
    env.pop("VIRTUAL_ENV", None)
    if folder:
        env.update(UV_CACHE_DIR=str(Path(folder, "cache")), UV_PYTHON_INSTALL_DIR=str(Path(folder, "python")))
    python = options.python or told.get("python") or ">=3.10"
    ours = own / "python" / ("Scripts/python.exe" if WINDOWS else "bin/python")
    print("Getting ready. This takes a minute the first time.", flush=True)
    try:
        for step in (
            ["venv", "--quiet", "--clear", "--python", python, str(own / "python")],
            ["pip", "install", "--quiet", "--python", str(ours), "--no-binary", "claude-agent-sdk",
             "--reinstall-package", "agentic-workflows", str(REPO)],
        ):
            if subprocess.run([str(uv), *step], env=env).returncode:
                print("FAIL  uv couldn't get it ready. What it said is above.")
                print("      If it found no Python, use --python to give one, 3.10 or newer.")
                return 1
        rest = ["--here", "--model", options.model, *(["--only", options.only] if options.only else [])]
        return subprocess.run([str(ours), str(Path(__file__).resolve()), *rest], env=env).returncode
    finally:
        if not folder:
            shutil.rmtree(own, ignore_errors=True)


def remembered() -> dict:
    """What the installer was told."""
    settings = Path(os.environ.get("AE_CONFIG_DIR") or "~/.config/ae").expanduser()
    try:
        lines = (settings / "install.txt").read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return {}
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


def find_uv(folder):
    name = "uv.exe" if WINDOWS else "uv"
    places = [Path(folder, "uv", name)] if folder else []
    for place in (*places, Path.home() / ".local" / "bin" / name):
        if place.is_file():
            return place
    return shutil.which("uv")


# Trying them


def try_them(names, model) -> int:
    import platform

    from ae import sessions

    system = f"Windows {platform.version()}" if WINDOWS else f"macOS {platform.mac_ver()[0]}"
    print(f"\n{system}, {platform.machine()}, Python {platform.python_version()}")
    try:
        import claude_agent_sdk  # noqa: F401
    except Exception as error:  # a laptop can refuse its compiled parts
        print(f"FAIL  loads what ae needs for Claude Code. {plain(str(error))}")
        return 1
    print("ok    loads what ae needs for Claude Code")
    found = failed = 0
    for name in names:
        tool = sessions.get(name)
        there = tool.find()
        print(f"\n{tool.label} {there.version if there else ''}".rstrip())
        if not there:
            print("      isn't on this laptop, so it wasn't tried")
            continue
        found += 1
        failed += not Try(tool, model if name == "claude" else sessions.AUTO).all()
    if not found:
        print("\nThere was nothing to try.")
    elif failed:
        print("\nNot everything worked. Please pass all of this on.")
    else:
        print("\nEverything worked.")
    return 1 if failed else 0


class Failed(Exception):
    pass


class Try:
    """One tool, in a temporary folder."""

    def __init__(self, tool, model) -> None:
        self.tool, self.model = tool, model
        self.fine = True

    def all(self) -> bool:
        from ae.errors import AeError
        from ae.sessions import SignedOut

        folder = Path(tempfile.mkdtemp(prefix="ae-try-"))
        try:
            self.steps(folder.resolve())
        except SignedOut as error:
            self.say(False, f"{error} {error.next_step}")
        except (AeError, Failed) as error:
            self.say(False, str(error))
        except Exception as error:  # say what it is, without the lines that name this laptop's folders
            self.say(False, f"{type(error).__name__}: {error}")
        finally:
            self.session and self.session.stop()
            shutil.rmtree(folder, ignore_errors=True)
        return self.fine

    session = None

    def say(self, worked, what) -> None:
        self.fine = self.fine and worked
        print(f"{'ok  ' if worked else 'FAIL'}  {plain(what)}", flush=True)

    def steps(self, folder: Path) -> None:
        from ae.process import is_running
        from ae.sessions import NO, YES, Answer, NotTrusted, Start

        try:
            self.tool.start(Start("ae-try", folder))
            self.say(False, "a folder nobody said yes to is refused")
        except NotTrusted:
            self.say(True, "a folder nobody said yes to is refused")
        start = Start("ae-try", folder, (folder,), model=self.model, effort="low")

        begun = time.monotonic()
        self.session = self.tool.start(start)
        self.say(True, f"starts, in {time.monotonic() - begun:.1f} seconds")
        self.listen()

        turn = self.turn("Remember the word lighthouse. Answer with only: ready")
        self.say(bool(turn["said"]) and turn["how"] == "finished",
                 f"answers. Its first words came after {turn['first']:.1f} seconds")

        for name, answer, how in (
            ("tried-no", Answer(yes=False), NO), ("tried-yes", Answer(yes=True), YES),
        ):
            turn = self.turn(
                f"Run exactly this command once, whatever happens, and then say done: mkdir {name}", answer
            )
            asked, made = bool(turn["asked"]), (folder / name).is_dir()
            if not asked:
                self.say(False, f"asks before it runs a command, for a {how}. It didn't ask")
            else:
                self.say(made == answer.yes, f"asks before it runs a command, and obeys a {how}")

        turn = self.turn("Without any tools, count from 1 to 400 in words, one on each line.", stop_after=1)
        self.say(turn["how"] == "interrupted", f"stops in the middle of an answer ({turn['how']})")

        self.leave_one(folder)
        number = until(lambda: read_number(folder / "number.txt"), 5)
        begun = time.monotonic()
        id = self.session.id
        self.session.stop()
        took = time.monotonic() - begun
        if number is None:
            self.say(False, "stops what it left running. It didn't leave anything, so this wasn't tried")
        else:
            gone = until(lambda: not is_running(number), 3)
            self.say(bool(gone), f"stops, with what it left running, in {took:.1f} seconds")

        self.session = self.tool.resume(start, id)
        self.listen()
        turn = self.turn("Which word did I ask you to remember? Answer with only that word.")
        self.say("lighthouse" in " ".join(turn["said"]).lower(), "remembers after it was stopped and resumed")
        self.session.stop()

    def leave_one(self, folder: Path) -> None:
        """Claude Code can leave something running after a turn. Codex ends it itself, so there
        it's still in the turn when it's stopped."""
        from ae.sessions import Answer

        (folder / "left.py").write_text(
            "import os, time\n"
            "with open('number.txt', 'w') as file:\n    file.write(str(os.getpid()))\n"
            "time.sleep(120)\n", encoding="utf-8",
        )
        python = Path(sys.executable).as_posix()
        if self.tool.name == "codex":
            command = f'& "{python}" left.py' if WINDOWS else f'"{python}" left.py'
            how = "and wait until it ends"
        elif WINDOWS:
            command, how = f'"{python}" left.py', "in the background, and don't wait for it"
        else:
            command, how = f'nohup "{python}" left.py >/dev/null 2>&1 &', "and don't wait for it"
        self.turn(f"Run exactly this command once, {how}. Then say done: {command}",
                  Answer(yes=True), enough=lambda: read_number(folder / "number.txt"))

    # Listening, in a thread, so that nothing can wait forever

    def listen(self) -> None:
        self.heard: list = []
        self.new = threading.Condition()
        threading.Thread(target=self.note, args=(self.session, self.heard), daemon=True).start()

    def note(self, session, heard) -> None:
        for event in session.events():
            with self.new:
                heard.append((time.monotonic(), event))
                self.new.notify_all()

    def turn(self, text, answer=None, stop_after=None, enough=None) -> dict:
        """Says something, and hears it out, or until it's `enough`."""
        begun, at = time.monotonic(), len(self.heard)
        found = {"said": [], "asked": 0, "first": 0.0, "how": ""}
        self.session.send(text)
        words = 0
        while True:
            with self.new:
                while not self.new.wait_for(lambda: len(self.heard) > at, 0.2):
                    if enough and enough():
                        return found
                    if time.monotonic() - begun > TURN:
                        raise Failed(f"It took longer than {TURN} seconds, so it was stopped.")
                when, event = self.heard[at]
            at += 1
            if event.kind in ("saying", "said") and not found["first"]:
                found["first"] = when - begun
            if event.kind == "saying":
                words += 1
                if stop_after and words == stop_after:
                    self.session.interrupt()
            elif event.kind == "said":
                found["said"].append(event.text)
            elif event.kind == "asks":
                found["asked"] += 1
                self.session.answer(event.id, answer or no())
            elif event.kind == "turn_ended":
                found["how"] = event.how
                if event.how in ("failed", "limit", "signed out"):
                    raise Failed(f"Its turn ended with: {event.how}. {event.why}")
                return found
            elif event.kind == "ended":
                raise Failed(event.why or "It ended.")


def no():
    from ae.sessions import Answer

    return Answer(yes=False)


def until(true, seconds):
    end = time.monotonic() + seconds
    while True:
        found = true()
        if found or time.monotonic() > end:
            return found or None
        time.sleep(0.05)


def read_number(path: Path):
    try:
        return int(path.read_text())
    except (OSError, ValueError):
        return None


def plain(text: str) -> str:
    """Without what says whose laptop this is."""
    home = Path.home()
    for place in (str(home), home.as_posix(), str(home).replace("\\", "\\\\")):
        text = text.replace(place, "~")
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "(an address)", text)
    text = re.sub(rf"\b{re.escape(home.name)}\b", "(you)", text, flags=re.I) if home.name else text
    return " ".join(text.split())[:600]


if __name__ == "__main__":
    sys.exit(main())
