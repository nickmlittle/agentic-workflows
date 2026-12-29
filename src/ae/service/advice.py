"""Asks an agent that's new to it which choice it recommends. What it's told and may say is in `ae.rules.advice`.

It runs in an empty folder of its own, can change nothing and needs to read nothing. If it gives no answer, the question goes
without one.
"""

from __future__ import annotations

import os
import tempfile
import threading
import time
import traceback
from contextlib import suppress
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import advice as rules, secrets, worker
from ae.sessions.program import WINDOWS

MOST = 120.0  # seconds that the question waits for it, all tries together

Row = Mapping[str, Any]


def recommend(
    tool_of: Callable[[str], sessions.SessionTool], agents: Sequence[Row], told: str, options: Sequence[Row], many: bool = False,
    shut: Sequence[Path] = (),
) -> dict[str, Any] | None:
    """`agents` are those that could do it, each with its `tool`, `model` and `effort`. The next one is tried if one can't,
    such as at a usage limit. None if none of them said anything. `shut` are the project's folders."""
    until = time.monotonic() + MOST
    for agent in agents:
        left = until - time.monotonic()
        if left <= 0:
            break
        try:
            tool = tool_of(agent["tool"])
            if tool.find() is not None and (found := _ask(tool, agent, told, options, many, until, shut)):
                return found
        except AeError:
            continue  # it isn't there, isn't signed in or can't be held here
        except Exception:
            traceback.print_exc()
    return None


def _ask(
    tool: sessions.SessionTool, agent: Row, told: str, options: Sequence[Row], many: bool, until: float, shut: Sequence[Path]
) -> dict[str, Any] | None:
    found: dict[str, Any] = {}

    def answers(given: Mapping[str, Any]) -> str:
        found.update(rules.read(given, options, many))
        return "ae has it. End your turn now."

    with tempfile.TemporaryDirectory(prefix="ae-advice-", ignore_cleanup_errors=True) as temporary:
        folder = Path(temporary).resolve()
        session = tool.start(_start(folder, agent, sessions.Tool(
            rules.TOOL, "Say which choice you recommend, and why. Once, then end your turn.", rules.form(options), answers,
            "report", "why"), shut))
        timer = threading.Timer(max(0.0, until - time.monotonic()), session.stop)  # starting one takes time too
        timer.daemon = True
        timer.start()
        try:
            sent = False
            for event in session.events():
                if isinstance(event, sessions.Began) and not sent:
                    sent = True
                    with suppress(sessions.Over):
                        session.send(told)
                elif isinstance(event, sessions.Asks):
                    with suppress(sessions.Closed, sessions.Over):
                        session.answer(event.id, sessions.Answer(yes=False, note="There's nobody to ask.", from_ae=True))
                elif isinstance(event, (sessions.TurnEnded, sessions.Ended)):
                    break
        finally:
            timer.cancel()
            session.stop()
    return found or None


def _start(folder: Path, agent: Row, answers: sessions.Tool, shut: Sequence[Path]) -> sessions.Start:
    """Held as a worker is, with nothing that it may write but its own empty folder, and next to nothing that it may read.

    Claude Code is refused every file. Codex runs commands, which need the system's files, so there the home folder and the
    project's are shut. Not the home folder on Windows, where that's not tried: there it reads what a worker could.
    """
    codex = agent["tool"] == "codex"
    remembers = () if WINDOWS and codex else worker.REMEMBERS
    home = () if WINDOWS and codex else (Path.home(),)
    box = sessions.Sandbox(
        writes=(folder,),
        hides=(*(Path.home() / place for place in (*worker.SIGN_INS, *remembers)), settings.config_dir(), settings.data_dir(),
               *home, *shut),
        hides_named=secrets.NAMES if codex else ("*",),
        hides_in=(folder,) if codex else tuple(dict.fromkeys(Path(one.anchor) for one in (folder, Path.home()))),
    )
    back = [name for name, value in os.environ.items() if worker.is_kept_back(name, value, False)]
    return sessions.Start(
        name="advisor", folder=folder, trusted=(folder,), model=agent["model"], effort=agent["effort"],
        instructions=rules.ROLE, tools=(answers,),
        limits=sessions.Limits(edits=False, runs=False, sandbox=box),
        without=[name for name in back if not worker.is_a_proxy(name)],
        not_for_commands=[name for name in back if worker.is_a_proxy(name)],
    )
