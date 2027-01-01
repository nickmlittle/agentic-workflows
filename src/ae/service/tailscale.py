"""The Tailscale on this computer, for the owner's phone: see `ae.service.phone`.

ae only looks, and asks for Serve, which only the owner's own devices reach. It never asks for Funnel, which is the
internet, and it takes no address that something else is served on.
"""

from __future__ import annotations

import json
import os
import shutil
from typing import Sequence

from ae import process
from ae.errors import AeError

PLACES = ("/Applications/Tailscale.app/Contents/MacOS/Tailscale",)  # where the app has it, off the PATH
LOOKS = 10.0  # seconds
SETS_UP = 30.0  # it waits for someone to switch Serve on, where that's off


def run(args: Sequence[str], timeout: float) -> tuple[int, str]:
    """Its exit code and what it said."""
    program = shutil.which("tailscale") or next((place for place in PLACES if os.path.isfile(place)), "")
    if not program:
        raise AeError("Tailscale isn't installed on this Mac.", "Install it and sign in, then try again.")
    done = process.run([program, *args], timeout=timeout)
    return done.returncode, done.stdout if done.returncode == 0 else f"{done.stderr}\n{done.stdout}".strip()


def command(port: int) -> list[str]:
    """What sets it up, which the owner is shown before it's run."""
    return ["serve", "--bg", f"--https={port}", f"http://127.0.0.1:{port}"]


def _read(args: Sequence[str]) -> dict:
    code, said = run(args, LOOKS)
    if code:
        raise AeError(f"Tailscale said: {said[:500]}")
    try:
        answer = json.loads(said or "{}")
    except ValueError:
        answer = None
    if not isinstance(answer, dict):
        raise AeError("Tailscale's answer couldn't be read.", "Update Tailscale, then try again.")
    return answer


def name() -> str:
    """This computer's name on the owner's network, such as mac.tail1234.ts.net."""
    status = _read(["status", "--json"])
    found = str((status.get("Self") or {}).get("DNSName") or "").rstrip(".").lower()
    if status.get("BackendState") != "Running" or not found:
        raise AeError("Tailscale isn't running on this Mac.", "Open it and sign in, then try again.")
    if not status.get("CertDomains"):
        raise AeError("Tailscale didn't accept it. It says that HTTPS certificates are switched off for your network.",
                      "Switch them on in Tailscale's admin page, under DNS, then try again.")
    return found


def served(host: str, port: int) -> bool:
    """Whether `host`, a name with the port, leads to ae here. Refuses if something else is there, or it's open to the
    internet."""
    config = _read(["serve", "status", "--json"])
    configs = [config, *(config.get("Foreground") or {}).values()]
    if any((one.get("AllowFunnel") or {}).get(host) for one in configs):
        raise AeError(f"Funnel opens port {port} to the internet, which ae never does.",
                      "Switch it off with `tailscale funnel reset`, then try again.")
    ours = {"/": {"Proxy": f"http://127.0.0.1:{port}"}}
    if not any(str(port) in (one.get("TCP") or {}) for one in configs):
        return False
    if ((config.get("Web") or {}).get(host) or {}).get("Handlers") != ours or len(configs) > 1 and any(
            str(port) in (one.get("TCP") or {}) for one in configs[1:]):
        raise AeError(f"Something else of yours is served on port {port} already.",
                      f"Take it off with `tailscale serve --https={port} off`, then try again.")
    return True


def serve(port: int) -> None:
    try:
        code, said = run(command(port), SETS_UP)
    except process.NoAnswer:
        raise AeError("Tailscale didn't finish. Serve may be switched off for your network.",
                      f"Run `tailscale {' '.join(command(port))}` in a terminal, which says how to switch it on.") from None
    if code:
        raise AeError(f"Tailscale didn't accept it. It said: {said[:500]}")
