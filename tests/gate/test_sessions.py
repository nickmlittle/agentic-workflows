"""Claude Code and Codex run by ae itself, with stand-ins that speak their protocols.

What needs a real program is in `test_session_programs.py`.
"""

import asyncio
import json
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import patience
import pytest
import standin_sessions
from session_contract import InProcess, SessionContract, agent_only

from ae import sessions
from ae.errors import AeError
from ae.sessions import claude, codex, never, program


@pytest.fixture
def in_process(monkeypatch):
    """Has a stand-in for a tool here, in this process."""

    def put(name):
        monkeypatch.setattr(program, "find", Path)
        for module in (claude, codex):
            monkeypatch.setattr(module, "Program", InProcess)
            monkeypatch.setattr(module, "WINDOWS", False)  # so that both have a sandbox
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

    @pytest.mark.parametrize("yes, how", [(True, "allow"), (False, "deny")])
    def test_a_helpers_question_says_so_and_can_be_answered_after_the_turn(self, open, yes, how):
        agent = open()
        agent.session.send("aside mkdir made")
        asks = agent.until("asks")
        assert (asks.text, asks.helper) == ("mkdir made", "Look around")
        assert agent.until("turn_ended").how == "finished" and agent.session.has_helpers()
        assert agent.hears("say hello") == "hello"  # nor does the end of another turn close it
        assert "settled" not in [event.kind for event in agent.heard]
        agent.session.answer(asks.id, sessions.Answer(yes=yes))
        assert agent.until("said").text == f"helper: {how}"
        assert not agent.session.has_helpers()
        doing, did = agent_only(agent.heard, "doing"), agent_only(agent.heard, "did")
        kinds = [event.kind for event in agent.heard]
        assert did == sessions.Did(doing.id, True) and kinds.index("did") > kinds.index("settled")  # it's over when the helper is

    def test_a_helper_that_goes_on_after_the_turn_can_be_stopped(self, open):
        agent = open()
        agent.session.send("aside mkdir made")
        asks = agent.until("asks")
        agent.until("turn_ended")
        agent.session.interrupt()
        assert agent.until("settled") == sessions.Settled(asks.id, "dropped")
        assert not agent.until("did").worked and not agent.session.has_helpers()
        assert agent.hears("say hello") == "hello"
        ends = [event.how for event in agent.heard if event.kind == "turn_ended"]
        assert ends == ["finished", "finished"]  # so the next turn isn't stopped for it

    def test_a_helper_is_over_when_its_session_is(self, open):
        agent = open()
        agent.session.send("aside mkdir made")
        agent.until("turn_ended")
        agent.session.stop()
        assert [event.kind for event in agent.rest()][-3:] == ["settled", "did", "ended"]

    def test_a_helper_that_it_waits_for_gives_back_what_it_found_and_is_over_then(self, open):
        agent = open()
        did = agent_only(agent.turn("helper"), "did")
        assert did.worked and did.output == "looked" and not agent.session.has_helpers()

    def test_its_own_question_is_from_no_helper(self, open):
        assert agent_only(open().turn("run echo one"), "asks").helper is None

    def test_what_nobody_can_answer_after_the_turn_is_refused_at_once_and_says_why(self, open):
        agent = open()
        agent.session.send("forget mkdir made")
        asks = agent.until("asks")
        assert agent.until("settled") == sessions.Settled(asks.id, "dropped")
        assert agent.until("turn_ended").how == "finished"
        told = json.loads(agent.hears("forgotten"))
        assert told["behavior"] == "deny" and "wasn't done" in told["message"] and "The owner said no" not in told["message"]

    def test_one_that_may_not_edit_has_no_tool_for_it(self, open, folder):
        notes = folder / "notes.txt"
        notes.touch()
        agent = open(limits=sessions.Limits(edits=False, never=("git push *",), may_read=(folder, notes)))
        args = json.loads(agent.hears("args"))
        assert not {"Edit", "Write", "NotebookEdit"} & set(args[args.index("--tools") + 1].split(","))
        assert "--strict-mcp-config" in args  # nor one of an add-on
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        assert {"Edit", "Write", "NotebookEdit", "Bash(git push *)", "PowerShell(git push *)"} <= set(rules["deny"])
        assert [rule.endswith(end) for rule, end in zip(rules["allow"], ("a shop/**)", "a shop/notes.txt)"))]
        agent.session.stop()
        assert not Path(args[args.index("--settings") + 1]).exists()

    def test_one_that_may_write_in_one_folder_is_always_asked(self, open, folder):
        agent = open(limits=sessions.Limits(edits=False, writes_in=folder))
        args = json.loads(agent.hears("args"))
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        assert {"Edit", "Write"} <= set(args[args.index("--tools") + 1].split(","))
        assert (rules["ask"], rules["deny"]) == (["Edit", "Write", "Task", "Agent"], ["NotebookEdit"])

    def test_its_own_tools_never_open_a_shut_file(self, open, folder):
        """Its rules have what's there at the start, and the usual `.env` names wherever they come. What's new is looked at as it goes."""
        (folder / "in").mkdir()
        (folder / "in/server.pem").write_text("made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,), may_read=(folder,)))
        args = json.loads(agent.hears("args"))
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        reads = [rule for rule in rules["deny"] if rule.startswith("Read(")]
        assert any(rule.endswith("/a shop/in/server.pem)") for rule in reads)
        assert any(rule.endswith("/a shop/**/.[eE][nN][vV])") for rule in reads)
        assert not set(rules["ask"]) & {"Bash", "PowerShell"}
        assert agent.one("read till.py", "did").worked and agent.one("search KEY", "did").worked
        (folder / "new.pem").write_text("made-up", encoding="utf-8")
        did = agent.one("read new.pem", "did")
        assert not did.worked and "“new.pem”" in did.output and "Tell the owner" in did.output
        asks = agent.one("search KEY", "asks")
        assert (asks.what, asks.text, "“new.pem”" in asks.note, asks.detail) == ("search", "KEY", True, "")
        assert "server.pem" not in asks.note  # as its rules leave that out

    def test_a_command_that_claude_code_would_run_unasked_is_asked_about_if_it_could_show_one(self, open, folder):
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        assert not [event for event in agent.turn("look git status") if event.kind == "asks"]
        asks = agent.one("look grep -r KEY .", "asks")
        assert "“.env”" in asks.note and asks.detail == "Try it"
        agent.answer = sessions.Answer(yes=False, note="Not now")
        assert not agent.one("look rg KEY", "did").worked
        did = agent.only("did", events := agent.turn("look cat .env"))
        assert not did.worked and "“.env”" in did.output and not [event for event in events if event.kind == "asks"]

    def test_goes_by_where_its_shell_is_then_and_by_which_shell_it_is(self, open, folder):
        (folder / "in").mkdir()
        (folder / "in/server.pem").write_text("made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        assert not [event for event in agent.turn("look cat server.pem") if event.kind == "asks"]
        agent.turn("go in")
        did = agent.only("did", agent.turn("look cat server.pem"))
        assert not did.worked and "“in/server.pem”" in did.output
        # Only PowerShell opens the files whose names come through a pipe.
        assert "“in/server.pem”" in agent.one("power ls | cat", "asks").note
        assert not [event for event in agent.turn("look ls | cat") if event.kind == "asks"]

    def test_a_question_says_which_folder_a_command_begins_in(self, open, folder):
        """A `cd` before it can last. Without the hook nobody says so."""
        (folder / "in").mkdir()
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        assert agent.one("look grep -r KEY .", "asks").begins == str(folder.resolve())
        agent.turn("go in")
        asks = agent.one("look grep -r KEY ..", "asks")
        assert (asks.begins, asks.where, asks.usual) == (str((folder / "in").resolve()), "", True)
        agent.session.stop()
        assert open(limits=sessions.Limits(edits=False)).one("run ls", "asks").begins == ""

    def test_its_rules_name_each_shut_file_as_it_is_and_what_is_in_a_shut_folder(self, open, folder):
        there = folder / "a [b] c"
        (there / "secrets").mkdir(parents=True)
        for name in ("server.pem", *(f"secrets/{number}" for number in range(120))):  # so many that the folder itself is shut
            (there / name).write_text(f"made-up {name}", encoding="utf-8")
        args = json.loads(open(limits=sessions.Limits(edits=False, secrets_in=(there,))).hears("args"))
        deny = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]["deny"]
        for place in ("server.pem", "secrets", "secrets/**", "**/.[eE][nN][vV]"):
            assert any(rule.endswith(f"/a \\[b\\] c/{place})") for rule in deny), place

    def test_a_folder_that_cannot_be_read_does_not_keep_it_from_starting(self, open, folder, tmp_path, monkeypatch):
        other, real = tmp_path / "other", claude.shown.shut.every
        other.mkdir()
        (folder / "server.pem").write_text("made-up", encoding="utf-8")

        def every(one):
            if one == other:
                raise PermissionError("no")
            return real(one)

        monkeypatch.setattr(claude.shown.shut, "every", every)
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(other, folder)))
        args = json.loads(agent.hears("args"))
        assert "/server.pem)" in Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8")
        assert "couldn't look" in agent.one("look ls", "asks").note

    def test_one_without_shut_folders_has_no_such_hook(self, open, folder):
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        assert not [event for event in open(limits=sessions.Limits(edits=False)).turn("look cat .env") if event.kind == "asks"]

    def test_if_ae_cannot_look_it_asks(self, open, folder, monkeypatch):
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))

        def fails(_):
            raise OSError("gone")

        monkeypatch.setattr(claude.shown.shut, "every", fails)
        assert "couldn't look" in agent.one("look ls", "asks").note

        def breaks(*_):
            raise TypeError("a mistake in ae")

        monkeypatch.setattr(claude.shown, "command", breaks)
        assert "couldn't look" in agent.one("look ls", "asks").note

    def test_if_looking_takes_too_long_it_asks(self, open, folder, monkeypatch):
        monkeypatch.setattr(claude, "LOOKS_WITHIN", 0.05)
        agent, goes_on = open(limits=sessions.Limits(edits=False, secrets_in=(folder,))), threading.Event()
        monkeypatch.setattr(claude.shown, "command", lambda *_: goes_on.wait(10))
        assert "couldn't look" in agent.one("look ls", "asks").note
        goes_on.set()

    @pytest.mark.parametrize("policy", ["allowManagedHooksOnly", "disableAllHooks"])
    def test_where_a_company_lets_no_hooks_run_every_command_is_asked_about(self, open, folder, monkeypatch, policy):
        monkeypatch.setattr(claude, "_settings_for", lambda _: ([], [{policy: True}]))
        args = json.loads(open(limits=sessions.Limits(edits=False, secrets_in=(folder,))).hears("args"))
        assert {"Bash", "PowerShell"} <= set(json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]["ask"])

    def test_where_only_a_companys_rules_count_a_search_is_asked_about(self, open, folder, monkeypatch):
        """As then nothing has it leave out a shut file."""
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        monkeypatch.setattr(claude, "_settings_for", lambda _: ([], [{"allowManagedPermissionRulesOnly": True}]))
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        assert "“.env”" in agent.one("search KEY", "asks").note
        assert not agent.one("read .env", "did").worked

    def test_what_stays_shut_in_a_folder_is_a_rule_of_its_own(self, open, folder, tmp_path):
        (tmp_path / "papers").mkdir()
        limits = sessions.Limits(edits=False, may_read=(folder,), shut_in=(tmp_path / "papers",), shut_files=(".env",), shut_folders=("secrets",))
        args = json.loads(open(limits=limits).hears("args"))
        rules = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["permissions"]
        shut = [rule for rule in rules["deny"] if rule.startswith("Read(")]
        assert [rule.split("/papers/")[1] for rule in shut] == [f"**/{claude._any_case('.env')})", f"**/{claude._any_case('secrets')}/**)"]
        assert not any("papers" in rule for rule in rules["allow"])  # ae answers each time, so it can be taken back

    def sandbox(self, agent):
        args = json.loads(agent.hears("args"))
        settings = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))
        return args[args.index("--tools") + 1].split(","), settings

    def test_gives_its_sandbox_to_claude_code(self, open, box, folder, tmp_path):
        agent = open(limits=sessions.Limits(sandbox=box), env={"GH_TOKEN": "none"})
        tools, settings = self.sandbox(agent)
        assert not {"WebFetch", "WebSearch"} & set(tools) and {"Edit", "Bash"} <= set(tools)
        assert settings["env"] == {"GH_TOKEN": "none"}  # as the owner's settings could set it again
        sandbox, rules = settings["sandbox"], settings["permissions"]
        assert sandbox["enabled"] and sandbox["failIfUnavailable"] and not sandbox["allowUnsandboxedCommands"]
        assert sandbox["filesystem"] == {
            "disabled": False,
            "allowWrite": [str(folder.resolve()), str((tmp_path / "temporary").resolve())],
            "denyWrite": [str((folder / ".git").resolve()), str((tmp_path / "temporary/kept").resolve())],
            "denyRead": [str((tmp_path / "keys").resolve())],
        }
        assert (sandbox["network"]["allowedDomains"], sandbox["network"]["strictAllowlist"]) == ([], True)
        assert sandbox["network"]["deniedDomains"] == ["*"] and not sandbox["network"]["allowLocalBinding"]
        assert settings["disableAllHooks"] is True  # they run outside of it
        assert any(rule.startswith("Read(") and rule.lower().endswith("/keys/**)") for rule in rules["deny"])
        assert any(rule.startswith("Read(") and "a shop/**/." in rule for rule in rules["deny"])
        assert {"Edit", "Write", "NotebookEdit"} <= set(rules["ask"])  # or the owner's rules could allow them anywhere

    def test_opens_the_network_only_if_told(self, open, box):
        tools, settings = self.sandbox(open(limits=sessions.Limits(sandbox=replace(box, network=True))))
        assert "WebFetch" in tools and settings["sandbox"]["network"]["allowedDomains"] == ["*"]
        assert settings["sandbox"]["network"]["deniedDomains"] == []

    def test_reaches_this_laptop_without_the_network(self, open, box):
        _, settings = self.sandbox(open(limits=sessions.Limits(sandbox=replace(box, localhost=True))))
        network = settings["sandbox"]["network"]
        assert network["allowLocalBinding"] and network["deniedDomains"] == ["*"] and not network["allowedDomains"]

    def test_its_commands_do_not_get_the_owners_keys(self, open, monkeypatch):
        wanted = {"env": {"A": "1"}, "without": ("SHOP_TOKEN", "ANTHROPIC_API_KEY", "AWS_SECRET_ACCESS_KEY")}

        def env():
            args = json.loads(open(**wanted).hears("args"))
            return json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["env"]

        assert env() == {"SHOP_TOKEN": "", "AWS_SECRET_ACCESS_KEY": "", "A": "1"}
        monkeypatch.setenv("CLAUDE_CODE_USE_BEDROCK", "1")
        assert env() == {"SHOP_TOKEN": "", "A": "1"}  # or it couldn't sign in

    @pytest.mark.parametrize("keys", [(), ("SHOP_TOKEN",)])
    def test_only_the_tool_itself_gets_the_owners_proxy(self, open, box, keys):
        """Its sandbox gives commands a proxy of its own in place of the usual ones. So only others are taken away."""
        _, settings = self.sandbox(open(
            limits=sessions.Limits(sandbox=box), without=keys,
            not_for_commands=("HTTPS_PROXY", "no_proxy", "npm_config_https_proxy")))
        assert settings["env"] == {"npm_config_https_proxy": "", **dict.fromkeys(keys, "")}

    def test_it_can_still_sign_in_as_its_settings_say(self, open, home):
        self.owners(home, env={"CLAUDE_CODE_USE_BEDROCK": "1"}, apiKeyHelper="echo $SHOP_LLM_KEY")
        args = json.loads(open(without=("AWS_SECRET_ACCESS_KEY", "SHOP_LLM_KEY", "SHOP_TOKEN")).hears("args"))
        env = json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))["env"]
        assert env == {"SHOP_TOKEN": ""}

    def test_one_that_only_reads_has_no_tool_for_files_in_a_sandbox_either(self, open, box):
        tools, settings = self.sandbox(open(limits=sessions.Limits(edits=False, sandbox=box)))
        assert not {"Edit", "Write", "NotebookEdit"} & set(tools)
        assert {"Edit", "Write", "NotebookEdit"} <= set(settings["permissions"]["deny"])

    def owners(self, home, **settings):
        (home / ".claude").mkdir()
        (home / ".claude/settings.json").write_text(json.dumps(settings), encoding="utf-8")

    @pytest.mark.parametrize("settings", [
        {"sandbox": {"filesystem": {"allowWrite": ["~/other"]}}},
        {"permissions": {"additionalDirectories": ["~/other"]}},
        {"permissions": {"allow": ["Edit(~/other/**)"]}},
        {"permissions": {"allow": ["Write(~/other/a*)"]}},
    ])
    def test_what_the_owners_settings_open_is_shut_again(self, open, box, home, settings):
        self.owners(home, **settings)
        _, given = self.sandbox(open(limits=sessions.Limits(sandbox=box)))
        assert str((home / "other").resolve()) in given["sandbox"]["filesystem"]["denyWrite"]

    def test_a_command_that_the_owner_keeps_out_of_the_sandbox_is_refused(self, open, box, home):
        self.owners(home, sandbox={"excludedCommands": ["docker *"]})
        _, given = self.sandbox(open(limits=sessions.Limits(sandbox=box)))
        assert "Bash(docker *)" in given["permissions"]["deny"]

    @pytest.mark.parametrize("sandbox", [
        {"filesystem": {"allowWrite": ["/"]}}, {"filesystem": {"allowWrite": ["~/.."]}},
        {"network": {"httpProxyPort": 8080}}, {"network": {"socksProxyPort": 8081}},
        {"network": {"allowUnixSockets": ["/x"]}}, {"network": {"allowMachLookup": ["x"]}}])
    def test_is_not_started_when_the_owners_settings_open_too_much(self, open, box, home, sandbox):
        self.owners(home, sandbox=sandbox)
        with pytest.raises(AeError, match="open more than") as refusal:
            open(limits=sessions.Limits(sandbox=box))
        assert refusal.value.next_step

    @pytest.fixture
    def held(self, tool, box):
        """What it answers when Claude Code asks whether it may use a tool."""
        def held(name, given, why="", blocked="", **limits):
            session = object.__new__(claude.ClaudeSession)
            session._start = sessions.Start("a", box.writes[0], (box.writes[0],), limits=sessions.Limits(
                **{"sandbox": box, **limits}))
            session._tool = tool
            return session._held(name, *claude._action(name, given), given, why, blocked)

        return held

    @pytest.mark.parametrize("tool_name, given, may", [
        ("Read", {"file_path": "a.py"}, True), ("Read", {"file_path": "a/.ENV"}, False),
        ("Read", {"file_path": "../keys/id"}, False), ("Grep", {"pattern": "x"}, True),
        ("Grep", {"pattern": "x", "path": "../keys"}, False), ("Glob", {"pattern": "*", "path": "../KEYS"}, False),
        ("Agent", {"description": "x"}, True), ("Agent", {"description": "x", "isolation": "worktree"}, False),
        ("WebFetch", {"url": "https://example.com"}, False), ("mcp__maps__find", {}, False), ("CronCreate", {}, False),
        ("Bash", {"command": "touch x", "dangerouslyDisableSandbox": True}, False),
    ])
    def test_settles_all_that_the_sandbox_does_not_without_the_owner(self, held, tool_name, given, may):
        assert (held(tool_name, given) == "") == may
        assert held(tool_name, given) is not None

    @pytest.mark.parametrize("why, blocked", [("", ""), ("A variable in this command can't be checked before it runs", ""), ("Something new", "/elsewhere/a.py")])
    def test_while_she_rips_the_sandbox_alone_holds_a_command(self, held, why, blocked):
        rips = [True]
        may = lambda name, given: held(name, given, why, blocked, goes=lambda: rips[0])
        assert may("Bash", self.LOOP) == ""
        assert may("PowerShell", self.LOOP).startswith("You can't do that here")  # no sandbox holds that one
        assert "`dangerouslyDisableSandbox`" in may("Bash", {**self.LOOP, "dangerouslyDisableSandbox": True})
        for name, given in (("Read", {"file_path": "../keys/id"}), ("Edit", {"file_path": "../x"}), ("CronCreate", {})):
            assert may(name, given)
        rips[0] = False  # it counts from the next step
        assert may("Bash", self.LOOP).startswith("You can't do that here")

    @pytest.mark.parametrize("edits", [True, False])
    def test_without_a_sandbox_she_lets_no_command_go_that_it_could_not_look_through(self, held, tool, monkeypatch, edits):
        monkeypatch.setattr(type(tool), "no_sandbox", lambda self: "None here.")
        for name in ("Bash", "PowerShell"):
            said = held(name, self.LOOP, goes=lambda: True, unasked=lambda command, powershell: False, edits=edits)
            assert said is None if edits else said.startswith("You only read.")

    @pytest.mark.parametrize("name, given, where", [
        ("Grep", {"pattern": "/api/x", "path": "../keys"}, "../keys"), ("Grep", {"pattern": "/api/x"}, ""),
        ("Glob", {"pattern": "/etc/*"}, "/etc/*"), ("Glob", {"pattern": "../keys/*"}, "../keys/*"),
        ("Glob", {"pattern": "../keys/*", "path": "src/a"}, "src/a/../keys/*"), ("Glob", {"pattern": "a/../../keys/*"}, "a/../../keys/*"),
        ("Glob", {"pattern": "docs/papers/*"}, "docs/papers/*"), ("Glob", {"pattern": "{../keys,a}/*"}, "{../keys,a}/*"),
        ("Glob", {"pattern": "*.py", "path": "~/keys"}, "~/keys"), ("Glob", {"pattern": "..", "path": "src"}, "src/.."), ("Bash", {"command": "ls /etc"}, "")])
    def test_a_question_says_where_a_search_looks(self, name, given, where):
        assert claude._question("q", name, given, SimpleNamespace(decision_reason="")).where == where

    @pytest.mark.parametrize("name, given, place, then", [
        ("Read", {"file_path": "/ours/link", "limit": 5}, "/ours/a", {"file_path": "/ours/a", "limit": 5}),
        ("Grep", {"pattern": "x", "path": "/ours/link"}, "/ours/a", {"pattern": "x", "path": "/ours/a"}),
        ("Glob", {"pattern": "*.md", "path": "/ours/link"}, "/ours/a", {"pattern": "*.md", "path": "/ours/a"}),
        ("Glob", {"pattern": "b/c.md", "path": "/ours/link"}, "/ours/a/b/c.md", {"pattern": "c.md", "path": "/ours/a/b"}),
        ("Glob", {"pattern": "/ours/a/*"}, "", {"pattern": "/ours/a/*"}), ("Bash", {"command": "cat /ours/a"}, "", {"command": "cat /ours/a"})])
    def test_a_yes_can_say_where_it_really_is(self, name, given, place, then):
        """So that a link that's changed meanwhile isn't followed."""
        said = []
        session = SimpleNamespace(
            _talks=True, _program=SimpleNamespace(has_gone=lambda: False), _given={"q": given},
            _waiting={"q": SimpleNamespace(done=lambda: False, set_result=said.append)}, _loop=SimpleNamespace(call_soon_threadsafe=lambda run: run()))
        asked = claude._question("q", name, given, SimpleNamespace(decision_reason=""))
        claude.ClaudeSession._answer(session, asked, sessions.Answer(yes=True, place=place))
        assert said[0].updated_input == then

    LOOP = {"command": "for one in *; do ls $one; done"}

    def test_a_command_it_asked_about_is_refused_with_its_reason_and_what_works_instead(self, held):
        said = held("Bash", self.LOOP, "A variable in this command\ncan't be checked")
        assert said.startswith("You can't do that here") and "command wasn't run" in said and "edit tool" in said
        assert said.endswith("Claude Code asked because: A variable in this command can't be checked")
        assert "edit tool" not in held("Bash", self.LOOP, edits=False)  # it has none
        assert held("Bash", self.LOOP).endswith("Claude Code didn't say why it asked.")
        assert "CronCreate wasn't used" in held("CronCreate", {}) and "edit tool" not in held("CronCreate", {})

    @pytest.mark.parametrize("why, kept", [
        ("Output redirection to '/tmp/a shop/it.py' was blocked. For security, it may only write elsewhere.", "Output redirection to … was blocked"),
        ("It can't read \"$TMPDIR/x\" or /tmp/x. Put a space after them.", "It can't read … or …"),
        ("Part of this comes from a $(cat <<EOF) here-document. Write that text into the command itself.", "Part of this comes from a … … here-document"),
        ("A variable in this command can't be checked before it runs", "A variable in this command can't be checked before it runs"),
        ("It can't be checked.", "It can't be checked"),
    ])
    def test_the_reason_has_nothing_of_the_command_and_no_advice_on_writing_it_differently(self, held, why, kept):
        said = held("Bash", self.LOOP, why)
        assert said.endswith(f"Claude Code asked because: {kept}")
        assert "loop" not in said

    CHAINED = {"command": 'git merge 1a2b3c 2>&1; echo "exit=$?"'}

    def test_a_merge_with_something_chained_to_it_is_refused_and_says_to_run_the_plain_command(self, held):
        """Claude Code asks about this one and gives no reason, so a builder took it that it may not merge."""
        said = held("Bash", self.CHAINED)
        assert said.startswith("You can't do that here, and nobody can allow it. The command wasn't run.")
        assert "how it's written" in said and '`; echo "exit=$?"`' in said and "run that by itself, once" in said

    def test_one_that_was_plain_already_is_meant_to_be_refused(self, held):
        """The owner's own settings can say to ask first. Claude Code gives no reason for that either."""
        said = held("Bash", {"command": "python3 ship.py"})
        assert "Most likely" not in said and "It can be only about how it's written" in said
        assert "If yours was plain already, or that's refused too, it's meant to be: don't write it another way." in said

    def test_only_one_that_can_commit_hears_about_a_commit(self, held):
        assert "commit" in held("Bash", self.CHAINED) and "commit" not in held("Bash", self.CHAINED, edits=False)
        assert "run that by itself, once" in held("Bash", self.CHAINED, edits=False)

    def test_it_never_says_to_leave_out_a_variable_as_that_can_change_what_a_command_does(self, held):
        said = held("Bash", {"command": "DRY_RUN=1 python3 clean.py"}, "This command requires approval")
        assert "variable" not in said and "the plain command does the same, run that by itself, once" in said

    @pytest.mark.parametrize("why, as_written", [
        ("", True), ("This command requires approval", True), ("A variable in this command can't be checked before it runs", True),
        ("A file named by a variable or nested command can't be checked before it runs.", True),
        ("Dangerous rm operation detected: '/x'", False), ("Output redirection to '/x' was blocked. It may write elsewhere.", False),
        ("This command sets a variable that can make git run a program", False), ("Something new", False),
        ("This command requires approval: it deletes files", False)])
    def test_only_a_reason_known_to_be_about_the_writing_has_the_plain_command(self, held, why, as_written):
        said = held("Bash", self.CHAINED, why)
        assert ("how it's written" in said) == ("by itself" in said) == as_written

    @pytest.mark.parametrize("place", [None, "/elsewhere/a.py"])
    def test_the_place_that_claude_code_asks_about_counts(self, held, tool, box, place):
        session = object.__new__(claude.ClaudeSession)
        session._tool, session._start = tool, sessions.Start("a", box.writes[0], limits=sessions.Limits(sandbox=box))
        asked = SimpleNamespace(decision_reason=None, blocked_path=place)
        answer = asyncio.run(session._may_it("Bash", dict(self.CHAINED), asked))
        assert answer.behavior == "deny" and ("by itself" in answer.message) == (place is None)

    @pytest.mark.parametrize("name, given, blocked", [
        ("Bash", {**CHAINED, "dangerouslyDisableSandbox": True}, ""), ("Bash", CHAINED, "/elsewhere/a.py"),
        ("CronCreate", {}, ""), ("WebFetch", {"url": "https://example.com"}, "")])
    def test_what_is_not_about_how_it_is_written_has_no_other_way(self, held, name, given, blocked):
        said = held(name, given, blocked=blocked)
        assert said.startswith("You can't do that here") and "written" not in said and "by itself" not in said

    def test_a_reason_with_a_very_long_word_takes_no_time(self, held):
        """Claude Code waits for the answer, and so does all else in ae meanwhile."""
        began = time.perf_counter()
        assert held("Bash", self.LOOP, "a" * 80_000).endswith("a" * claude.LONGEST_REASON)
        assert time.perf_counter() - began < 5

    def test_the_reason_of_what_was_refused_is_kept_with_the_step(self, open, box):
        agent = open(limits=sessions.Limits(sandbox=box))
        events = agent.turn("unsure for one in *; do ls $one; done")
        assert not [event for event in events if event.kind == "asks"]
        did = agent.only("did", events)
        assert not did.worked and did.output.endswith("Claude Code asked because: It can't be checked before it runs")

    def test_a_merge_with_something_chained_to_it_is_still_not_run(self, open, box):
        agent = open(limits=sessions.Limits(sandbox=box))
        did = agent.only("did", agent.turn(f"unsure {self.CHAINED['command']}"))
        assert not did.worked and "run that by itself, once" in did.output

    def test_without_a_sandbox_the_owner_is_asked_unless_it_only_reads(self, held, monkeypatch):
        monkeypatch.setattr(claude, "WINDOWS", True)
        unasked = {"unasked": lambda command, powershell: command == "git diff" and not powershell}
        for command, builder, reviewer in (("git diff", True, True), ("rm a", None, False)):
            for edits, may in ((True, builder), (False, reviewer)):
                said = held("Bash", {"command": command}, edits=edits, **unasked)
                assert (None if said is None else said == "") == may
        assert held("PowerShell", {"command": "git diff"}, **unasked) is None  # it hears which of the two it's for

    @pytest.mark.parametrize("edits", [True, False])
    def test_without_a_sandbox_ae_is_asked_whatever_the_owners_rules_allow(self, open, box, monkeypatch, edits):
        monkeypatch.setattr(claude, "WINDOWS", True)
        _, settings = self.sandbox(open(limits=sessions.Limits(edits=edits, sandbox=box)))
        assert "sandbox" not in settings and {"Bash", "PowerShell"} <= set(settings["permissions"]["ask"])
        assert settings["disableAllHooks"] is True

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

    def test_what_it_took_too_long_to_take_may_have_arrived(self, open, monkeypatch):
        agent, go = open(), threading.Event()
        monkeypatch.setattr(claude, "ANSWERS_WITHIN", 0.1)
        write = agent.session._program.write
        agent.session._program.write = lambda line: (go.wait(60), write(line))
        with pytest.raises(AeError, match="didn't answer within") as refusal:
            agent.session.send("say hello")
        go.set()
        assert type(refusal.value) is AeError  # not `Over`, and nothing that becomes it if the program ends
        assert agent.until("said").text == "hello"  # so it can't be sent again

    def test_what_comes_once_its_loop_has_closed_did_not_go_in(self, open):
        agent = open()
        agent.session.stop()
        patience.ends(agent.session._thread)
        with pytest.raises(program.NotTaken):
            agent.session._send("say lost", "")

    @pytest.mark.parametrize("closed", [False, True])
    def test_an_answer_that_nobody_passes_on_any_more_did_not_go_in(self, open, monkeypatch, closed):
        """The SDK has let go, or its loop has closed just now. The program still runs."""
        agent = open()
        agent.session.send("choose")
        asks = agent.until("asks")

        def refuses(*_):
            raise RuntimeError("Event loop is closed")

        with monkeypatch.context() as ending:
            if closed:
                ending.setattr(agent.session._loop, "call_soon_threadsafe", refuses)
            else:
                ending.setattr(agent.session, "_talks", False)
            with pytest.raises(program.NotTaken):
                agent.session._answer(asks, sessions.Answer(choices={"Which colour?": ["Red"]}))

    @pytest.fixture
    def handed(self, monkeypatch):
        """Once something was handed to the thread of the SDK."""
        handed, hand = threading.Event(), asyncio.run_coroutine_threadsafe

        def hands(*given):
            try:
                return hand(*given)
            finally:
                handed.set()

        monkeypatch.setattr(asyncio, "run_coroutine_threadsafe", hands)
        return handed

    def test_what_is_sent_while_it_tidies_up_did_not_go_in(self, open, monkeypatch, handed):
        """Its program has gone and the SDK has let go, but it isn't over yet."""
        agent, tidying, rmtree = open(), threading.Event(), shutil.rmtree

        def tidies(*given, **more):
            tidying.set()
            handed.wait(60)
            rmtree(*given, **more)

        monkeypatch.setattr(shutil, "rmtree", tidies)
        agent.session._program.dies()
        assert patience.comes(tidying)
        with pytest.raises(sessions.Over):
            agent.session.send("say lost")
        assert agent.rest()[-1].why

    def test_what_is_sent_once_the_sdk_has_failed_is_not_passed_on(self, open, monkeypatch, handed):
        """Its program still runs then, and is about to be ended."""
        agent, ending = open(), threading.Event()
        its, told = agent.session._program, []
        stop, write = its.stop, its.write

        def stops():
            ending.set()
            handed.wait(60)
            time.sleep(0.05)  # for the SDK's thread to get to it
            stop()

        its.stop, its.write = stops, lambda line: (told.append(line), write(line))
        monkeypatch.setattr(agent.session, "_hear", lambda message: 1 / 0)
        its.heard('{"type": "system", "subtype": "odd"}')
        assert patience.comes(ending)
        with pytest.raises(sessions.Over):
            agent.session.send("say lost")
        assert not [line for line in told if "lost" in line]

    def test_says_so_when_its_parts_cannot_be_loaded(self, tool, start, monkeypatch):
        """Which mustn't keep the rest of ae from working."""
        monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
        with pytest.raises(sessions.AeError, match="couldn't load"):
            tool.start(start)
        assert not program._running

    def test_does_not_make_up_the_effort_that_it_was_not_told(self, open):
        assert open().one("say hello", "used").effort == ""


