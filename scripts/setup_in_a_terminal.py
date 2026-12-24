"""Run a command that ends in the setup screen in a real terminal, and save from it.

    python scripts/setup_in_a_terminal.py powershell -File install.ps1

GitHub's machines give a program no terminal, so this makes one of 80 by 24. It needs
`pyte`, and on Windows `pywinpty`. It prints what the screen showed.
"""

import os
import queue
import sys
import threading
import time

import pyte

COLUMNS, LINES = 80, 24
WANTED = (" ae setup", " AI tools", " Where agents open", " Defaults", " Also needed", "s save")


def begin(command):
    """How to read from, type into and wait for the command."""
    if sys.platform == "win32":
        from winpty import PtyProcess

        program = PtyProcess.spawn(command, dimensions=(LINES, COLUMNS))
        return program.read, program.write, program.wait

    import fcntl
    import pty
    import struct
    import termios

    child, terminal = pty.fork()
    if not child:
        size = struct.pack("HHHH", LINES, COLUMNS, 0, 0)
        fcntl.ioctl(0, termios.TIOCSWINSZ, size)
        os.execvp(command[0], command)
    return (
        lambda: os.read(terminal, 4096).decode("utf-8", "replace"),
        lambda text: os.write(terminal, text.encode()),
        lambda: os.waitpid(child, 0)[1],
    )


def main(command):
    read, write, wait = begin(command)
    said = queue.Queue()

    def listen():
        try:
            while text := read():  # a Mac says "" once the command has ended
                said.put(text)
        except (EOFError, OSError):
            pass
        said.put(None)

    threading.Thread(target=listen, daemon=True).start()
    screen = pyte.Screen(COLUMNS, LINES)
    stream = pyte.Stream(screen)

    def watch(done, seconds):
        """Draw what arrives until `done`, or the command ends."""
        until = time.monotonic() + seconds
        while not done():
            if time.monotonic() > until:
                return False
            try:
                text = said.get(timeout=max(0.1, until - time.monotonic()))
            except queue.Empty:
                return False
            if text is None:
                return done()
            stream.feed(text)
            if "\x1b[6n" in text:  # "where is the cursor?"
                write(f"\x1b[{screen.cursor.y + 1};{screen.cursor.x + 1}R")
        return True

    def shows(*wanted):
        return lambda: all(any(text in line for line in screen.display) for text in wanted)

    drawn = watch(shows(*WANTED), 120)
    print("\n".join(line.rstrip() for line in screen.display).rstrip(), flush=True)
    if not drawn:
        print("The setup screen wasn't drawn.")
        return 1
    write("s")
    saved = watch(shows("Saved"), 30)
    print("\n".join(line.rstrip() for line in screen.display).rstrip(), flush=True)
    if not saved:
        print("Setup didn't save.")
        return 1
    return 1 if wait() else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    code = main(sys.argv[1:])
    sys.stdout.flush()
    os._exit(code)  # the thread may still be reading
