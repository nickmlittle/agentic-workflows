"""What an AI tool runs to say what its agent is doing: `ae hook <event>`.

The agent waits for this, so it is quick. It never fails and never prints: some tools
take a failure as "stop", and read out loud what is printed.

Tools run what `command` gives: `ae` by its whole path, which every update replaces. An ae that isn't the
one in use, such as in a worktree, has them run this file directly.
"""

from __future__ import annotations

import os
import sys

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ae.clock import tick

BEGAN = tick()  # before anything slow, as events can overtake each other after this

import contextlib
import json
import subprocess
from pathlib import Path
from typing import Any

from ae import agents, installed, tools

DELIVER = "--deliver"

# Python itself fails when this file has gone, such as after an upgrade, and some tools
# would then refuse every step of every open agent.
QUIETLY = """import runpy, sys
del sys.argv[0]
try: runpy.run_path(sys.argv[0], run_name="__main__")
except BaseException: pass"""


def command(event: str) -> list[str]:
    """The program and arguments that report an event, also after ae was updated."""
    called = installed.called()
    return _with_this_ae(event) if called.name == Path(__file__).name else [str(called), "hook", event]


def _with_this_ae(event: str) -> list[str]:
    return [sys.executable, "-I", "-c", QUIETLY, str(Path(__file__).resolve()), event]


def main(args: list[str], began: int = BEGAN) -> None:
    with contextlib.suppress(Exception):
        if args[:1] == [DELIVER]:
            agents.deliver(args[1])
        elif args and os.environ.get("AE_AGENT"):
            record(args[0], _what_was_said(), began)


def record(event: str, said: dict[str, Any], began: int) -> None:
    agent = agents.get(os.environ["AE_AGENT"])
    report = tools.get(agent.tool).report(event, said)
    if report and agents.hear(agent.name, os.environ.get("AE_RUN", ""), report, began):
        deliver_later(agent.name)


def deliver_later(name: str) -> None:
    """Type held messages from a separate program, so the agent doesn't wait for it."""
    if sys.platform == "win32":
        apart = {
            "creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        }
    else:
        apart = {"start_new_session": True}
    subprocess.Popen(
        [*_with_this_ae(DELIVER), name],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=Path.home(),  # the agent's folder may be tidied away meanwhile
        **apart,
    )


def _what_was_said() -> dict[str, Any]:
    """Nothing if it can't be read: the event itself still counts."""
    with contextlib.suppress(AttributeError, OSError, ValueError):
        if sys.stdin.isatty():
            return {}
        said = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        if isinstance(said, dict):
            return said
    return {}


if __name__ == "__main__":
    main(sys.argv[1:])
