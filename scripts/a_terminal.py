"""A real terminal for a program, and someone who reads its screen and presses keys.

GitHub's machines give a program no terminal, so this makes one. It needs `pyte`, and on
Windows `pywinpty`.
"""

import os
import queue
import sys
import threading
import time

import pyte


class Terminal:
    def __init__(self, command, columns=80, lines=24):
        self.screen = pyte.Screen(columns, lines)
        self._stream = pyte.Stream(self.screen)
        self._said = queue.Queue()
        self._begin(command, columns, lines)
        threading.Thread(target=self._listen, daemon=True).start()

    def _begin(self, command, columns, lines):
        if sys.platform == "win32":
            from winpty import PtyProcess

            program = PtyProcess.spawn(command, dimensions=(lines, columns))
            self.number = program.pid
            self._read, self.write, self.wait = program.read, program.write, program.wait
            self._resize = lambda columns, lines: program.setwinsize(lines, columns)
            return

        import fcntl
        import pty
        import struct
        import termios

        def resize(columns, lines, terminal):
            fcntl.ioctl(terminal, termios.TIOCSWINSZ, struct.pack("HHHH", lines, columns, 0, 0))

        child, terminal = pty.fork()
        if not child:
            resize(columns, lines, 0)
            os.execvp(command[0], command)
        self.number = child
        self._read = lambda: os.read(terminal, 65536).decode("utf-8", "replace")
        self.write = lambda text: os.write(terminal, text.encode())
        self.wait = lambda: os.waitpid(child, 0)[1]
        self._resize = lambda columns, lines: resize(columns, lines, terminal)

    def _listen(self):
        try:
            while text := self._read():  # a Mac says "" once the command has ended
                self._said.put(text)
        except (EOFError, OSError):
            pass
        self._said.put(None)

    def resize(self, columns, lines):
        self.screen.resize(lines, columns)
        self._resize(columns, lines)

    def watch(self, done, seconds):
        """Draw what arrives until `done`, or the command ends."""
        until = time.monotonic() + seconds
        while not done():
            if time.monotonic() > until:
                return False
            try:
                text = self._said.get(timeout=max(0.1, until - time.monotonic()))
            except queue.Empty:
                return False
            if text is None:
                return done()
            self._stream.feed(text)
            if "\x1b[6n" in text:  # "where is the cursor?"
                self.write(f"\x1b[{self.screen.cursor.y + 1};{self.screen.cursor.x + 1}R")
        return True

    def shows(self, *wanted, seconds=30):
        """Wait until all of these are on the screen."""
        return self.watch(
            lambda: all(any(text in line for line in self.screen.display) for text in wanted),
            seconds,
        )

    @property
    def text(self):
        return "\n".join(line.rstrip() for line in self.screen.display).rstrip()
