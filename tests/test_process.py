import os
import subprocess
import sys
import time

import pytest

from ae import process
from ae.errors import AeError


def test_gives_back_what_the_program_said_in_any_language():
    code = "import sys; sys.stdout.buffer.write('é—✓'.encode()); sys.exit(3)"

    done = process.run([sys.executable, "-c", code])

    assert (done.returncode, done.stdout) == (3, "é—✓")


@pytest.mark.slow
@pytest.mark.timing
def test_a_program_that_hangs_is_stopped_with_what_it_started():
    """The one it started holds the output open, as a program behind a `.cmd` does."""
    waits = [sys.executable, "-c", "import time; time.sleep(60)"]
    code = f"import subprocess; subprocess.run({waits!r})"
    began = time.monotonic()

    with pytest.raises(process.NoAnswer, match="didn't answer within 1 seconds"):
        process.run([sys.executable, "-c", code], timeout=1)

    assert time.monotonic() - began < 20


@pytest.mark.slow
@pytest.mark.timing
@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows needs taskkill")
def test_a_program_that_hangs_is_stopped_even_when_taskkill_is_blocked(monkeypatch):
    def blocked(*_, **__):
        raise PermissionError("blocked")

    monkeypatch.setattr(process.subprocess, "run", blocked)
    began = time.monotonic()

    with pytest.raises(process.NoAnswer):
        process.run([sys.executable, "-c", "import time; time.sleep(60)"], timeout=1)

    assert time.monotonic() - began < 20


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


TERMINAL = """
import os, pathlib, pty, signal, sys, time
child, screen = pty.fork()
if not child:
    signal.signal(signal.SIGINT, signal.SIG_DFL)  # a background job ignores it
    os.execv(sys.executable, [sys.executable, "-c", sys.argv[1]])
if sys.argv[2:]:
    while not pathlib.Path(sys.argv[2]).exists():
        time.sleep(0.02)
    os.write(screen, b"\\x03")
try:
    while seen := os.read(screen, 1000):
        os.write(1, seen)
except OSError:
    pass  # how Linux says the terminal has closed
"""

needs_a_terminal = pytest.mark.skipif(
    sys.platform == "win32", reason="Windows has no terminal a test can stand in for"
)


def in_a_terminal(code, folder, ctrl_c_after=()):
    """Run code in a terminal, pressing Ctrl-C once the named file is there."""
    command = [sys.executable, "-c", TERMINAL, code, *ctrl_c_after]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=20)
    return done.stdout


@needs_a_terminal
def test_a_program_cannot_go_round_to_the_terminal_itself(tmp_path):
    """git and ssh ask for passwords there, whatever they were given to read."""
    asks = [sys.executable, "-c", "open('/dev/tty'); print('reached it')"]

    said = in_a_terminal(f"from ae import process; print(process.run({asks!r}))", tmp_path)

    assert "returncode=1" in said and "stdout=''" in said, said


@pytest.mark.timing  # not `slow`: Windows skips it, so only `Checks` has it on a pull request
@needs_a_terminal
def test_ctrl_c_stops_everything_and_lets_it_tidy_up(tmp_path):
    """Otherwise git leaves its lock behind, and an installer's children carry on."""
    works = """
import pathlib, time
try:
    pathlib.Path("started").touch()
    time.sleep(15)
except KeyboardInterrupt:
    time.sleep(0.6)
    pathlib.Path("tidied").touch()
"""
    starts_it = f"import subprocess, sys; subprocess.Popen([sys.executable, '-c', {works!r}]).wait()"
    command = [sys.executable, "-c", starts_it]

    said = in_a_terminal(
        f"from ae import process; process.run({command!r})", tmp_path, ctrl_c_after=["started"]
    )

    assert (tmp_path / "tidied").exists(), said
    assert "KeyboardInterrupt" in said


def test_windows_line_endings_are_made_plain():
    code = r"import sys; sys.stdout.buffer.write(b'one\r\ntwo\r\n')"

    assert process.run([sys.executable, "-c", code]).stdout == "one\ntwo\n"


def test_a_missing_program_is_named():
    with pytest.raises(AeError, match="no-such-program"):
        process.run(["no-such-program"])


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform == "win32", reason="Windows doesn't say it in words")
def test_when_a_process_began_is_the_same_in_every_time_zone(monkeypatch):
    began = set()
    for zone in ("UTC0", "XXX-9"):
        monkeypatch.setenv("TZ", zone)
        began.add(process.began(os.getpid()))

    assert len(began) == 1 and began != {""}
