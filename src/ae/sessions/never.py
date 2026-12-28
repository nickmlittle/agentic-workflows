"""What Codex runs before each step of an agent with limits. It refuses what that may never do.

Codex asks ae about a command only if the owner's own rules for Codex don't allow it. One who once
said "always" to `git push` would otherwise have said it for every lead too. The same goes for the owner's add-ons.
"""

from __future__ import annotations

import base64
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Sequence

from ae.rules import commands
from ae.service import shown

ADD_ON = "mcp__"  # how Codex names the tools of one. Those from ae itself have no such name
NOT_COMMANDS = ("apply_patch",)  # it calls a patch a command too, and that's asked about by itself


def hook(never: Sequence[str], add_ons: bool, secrets_in: Sequence[Path] = ()) -> dict[str, Any]:
    """For Codex's settings. If it can't run, Codex refuses the step.

    `secrets_in` are folders with files that may be shut. It can't have the owner asked, so it only refuses what names
    one. Codex asks about the rest by itself.
    """
    # `-I`, or a folder called `ae` in the project would be run in its place.
    told = base64.urlsafe_b64encode(json.dumps([list(never), add_ons, list(map(str, secrets_in))]).encode()).decode()
    parts = [sys.executable, "-I", "-m", "ae.sessions.never", told]
    command = subprocess.list2cmdline(parts) if os.name == "nt" else shlex.join(parts)
    return {"type": "command", "command": command, "timeout": 20, "onFailure": "block"}


def refusal(told: Any, never: Sequence[str], add_ons: bool = True, secrets_in: Sequence[str] = ()) -> str:
    """What to say to this step, or nothing if it may go on to be asked about."""
    if told["tool_name"] in NOT_COMMANDS:
        return ""
    if told["tool_name"].startswith(ADD_ON):
        return "" if add_ons else _no("The owner's add-ons aren't for you.")
    given = told.get("tool_input")
    command = given.get("command") if isinstance(given, dict) else ""
    command = shlex.join(command) if isinstance(command, list) else str(command or "")
    if commands.is_one_of(command, never):
        return _no("You can't do that yourself.")
    if not secrets_in or not command:
        return ""
    at = str(given.get("workdir") or told.get("cwd") or secrets_in[0])
    held = shown.command(command, os.path.join(str(told.get("cwd") or secrets_in[0]), at), [Path(one) for one in secrets_in], os.name == "nt")
    return _no(held.no) if held.no else ""


def _no(why: str) -> str:
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why,
    }})


if __name__ == "__main__":
    print(refusal(json.loads(sys.stdin.buffer.read()), *json.loads(base64.urlsafe_b64decode(sys.argv[1]))))
