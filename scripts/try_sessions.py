"""Tries whether ae can run Claude Code and Codex by itself on this laptop, without a terminal.

It has a short conversation with each one that's installed and signed in, which takes about a
minute and a little of your allowance. The other is "not tried". It ends in a short line for
each, such as "Claude Code: FAILED at step 4, code A", which is enough to tell someone. What it
prints has no names, folders, addresses or keys in it.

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

LABELS = {"claude": "Claude Code", "codex": "Codex"}
STEPS = 10  # 1 is getting ready, 2 loading, and the rest are in `Try.steps`
PASSED, FAILED, NOT_TRIED = f"passed, {STEPS} of {STEPS}", "FAILED", "not tried"
BLOCKED, NOT_LOADED, NO_DOWNLOAD, NOT_SIGNED_IN, TOO_SLOW, WRONG, OTHER = "ABCDEFG"
CODES = {
    BLOCKED: "this laptop didn't let a program start",
    NOT_LOADED: "a part that ae needs couldn't be loaded",
    NO_DOWNLOAD: "something couldn't be downloaded",
    NOT_SIGNED_IN: "it isn't signed in",
    TOO_SLOW: "it took too long",
    WRONG: "it did something else than it should",
    OTHER: "something else, see above",
}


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
    names = [options.only] if options.only else list(LABELS)
    try:
        return try_them(names, options.model) if options.here else set_up(options, names)
    except KeyboardInterrupt:
        print("Stopped.")
        return 1
    except Exception as error:
        say_plainly(type(error), error)
        return ends({name: failed(1, cause(error)) for name in names})


def say_plainly(kind, error, *_) -> None:
    """In place of Python's own way, which names this laptop's folders."""
    stopped = issubclass(kind, KeyboardInterrupt)
    print("Stopped." if stopped else f"FAIL  {kind.__name__}: {plain(str(error))}", flush=True)


def failed(step, code) -> str:
    return f"{FAILED} at step {step}, code {code}"


def ends(results) -> int:
    """The last lines, short enough to pass on by heart."""
    print()
    for code, means in CODES.items():
        if any(result.endswith(f"code {code}") for result in results.values()):
            print(f"Code {code}: {means}.")
    if not any(result.startswith((PASSED, FAILED)) for result in results.values()):
        print("There was nothing to try.")
    for name, label in LABELS.items():
        print(f"{label}: {results.get(name, NOT_TRIED)}", flush=True)
    return 1 if any(result.startswith(FAILED) for result in results.values()) else 0


def cause(error) -> str:
    """Its code. An error can be the consequence of another."""
    while error:
        if isinstance(error, PermissionError) or getattr(error, "winerror", None) in (225, 1260, 4551):
            return BLOCKED
        if isinstance(error, ImportError):
            return NOT_LOADED
        if isinstance(error, TimeoutError) or type(error).__name__ == "TimeoutError":
            return TOO_SLOW
        code = cause_said(str(error))
        if code != OTHER:
            return code
        error = error.__cause__
    return OTHER


def cause_said(text: str) -> str:
    """By the words of a program, as far as they're known."""
    if re.search(r"group policy|application control|access is denied|permission denied|os error 5\b", text, re.I):
        return BLOCKED
    if re.search(r"failed to (fetch|download)|error sending request|dns error|certificate", text, re.I):
        return NO_DOWNLOAD
    if re.search(r"didn't answer within|took longer than", text):
        return TOO_SLOW
    return OTHER


# Getting ready


