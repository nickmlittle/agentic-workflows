"""Claude Code. What comes with each event was recorded from Claude Code 2.1.358."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

import pytest
from contracts import ToolContract

from ae import agents, terminals, tools
from ae.settings import data_dir
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING
from ae.tools import Start, claude

pytestmark = pytest.mark.old

HELPER = {"agent_id": "a6afbd897ef0fdf54", "agent_type": "general-purpose"}
HELPER_AT_WORK = {"id": "a6afbd897ef0fdf54", "type": "subagent", "status": "running"}
SERVER_RUNNING = {"id": "b1", "type": "shell", "status": "running", "command": "serve"}


@pytest.fixture(autouse=True)
def no_policy(tmp_path, monkeypatch):
    """This laptop's own Claude Code settings stay out of the tests."""
    monkeypatch.setattr(claude, "POLICY_FOLDER", tmp_path / "policy")
    monkeypatch.setattr(claude, "PREFERENCES_FOLDER", tmp_path / "preferences")
    monkeypatch.setattr(claude, "REGISTRY_KEY", r"SOFTWARE\ae-tests\none")
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)


@pytest.fixture
def module():
    return tools.get("claude")


class TestClaude(ToolContract):
    events = {
        READY: ("SessionStart", {"source": "startup", "session_id": "abc"}),
        WORKING: ("UserPromptSubmit", {"prompt": "Go"}),
        NEEDS_YOU: ("PermissionRequest", {"tool_name": "Bash"}),
        DONE: ("Stop", {"background_tasks": [], "session_crons": []}),
        STOPPED: ("SessionEnd", {"reason": "prompt_input_exit"}),
    }

    @pytest.fixture
    def module(self):
        return tools.get("claude")


@pytest.fixture
def running(module, standin_terminal, tmp_path):
    """An agent, and a way to run the hooks it was really given, as Claude Code would."""
    folder = tmp_path / "shop-login"
    folder.mkdir()
    # Files in the agent's folder must not be picked up by the hook.
    (folder / "json.py").write_text("raise SystemExit(2)", encoding="utf-8")
    agent = agents.launch(
        module, Start("shop-login", folder, "Go"), tmp_path / "shop", standin_terminal
    )
    launched = standin_terminal.opened[agent.window].launch
    hooks = settings_passed(launched)["hooks"]

    def run(event, **said):
        said = {"session_id": "abc-123", "hook_event_name": event, **said}
        for group in hooks[event]:
            for hook in group["hooks"]:
                assert hook["type"] == "command"
                done = subprocess.run(
                    [hook["command"], *hook["args"]],
                    input=json.dumps(said).encode(),
                    capture_output=True,
                    cwd=folder,
                    env={**os.environ, **launched.env},
                    timeout=hook["timeout"],
                )
                assert (done.returncode, done.stdout, done.stderr) == (0, b"", b"")
        return agents.get("shop-login").doing

    return run


def test_an_agent_may_read_its_instructions_and_the_notes_without_asking(module, tmp_path):
    allowed = settings_passed(module.start(Start("shop-login", tmp_path)))["permissions"]

    assert [rule for rule in allowed["allow"] if not rule.startswith(("Bash(", "PowerShell("))] == [
        "Read(~/.claude/skills/ae-lead/**)",
        "Read(~/.config/ae/projects/**)",
    ]


@pytest.mark.parametrize(
    ("folder", "rule"),
    [
        (PurePosixPath("/opt/my tools/skills"), "Read(//opt/my tools/skills/**)"),
        (PureWindowsPath(r"D:\Allowed\skills"), "Read(//d/Allowed/skills/**)"),
    ],
)
def test_a_folder_outside_the_home_folder_is_named_in_full(folder, rule):
    assert claude._may_read(folder) == rule


def test_it_may_write_one_file_there_and_nothing_else(module, home, tmp_path):
    place = home / ".config" / "ae" / "projects" / "shop.handover.txt"

    passed = settings_passed(module.start(Start("shop-lead", tmp_path, may_write=place)))

    allowed = passed["permissions"]["allow"]
    assert [rule for rule in allowed if rule.startswith("Edit(")] == [
        "Edit(~/.config/ae/projects/shop.handover.txt)"
    ]
    # Agents that are open read theirs again, so each has to have its own.
    others = settings_passed(module.start(Start("cafe-lead", tmp_path)))
    assert not [rule for rule in others["permissions"]["allow"] if rule.startswith("Edit(")]
    assert settings_passed(module.start(Start("shop-lead", tmp_path, may_write=place))) == passed