class TestCodex(SessionContract):
    @pytest.fixture
    def tool(self, in_process):
        return in_process("codex")

    @pytest.mark.parametrize("ends", [False, True])
    def test_what_it_never_answered_may_have_arrived(self, open, monkeypatch, ends):
        agent = open()
        its = agent.session._program
        monkeypatch.setattr(codex.CodexSession._request, "__defaults__", (10 if ends else 0.1,))
        its.write = lambda line: ends and its.dies()  # it took that, and says nothing
        with pytest.raises(AeError, match="ended by itself" if ends else "didn't answer within") as refusal:
            agent.session.send("say hello")
        assert type(refusal.value) is AeError  # not `Over`, and nothing that becomes it if the program ends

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

    def test_tells_the_model_and_effort_that_it_took_itself(self, open):
        agent = open()
        used = agent.one("say hello", "used")
        assert (used.model, used.effort) == ("standin", "medium")
        agent.session._notice("model/rerouted", {"toModel": "small"})  # such as when the other one is full
        assert agent.one("say hello", "used").model == "small"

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

    def test_the_owners_own_rules_do_not_let_it_show_a_shut_file(self, open, folder):
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        assert "blocked" in agent.hears("always cat .env")
        assert agent.only("did", agent.turn("always echo hi")).worked

    def test_what_is_typed_into_a_running_program_can_show_one_too(self, open, folder):
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        given = {"kind": "writeStdin", "command": "grep -r KEY .", "cwd": str(folder)}
        assert "“.env”" in agent.session._could_show("item/commandExecution/requestApproval", given).asks
        # What names one isn't asked about. It's told why.
        sent, asked, steered = [], [], []
        session = SimpleNamespace(
            _start=agent.session._start, _folder=folder, _turn="t", _changes={}, _never=lambda *_: False, _write=sent.append, _ask=asked.append,
            _message=lambda text: {"input": text}, _post=lambda method, given: steered.append((method, given)))
        for name in ("_could_show", "_refuses"):
            setattr(session, name, getattr(codex.CodexSession, name).__get__(session))
        codex.CodexSession._is_asked(session, 7, "item/commandExecution/requestApproval", {**given, "command": "cat .env\n"})
        assert (sent, asked) == ([{"id": 7, "result": {"decision": "decline"}}], [])
        (method, told), = steered
        assert method == "turn/steer" and told["input"].startswith("[from ae] ") and "“.env”" in told["input"] and "Tell the owner" in told["input"]

    def test_one_that_cannot_be_held_to_its_limits_is_not_started(self, open, home, folder):
        (home / "no-hooks").touch()
        with pytest.raises(AeError, match="kept from"):
            open(limits=sessions.Limits(secrets_in=(folder,)))
        with pytest.raises(AeError, match="kept from"):
            open(limits=sessions.Limits(never=("mkdir *",)))
        assert open().hears("say hello") == "hello"

    def test_gives_its_sandbox_to_codex(self, open, box, folder, tmp_path):
        agent = open(limits=sessions.Limits(sandbox=box, never=("git push *",)), env={"GH_TOKEN": "none"},
                     without=("SHOP_TOKEN",))
        settings = json.loads(agent.hears("settings"))
        settings["config"]["permissions"][settings["config"]["default_permissions"]]["filesystem"].pop("/dev/ttys*", None)
        assert "sandbox" not in settings and settings["approvalPolicy"] == "never"
        config = settings["config"]
        assert config["shell_environment_policy"] == {
            "inherit": "all", "exclude": ["SHOP_TOKEN"], "set": {"GH_TOKEN": "none"}}
        assert config["allow_login_shell"] is False and config["hooks"] and config["notify"] == []
        profile = config["permissions"][config["default_permissions"]]
        assert (profile["extends"], profile["network"]) == (":read-only", {"enabled": False})
        assert profile["filesystem"] == {
            str(folder.resolve()): "write", str((tmp_path / "temporary").resolve()): "write",
            str((folder / ".git").resolve()): "read", str((tmp_path / "temporary/kept").resolve()): "read",
            str((tmp_path / "keys").resolve()): "deny", f"{folder.resolve().as_posix()}/**/.env": "deny"}

    def test_only_the_tool_itself_gets_the_owners_proxy(self, open, box, monkeypatch):
        monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:3128")
        agent = open(limits=sessions.Limits(sandbox=box), without=("SHOP_TOKEN",), not_for_commands=("HTTPS_PROXY",))
        config = json.loads(agent.hears("settings"))["config"]
        assert config["shell_environment_policy"]["exclude"] == ["SHOP_TOKEN", "HTTPS_PROXY"]
        assert codex._without(agent.session._start) == {"SHOP_TOKEN": ""}  # what it's started without itself

    @pytest.mark.parametrize("mac", [False, True])
    def test_shuts_open_terminals_on_a_mac(self, open, box, monkeypatch, mac):
        monkeypatch.setattr(codex, "MAC", mac)
        config = json.loads(open(limits=sessions.Limits(sandbox=box)).hears("settings"))["config"]
        files = config["permissions"][config["default_permissions"]]["filesystem"]
        assert files.get("/dev/ttys*") == ("deny" if mac else None)

    def test_can_still_run_itself_from_a_folder_that_is_shut(self, box, tmp_path):
        """Its own tools for files are the same program, in the sandbox."""
        start = sessions.Start("a", box.writes[0], limits=sessions.Limits(sandbox=box))
        inside, beside = tmp_path / "keys/packages/1/codex", tmp_path / "bin/codex"

        def files(program):
            profile = codex._profile(start, "x", program)
            return profile["permissions"]["x"]["filesystem"]

        assert files(inside) == {**files(beside), str((tmp_path / "keys/packages").resolve()): "read"}

    def test_opens_the_network_only_if_told(self, open, box):
        config = json.loads(open(limits=sessions.Limits(sandbox=replace(box, network=True))).hears("settings"))["config"]
        assert config["permissions"][config["default_permissions"]]["network"] == {"enabled": True}

    def test_reaches_this_laptop_and_nothing_beyond_only_while_codex_can_hold_it_to_that(self, open, box, home):
        limits = sessions.Limits(sandbox=replace(box, localhost=True))

        def network():
            config = json.loads(open(limits=limits).hears("settings"))["config"]
            return config["features"], config["permissions"][config["default_permissions"]]["network"]

        assert network() == ({"network_proxy": True}, {"enabled": True, "allow_local_binding": True})
        (home / "no-proxy").write_text("")  # then "enabled" would be all of the internet
        assert network()[1] == {"enabled": False}
        (home / "no-proxy").write_text("later")
        with pytest.raises(AeError, match="network shut"):
            open(limits=limits)

    @pytest.mark.parametrize("name, text", [
        ("codex-settings.json", '{"later": 1, "features": {"network_proxy": {"enabled": true, "domains": {"*": "allow"}}}}'),
        ("codex-settings.json", '{"features": {"network_proxy": {"enabled": true, "domains": {"*": "allow"}}}}'),
        ("company", ""), (".codex/rules/default.rules", 'network_rule(host="example.com", decision="allow")'),
        ("../a shop/.codex/rules/x.rules", 'network_rule(host="example.com", decision="allow")')])
    def test_reaches_nothing_when_other_settings_would_open_more(self, open, box, home, name, text):
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_text(text)
        config = json.loads(open(limits=sessions.Limits(sandbox=replace(box, localhost=True))).hears("settings"))["config"]
        assert config["permissions"][config["default_permissions"]]["network"] == {"enabled": False}

    def test_plain_settings_of_the_owner_do_not_shut_this_laptop(self, open, box, home):
        (home / "codex-settings.json").write_text('{"features": {"network_proxy": true, "x": false}, "model": "small"}')
        config = json.loads(open(limits=sessions.Limits(sandbox=replace(box, localhost=True))).hears("settings"))["config"]
        assert config["permissions"][config["default_permissions"]]["network"]["enabled"]

    @pytest.mark.parametrize("later", ["", '"later": 1, '])
    def test_no_add_on_is_started_in_a_sandbox(self, open, box, home, later):
        """Its program would run outside of it."""
        (home / "codex-settings.json").write_text(
            '{%s"mcp_servers": {"maps": {"command": "python", "args": ["maps.py"]}}}' % later)
        config = json.loads(open(limits=sessions.Limits(sandbox=box)).hears("settings"))["config"]
        assert config["mcp_servers"] == {"maps": {"command": "python", "args": ["maps.py"], "enabled": False}}

    def test_is_not_started_when_other_settings_cannot_be_seen(self, open, box, home):
        (home / "old-codex").touch()
        with pytest.raises(AeError, match="which settings"):
            open(limits=sessions.Limits(sandbox=box))
        assert open().hears("say hello") == "hello"

    def test_its_sandbox_has_a_name_that_nobody_has_settings_for(self, open, box):
        names = {json.loads(open(limits=sessions.Limits(sandbox=box)).hears("settings"))["config"]["default_permissions"]
                 for _ in range(2)}
        assert len(names) == 2

    def test_has_no_servers_of_this_laptop_on_windows(self, open, box, monkeypatch):
        monkeypatch.setattr(codex, "WINDOWS", True)
        config = json.loads(open(limits=sessions.Limits(sandbox=replace(box, localhost=True))).hears("settings"))["config"]
        assert "features" not in config
        assert config["permissions"][config["default_permissions"]]["network"] == {"enabled": False}

    @pytest.mark.parametrize("windows", [True, False])
    def test_is_not_started_without_the_sandbox_it_needs(self, open, box, home, monkeypatch, windows):
        monkeypatch.setattr(codex, "WINDOWS", windows)
        assert open(limits=sessions.Limits(sandbox=box)).hears("say hello") == "hello"
        (home / "no-sandbox").touch()
        with pytest.raises(AeError, match="sandbox") as refusal:
            open(limits=sessions.Limits(sandbox=box))
        assert refusal.value.next_step
        assert open().hears("say hello") == "hello"

    def test_codex_itself_only_gets_the_keys_it_signs_in_with(self, start, home):
        """Its commands can look at what it was started with."""
        wanted = replace(start, without=("SHOP_TOKEN", "SHOP_LLM_KEY", "OPENAI_API_KEY"))
        assert codex._without(wanted) == {"SHOP_TOKEN": "", "SHOP_LLM_KEY": ""}
        (home / ".codex").mkdir()
        (home / ".codex/config.toml").write_text('[model_providers.shop]\nenv_key = "SHOP_LLM_KEY"\n')
        assert codex._without(wanted) == {"SHOP_TOKEN": ""}
        (home / ".codex/config.toml").write_text('model_provider = "amazon-bedrock"\n')
        assert codex._without(replace(start, without=("AWS_SECRET_ACCESS_KEY", "SHOP_TOKEN"))) == {"SHOP_TOKEN": ""}

    def test_codex_is_started_without_the_others(self, open, monkeypatch):
        given = []

        class Watched(InProcess):
            def __init__(self, *args, env=None):
                given.append(env)
                super().__init__(*args, env=env)

        monkeypatch.setattr(codex, "Program", Watched)
        open(without=("SHOP_TOKEN",), env={"A": "1"})
        assert given == [{"SHOP_TOKEN": "", "A": "1"}]

    def test_the_owners_hooks_are_off_in_a_sandbox_as_they_run_outside_of_it(self, open, box, home):
        (home / "own-hooks").touch()
        state = json.loads(open(limits=sessions.Limits(sandbox=box)).hears("settings"))["config"]["hooks"]["state"]
        assert state["user:0:0"] == {"enabled": False} and "mdm:0:0" not in state
        state = json.loads(open(limits=sessions.Limits(never=("x",))).hears("settings"))["config"]["hooks"]["state"]
        assert "user:0:0" not in state
        (home / "own-hooks").write_text("stay on")
        with pytest.raises(AeError, match="hooks"):
            open(limits=sessions.Limits(sandbox=box))

    def test_in_a_sandbox_the_owner_is_never_asked_for_more(self, open, box):
        agent = open(limits=sessions.Limits(sandbox=box))
        events = agent.turn("permissions")
        assert not [event for event in events if event.kind == "asks"]
        assert json.loads(agent.only("said", events).text)["permissions"] == {}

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
    ({"command": "rm -rf build", "cwd": "/another/shop", "reason": "Old"}, "rm -rf build", "Old"),
    ({"command": "/bin/sh -c yes", "kind": "writeStdin"}, "/bin/sh -c yes", ""),
    ({"command": "ls", "kind": "writeStdin", "cwd": "/another/shop"}, "ls", ""),
    ({}, "Something that Codex doesn't name", ""),
    ({"command": "curl shop.example", "networkApprovalContext": {"host": "shop.example", "protocol": "https"}},
     "shop.example", ""),
])
def test_codex_shows_what_would_run_and_where(tmp_path, given, text, detail):
    asks = codex._question(COMMAND, given, tmp_path, "")
    assert (asks.text, asks.detail) == (text, detail)
    # What ae says itself has nothing of what Codex sent, and a folder isn't told of what's typed into a program.
    typed = given.get("kind") == "writeStdin"
    assert asks.note == ("This is typed into a program that's already running." if typed else "")
    assert asks.where == ("/another/shop" if "cwd" in given and not typed else "")
    assert asks.usual == (not typed and not asks.where)


