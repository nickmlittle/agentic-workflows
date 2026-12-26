"""cmux 2.0 or later, through its own `cmux` program.

Each agent has a workspace, in a group for its project. An agent's id is its terminal there,
its process and when that began.
"""

from __future__ import annotations

import base64
import json
import os
import re
import shlex
import shutil
import signal
import time
import uuid
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

from ae import agents, files, process
from ae.errors import AeError
from ae.modules import Found, TooOld
from ae.settings import data_dir
from ae.terminals import TYPES_WITHIN, NotEntered, Opening, Terminal
from ae.terminals.input_box import half_typed, no_pictures
from ae.tools import Launch

OLDEST = 2  # the first version with these commands
USUAL_PLACES = tuple(
    f"{folder}/{app}.app/Contents/Resources/bin/cmux"
    for app in ("cmux", "cmux RC")
    for folder in ("/Applications", "~/Applications")
)
ANSWERS_WITHIN = 5  # seconds
OPENS_WITHIN = 25  # for all of opening an agent. Less than the core allows.
ENDS_WITHIN = 6  # for an AI tool to end after its terminal has closed
STARTS_WITHIN = 20  # for cmux itself
PATIENCE = 10  # for another `ae` to finish with the groups
LOOK_EVERY = 0.05
SCRIPT, PID = "start.sh", "pid"  # in a folder for each opening
PASTE_BEGINS, PASTE_ENDS = "\x1b[200~", "\x1b[201~"
LAST = 9999  # a place in a group. cmux takes one that's too high as the last.

# Its folders of stand-ins for AI tools, which tell cmux what they're doing. The agent gets the
# one of its own terminal, so the one of whoever runs `ae` is left out.
STAND_INS = re.compile(r"/cmux-tui/builds/[^/]+/shims/|/cmux-cli-shims/")


class Gone(AeError):
    """What was asked about isn't in cmux any more."""


class NotRunning(AeError):
    """There was nothing to connect to, so nothing was done."""


class Unknown(AeError):
    """It was asked, but its answer didn't come. It may have done it."""


@dataclass(frozen=True)
class Agent:
    terminal: str
    pid: int
    began: str

    @property
    def is_running(self) -> bool:
        if not process.is_running(self.pid):
            return False
        # The system gives a number that's free again to another program. If it can't be
        # told, it's the agent: taking it for ended could lose its work.
        began = process.began(self.pid)
        return not (began and self.began) or began == self.began