@pytest.fixture
def reads(module, tmp_path):
    """Starts one that only reads, with whatever else is asked for."""

    def run(**more):
        what = tools.Reads(tmp_path / "Projects", (".env*", "*.pem"), (".aws",))
        return module.start(Start("lead-dev", tmp_path, "Look", reads=what, **more))

    return run


def test_one_that_only_reads_has_nothing_to_change_or_run_anything_with(reads):
    """Tried with Claude Code 2.1.358: these three are all the tools it then has."""
    command = reads().command

    assert command[command.index("--tools") + 1] == "Read,Grep,Glob"
    assert command[command.index("--permission-mode") + 1] == "dontAsk"
    # --tools says nothing about those of MCP servers. The owner's own settings could allow more,
    # and add servers, hooks and skills. An empty word of its own would be lost on Windows.
    assert "--strict-mcp-config" in command and "--setting-sources=" in command
    assert "--disable-slash-commands" in command and "--mcp-config" not in command


def test_it_may_open_the_projects_but_no_file_that_holds_secrets(reads, tmp_path):
    passed = settings_passed(reads())

    assert passed["permissions"] == {
        "allow": [claude._may_read(tmp_path / "Projects")],
        "deny": [  # a Mac opens .ENV as .env, and a rule tells them apart
            "Read(//**/.[eE][nN][vV]*)", "Read(//**/*.[pP][eE][mM])", "Read(//**/.[aA][wW][sS]/**)",
        ],
    }
    assert set(passed["hooks"]) == set(claude.EVENTS)  # or its answer wouldn't arrive


@pytest.mark.parametrize("more", [
    {"permissions": "auto"}, {"limits": tools.Limits(lead=True)}, {"limits": tools.Limits("main")}])
def test_nothing_else_it_is_started_with_gives_it_more(reads, more):
    assert reads(**more).command == reads().command


def test_it_has_the_owners_model_all_the_same(module, reads, home):
    put(home / ".claude" / "settings.json", model="sonnet")

    assert reads().command[-4:] == ("--model", "sonnet", "--", "Look")
    assert "opus" in reads(model="opus").command and "sonnet" not in reads(model="opus").command


def settings_passed(launch):
    file = launch.command[launch.command.index("--settings") + 1]
    with open(file, encoding="utf-8") as text:
        return json.load(text)


def test_it_really_reports_its_status(running):
    assert agents.get("shop-login").doing == STARTING
    assert running("SessionStart", source="startup") == READY
    assert agents.get("shop-login").session == "abc-123"
    assert running("UserPromptSubmit", prompt="Go") == WORKING
    assert running("PreToolUse", tool_name="Bash") == WORKING
    assert "middle of a step" in agents.get("shop-login").why_not_type
    assert running("PermissionRequest", tool_name="Bash") == NEEDS_YOU
    assert running("PostToolBatch") == WORKING
    assert agents.get("shop-login").why_not_type == ""
    assert running("Stop", background_tasks=[]) == DONE
    assert running("UserPromptSubmit", prompt="More") == WORKING
    assert running("Interrupt", source="user", reason="stop") == READY
    assert running("SessionEnd", reason="other") == STOPPED


def test_a_question_from_a_subagent_needs_the_owner_until_it_is_answered(running):
    running("UserPromptSubmit")
    running("PreToolUse", tool_name="Bash", **HELPER)
    running("PermissionRequest", tool_name="Bash", **HELPER)
    assert running("Stop", background_tasks=[HELPER_AT_WORK]) == NEEDS_YOU
    assert running("PostToolBatch", **HELPER) == WORKING
    assert running("SubagentStop", background_tasks=[HELPER_AT_WORK], **HELPER) == WORKING
    assert running("Stop", background_tasks=[]) == DONE


def test_a_turn_that_ends_while_subagents_work_is_not_done(running):
    running("UserPromptSubmit")
    assert running("Stop", background_tasks=[HELPER_AT_WORK]) == WORKING
    assert running("Stop", background_tasks=[SERVER_RUNNING]) == DONE


def test_a_question_known_only_from_a_notification_needs_the_owner(running):
    """Auto mode has a question of its own, which PermissionRequest doesn't report."""
    running("UserPromptSubmit")
    running("PreToolUse", tool_name="Agent")
    assert running("Notification", notification_type="agent_needs_input") == NEEDS_YOU
    assert running("PostToolBatch") == WORKING


