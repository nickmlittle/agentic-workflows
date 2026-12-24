import subprocess
import sys

import pytest

from ae import process
from ae.errors import AeError


def test_gives_back_what_the_program_said_in_any_language():
    code = "import sys; sys.stdout.buffer.write('é—✓'.encode()); sys.exit(3)"

    done = process.run([sys.executable, "-c", code])

    assert (done.returncode, done.stdout) == (3, "é—✓")


def test_passes_text_in_and_runs_in_the_folder(tmp_path):
    code = "import os, sys; print(os.getcwd()); print(ascii(sys.stdin.buffer.read().decode()))"

    done = process.run([sys.executable, "-c", code], cwd=tmp_path, text="a\né")

    folder, read = done.stdout.split()
    assert folder.endswith(tmp_path.name)
    assert read == r"'a\n\xe9'"


def test_a_program_that_asks_a_question_never_reaches_the_owners_keyboard():
    """Run from a program that has something waiting to be read, as a terminal would."""
    asks = [sys.executable, "-c", "print(input('Sure? '))"]
    code = f"from ae import process; done = process.run({asks!r}); print(done.stderr)"

    done = subprocess.run(
        [sys.executable, "-c", code], input="yes\n", capture_output=True, encoding="utf-8"
    )

    assert "EOFError" in done.stdout


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no /dev/tty")
def test_a_program_cannot_go_round_to_the_terminal_itself():
    """git and ssh ask for passwords there, whatever they were given to read."""
    asks = [sys.executable, "-c", "open('/dev/tty'); print('reached it')"]
    inside = f"from ae import process; print(process.run({asks!r}))"
    in_a_terminal = f"""
import os, pty, sys
child, screen = pty.fork()
if not child:
    os.execv(sys.executable, [sys.executable, "-c", {inside!r}])
try:
    while seen := os.read(screen, 1000):
        os.write(1, seen)
except OSError:
    pass  # how Linux says the terminal has closed
"""

    done = subprocess.run(
        [sys.executable, "-c", in_a_terminal], capture_output=True, text=True, timeout=20
    )

    assert "returncode=1" in done.stdout, done
    assert "stdout=''" in done.stdout


def test_windows_line_endings_are_made_plain():
    code = r"import sys; sys.stdout.buffer.write(b'one\r\ntwo\r\n')"

    assert process.run([sys.executable, "-c", code]).stdout == "one\ntwo\n"


def test_a_missing_program_is_named():
    with pytest.raises(AeError, match="no-such-program"):
        process.run(["no-such-program"])