class Cmux(Terminal):
    name = "cmux"
    label = "cmux"
    how_to_install = "See https://cmux.com"
    runs_on = ("darwin",)

    def find(self) -> Found | None:
        found = _best()
        if found and _is_too_old(found):
            raise _too_old(found)
        return found

    def get_ready(self) -> None:
        try:
            _ask("workspace", "list")
        except NotRunning:
            if "CMUX_TUI_TERMINAL_ID" in os.environ:  # it is running, and something else is wrong
                raise
            _start_cmux()

    def open(self, opening: Opening) -> str:
        end = time.monotonic() + OPENS_WITHIN
        if shutil.which(opening.launch.command[0]) is None:
            raise AeError(f"{opening.launch.command[0]} isn't installed, or isn't on the PATH.")
        start = _write_start(opening.launch)
        workspace = terminal = ""
        try:
            # Empty at first, or it would stay after the agent has ended.
            made = _ask("workspace", "create", "--name", opening.agent, "--empty", end=end)
            workspace = made["value"]["workspace_id"]
            _put_in_group(opening, workspace, end)
            run = ("run", "--on-exit", "close", "--", *_start_command(start / SCRIPT))
            made = _ask("workspace", workspace, *run, end=end)
            terminal = made["value"]["terminal_id"]
            while not (start / PID).exists():
                if time.monotonic() > end:
                    raise AeError(
                        f"cmux didn't start {opening.launch.command[0]}.",
                        "Try again. If it keeps happening, see whether your shell's settings, "
                        "such as .zshrc, ask something or start another shell.",
                    )
                time.sleep(LOOK_EVERY)
            pid = int(files.read(start / PID))
            window = f"{terminal}/{pid}/{process.began(pid)}"
        except BaseException:
            _call_off(start, workspace, terminal)
            raise
        shutil.rmtree(start, ignore_errors=True)
        return window

    def send(self, window: str, text: str) -> None:
        end = time.monotonic() + TYPES_WITHIN * 0.95
        agent = _parts(window)
        if not agent.is_running:
            raise Gone("That agent isn't open.")
        # cmux types over whatever is there, so look first. As late as possible: what the owner
        # begins to type after this would get the message added to it.
        now = _ask("terminal", agent.terminal, "show", end=end)
        if not now.get("tab_id"):
            raise _its_tab_was_closed()
        if _is_asking(now):
            raise AeError("It's asking the owner something.")
        shown = _ask("terminal", agent.terminal, "state", "read", end=end)
        typed = half_typed(base64.b64decode(shown["state_base64"]).decode("utf-8", "replace"))
        if typed is None:
            raise AeError("Its input box can't be seen, so it may be asking something.")
        if typed:
            raise AeError("The owner has half-typed something there.")
        # As a paste, so that a new line in it isn't taken as Enter. With the real Enter in the
        # same write, so that nothing can be typed in between. The space before that closes the
        # tool's list of emoji or files, which would take the Enter after a word like `:80`. It
        # also keeps a \ at the end from making the Enter a new line.
        text = no_pictures(text.replace(PASTE_ENDS, ""))
        keys = f"{PASTE_BEGINS}{text} {PASTE_ENDS}\r".encode()
        write = ("write", "--bytes-base64", base64.b64encode(keys).decode())
        try:
            _ask("terminal", agent.terminal, *write, end=end)
        except Unknown as error:
            raise NotEntered(str(error), error.next_step) from error

    def focus(self, window: str) -> None:
        agent = _parts(window)
        if not agent.is_running:
            raise Gone("That agent isn't open.")
        workspace, tab = _find(agent.terminal)
        _ask("workspace", workspace, "focus")
        _ask("tab", tab, "focus")  # the owner may have others beside it
        _show_app()

    def close(self, window: str) -> None:
        agent = _parts(window)
        if self.is_open(window):
            # Its workspace goes too, unless the owner has added something there. Closing only
            # the workspace would leave the agent running for a while.
            with suppress(Gone):
                _ask("terminal", agent.terminal, "close")
            # The folder it works in may be about to go too.
            end = time.monotonic() + ENDS_WITHIN
            while agent.is_running:
                if time.monotonic() > end:
                    raise AeError(
                        f"The agent is still running, as process {agent.pid}.",
                        "Close its workspace in cmux if it's still there, and try again.",
                    )
                time.sleep(LOOK_EVERY)
        with suppress(AeError):
            _remove_empty_groups()

    def is_open(self, window: str) -> bool:
        agent = _parts(window)
        if not agent.is_running:
            return False  # its terminal closes as soon as it ends
        if agent.began:
            return True
        # Another program may have its number by now, so go by cmux.
        try:
            return bool(_ask("terminal", agent.terminal, "show")["running"])
        except Gone:
            return False

    def on_a_phone(self, agent: str) -> str:
        return f"The Mac shows {agent}. On a phone, tap Workspaces, then that name."


def _is_asking(terminal: dict[str, Any]) -> bool:
    """Whether the AI tool itself has told cmux so. Not every tool does."""
    said = (terminal.get("extra") or {}).get("program_status") or []
    return any(one.get("state") == "blocked" for one in said)


def _find(terminal: str) -> tuple[str, str]:
    """Its workspace and tab now, as the owner may have moved it."""
    for workspace in _ask("workspace", "list", "--tree"):
        for pane in workspace["panes"]:
            for tab in pane["tabs"]:
                if tab["content_id"] == terminal:
                    return workspace["id"], tab["id"]
    raise _its_tab_was_closed()


def _its_tab_was_closed() -> Gone:
    """cmux gives the owner half a minute to reopen it, and only then ends what runs in it."""
    return Gone(
        "Its tab was closed in cmux, which ends the agent soon.",
        "Reopen it in cmux, or close it with `ae close` and open it again. "
        "It goes on where it was.",
    )


# Groups


@contextmanager
def _groups() -> Iterator[dict[str, str]]:
    """The group ae made for each project, by its id: names aren't unique, and the owner may
    change them. One `ae` at a time, so that none removes a group another is about to use.
    """
    path = data_dir() / "cmux-groups.json"
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with files.lock(path.with_suffix(".lock"), PATIENCE) as held:
        if not held:
            raise AeError("Another ae is busy with cmux's groups.", "Try again in a moment.")
        known: dict[str, str] = {}
        with suppress(OSError, ValueError):
            known = dict(json.loads(files.read(path)))
        before = dict(known)
        try:
            yield known
        finally:
            if known != before:
                files.write(path, json.dumps(known, indent=2) + "\n")


