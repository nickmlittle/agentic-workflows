"""What an ae that was killed left running is ended at the next start, and nothing else on the laptop is.

These never look at the real programs there: they could be the owner's own agents.
"""

import os
import signal
import threading

import patience
import pytest

from ae.sessions import program

pytestmark = pytest.mark.skipif(program.WINDOWS, reason="Windows ends them together with ae")

DEAD, ALIVE = 900001, 900002
KEY = "0123456789abcdef" * 2


def row(pid, group, ae=0, parent=1):
    return pid, parent, group, 5.0, f"tool --run {program.MARK}={ae}-{KEY}" if ae else "tool --run"


@pytest.fixture
def ended(monkeypatch):
    """Says which programs it would have ended."""
    ended = []

    def kill(pid, how):
        assert how == signal.SIGKILL
        ended.append(pid)

    monkeypatch.setattr(program, "_is_there", lambda pid: pid == ALIVE)
    monkeypatch.setattr(program.os, "kill", kill)

    def after(*rows):
        monkeypatch.setattr(program, "_everything", lambda: list(rows))
        program.end_leftovers()
        return sorted(ended)

    return after


def test_only_what_a_killed_ae_started_is_ended(ended):
    assert ended(
        row(11, 11, DEAD), row(12, 11), row(13, 13, DEAD, parent=11),  # the second doesn't show its mark
        row(21, 21, ALIVE), row(22, 21), row(31, 31),
    ) == [11, 12, 13]


def test_an_agent_of_an_ae_that_runs_stays_also_in_the_group_of_one_that_does_not(ended):
    assert ended(row(11, 11, DEAD), row(12, 11, ALIVE)) == [11]


def test_it_never_ends_itself_or_what_it_runs_in(ended):
    mine = os.getpgrp()
    assert ended(row(os.getpid(), mine, DEAD), row(os.getppid(), mine, DEAD), row(11, mine), row(1, 1, DEAD), row(12, 12, DEAD)) == [12]


def test_an_agent_carries_the_mark_by_which_it_is_found(tmp_path):
    said, over = [], threading.Event()
    program.Program(["/bin/sh", "-c", f'echo "${program.MARK} $AE_AGENT"'], tmp_path, "14-gate", said.append,
                    lambda code: over.set(), spoken_to=False)
    patience.comes(over)
    mark, name = "".join(said).split()
    assert program.OF_AE.search(f"{program.MARK}={mark}")[1] == str(os.getpid()) and name == "14-gate"
