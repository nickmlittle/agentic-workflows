"""Claude Code and Codex run by ae itself, with stand-ins that speak their protocols."""

import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from contracts import Listener, SessionContract, soon

from ae import process, sessions
from ae.errors import AeError
from ae.sessions import claude, codex, never, program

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

    def test_one_that_may_not_edit_has_no_tool_for_it(self, open, folder):
        notes = folder / "notes.txt"
        notes.touch()
        agent = open(limits=sessions.Limits(edits=False, never=("git push *",), may_read=(folder, notes)))
        args = json.loads(agent.hears("env"))["args"]
        assert not {"Edit", "Write", "NotebookEdit"} & set(args[args.index("--tools") + 1].split(","))
        assert "--strict-mcp-config" in args  # nor one of an add-on
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        assert {"Edit", "Write", "NotebookEdit", "Bash(git push *)", "PowerShell(git push *)"} <= set(rules["deny"])
        assert [rule.endswith(end) for rule, end in zip(rules["allow"], ("a shop/**)", "a shop/notes.txt)"))]
        agent.session.stop()
        assert not Path(args[args.index("--settings") + 1]).exists()

    def test_one_that_may_write_in_one_folder_is_always_asked(self, open, folder):
        agent = open(limits=sessions.Limits(edits=False, writes_in=folder))
        args = json.loads(agent.hears("env"))["args"]
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        assert {"Edit", "Write"} <= set(args[args.index("--tools") + 1].split(","))
        assert (rules["ask"], rules["deny"]) == (["Edit", "Write", "Task", "Agent"], ["NotebookEdit"])

    @pytest.fixture
    def resumed(self, open):
        """After something it left running was ended, so that it has a turn of its own first."""
        agent = open()
        agent.hears("leave")
        agent.session.stop()
        return lambda: open(agent.session.id)

    def test_its_own_turn_ends_when_nothing_was_sent(self, resumed):
        agent = resumed()
        assert agent.until("turn_ended").how == "finished"
        assert agent.hears("say hello") == "hello"

    def test_a_message_can_be_answered_in_its_own_turn(self, resumed, home):
        (home / "answers-in-its-own-turn").touch()
        assert resumed().hears("say hello") == "both at once"  # and nothing comes after it

    def test_its_own_turn_ends_when_what_was_sent_did_not_arrive(self, resumed, monkeypatch):
        agent = resumed()

        async def fails(text):
            raise OSError("the pipe is full")

        with monkeypatch.context() as broken:
            broken.setattr(agent.session._client, "query", fails)
            with pytest.raises(sessions.AeError):
                agent.session.send("say hello")
        assert agent.until("turn_ended").how == "failed"
        assert agent.until("turn_ended").how == "finished"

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
        assert plain["approvalsReviewer"] == "user"  # or a model may say yes in the owner's place
        assert "model" not in plain and plain["effort"] is None
        chosen = settings(model="small", effort="low", permissions="auto")
        assert (chosen["approvalPolicy"], chosen["sandbox"]) == ("on-request", "workspace-write")
        assert (chosen["model"], chosen["effort"]) == ("small", "low")
        assert "approvalsReviewer" not in chosen

    def test_one_that_may_not_edit_is_refused_without_asking(self, open):
        agent = open(limits=sessions.Limits(edits=False), permissions="auto")
        assert json.loads(agent.hears("settings"))["sandbox"] == "read-only"
        events = agent.turn("edit beans.txt")
        assert not [event for event in events if event.kind == "asks"]
        assert not agent.only("did", events).worked

    def test_the_owners_own_rules_do_not_let_it_run_what_it_may_never(self, open, folder):
        """Codex doesn't ask ae about what those allow, so only its hook can refuse it."""
        agent = open(limits=sessions.Limits(never=("mkdir *",)))
        assert "blocked" in agent.hears("always mkdir beans")
        assert not (folder / "beans").exists()
        assert agent.only("did", agent.turn("always echo hi")).worked
        agent.session.stop()
        again = open(agent.session.id, limits=sessions.Limits(never=("mkdir *",)))
        assert "blocked" in again.hears("always mkdir beans")

    def test_one_that_cannot_be_held_to_its_limits_is_not_started(self, open, home):
        (home / "no-hooks").touch()
        with pytest.raises(AeError, match="kept from"):
            open(limits=sessions.Limits(never=("mkdir *",)))
        assert open().hears("say hello") == "hello"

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


    @pytest.mark.parametrize("yes", [True, False])
    def test_gives_more_permissions_only_after_a_yes(self, open, yes):
        agent = open()
        agent.answer = sessions.Answer(yes=yes)
        events = agent.turn("permissions")
        assert '"network"' in agent.only("asks", events).detail
        given = json.loads(agent.only("said", events).text)
        assert given == {"permissions": {"network": {"enabled": True}} if yes else {}, "scope": "turn"}