def _put_in_group(opening: Opening, workspace: str, end: float) -> None:
    """In the project's group, whatever the owner has since called it. The lead goes on top."""
    project = str(opening.project)
    is_lead = opening.agent == f"{opening.project.name}-{agents.LEAD}"
    with _groups() as known:
        if known.get(project) not in _group_ids(end):
            made = _ask("workspace", "group", "create", "--name", opening.project.name, end=end)
            known[project] = made["value"]["id"]
        add = ("add", "--workspace", workspace, "--index", "0" if is_lead else str(LAST))
        _ask("workspace", "group", known[project], *add, end=end)


def _remove_empty_groups() -> None:
    """Of those ae made. cmux keeps a group after its last workspace has gone."""
    with _groups() as known:
        there = _group_ids()
        used = {workspace["group_id"] for workspace in _ask("workspace", "list")}
        for project, group in list(known.items()):
            if group in there and group not in used:
                _ask("workspace", "group", group, "delete")
            if group not in used:
                del known[project]


def _group_ids(end: float | None = None) -> set[str]:
    return {group["id"] for group in _ask("workspace", "group", "list", end=end)}


# Starting cmux


def _start_cmux() -> None:
    """Open cmux and wait until it answers."""
    if not _show_app(behind=True):
        raise AeError("cmux isn't running.", "Open cmux, and try again.")
    end = time.monotonic() + STARTS_WITHIN
    while True:
        with suppress(AeError):
            _ask("workspace", "list")
            return
        if time.monotonic() > end:
            raise AeError("ae opened cmux, but it isn't answering yet.", "Look at cmux, and try again.")
        time.sleep(LOOK_EVERY * 5)


def _show_app(behind: bool = False) -> bool:
    """Bring cmux to the front, or open it `behind` the owner's windows. As if from the Dock.

    `open` gives an app what's in our environment. With AE_AGENT in it, every terminal in cmux
    would pass for an agent. False when its program isn't in an app.
    """
    app = next((up for up in Path(_must_have()).resolve().parents if up.suffix == ".app"), None)
    if app is None:
        return False
    env = {name: os.environ.get(name, "") for name in ("HOME", "USER", "LOGNAME", "SHELL", "TMPDIR")}
    env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
    given = [f"{name}={value}" for name, value in env.items() if value]
    how = ["-g"] if behind else []
    done = process.run(["env", "-i", *given, "/usr/bin/open", *how, str(app)], timeout=process.QUICK)
    if done.returncode:
        raise AeError(f"ae couldn't open cmux. {done.stderr.strip()}".strip(), "Open it yourself.")
    return True


# Starting an agent


def _parts(window: str) -> Agent:
    terminal, pid, began = window.split("/")
    return Agent(terminal, int(pid), began)


def _write_start(launch: Launch) -> Path:
    """A folder with what starts the agent, which is too long to give to cmux."""
    start = data_dir() / "cmux" / uuid.uuid4().hex
    start.mkdir(parents=True, mode=0o700)
    pid = shlex.quote(str(start / PID))
    path = os.environ.get("PATH", "").split(os.pathsep)
    path = os.pathsep.join(entry for entry in path if not STAND_INS.search(f"{entry}/"))
    env = {**launch.env}
    ours = shlex.quote(env.pop("PATH", path))
    stand_ins = "${CMUX_TUI_AGENT_SHIMS:+$CMUX_TUI_AGENT_SHIMS:}"
    lines = [
        'rm -f -- "$0"',
        f"cd -- {shlex.quote(str(launch.folder))} || exit",
        f'export PATH="{stand_ins}"{ours}"${{PATH:+:$PATH}}"',
        *(f"export {name}={shlex.quote(value)}" for name, value in env.items()),
        # Not once it has been called off, as the folder has gone then.
        f"echo $$ > {pid}.new && mv {pid}.new {pid} || exit",
        # In place of the shell. When the tool ends so does its workspace, so that a message
        # can never be run as a command.
        f"exec {shlex.join(launch.command)}",
    ]
    files.write(start / SCRIPT, "\n".join(lines) + "\n")  # for the owner's account only
    return start


