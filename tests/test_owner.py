"""A question only the owner can answer."""

import io
import os
import subprocess
import sys

import pytest

from ae import owner
from ae.errors import AeError

pytestmark = pytest.mark.system


class Terminal(io.StringIO):
    def isatty(self):
        return True


@pytest.fixture
def types(monkeypatch):
    """Someone at a real terminal, and what they type."""

    def run(text):
        monkeypatch.setattr(sys, "stdin", Terminal(text))
        monkeypatch.setattr(sys, "stderr", Terminal())

    monkeypatch.delenv("AE_AGENT", raising=False)
    return run


def test_the_owner_confirms_by_typing_the_answer(types):
    types("fix-login\n")

    owner.confirm("Was it merged?", "fix-login")

    assert "Was it merged?" in sys.stderr.getvalue()
    assert "fix-login" in sys.stderr.getvalue()


@pytest.mark.parametrize("typed", ["", "\n", "y\n", "yes\n", "other\n", "Fix-login\n"])
def test_anything_else_is_a_no(types, typed):
    types(typed)

    with pytest.raises(AeError, match="[Nn]ot confirmed"):
        owner.confirm("Was it merged?", "fix-login")


@pytest.mark.parametrize("missing", ["stdin", "stderr"])
def test_it_is_not_asked_without_a_terminal(types, monkeypatch, missing):
    types("fix-login\n")
    monkeypatch.setattr(sys, missing, io.StringIO("fix-login\n"))

    with pytest.raises(AeError) as refusal:
        owner.confirm("Was it merged?", "fix-login")

    assert "owner" in refusal.value.next_step


def test_an_agent_with_a_real_terminal_is_not_asked(types, monkeypatch):
    types("fix-login\n")
    monkeypatch.setenv("AE_AGENT", "lead")

    with pytest.raises(AeError) as refusal:
        owner.confirm("Was it merged?", "fix-login")

    assert "owner" in refusal.value.next_step
    assert sys.stdin.read() == "fix-login\n"


def test_a_long_question_is_shown_whole_before_the_answer(owner_types, capsys):
    owner_types("y")
    long = "The shop is public, so " + "anyone can read what is in it, " * 5

    assert owner.agree(f"{long}\nMay it be used?")

    shown = capsys.readouterr().out
    assert " ".join(shown.split()) == long.strip()
    assert max(map(len, shown.splitlines())) < 80


def test_a_long_last_line_is_shown_whole_too(owner_types, capsys):
    owner_types("\r")
    long = "May it add a very long list of things to another program, " * 2

    assert not owner.agree(long)

    assert " ".join(capsys.readouterr().out.split()) == long.strip()


IN_A_TERMINAL = """
import os, pty, sys
child, screen = pty.fork()
if not child:
    os.execv(sys.executable, [sys.executable, "-c", sys.argv[1]])
os.write(screen, b"fix-login\\n")
try:
    while seen := os.read(screen, 1000):
        os.write(1, seen)
except OSError:
    pass  # how Linux says the terminal has closed
"""


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no terminal a test can stand in for")
@pytest.mark.parametrize("agent, outcome", [("", "CONFIRMED"), ("lead", "REFUSED")])
def test_the_same_in_a_real_terminal(agent, outcome):
    asks = """
from ae import owner
from ae.errors import AeError
try:
    owner.confirm("Was it merged?", "fix-login")
    print("CONFIRMED")
except AeError:
    print("REFUSED")
"""

    done = subprocess.run(
        [sys.executable, "-c", IN_A_TERMINAL, asks],
        capture_output=True,
        text=True,
        timeout=20,
        env={**os.environ, "AE_AGENT": agent},
    )

    assert outcome in done.stdout, done.stdout
