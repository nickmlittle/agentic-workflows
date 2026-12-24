"""Running other programs, the same way on every system."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Sequence

from ae.errors import AeError


def run(
    args: Sequence[str], cwd: Path | None = None, text: str | None = None
) -> subprocess.CompletedProcess[str]:
    """Run a program to its end and give back its exit code and what it said.

    It reads `text`, or nothing: it can never stop to ask a question.
    """
    return _execute(list(args), cwd, text)


def _execute(
    args: list[str], cwd: Path | None, text: str | None
) -> subprocess.CompletedProcess[str]:
    # Windows finds `code.cmd` and the like only when given the whole path.
    program = shutil.which(args[0])
    if program is None:
        raise AeError(f"{args[0]} isn't installed, or isn't on the PATH.")
    done = subprocess.run(
        [program, *args[1:]], cwd=cwd, input=(text or "").encode("utf-8"), capture_output=True
    )
    return subprocess.CompletedProcess(
        args, done.returncode, _decode(done.stdout), _decode(done.stderr)
    )


def _decode(output: bytes) -> str:
    return output.decode("utf-8", errors="replace").replace("\r\n", "\n")