def test_only_questions_are_asked_to_notify(module, tmp_path):
    [group] = settings_passed(module.start(Start("a", tmp_path)))["hooks"]["Notification"]

    assert "idle_prompt" not in group["matcher"]
    assert "permission_prompt" in group["matcher"].split("|")


def test_a_turn_that_ends_in_an_error_needs_the_owner(running):
    running("UserPromptSubmit")
    assert running("StopFailure", error="rate_limit") == NEEDS_YOU
    assert running("UserPromptSubmit") == WORKING


def test_the_last_thing_it_said_is_kept(running):
    running("UserPromptSubmit")
    running("Stop", background_tasks=[], last_assistant_message="It's reviewed.\nMerge it?")
    assert agents.get("shop-login").said == "It's reviewed.\nMerge it?"


@pytest.mark.parametrize("last", [{}, {"last_assistant_message": None}])
def test_an_older_version_does_not_say_it(running, last):
    running("UserPromptSubmit")
    assert running("Stop", **last) == DONE
    assert agents.get("shop-login").said == ""


@pytest.mark.parametrize(
    ("tool", "given", "why"),
    [
        ("Bash", {"command": "npm test\nnpm run lint"}, "wants to run npm test npm run lint"),
        ("PowerShell", {"command": "npm test"}, "wants to run npm test"),
        ("Edit", {"file_path": "/work/shop/package.json"}, "wants to change package.json"),
        ("Write", {"file_path": "C:\\work\\notes.md"}, "wants to change notes.md"),
        ("NotebookEdit", {"notebook_path": "/work/a.ipynb"}, "wants to change a.ipynb"),
        ("AskUserQuestion", {"questions": [{"question": "Which harbour?"}]}, '"Which harbour?"'),
        ("ExitPlanMode", {"plan": "1. Do it"}, "has a plan for you to approve"),
        ("WebFetch", {"url": "https://example.com"}, "wants to use WebFetch"),
        ("mcp__maps__find", {}, "wants to use mcp__maps__find"),
        ("Bash", None, "wants to use Bash"),
        ("AskUserQuestion", {"questions": []}, "has a question for you"),
        (None, None, ""),
    ],
)
def test_a_question_says_what_it_is_about(module, tool, given, why):
    report = module.report("PermissionRequest", {"tool_name": tool, "tool_input": given})

    assert (report.question, report.why) == (tools.OPEN, why)


def test_a_subagents_question_and_an_error_say_why_too(module):
    asked = {"tool_name": "Bash", "tool_input": {"command": "npm test"}, **HELPER}
    assert module.report("PermissionRequest", asked).why == "wants to run npm test"
    assert module.report("StopFailure", {"error": "rate_limit"}).why


@pytest.mark.parametrize("reason", ["clear", "resume"])
def test_moving_to_another_conversation_is_not_stopping(running, reason):
    running("SessionStart", source="startup")
    assert running("SessionEnd", reason=reason) == READY
    running("SessionStart", source=reason, session_id="def-456")
    assert agents.get("shop-login").session == "def-456"


@pytest.mark.parametrize(
    ("event", "said", "heard"),
    [
        ("UserPromptSubmit", {"prompt": "Yes, go on"}, True),
        # Seen in the real one: a background command that ends comes in like this.
        ("UserPromptSubmit", {"prompt": "<task-notification>\n<task-id>b0</task-id>"}, False),
        ("PostToolBatch", {"tool_calls": [{"tool_name": "AskUserQuestion"}]}, True),
        ("PostToolBatch", {"tool_calls": [{"tool_name": "Bash"}]}, False),
        ("PostToolBatch", {"tool_calls": None}, False),
        ("PostToolBatch", {}, False),
        ("PreToolUse", {"tool_name": "AskUserQuestion"}, False),
        ("Stop", {"background_tasks": []}, False),
    ],
)
def test_the_owners_words_are_told_from_its_own_work_reporting_back(module, event, said, heard):
    report = module.report(event, said)

    assert report.heard is heard
    assert report.prompted == (event == "UserPromptSubmit")


def test_it_says_whether_a_turn_is_going_on():
    def in_turn(event, **said):
        report = tools.get("claude").report(event, said)
        return report and report.in_turn

    for event in ("UserPromptSubmit", "PreToolUse", "PostToolBatch"):
        assert in_turn(event) is True
    for event in ("Stop", "StopFailure", "Interrupt"):
        assert in_turn(event) is False
    assert in_turn("Stop", background_tasks=[{"type": "subagent"}]) is False
    for event in ("PreToolUse", "PostToolBatch", "SubagentStop", "PermissionRequest"):
        assert in_turn(event, agent_id="a1") is None


