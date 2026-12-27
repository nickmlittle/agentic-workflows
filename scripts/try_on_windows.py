"""For try_on_windows.ps1, and out again with it: the trial, whose last line goes in a file.

The script says that line once it has cleaned up. Reading the trial's output itself, it would
end the trial at once on Ctrl+C, before that has ended Claude Code.
"""

import os
import signal
import subprocess
import sys
from pathlib import Path

LINE = "Claude Code: "


def main(note, *options):
    signal.signal(signal.SIGINT, lambda *_: None)  # the trial gets it too, and stops by itself
    trial = subprocess.Popen(
        [sys.executable, str(Path(__file__).with_name("try_sessions.py")), "--only", "claude", *options],
        stdout=subprocess.PIPE, env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    for line in trial.stdout:
        line = line.decode(errors="replace").rstrip()
        if line.startswith(LINE):
            Path(note).write_text(line + "\n", encoding="ascii", errors="replace")
        elif not line.startswith("Codex: "):  # which wasn't asked for
            print(line, flush=True)
    return trial.wait()


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main(*sys.argv[1:]))
