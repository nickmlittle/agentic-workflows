"""Run a command that ends in the setup screen in a real terminal, and save from it.

    python scripts/setup_in_a_terminal.py powershell -File install.ps1

It prints what the screen showed. See `a_terminal.py` for what it needs.
"""

import os
import sys

from a_terminal import Terminal

WANTED = (" ae setup", " AI tools", " Where agents open", " Defaults", " Also needed", "s save")


def main(command):
    terminal = Terminal(command)
    drawn = terminal.shows(*WANTED, seconds=120)
    print(terminal.text, flush=True)
    if not drawn:
        print("The setup screen wasn't drawn.")
        return 1
    terminal.write("s")
    saved = terminal.shows("Saved")
    print(terminal.text, flush=True)
    if not saved:
        print("Setup didn't save.")
        return 1
    return 1 if terminal.wait() else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    code = main(sys.argv[1:])
    sys.stdout.flush()
    os._exit(code)  # the thread may still be reading