def test_shortening_a_long_conversation_does_not_look_like_a_new_one(running):
    running("UserPromptSubmit")
    assert running("SessionStart", source="compact") == WORKING


@pytest.mark.parametrize("message", ["- did it", "--help", "fix it"])
def test_the_first_message_cannot_be_taken_for_an_option(module, tmp_path, message):
    for launch in (
        module.start(Start("shop-login", tmp_path, message)),
        module.resume(Start("shop-login", tmp_path, message), "abc-123"),
    ):
        assert launch.command[-2:] == ("--", message)


def _model_when_resumed(module, folder, **options):
    command = module.resume(Start("a", folder, **options), "abc-123").command
    assert command.count("--model") <= 1
    return command[command.index("--model") + 1] if "--model" in command else ""


def test_a_conversation_goes_on_with_todays_model_and_not_its_last(
    module, home, tmp_path, monkeypatch
):
    """Seen in the real one: without the option it keeps the model it had."""
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)

    assert _model_when_resumed(module, tmp_path) == "default"
    assert _model_when_resumed(module, tmp_path, model="sonnet") == "sonnet"
    assert "--model" not in module.start(Start("a", tmp_path)).command

    put(home / ".claude" / "settings.json", model="opus")
    assert _model_when_resumed(module, tmp_path) == "opus"
    put(tmp_path / ".claude" / "settings.json", model="haiku")
    assert _model_when_resumed(module, tmp_path) == "haiku"
    put(claude.POLICY_FOLDER / "managed-settings.json", model="sonnet")
    assert _model_when_resumed(module, tmp_path) == "sonnet"


@pytest.mark.parametrize("where", ["the laptop", "the settings"])
def test_a_model_named_by_a_variable_is_left_to_it(module, home, tmp_path, monkeypatch, where):
    """It counts over the last model by itself, and the option would count over it."""
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)
    if where == "the laptop":
        monkeypatch.setenv("ANTHROPIC_MODEL", "sonnet")
        put(home / ".claude" / "settings.json", model="opus")
    else:
        put(home / ".claude" / "settings.json", model="opus", env={"ANTHROPIC_MODEL": "sonnet"})

    assert _model_when_resumed(module, tmp_path) == ""


def test_in_a_worktree_the_main_checkouts_own_settings_count(module, repo, git, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)
    folder = repo.with_name("shop-login")
    git("worktree", "add", "-b", "login", str(folder), cwd=repo)
    put(repo / ".claude" / "settings.local.json", model="sonnet")

    on_windows = sys.platform == "win32"  # where Claude Code doesn't
    assert _model_when_resumed(module, folder) == ("default" if on_windows else "sonnet")

    put(folder / ".claude" / "settings.local.json", model="opus")
    assert _model_when_resumed(module, folder) == "opus"


def test_ask_is_passed_as_claude_code_would_otherwise_choose_auto(module, tmp_path):
    def mode(permissions):
        command = module.start(Start("a", tmp_path, permissions=permissions)).command
        return command[command.index("--permission-mode") + 1]

    assert (mode("ask"), mode("auto")) == ("default", "auto")


def test_the_owners_claude_settings_are_left_alone(module, home, tmp_path):
    folder = home / ".claude"
    folder.mkdir()
    (folder / "settings.json").write_text('{"model": "opus"}', encoding="utf-8")

    module.start(Start("shop-login", tmp_path, "Go"))

    assert [file.name for file in folder.iterdir()] == ["settings.json"]
    assert (folder / "settings.json").read_text(encoding="utf-8") == '{"model": "opus"}'
    assert (data_dir() / "claude-hooks.json").exists()


def put(path, **values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(values), encoding="utf-8")