def _call_off(start: Path, workspace: str, terminal: str) -> None:
    """Leave nothing running, even if cmux started it and never said so."""
    gone = start.with_suffix(".gone")
    start.rename(gone)  # what hasn't said its process by now can't go on
    with suppress(OSError, ValueError):
        os.kill(int(files.read(gone / PID)), signal.SIGHUP)  # as when a terminal closes
    shutil.rmtree(gone, ignore_errors=True)
    for what, made in (("terminal", terminal), ("workspace", workspace)):
        if made:
            with suppress(AeError):
                _ask(what, made, "close")


def _start_command(script: Path) -> tuple[str, ...]:
    """Through the owner's own shell, with their settings for it, as in any terminal in cmux."""
    through = 'exec "${SHELL:-/bin/sh}" -ilc "$1"'
    return "/bin/sh", "-c", through, "sh", f"exec /bin/sh {shlex.quote(str(script))}"


# Asking cmux


def _ask(*words: str, end: float | None = None) -> Any:
    """Run one of its commands, by `end` at the latest, and give back what it answers."""
    left = ANSWERS_WITHIN if end is None else min(end - time.monotonic(), ANSWERS_WITHIN)
    if left <= 0:
        raise AeError("cmux was too slow.", "Look at cmux, and try again.")
    # Whatever comes after a -- is the command to run.
    at = words.index("--") if "--" in words else len(words)
    args = [_must_have(), *words[:at], "--json", *words[at:]]
    try:
        done = process.run(args, timeout=left)
    except process.NoAnswer:
        raise Unknown("cmux isn't answering.", "Look at cmux, and try again.") from None
    if done.returncode:
        raise _problem(done.stderr.strip())
    try:
        return json.loads(done.stdout)
    except ValueError:
        raise AeError(
            f"cmux gave an answer to `{' '.join(words[:2])}` that ae doesn't know.",
            "Update cmux and ae.",
        ) from None


def _problem(said: str) -> AeError:
    """It says what's wrong in JSON on the last line, after any warnings."""
    code, message = "", said
    with suppress(ValueError, IndexError, KeyError, TypeError):
        wrong = json.loads(said.splitlines()[-1])
        code, message = str(wrong["code"]), str(wrong["message"])
    if code in ("selector.not_found", "resource.not_found"):
        return Gone("That isn't in cmux any more.")
    if code == "socket.unreachable":
        return NotRunning("cmux isn't running.", "Open cmux, and try again.")
    if code == "transport":  # the connection broke, also when it had begun
        return Unknown(f"cmux refused. {message}".strip())
    return AeError(f"cmux refused. {message}".strip())


# Finding cmux


def _must_have() -> str:
    found = _best()
    if found is None:
        raise AeError("cmux isn't installed, or ae can't find it.", Cmux.how_to_install)
    if _is_too_old(found):
        raise _too_old(found)
    return str(found.path)


def _best() -> Found | None:
    """The first that's new enough, or else the first: an older one may come first on the PATH."""
    oldest = None
    for program in _programs():
        found = Found(Path(program), _version(program))
        if not _is_too_old(found):
            return found
        oldest = oldest or found
    return oldest


def _programs() -> list[str]:
    """The one of the cmux this runs in comes first, as others have other workspaces."""
    places = (os.environ.get("CMUX_TUI_CLI"), "cmux", *map(os.path.expanduser, USUAL_PLACES))
    return [found for found in (shutil.which(place) for place in places if place) if found]


def _version(program: str) -> str:
    """Empty if it doesn't say."""
    with suppress(AeError, OSError):
        return _version_of(program, os.stat(program).st_mtime_ns)
    return ""


@lru_cache(maxsize=None)
def _version_of(program: str, _changed: int) -> str:
    """Asked once, as every command needs it, and again when the program has been updated."""
    done = process.run([program, "--version"], timeout=process.QUICK)
    said = done.stdout.split()  # such as: cmux 2.0.0 (f8be962; ghostty ccec94a)
    return said[1] if len(said) > 1 and done.returncode == 0 else ""


def _is_too_old(found: Found) -> bool:
    major = re.match(r"\d+", found.version)
    return bool(major) and int(major[0]) < OLDEST


def _too_old(found: Found) -> TooOld:
    return TooOld(
        f"ae needs cmux {OLDEST}.0 or later, and this is {found.version}.",
        f"Update cmux. {Cmux.how_to_install}",
        found.version,
    )


MODULE = Cmux