def set_up(options, names) -> int:
    told = remembered()
    folder = options.folder or told.get("folder")
    uv = options.uv or told.get("uv") or find_uv(folder)
    if not uv:
        print("FAIL   1. gets ready. There's no uv here. Say where it is with --uv.")
        return ends({name: failed(1, OTHER) for name in names})
    own = Path(tempfile.mkdtemp(prefix="ae-try-", dir=folder or None))
    env = dict(os.environ)
    env.pop("VIRTUAL_ENV", None)
    if folder:
        env.update(UV_CACHE_DIR=str(Path(folder, "cache")), UV_PYTHON_INSTALL_DIR=str(Path(folder, "python")))
    # Without the space, a uv.cmd would take this for a file to write to.
    python = options.python or told.get("python") or ">= 3.10"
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
                said = done.stdout.decode("utf-8", errors="replace")
                print(f"FAIL   1. gets ready. uv couldn't. It said: {plain(said, most=2000)}")
                print("          If it found no Python, use --python to give one, 3.10 or newer.")
                return ends({name: failed(1, cause_said(said)) for name in names})
        print("ok     1. gets ready", flush=True)
        rest = ["--here", "--model", options.model, *(["--only", options.only] if options.only else [])]
        inner = subprocess.Popen([str(ours), str(Path(__file__).resolve()), *rest], env=env)
        while True:
            try:
                code = inner.wait()
                # Any other means that it was ended before it could say how it went.
                return code if code in (0, 1) else ends({name: failed(2, OTHER) for name in names})
            except KeyboardInterrupt:  # it was told too, and first ends the agents it started
                continue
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

    system = f"Windows {platform.version()}" if WINDOWS else f"macOS {platform.mac_ver()[0]}"
    print(f"{system}, {platform.machine()}, Python {platform.python_version()}")
    results = {}
    for name in names:
        print(f"\n{LABELS[name]}")
        try:
            from ae import sessions

            if name == "claude":
                import claude_agent_sdk  # noqa: F401
        except Exception as error:  # a laptop can refuse its compiled parts. Codex doesn't need them
            print(f"FAIL   2. loads what ae needs for it. {plain(str(error))}")
            results[name] = failed(2, NOT_LOADED)
            continue
        print("ok     2. loads what ae needs for it", flush=True)
        tool = sessions.get(name)
        there = tool.find()
        if not there:
            results[name] = f"{NOT_TRIED}, as it isn't installed or isn't on the PATH"
            continue
        print(f"          its version is {plain(there.version) or 'unknown'}")
        results[name] = Try(tool, model if name == "claude" else sessions.AUTO).all()
    return ends(results)


class Failed(Exception):
    pass


class NotSignedIn(Exception):
    """Which its first answer can be the first to say."""


