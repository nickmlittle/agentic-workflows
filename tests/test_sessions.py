"""Claude Code and Codex run by ae itself, with stand-ins that speak their protocols."""

import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import pytest
from contracts import SessionContract, soon

from ae import process, sessions
from ae.sessions import program

STANDIN = Path(__file__).with_name("standin_sessions.py")
WINDOWS = sys.platform == "win32"


@pytest.fixture
def standin(tmp_path, monkeypatch):
    """Puts a stand-in for a tool's program on the PATH. On Windows it's a .cmd, as from npm."""

    def put(name):
        folder = tmp_path / "programs here"
        folder.mkdir()
        if WINDOWS:
            text = f'@"{sys.executable}" "{STANDIN}" {name} %*\n'
            (folder / f"{name}.cmd").write_text(text, encoding="utf-8")
        else:
            path = folder / name
            path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{STANDIN}" {name} "$@"\n', encoding="utf-8")
            path.chmod(0o755)
        monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")
        return sessions.get(name)

    return put


class TestClaude(SessionContract):
    @pytest.fixture
    def tool(self, standin):
        return standin("claude")

    def test_passes_on_what_the_owner_chose(self, open):
        def args(**changes):
            return json.loads(open(**changes).hears("env"))["args"]

        plain = args()
        assert plain[plain.index("--permission-mode") + 1] == "default"
        assert not {"--model", "--effort", "auto"} & set(plain)
        chosen = args(model="haiku", effort="low", permissions="auto")
        for option, value in (("--model", "haiku"), ("--effort", "low"), ("--permission-mode", "auto")):
            assert chosen[chosen.index(option) + 1] == value

    def test_says_so_when_its_parts_cannot_be_loaded(self, tool, start, monkeypatch):
        """Which mustn't keep the rest of ae from working."""
        monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
        assert tool.find()
        with pytest.raises(sessions.AeError, match="couldn't load"):
            tool.start(start)
        assert not program._running

    def test_ae_works_without_loading_them(self):
        code = "import sys, ae.cli, ae.sessions.claude; print('claude_agent_sdk' in sys.modules)"
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        assert done.stdout.strip() == "False", done.stderr


class TestCodex(SessionContract):
    @pytest.fixture
    def tool(self, standin):
        return standin("codex")

    @pytest.mark.parametrize("again", [False, True])
    def test_passes_on_what_the_owner_chose(self, open, folder, again):
        def settings(**changes):
            agent = open(**changes)
            if again:
                agent.hears("say hello")
                agent.session.stop()
                agent = open(agent.session.id, **changes)
            return json.loads(agent.hears("settings"))

        plain = settings()
        assert plain["cwd"] == str(folder)
        assert (plain["approvalPolicy"], plain["sandbox"]) == ("untrusted", "read-only")
        assert "model" not in plain and plain["effort"] is None
        chosen = settings(model="small", effort="low", permissions="auto")
        assert (chosen["approvalPolicy"], chosen["sandbox"]) == ("on-request", "workspace-write")
        assert (chosen["model"], chosen["effort"]) == ("small", "low")

    def test_never_asks_the_owner_for_a_password(self, open):
        agent = open()
        events = agent.turn("secret")
        assert not [event for event in events if event.kind == "asks"]
        assert agent.only("said", events).text == '{"answers": {}}'

    @pytest.mark.parametrize("yes", [True, False])
    def test_asks_for_an_add_on(self, open, yes):
        agent = open()
        agent.answer = sessions.Answer(yes=yes)
        events = agent.turn("addon")
        assert agent.only("asks", events).text == "Allow maps to look up a place?"
        assert agent.only("said", events).text == ("accept" if yes else "decline")


# Ending all that a program started


@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
@pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac tells what's cut loose without its mark")
def test_ends_a_program_of_macos_that_a_command_cut_loose(tmp_path):
    """macOS doesn't show what's in the environment of its own programs, so the mark isn't there."""
    note = tmp_path / "number"
    command = f"sleep 0.3; nohup tail -f /dev/null >/dev/null 2>&1 & echo $! > '{note}'; sleep 0.3"
    code = (
        "import subprocess, sys\n"
        "for line in sys.stdin:\n"
        "    subprocess.run(['/bin/sh', '-c', line], start_new_session=True); print('ran', flush=True)\n"
    )
    heard, ended = [], []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, ended.append)
    one.watch(True)
    one.write(command)
    assert soon(lambda: heard)
    one.watch(False)
    number = int(note.read_text())
    assert soon(lambda: process.is_running(number))

    one.stop()

    assert ended and soon(lambda: not process.is_running(number))


@pytest.mark.skipif(WINDOWS, reason="Windows has no such groups")
def test_leaves_a_group_that_someone_else_has_by_now(tmp_path):
    other = subprocess.Popen(["sleep", "30"], start_new_session=True)
    try:
        code = "import sys; sys.stdin.read()"
        one = program.Program([sys.executable, "-c", code], tmp_path, "a", print, lambda code: None)
        # As if a group of that number had been seen long before that program began.
        one._family._groups[other.pid] = time.monotonic() - 60
        one.stop()
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()


def test_ends_one_that_will_not_end_by_itself(tmp_path, monkeypatch):
    monkeypatch.setattr(program, "ENDS_WITHIN", 0.5)
    code = (
        "import signal, time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN); print('ready', flush=True); time.sleep(60)\n"
    )
    heard, ended = [], []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, ended.append)
    assert soon(lambda: heard)
    one.stop()
    assert len(ended) == 1 and ended[0] != 0


@pytest.mark.skipif(WINDOWS, reason="only `ps` needs this")
def test_reads_how_old_a_program_is():
    assert [program._seconds(age) for age in ("00:05", "02:03:04", "1-02:03:04")] == [5, 7384, 93784]