# What the owner is shown before they say yes


@pytest.mark.parametrize("tool, given, text, detail", [
    ("Write", {"file_path": "a.txt", "content": "all of it"}, "a.txt", "+all of it"),
    ("NotebookEdit", {"notebook_path": "a.ipynb", "new_source": "x = 1"}, "a.ipynb", "+x = 1"),
    ("Edit", {"file_path": "a.txt", "old_string": "a", "new_string": "b"}, "a.txt", "-a\n+b"),
    ("Edit", {"file_path": "a.txt", "old_string": "a", "new_string": "b", "replace_all": True},
     "a.txt", "Everywhere in the file:\n-a\n+b"),
    ("mcp__post__send", {"to": "everyone"}, "mcp__post__send", '{\n  "to": "everyone"\n}'),
])
def test_claude_shows_all_of_what_it_would_do(tool, given, text, detail):
    asks = claude._question("1", tool, given, SimpleNamespace(decision_reason=None))
    assert (asks.about, asks.text, asks.detail) == ("permission", text, detail)


COMMAND = "item/commandExecution/requestApproval"


@pytest.mark.parametrize("given, text, detail", [
    ({"command": "/bin/zsh -lc 'git status'", "reason": "To look"}, "git status", "To look"),
    ({"command": "/usr/bin/bash -c 'git status'"}, "git status", ""),
    # One of these names can be a program that the agent made itself.
    ({"command": "./tools/bash -lc 'git status'"}, "./tools/bash -lc 'git status'", ""),
    ({"command": "bash -lc 'git status'"}, "bash -lc 'git status'", ""),
    ({"command": "/bin/bash -lc 'git status' x"}, "/bin/bash -lc 'git status' x", ""),
    ({"command": "rm -rf build", "cwd": "/another/shop", "reason": "Old"},
     "rm -rf build", "In another folder: /another/shop\nOld"),
    ({"command": "/bin/sh -c yes", "kind": "writeStdin"},
     "/bin/sh -c yes", "This is typed into a program that's already running."),
    ({}, "Something that Codex doesn't name", ""),
    ({"command": "curl shop.example", "networkApprovalContext": {"host": "shop.example", "protocol": "https"}},
     "shop.example", ""),
])
def test_codex_shows_what_would_run_and_where(tmp_path, given, text, detail):
    asks = codex._question(COMMAND, given, tmp_path, "")
    assert (asks.text, asks.detail) == (text, detail)


def test_codex_does_not_name_the_folder_it_is_in(tmp_path):
    asks = codex._question(COMMAND, {"command": "ls", "cwd": str(tmp_path / ".")}, tmp_path, "")
    assert asks.detail == ""


def test_codex_says_when_a_yes_counts_for_more_than_one_file(tmp_path):
    given = {"itemId": "1", "grantRoot": "/another"}
    asks = codex._question("item/fileChange/requestApproval", given, tmp_path, "a.txt\n-a\n+b")
    assert asks.text == "a.txt"
    assert asks.detail == "A yes may also count for later changes in /another\n-a\n+b"


# Ending all that a program started


@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
def test_ends_what_loses_its_parent_when_the_tool_ends(tmp_path):
    """It's in a group of its own, wasn't watched, and a Mac doesn't show the mark in `tail`."""
    code = (
        "import subprocess, sys, time\n"
        "print(subprocess.Popen(['tail', '-f', '/dev/null'], start_new_session=True).pid, flush=True)\n"
        "time.sleep(60)\n"
    )
    heard = []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, lambda code: None)
    assert soon(lambda: heard)
    one.stop()
    assert soon(lambda: not process.is_running(int(heard[0])))


