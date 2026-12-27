"""Tries whether ae can run Claude Code and Codex by itself on this laptop, without a terminal.

It has a short conversation with each one that's installed and signed in, which takes about a
minute and a little of your allowance. The other is "not tried". What it prints has no names,
folders, addresses or keys in it, so you can pass it on.

On a Mac or Windows, in this folder:

    uv run --no-project python scripts/try_sessions.py

If programs may only run from one folder, use the Python of the ae that's installed there:

    & "D:\\Approved\\ae\\tools\\agentic-workflows\\Scripts\\python.exe" scripts\\try_sessions.py

What it needs goes in a new folder in there, or in a temporary one, and the agents work in a
temporary folder too. Both are removed. The ae that's installed stays as it is, and so do your
settings. What stays: uv's downloads, and the conversations in the tools' own history.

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
    try:
        if options.here:
            return try_them([options.only] if options.only else ["claude", "codex"], options.model)
        return set_up(options)
    except Exception as error:  # Python would name this laptop's folders
        print(f"FAIL  {type(error).__name__}: {plain(str(error), options.folder)}")
        return 1


# Getting ready


def set_up(options) -> int:
    told = remembered()
    folder = options.folder = options.folder or told.get("folder")
    uv = options.uv or told.get("uv") or find_uv(folder)
    if not uv:
        print("There's no uv here. Say where it is with --uv.")
        return 1
    own = Path(tempfile.mkdtemp(prefix="ae-try-", dir=folder or None))
    env = dict(os.environ)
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
            done = subprocess.run(
                [str(uv), *step], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            if done.returncode:
                said = plain(done.stdout.decode("utf-8", errors="replace"), folder, most=2000)
                print(f"FAIL  uv couldn't get it ready. It said: {said}")
                print("      If it found no Python, use --python to give one, 3.10 or newer.")
                return 1
        rest = ["--here", "--model", options.model, *(["--only", options.only] if options.only else [])]
        return subprocess.run([str(ours), str(Path(__file__).resolve()), *rest], env=env).returncode
    finally:
        shutil.rmtree(own, ignore_errors=True)
        if own.exists():
            print(f"      {own.name} couldn't be removed. You can delete it.")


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
    results = {}
    if "claude" in names:
        try:
            import claude_agent_sdk  # noqa: F401

            print("ok    loads what ae needs for Claude Code")
        except Exception as error:  # a laptop can refuse its compiled parts. Codex doesn't need them
            print(f"FAIL  loads what ae needs for Claude Code. {plain(str(error))}")
            results["claude"] = FAILED
    for name in names:
        if name in results:
            continue
        tool = sessions.get(name)
        there = tool.find()
        print(f"\n{tool.label} {there.version if there else ''}".rstrip())
        if there:
            results[name] = Try(tool, model if name == "claude" else sessions.AUTO).all()
        else:
            results[name] = f"{NOT_TRIED}. It isn't installed, or isn't on the PATH"
    print()
    for name in names:
        print(f"{sessions.get(name).label}: {results[name]}")
    if FAILED in results.values():
        print("Not everything worked. Please pass all of this on.")
    elif PASSED not in results.values():
        print("There was nothing to try.")
    elif len(set(results.values())) > 1:
        print("Only a part was tried.")
    else:
        print("Everything worked.")
    return 1 if FAILED in results.values() else 0


PASSED, FAILED, NOT_TRIED = "passed", "FAILED", "not tried"


class Failed(Exception):
    pass


class NotSignedIn(Exception):
    """Which its first answer can be the first to say."""


class Try:
    """One tool, in a temporary folder."""

    def __init__(self, tool, model) -> None:
        self.tool, self.model = tool, model
        self.fine = True

    def all(self) -> str:
        """How it went, in a few words."""
        from ae.errors import AeError
        from ae.sessions import SignedOut

        folder = Path(tempfile.mkdtemp(prefix="ae-try-"))
        try:
            self.steps(folder.resolve())
        except (SignedOut, NotSignedIn):
            if self.fine:
                return f"{NOT_TRIED}. It isn't signed in. Sign in to it in a terminal, then run this again"
        except (AeError, Failed) as error:
            self.say(False, str(error))
        except Exception as error:  # say what it is, without the lines that name this laptop's folders
            self.say(False, f"{type(error).__name__}: {error}")
        finally:
            self.session and self.session.stop()
            shutil.rmtree(folder, ignore_errors=True)
        return PASSED if self.fine else FAILED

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
                if event.how == "signed out":
                    raise NotSignedIn
                if event.how in ("failed", "limit"):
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


def plain(text: str, folder=None, most=600) -> str:
    """Without what says whose laptop this is, or who they work for."""
    # A server can be named again without the rest of its address.
    servers = set(re.findall(r"[a-z][a-z0-9+.-]*://(?:[^\s/@]*@)?([^\s/:?#'\"`)>,]+)", text, flags=re.I))
    text = re.sub(r"[a-z][a-z0-9+.-]*://[^\s'\"`)>,]+", "(an address)", text, flags=re.I)
    for server in servers:
        text = re.sub(re.escape(server), "(a server)", text, flags=re.I)
    home = Path.home()
    places = [(home, "~"), (REPO, "(this folder)"), (sys.prefix, "(its Python)"), (folder, "(the folder)")]
    for place, name in sorted(places, key=lambda one: -len(str(one[0] or ""))):
        if not place:
            continue
        for written in {str(place), Path(place).as_posix(), str(place).replace("\\", "\\\\")}:
            text = re.sub(re.escape(written), lambda _: name, text, flags=re.I)
    # Other people's folders, and Windows' short names, such as ROBIN~1.EXA.
    text = re.sub(r"(?:[a-z]:)?([/\\]+)users[/\\]+[^/\\\s'\":]+", "~", text, flags=re.I)
    text = re.sub(r"[^/\\\s'\":]{1,8}~\d+(\.[^/\\\s'\":]{1,3})?(?![^/\\\s'\":])", "(a folder)", text)
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "(an address)", text)
    # Keys, and the numbers of accounts and conversations.
    text = re.sub(r"\b(?:sk|pk|gh[a-z]|github_pat|xox[a-z])[-_][\w-]{6,}", "(a key)", text)
    text = re.sub(r"\b(?=[\w-]*\d)[\w-]{20,}", "(a key)", text)
    own = {home.name, *(os.environ.get(name, "") for name in ("USERNAME", "USERDOMAIN", "COMPUTERNAME"))}
    for name in own - {""}:
        text = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", "(you)", text, flags=re.I)
    return " ".join(text.split())[:most]


if __name__ == "__main__":
    sys.exit(main())
