"""cmux, through its own `cmux` program.

Each agent has a workspace, in a group for its project. An agent's id is its terminal there
(a "surface" to cmux), its process and when that began.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import signal
import subprocess
import time
import uuid
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from ae import agents, files, process
from ae.errors import AeError
from ae.modules import Found
from ae.settings import data_dir
from ae.terminals import TYPES_WITHIN, Opening, Terminal
from ae.tools import Launch

USUAL_PLACE = "/Applications/cmux.app/Contents/Resources/bin/cmux"
ANSWERS_WITHIN = 5  # seconds
OPENS_WITHIN = 25  # for all of opening an agent. Less than the core allows.
ENDS_WITHIN = 6  # for an AI tool to end after its workspace has closed
LOOK_EVERY = 0.05
SCRIPT, PID = "start.sh", "pid"  # in a folder for each opening

# cmux drops about half of the requests over this size, before it has read them whole.
# A smaller one is always read, so if that gets no answer it may have been done.
ALWAYS_READ = 4096  # bytes

# Its folder of stand-ins for AI tools, which tell cmux what they're doing. Each terminal has
# its own, so the one of whoever runs `ae` is no use to the agent.
STAND_INS = "/cmux-cli-shims/"


class Gone(AeError):
    """What was asked about isn't in cmux any more."""


class Dropped(AeError):
    """cmux hung up without an answer."""


@dataclass(frozen=True)
class Agent:
    surface: str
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


@dataclass(frozen=True)
class Place:
    window: str
    workspace: str
    surfaces: tuple[str, ...]  # all there are in the workspace


class Cmux(Terminal):
    name = "cmux"
    label = "cmux"
    how_to_install = "See https://cmux.com"
    runs_on = ("darwin",)

    def find(self) -> Found | None:
        program = _program()
        if program is None:
            return None
        try:
            done = process.run([program, "--version"], timeout=process.QUICK)
        except (AeError, OSError):
            return Found(Path(program))
        said = done.stdout.split()  # such as: cmux 0.65.2 (113)
        return Found(Path(program), said[1] if len(said) > 1 and done.returncode == 0 else "")

    def open(self, opening: Opening) -> str:
        end = time.monotonic() + OPENS_WITHIN
        if shutil.which(opening.launch.command[0]) is None:
            raise AeError(f"{opening.launch.command[0]} isn't installed, or isn't on the PATH.")
        start = _write_start(opening.launch)
        surface = ""
        try:
            surface = _make_workspace(opening, start / SCRIPT, end)
            while not (start / PID).exists():
                if time.monotonic() > end:
                    raise AeError(
                        f"cmux didn't start {opening.launch.command[0]}.",
                        "Try again. If it keeps happening, see whether your shell's settings, "
                        "such as .zshrc, ask something or start another shell.",
                    )
                time.sleep(LOOK_EVERY)
            pid = int(files.read(start / PID))
            window = f"{surface}/{pid}/{process.began(pid)}"
        except BaseException:
            _call_off(start, surface)
            raise
        shutil.rmtree(start, ignore_errors=True)
        return window

    def send(self, window: str, text: str) -> None:
        end = time.monotonic() + TYPES_WITHIN * 0.95
        agent = _parts(window)
        # Asked first, so that a cmux that's stuck is found out before it's given the message.
        place = _find(agent, within=end - time.monotonic())
        # As a paste, so that a new line in it isn't taken as Enter. cmux refuses it when the
        # owner has half-typed something there, or a question is open.
        paste = ["paste", "--workspace", place.workspace, "--surface", agent.surface]
        while True:
            left = end - time.monotonic()
            if left <= 0:
                raise AeError("cmux was too slow. Nothing was typed.")
            try:
                done = _run([*paste, "--submit", "-"], text, left)
            except Dropped:
                if len(json.dumps(text, ensure_ascii=False).encode()) <= ALWAYS_READ:
                    raise
                continue
            if "not sent" in done.stderr:  # it calls this a warning
                raise AeError("cmux typed the message, but didn't enter it.")
            return

    def focus(self, window: str) -> None:
        agent = _parts(window)
        place = _find(agent)
        _ask("workspace.select", workspace_id=place.workspace)
        _ask("surface.focus", workspace_id=place.workspace, surface_id=agent.surface)
        _ask("window.focus", window_id=place.window)

    def close(self, window: str) -> None:
        agent = _parts(window)
        if not self.is_open(window):
            return  # and so has its workspace. If cmux has brought that back, it's the owner's.
        _close(agent.surface)
        # The folder it works in may be about to go too.
        end = time.monotonic() + ENDS_WITHIN
        while agent.is_running:
            if time.monotonic() > end:
                raise AeError(
                    f"The agent is still running, as process {agent.pid}.",
                    "Close its workspace in cmux if it's still there, and try again.",
                )
            time.sleep(LOOK_EVERY)

    def is_open(self, window: str) -> bool:
        agent = _parts(window)
        if not agent.is_running:
            return False  # its workspace closes as soon as it ends
        if agent.began:
            return True
        # Another program may have its number by now, so go by cmux.
        try:
            _find(agent)
        except Gone:
            return False
        return True


def _parts(window: str) -> Agent:
    surface, pid, began = window.split("/")
    return Agent(surface, int(pid), began)


def _write_start(launch: Launch) -> Path:
    """A folder with what starts the agent, which is too long to give to cmux."""
    start = data_dir() / "cmux" / uuid.uuid4().hex
    start.mkdir(parents=True, mode=0o700)
    pid = shlex.quote(str(start / PID))
    path = os.environ.get("PATH", "").split(os.pathsep)
    path = os.pathsep.join(entry for entry in path if STAND_INS not in f"{entry}/")
    env = {**launch.env}
    ours = shlex.quote(env.pop("PATH", path))
    stand_ins = "${CMUX_AGENT_COMMAND_SHIM_ROOT:+$CMUX_AGENT_COMMAND_SHIM_ROOT:}"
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