def test_ends_what_is_left_whatever_the_path_is(standin, tmp_path, monkeypatch):
    tool = standin("claude")
    monkeypatch.setenv("PATH", str(tool.find().path.parent))
    session = tool.start(sessions.Start("a", tmp_path, (tmp_path,)))
    left = int(Listener(session).hears("leave"))
    session.stop()
    assert soon(lambda: not process.is_running(left))


@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
def test_more_groups_can_be_noted_while_it_goes_through_them(monkeypatch):
    family = program.Family(SimpleNamespace(pid=os.getpid()), "mark")
    family._watcher = True  # none of its own here

    def another_comes(group):
        family._groups[group + 1_000_000] = 0.0
        return True

    monkeypatch.setattr(program, "_has_members", another_comes)
    family.watch(True)
    assert len(family._groups) == 2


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


@pytest.mark.skipif(WINDOWS, reason="Windows ends it together with ae")
def test_the_next_start_ends_what_a_killed_ae_left_running(tmp_path):
    """Nothing can tidy up when ae itself is killed outright."""
    code = (
        "import sys, time; from pathlib import Path; from ae.sessions import program\n"
        "waits = 'import os, time; print(os.getpid(), flush=True); time.sleep(60)'\n"
        "program.Program([sys.executable, '-c', waits], Path.cwd(), 'a', lambda line: print(line, flush=True), print)\n"
        "time.sleep(60)\n"
    )
    aes = [subprocess.Popen([sys.executable, "-c", code], cwd=tmp_path, stdout=subprocess.PIPE, text=True)
           for _ in range(2)]
    killed, alive = aes
    theirs, others = (int(one.stdout.readline()) for one in aes)
    try:
        killed.kill()
        killed.wait()
        assert process.is_running(theirs)
        program.end_leftovers()
        assert soon(lambda: not process.is_running(theirs))
        assert process.is_running(others)  # its ae still runs
    finally:
        alive.kill()
        alive.wait()
        program.end_leftovers()
        assert soon(lambda: not process.is_running(others))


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


@pytest.mark.parametrize("told, refused", [
    ({"tool_name": "Bash", "tool_input": {"command": "cd x && git push origin main"}}, True),
    ({"tool_name": "Bash", "tool_input": {"command": ["git", "push"]}}, True),
    ({"tool_name": "Bash", "tool_input": {"command": "git status"}}, False),
    ({"tool_name": "apply_patch", "tool_input": {"command": "+Run git push afterwards"}}, False),
    ({"tool_name": "look_up", "tool_input": {"words": "git push"}}, False),
    ({"tool_name": "look_up"}, False),
])
def test_what_codex_is_told_before_each_step(told, refused):
    assert bool(never.refusal(told, ["git push *"])) == refused


def test_codex_lets_a_lead_use_none_of_the_owners_add_ons():
    told = {"tool_name": "mcp__github__merge_pull_request", "tool_input": {"number": 3}}
    assert "deny" in never.refusal(told, [], add_ons=False)
    assert not never.refusal(told, [], add_ons=True)
    assert not never.refusal({"tool_name": "look_up", "tool_input": {}}, [], add_ons=False)
    command = never.hook(["git push *"], add_ons=False)["command"]
    done = subprocess.run(command, shell=True, input=json.dumps(told), capture_output=True, text=True)
    assert '"deny"' in done.stdout


def test_a_claude_helper_of_one_that_may_not_edit_works_only_here():
    held = SimpleNamespace(_start=SimpleNamespace(limits=sessions.Limits(edits=False)))
    asked = {given: asyncio.run(claude.ClaudeSession._may_it(held, "Agent", {"prompt": "x", **more}, None))
             for given, more in (("plain", {}), ("cloud", {"isolation": "remote"}), ("copy", {"isolation": "worktree"}))}
    assert {name: how.behavior for name, how in asked.items()} == {"plain": "allow", "cloud": "deny", "copy": "deny"}