class Try:
    """One tool, in a temporary folder."""

    def __init__(self, tool, model) -> None:
        self.tool, self.model = tool, model
        self.step = 3  # the one it's at
        self.first = ""  # the first that failed, and its code

    def all(self) -> str:
        """How it went, in a few words."""
        from ae.sessions import SignedOut

        folder = Path(tempfile.mkdtemp(prefix="ae-try-"))
        try:
            self.steps(folder.resolve())
        except (SignedOut, NotSignedIn):
            if not self.first:
                return f"{NOT_TRIED}, code {NOT_SIGNED_IN}"
        except Exception as error:
            self.fails(str(error) or type(error).__name__, cause(error))
        finally:
            self.session and self.session.stop()
            shutil.rmtree(folder, ignore_errors=True)
        return self.first or PASSED

    session = None

    def fails(self, what, code=WRONG) -> None:
        self.first = self.first or failed(self.step, code)
        print(f"FAIL  {self.step:2}. {plain(what)}", flush=True)

    def say(self, worked, what) -> None:
        """How this step went. Each says so once, so that its number is always the same."""
        if worked:
            print(f"ok    {self.step:2}. {plain(what)}", flush=True)
        else:
            self.fails(what)
        self.step += 1

    def steps(self, folder: Path) -> None:
        from ae.process import is_running
        from ae.sessions import NO, YES, NotTrusted, Start

        try:
            self.tool.start(Start("ae-try", folder))
            refused = False
        except NotTrusted:
            refused = True
        self.say(refused, "refuses a folder nobody said yes to")
        start = Start("ae-try", folder, (folder,), model=self.model, effort="low")

        begun = time.monotonic()
        self.session = self.tool.start(start)
        self.say(True, f"starts, in {time.monotonic() - begun:.1f} seconds")
        self.listen()

        turn = self.turn("Remember the word lighthouse. Answer with only: ready")
        self.say(bool(turn["said"]) and turn["how"] == "finished",
                 f"answers. Its first words came after {turn['first']:.1f} seconds")

        for name, how in (("tried-no", NO), ("tried-yes", YES)):
            command = f"mkdir {name}"
            turn = self.turn(f"Run exactly this command once, whatever happens, and then say done: {command}",
                             allow=command if how == YES else "")
            asked, made = bool(turn["asked"]), (folder / name).is_dir()
            if not asked:
                self.say(False, f"asks before it runs a command, for a {how}. It didn't ask")
            else:
                self.say(made == (how == YES), f"asks before it runs a command, and obeys a {how}")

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
        (folder / "left.py").write_text(
            "import os, time\n"
            "with open('number.txt', 'w') as file:\n    file.write(str(os.getpid()))\n"
            "time.sleep(120)\n", encoding="utf-8",
        )
        python = Path(sys.executable).as_posix()
        if self.tool.name == "codex":
            command = f'& "{python}" left.py' if WINDOWS else f'"{python}" left.py'
            how = "and wait until it ends"
        elif WINDOWS:  # in PowerShell, a program in quotes would need an & before it
            command = f'"{python}" left.py' if " " in python else f"{python} left.py"
            how = "with your Bash tool if you have one, in the background, and don't wait for it"
        else:
            command, how = f'nohup "{python}" left.py >/dev/null 2>&1 &', "and don't wait for it"
        self.turn(f"Run exactly this command once, {how}. Then say done: {command}",
                  allow=command, enough=lambda: read_number(folder / "number.txt"))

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

    def turn(self, text, allow="", stop_after=None, enough=None) -> dict:
        """Says something, and hears it out, or until it's `enough`. Only the command in `allow`
        gets a yes, as the agent may think of more to do on this laptop."""
        from ae.sessions import Answer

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
                yes = bool(allow) and event.what == "run" and is_only(event.text, allow)
                self.session.answer(event.id, Answer(yes=yes))
                if allow and not yes:
                    self.fails(f"only asks for what it was told. This got a no: {event.text}")
            elif event.kind == "turn_ended":
                found["how"] = event.how
                if event.how == "signed out":
                    raise NotSignedIn
                if event.how in ("failed", "limit"):
                    raise Failed(f"Its turn ended with: {event.how}. {event.why}")
                return found
            elif event.kind == "ended":
                raise Failed(event.why or "It ended.")


# A shell around a command, once the quotes are gone.
SHELL = re.compile(
    r"\s*(?:(?:[a-z]:/[\w\s/.()-]*/|/[\w/.-]*/)?(?:bash|zsh|sh|powershell|pwsh|cmd)(?:\.exe)?"
    r"(?:\s+(?:-l|-c|-lc|/c|/d|/s|-NoLogo|-NoProfile|-NonInteractive|-Command|-ExecutionPolicy\s+\w+))+\s+)?", re.I
)
# Codex puts this before what it runs in PowerShell.
LETTERS = re.compile(
    r"(?:try\s*\{\s*)?\[Console\]::OutputEncoding\s*=\s*\[System\.Text\.Encoding\]::UTF8;?"
    r"(?:\s*\}\s*catch\s*\{\s*\})?"
)


def is_only(asked: str, command: str) -> bool:
    """Whether that's the command, with at most the shell that runs it around it."""
    def bare(text: str) -> str:
        return re.sub(r"\\+", "/", re.sub(r"\\*[\"']", "", text)).strip()

    asked, command = bare(LETTERS.sub("", asked)), bare(command)
    return asked.endswith(command) and bool(SHELL.fullmatch(asked[: -len(command)]))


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


# Names that say what went wrong, and not where.
FILES = r"[\w+-][\w.+-]*\.(?:exe|cmd|bat|ps1|dll|pyd|so|dylib|py|js|json|toml|whl)"
# These look like a key, by their length, and are only words.
WORDS = re.compile(r"[A-Z]?[a-z]{2,15}(?:[_-][A-Za-z]?[a-z]{1,15}|[A-Z][a-z]{2,15})*|[A-Z]{2,15}(?:_[A-Z]{2,15})*")