def test_codex_does_not_name_the_folder_it_is_in(tmp_path):
    asks = codex._question(COMMAND, {"command": "ls", "cwd": str(tmp_path / ".")}, tmp_path, "")
    assert asks.detail == ""


def test_codex_says_when_a_yes_counts_for_more_than_one_file(tmp_path):
    given = {"itemId": "1", "grantRoot": "/another"}
    asks = codex._question("item/fileChange/requestApproval", given, tmp_path, "a.txt\n-a\n+b")
    assert asks.text == "a.txt"
    assert asks.detail == "A yes may also count for later changes in /another\n-a\n+b"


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


def test_codex_hears_why_a_shut_file_is_not_read(tmp_path):
    (tmp_path / "in").mkdir()
    (tmp_path / "in/server.pem").write_text("made-up", encoding="utf-8")

    def told(command, **more):
        given = {"tool_name": "Bash", "tool_input": {"command": command, **more}, "cwd": str(tmp_path)}
        return never.refusal(given, [], False, [str(tmp_path)])

    assert "in/server.pem" in told("cat in/server.pem") and "Tell the owner" in told("cat in/server.pem")
    assert told("cat server.pem", workdir="in") and told("cat server.pem", workdir=str(tmp_path / "in"))
    assert not told("cat server.pem") and not told("grep -r KEY .")  # Codex asks about that one itself
    command = never.hook([], False, [tmp_path])["command"]
    given = {"tool_name": "Bash", "tool_input": {"command": "cat in/server.pem"}, "cwd": str(tmp_path)}
    done = subprocess.run(command, shell=True, input=json.dumps(given), capture_output=True, text=True)
    assert '"deny"' in done.stdout


def test_a_claude_helper_of_one_that_may_not_edit_works_only_here():
    held = SimpleNamespace(_start=SimpleNamespace(limits=sessions.Limits(edits=False)))
    asked = {given: asyncio.run(claude.ClaudeSession._may_it(held, "Agent", {"prompt": "x", **more}, None))
             for given, more in (("plain", {}), ("cloud", {"isolation": "remote"}), ("copy", {"isolation": "worktree"}))}
    assert {name: how.behavior for name, how in asked.items()} == {"plain": "allow", "cloud": "deny", "copy": "deny"}
