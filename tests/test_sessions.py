"""Claude Code and Codex run by ae itself, with stand-ins that speak their protocols.

What needs a real program is in `test_session_programs.py`.
"""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import standin_sessions
from session_contract import InProcess, SessionContract

from ae import sessions
from ae.sessions import claude, codex, program



@pytest.fixture
def in_process(monkeypatch):
    """Has a stand-in for a tool here, in this process."""

    def put(name):
        monkeypatch.setattr(program, "find", Path)
        for module in (claude, codex):
            monkeypatch.setattr(module, "Program", InProcess)
        monkeypatch.setattr(standin_sessions.Agent, "takes", 0.01)
        return sessions.get(name)

    return put


class TestClaude(SessionContract):
    @pytest.fixture
    def tool(self, in_process):
        return in_process("claude")

    def test_passes_on_what_the_owner_chose(self, open):
        def args(**changes):
            return json.loads(open(**changes).hears("args"))

        plain = args()
        assert plain[plain.index("--permission-mode") + 1] == "default"
        assert not {"--model", "--effort", "auto"} & set(plain)
        chosen = args(model="haiku", effort="low", permissions="auto")
        for option, value in (("--model", "haiku"), ("--effort", "low"), ("--permission-mode", "auto")):
            assert chosen[chosen.index(option) + 1] == value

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
        with pytest.raises(sessions.AeError, match="couldn't load"):
            tool.start(start)
        assert not program._running


class TestCodex(SessionContract):
    @pytest.fixture
    def tool(self, in_process):
        return in_process("codex")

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
    ("Write", {"file_path": "a.txt", "content": "all of it"}, "a.txt", "all of it"),
    ("NotebookEdit", {"notebook_path": "a.ipynb", "new_source": "x = 1"}, "a.ipynb", "x = 1"),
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