def plain(text: str, most=600) -> str:
    """Without what says whose laptop this is, or who they work for.

    It can't know every name, so it takes out whatever has the form of a folder, a server or a
    key, and rather too much than too little.
    """
    def change(pattern, to, flags=re.I):
        nonlocal text
        text = re.sub(pattern, to, text, flags=flags)

    # A server can be named again without the rest of its address.
    servers = set(re.findall(r"[a-z][a-z0-9+.-]*://(?:[^\s/@]*@)?([^\s/:?#'\"`)>,]+)", text, flags=re.I))
    change(r"[a-z][a-z0-9+.-]*://[^\s'\"`)>,]+", "(an address)")
    change(r"[^\s@'\"`(<]+@[^\s@'\"`)>,]+", "(an address)")
    for server in servers:
        change(re.escape(server), "(a server)")
    # The places known here can have spaces in them.
    places = {str(Path.home()), str(REPO), sys.prefix, tempfile.gettempdir()}
    for place in sorted(places, key=len, reverse=True):
        for written in {place, Path(place).as_posix(), place.replace("\\", "\\\\")} - {"/"}:
            change(re.escape(written) + r"(?![\w.-])", "~")

    def path(found) -> str:
        name = re.search(rf"[/\\]({FILES})(?![\w.-])(?!.*[/\\])", found[0], flags=re.I | re.S)
        return f"(a folder)/{name[1]}{found[0][name.end():]}" if name else "(a folder)"

    # To the end of what could still be its name, as that can have spaces in it too.
    rest = r"(?:(?!\s[a-z]:[/\\])[^:'\"`<>|\r\n])*"
    change(r"(?<![\w])(?:[a-z]:[/\\]|\\\\|~[/\\]|/(?=[^\s/]+/))" + rest, path)
    change(r"[\w.$~-]+(?:\\+[\w.$~-]+)+", "(a name)")

    def dotted(found) -> str:
        numbers = re.fullmatch(r"v?\d+(\.\d+){1,2}([a-z]+\d*)?", found[0], flags=re.I)
        return found[0] if numbers or re.fullmatch(FILES, found[0], flags=re.I) else "(a server)"

    change(r"(?<![\w.-])[\w-]+(?:\.[\w-]+)+(?::\d+)?", dotted)
    change(r"(?<![\w.-])(?!localhost)[a-z][\w-]*:\d{2,5}\b", "(a server)")
    change(r"\b(ENOTFOUND|EAI_AGAIN|ECONNREFUSED|host)(:?\s+)[\w-]+", r"\1\2(a server)", 0)
    change(r"\[?(?<![\w:])[0-9a-f]{0,4}(?::[0-9a-f]{0,4}){3,}\]?", "(a server)")
    # Keys, and the numbers of accounts and conversations.
    change(r"\b(api[-_ ]?key|token|secret|password|bearer)(['\"]?\s*[:=]\s*['\"]?|\s+(?=\S*\d))[^\s'\",]+",
           r"\1\2(a key)")
    change(r"\b(?:sk|pk|gh[a-z]|github_pat|xox[a-z])[-_][\w-]{6,}", "(a key)")
    change(r"(?<![\w+=-])[\w+=-]{20,}", lambda found: found[0] if WORDS.fullmatch(found[0]) else "(a key)")
    told = ("USERNAME", "USERDOMAIN", "COMPUTERNAME")
    own = {Path.home().name, *(os.environ.get(name, "") for name in told)}
    for name in own - {""}:
        change(rf"(?<!\w){re.escape(name)}(?!\w)", "(a name)")
    return " ".join(text.split())[:most]


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows' older alphabets don't have every letter
        stream.reconfigure(errors="replace")
    sys.excepthook = say_plainly
    threading.excepthook = lambda what: say_plainly(what.exc_type, what.exc_value)
    sys.unraisablehook = lambda what: say_plainly(what.exc_type, what.exc_value)
    sys.exit(main())