def _call_off(start: Path, surface: str) -> None:
    """Leave nothing running, even if cmux started it and never said so."""
    gone = start.with_suffix(".gone")
    start.rename(gone)  # what hasn't said its process by now can't go on
    with suppress(OSError, ValueError):
        os.kill(int(files.read(gone / PID)), signal.SIGHUP)  # as when a terminal closes
    shutil.rmtree(gone, ignore_errors=True)
    if surface:
        with suppress(AeError):
            _close(surface)


def _start_command(script: Path) -> str:
    """Through the owner's own shell, with their settings for it, as in any terminal in cmux."""
    return f'"${{SHELL:-/bin/sh}}" -ilc {shlex.quote(f"exec /bin/sh {shlex.quote(str(script))}")}'


def _make_workspace(opening: Opening, script: Path, end: float) -> str:
    """Give back its terminal's id."""
    is_lead = opening.agent == f"{opening.project.name}-{agents.LEAD}"
    for attempt in range(2):
        window, group = _group(opening.project, end)
        try:
            made = _ask(
                "workspace.create",
                end - time.monotonic(),
                **({"window_id": window} if window else {}),
                title=opening.agent,
                cwd=str(opening.launch.folder),
                focus=False,
                group_id=group,
                group_placement="top" if is_lead else "end",
                initial_command=_start_command(script),
            )
            return str(made["surface_id"])
        except Gone:
            if attempt:  # its last agent closed just then, and the group with it
                raise
    raise AssertionError


def _group(project: Path, end: float) -> tuple[str, str]:
    """The project's group and the window it's in, whatever the owner has since called it.

    cmux gives it a workspace of its own, for the heading, and removes it with its last agent.
    """
    known_by = f"ae:{project}"
    windows = _ask("system.tree", end - time.monotonic(), all_windows=True)["windows"]
    for window in windows:
        found = _ask("workspace.group.list", end - time.monotonic(), window_id=window["id"])
        for group in found["groups"]:
            if group.get("external_id") == known_by:
                return window["id"], group["id"]
    # In the window being used. If another `ae` has just made it, cmux gives that one back.
    current = next((window["id"] for window in windows if window.get("current")), "")
    group = _ask(
        "workspace.group.create",
        end - time.monotonic(),
        **({"window_id": current} if current else {}),
        name=project.name,
        cwd=str(project),
        external_id=known_by,
    )["group"]
    return current, group["id"]


def _close(surface: str) -> None:
    """Close the terminal, and its workspace unless the owner has added something there."""
    with suppress(Gone):
        place = _find(surface)
        # Without `force`, cmux refuses as the agent is still running.
        if place.surfaces == (surface,):
            _ask("workspace.close", workspace_id=place.workspace, force=True)
        else:
            _ask("surface.close", workspace_id=place.workspace, surface_id=surface, force=True)


def _find(agent: Agent | str, within: float = ANSWERS_WITHIN) -> Place:
    """Where it is now, as the owner may have moved it."""
    if isinstance(agent, Agent):
        if not agent.is_running:
            raise Gone("That agent isn't open.")
        agent = agent.surface
    for window in _ask("system.tree", within, all_windows=True)["windows"]:
        for workspace in window["workspaces"]:
            surfaces = tuple(
                surface["id"] for pane in workspace["panes"] for surface in pane["surfaces"]
            )
            if agent in surfaces:
                return Place(window["id"], workspace["id"], surfaces)
    raise Gone("That agent isn't in cmux any more.")


def _ask(method: str, within: float = ANSWERS_WITHIN, **details: Any) -> dict[str, Any]:
    done = _run(["rpc", method, "-"], json.dumps(details), min(within, ANSWERS_WITHIN))
    try:
        answer = json.loads(done.stdout)
        if isinstance(answer, dict):
            return answer
    except ValueError:
        pass
    raise AeError(f"cmux gave an answer to {method} that ae doesn't know.", "Update cmux and ae.")


def _run(args: Sequence[str], text: str, within: float) -> subprocess.CompletedProcess[str]:
    program = _program()
    if program is None:
        raise AeError("cmux isn't installed, or ae can't find it.", Cmux.how_to_install)
    try:
        done = process.run([program, *args], text=text, timeout=max(within, 0.1))
    except process.NoAnswer:
        raise AeError("cmux isn't answering.", "Look at cmux, and try again.") from None
    if done.returncode:
        raise _problem((done.stderr or done.stdout).strip())
    return done


def _problem(said: str) -> AeError:
    if "not_found" in said:
        return Gone("That agent isn't in cmux any more.")
    if "Socket closed" in said:
        return Dropped("cmux didn't answer.", "Try again.")
    if "Access denied" in said:
        return AeError(
            "cmux only listens to programs started in it.",
            "Run this in a terminal in cmux.",
        )
    if "Socket not found" in said or "Failed to connect" in said:
        return AeError(
            "cmux isn't running, or doesn't let programs connect.",
            "Open cmux, and run this in a terminal there.",
        )
    if "someone is typing" in said:
        return AeError("The owner has half-typed something there.")
    if "waiting on a question" in said:
        return AeError("It's asking the owner something.")
    return AeError(f"cmux refused. {said}".strip())


def _program() -> str | None:
    return shutil.which("cmux") or shutil.which(USUAL_PLACE)


MODULE = Cmux