@pytest.mark.parametrize(
    "where, values",
    [
        ("home/.claude/settings.json", {"disableAllHooks": True}),
        ("shop/.claude/settings.json", {"disableAllHooks": True}),
        ("shop/.claude/settings.local.json", {"disableAllHooks": True}),
        ("policy/managed-settings.json", {"disableAllHooks": True}),
        ("policy/managed-settings.json", {"allowManagedHooksOnly": True}),
        ("policy/managed-settings.d/10-hooks.json", {"allowManagedHooksOnly": True}),
        ("home/.claude/remote-settings.json", {"allowManagedHooksOnly": True}),
    ],
    ids=str,
)
def test_hooks_turned_off_mean_an_unknown_status(
    module, standin_terminal, tmp_path, where, values
):
    folder = tmp_path / "shop"
    assert module.reports_status(folder)
    put(tmp_path / where, **values)
    assert not module.reports_status(folder)

    agent = agents.launch(module, Start("shop-login", folder, "Go"), folder, standin_terminal)
    assert agent.doing == UNKNOWN


def test_what_counts_is_the_setting_claude_code_would_follow(module, tmp_path):
    folder = tmp_path / "shop"
    put(tmp_path / "home/.claude/settings.json", disableAllHooks=True, allowManagedHooksOnly=True)
    put(folder / ".claude/settings.json", disableAllHooks=False)
    assert module.reports_status(folder)
    put(tmp_path / "policy/managed-settings.json", disableAllHooks=True)
    assert not module.reports_status(folder)


def test_settings_that_cannot_be_read_do_not_stop_it(module, tmp_path):
    folder = tmp_path / "shop"
    (folder / ".claude").mkdir(parents=True)
    for text in ("{oops", "[]"):
        (folder / ".claude/settings.json").write_text(text, encoding="utf-8")
        assert module.reports_status(folder)


def test_finds_claude_code_and_its_version(module, monkeypatch, tmp_path):
    monkeypatch.setattr(claude.shutil, "which", lambda name: None)
    assert module.find() is None

    said = subprocess.CompletedProcess([], 0, "2.1.358 (Claude Code)\n", "")
    monkeypatch.setattr(claude.shutil, "which", lambda name: str(tmp_path / name))
    monkeypatch.setattr(claude.process, "run", lambda args, **_: said)
    found = module.find()
    assert (found.path, found.version) == (tmp_path / "claude", "2.1.358")

    said.returncode = 1
    assert module.find().version == ""


def test_the_hook_command_names_programs_by_their_whole_path():
    from ae import hook

    program, *_, file, event = hook.command("Stop")
    assert os.path.isabs(program) and os.path.isabs(file) and event == "Stop"
    assert program == sys.executable


def test_the_hooks_call_the_ae_that_every_update_replaces(module, tmp_path, monkeypatch):
    """Claude Code reads them once, when it starts. The version that opened it may be removed after that."""
    windows = sys.platform == "win32"
    own = tmp_path / "version" / ("Scripts/ae.exe" if windows else "bin/ae")
    on_path = tmp_path / "on the PATH" / own.name
    for file in (own, on_path):
        file.parent.mkdir(parents=True)
    own.write_text("this one")
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "version"))
    monkeypatch.setenv("PATH", os.pathsep.join((str(on_path.parent), os.environ["PATH"])))

    def called():
        launch = module.start(Start("shop-login", tmp_path))
        said = json.loads(Path(launch.command[launch.command.index("--settings") + 1]).read_text(encoding="utf-8"))
        [run] = said["hooks"]["Stop"][0]["hooks"]
        return [run["command"], *run["args"]]

    on_path.write_text("another one")
    on_path.chmod(0o755)
    assert called()[0] == sys.executable  # this one isn't in use, such as in a worktree
    on_path.unlink()
    shutil.copy2(own, on_path) if windows else on_path.symlink_to(own)
    own.chmod(0o755)
    assert called() == [str(on_path), "hook", "Stop"]
    monkeypatch.setenv("PATH", str(own.parent))  # that's inside the version
    assert called()[0] == sys.executable


def test_a_held_message_is_typed_by_another_program(running, monkeypatch):
    """The hook must not wait for it, or hold on to its output."""
    from ae import hook

    started = []
    monkeypatch.setattr(hook.subprocess, "Popen", lambda args, **how: started.append((args, how)))
    agents.send("shop-login", "hello")
    monkeypatch.setenv("AE_AGENT", "shop-login")
    monkeypatch.setenv("AE_RUN", agents.get("shop-login").run)

    hook.main(["UserPromptSubmit"], began=10**20)

    [(args, how)] = started
    assert args[-2:] == ["--deliver", "shop-login"]
    nothing = subprocess.DEVNULL
    assert (how["stdin"], how["stdout"], how["stderr"]) == (nothing, nothing, nothing)
    assert terminals.get("standin").typed[agents.get("shop-login").window] == []
