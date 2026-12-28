"""Run a program while the app is kept closed: `install.ps1` has uv replace ae with this.

    python scripts/while_closed.py uv tool install ...

It holds the lock that the app holds while it runs, as PowerShell's own commands can't. If this is ended, so is all
that it started, so nothing goes on changing ae once the app can be opened again. It ends as that program did, or
with RUNNING if the app is running. It only uses what comes with Python.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ae import files, settings  # noqa: E402
from ae.sessions import program  # noqa: E402

RUNNING = 75
PATIENCE = 1.0  # seconds, for an app that's just closing


def main(command):
    service = settings.data_dir() / "service"
    service.mkdir(parents=True, exist_ok=True, mode=0o700)  # also before the app was ever opened
    with files.lock(service / "lock", PATIENCE) as held:
        if not held:
            return RUNNING
        try:
            return program.call(command)
        except OSError as error:
            print(f"{error}\nNothing was changed.", file=sys.stderr)
            return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
