"""Claude Code."""

from __future__ import annotations

import contextlib
import json
import os
import plistlib
import re
import shutil
import sys
from hashlib import sha256
from pathlib import Path, PurePath, PureWindowsPath
from typing import Any, Mapping
from xml.parsers.expat import ExpatError

from ae import files, hook, process, skill, worktrees
from ae.errors import AeError
from ae.modules import Found
from ae.settings import AUTO, config_dir, data_dir
from ae.status import DONE, NEEDS_YOU, READY, STOPPED, WORKING
from ae.tools import MAY_COME, NONE, OPEN, Launch, Limits, Reads, Report, Start, Tool

# Where a company puts settings that nobody on the laptop can change.
POLICY_FOLDER = Path(
    {
        "darwin": "/Library/Application Support/ClaudeCode",
        "win32": r"C:\Program Files\ClaudeCode",
    }.get(sys.platform, "/etc/claude-code")
)
# The same from the software that manages the company's laptops.
PREFERENCES_FOLDER = Path("/Library/Managed Preferences")  # on a Mac
REGISTRY_KEY = r"SOFTWARE\Policies\ClaudeCode"  # on Windows

# Each event `report` knows, and which kinds of it to hear about.
EVENTS = {
    "SessionStart": "",
    "UserPromptSubmit": "",
    "PreToolUse": "",
    "PermissionRequest": "",
    "Elicitation": "",
    "Notification": "permission_prompt|agent_needs_input|elicitation_dialog|elicitation_url_dialog",
    "PostToolBatch": "",
    "SubagentStop": "",
    "Stop": "",
    "StopFailure": "",
    "Interrupt": "",
    "SessionEnd": "",
}
STILL_AT_WORK = ("subagent", "workflow")  # their end starts another turn
MAY_ASK = (*STILL_AT_WORK, "teammate")
# What isn't from the owner, though it comes in as if they had typed it.
NOT_TYPED = ("<task-notification>", "<cross-session-message")

# What every agent may run without asking: looking, waiting, tickets and messages. Each by name, as
# `ae *` would let through what only the owner decides. A longer command needs every part approved.
HARMLESS = (
    "ae list *",
    "ae wait *",
    "ae focus *",
    "ae send *",
    "ae ticket list *",
    "ae ticket show *",
    "ae ticket new *",
    "ae ticket edit *",
    "ae ticket comment *",
    "ae ticket status *",
    "ae ticket link *",
)
OPENING = ("ae open *", "ae task *", "ae review *")  # a lead may too
# Those that ask or refuse match a command's text, wherever it is in a longer one.
MERGING = (
    "gh pr merge *",
    "gh api *pulls/*/merge",
    "gh api *pulls/*/merge *",
    "gh api */merges",
    "gh api */merges *",
    "gh api *mergePullRequest*",
    "gh api *PullRequestAutoMerge*",
)
# Options can come before the command too, as in `git -C folder push`. `-*` can also stand for
# another command and what it's given, as in `git -C folder commit -m "Mend push"`. Asking once
# too often does no harm, but refusing does. So a refusal looks for the name of the remote too.
ANY_MERGE = ("gh pr -* merge *", "git merge *", "git -* merge *", "git pull * *", "git -* pull * *")
ANY_PUSH = ("git push *", "git -* push", "git -* push *")
PUSH = ("git push ", "git -* push *origin")
# Main as the last word or before more, by its name or as the target of another branch.
TO_MAIN = [
    f"{start}{{0}}{end}" for start in ("* ", "*:", "*+", "*heads/") for end in ("", " *")
]
# For one that only reads: no other tools, no MCP servers and no skills. Without the owner's and the
# project's settings, as those could allow more or run something.
ONLY_READS = ("--tools", "Read,Grep,Glob", "--strict-mcp-config", "--setting-sources=",
              "--disable-slash-commands")
TO_ALL = [f"{git} push *{option}*" for git in ("git", "git -*") for option in ("--all", "--mirror")]


class Claude(Tool):
    name = "claude"
    label = "Claude Code"
    how_to_install = "See https://code.claude.com/docs/en/setup"
    models = (AUTO, "opus", "sonnet", "haiku", "fable")
    efforts = (AUTO, "low", "medium", "high", "xhigh", "max")

    @property
    def skill_folder(self) -> Path:
        return _own_folder() / "skills"

    def find(self) -> Found | None:
        path = shutil.which("claude")
        if path is None:
            return None
        try:
            done = process.run(["claude", "--version"], timeout=process.QUICK)
        except (AeError, OSError):
            return Found(Path(path))
        said = done.stdout.split()
        return Found(Path(path), said[0] if said and done.returncode == 0 else "")

    def start(self, start: Start) -> Launch:
        return self._launch(start, [])

    def resume(self, start: Start, session: str = "") -> Launch:
        conversation = ["--resume", session] if session else ["--continue"]
        if start.model == AUTO:
            conversation += _model_of_a_new_one(start.folder)
        return self._launch(start, conversation)

    def _launch(self, start: Start, conversation: list[str]) -> Launch:
        # "ask" is passed too, as Claude Code may otherwise start in auto mode.
        mode = {"ask": "default", "auto": "auto"}[start.permissions]
        if start.reads:
            mode = "dontAsk"  # which refuses whatever isn't allowed
        command = ["claude", *conversation, "--name", start.name, "--permission-mode", mode]
        command += ["--settings", str(self._settings_file(start))]
        if start.reads:
            command += ONLY_READS
            if start.model == AUTO and not conversation:  # the owner's settings don't say it now
                command += _model_of_a_new_one(start.folder)
        if start.model != AUTO:
            command += ["--model", start.model]
        if start.effort != AUTO:
            command += ["--effort", start.effort]
        if start.message:
            command += ["--", start.message]
        return Launch(tuple(command), start.folder)

    def _settings_file(self, start: Start) -> Path:
        """Passed with --settings, which adds to the owner's own settings and changes none.

        Agents may read their instructions and the project's notes, and run ae's own harmless
        commands, without asking the owner.
        Each set of rules has a file of its own, as open agents read theirs again when it changes.
        """
        hooks = {}
        for event, kinds in EVENTS.items():
            program, *args = hook.command(event)
            run = {"type": "command", "command": program, "args": args, "timeout": 10}
            hooks[event] = [{**({"matcher": kinds} if kinds else {}), "hooks": [run]}]
        folders = (self.skill_folder / skill.NAME, config_dir() / "projects")
        limits = _limits(start.limits, start.folder) if start.limits else {}
        extra = _commands(*OPENING) if start.limits and start.limits.lead else []
        extra += [f"Edit({_place(start.may_write)})"] if start.may_write else []
        everyone = [*(_may_read(folder) for folder in folders), *_commands(*HARMLESS)]
        rules = {"allow": [*everyone, *extra], **limits}
        own = {**limits, **({"allow": extra} if extra else {})}
        if start.reads:
            rules = own = _only_reads(start.reads)
        which = f"-{sha256(json.dumps(own).encode()).hexdigest()[:12]}" if own else ""
        path = data_dir() / f"claude-hooks{which}.json"
        text = json.dumps({"hooks": hooks, "permissions": rules}, indent=2, ensure_ascii=False) + "\n"
        try:
            # Agents that are open read it too, so it's only touched when it differs.
            if not path.exists() or files.read(path) != text:
                path.parent.mkdir(parents=True, exist_ok=True)
                files.write(path, text)
        except OSError as error:
            raise AeError(f"Can't save {path}: {error}") from error
        return path

    def reports_status(self, folder: Path) -> bool:
        """Hooks can be turned off by the owner, the project or a company policy."""
        usual, rules = _settings_for(folder)
        if any(rule.get("allowManagedHooksOnly") is True for rule in rules):
            return False
        # The last one that says anything counts.
        said = [found.get("disableAllHooks") for found in (*usual, *rules)]
        return next((value for value in reversed(said) if value is not None), False) is not True

    def keeps_limits(self, folder: Path) -> bool:
        """A company policy can have only its own rules count."""
        _, policies = _settings_for(folder)
        return not any(policy.get("allowManagedPermissionRulesOnly") for policy in policies)

    def report(self, event: str, said: Mapping[str, Any]) -> Report | None:
        helper = str(said.get("agent_id") or "")  # only in a subagent
        if event in ("PermissionRequest", "Elicitation"):
            return Report(thread=helper, question=OPEN, why=_what_it_wants(said))
        if event == "Notification":
            return Report(thread=helper or None, question=OPEN)
        if helper:
            question = {"PreToolUse": MAY_COME, "PostToolBatch": NONE, "SubagentStop": NONE}
            return Report(thread=helper, question=question[event]) if event in question else None

        session = str(said.get("session_id") or "")
        if event == "SessionStart":
            if said.get("source") == "compact":  # in the middle of a turn
                return Report(session=session)
            return Report(READY, session=session, first=True)
        if event == "UserPromptSubmit":
            # Comes when Enter is pressed, also while a step is under way, so it says nothing
            # about questions. Claude Code takes it in when that step ends, or the turn.
            typed = not str(said.get("prompt") or "").lstrip().startswith(NOT_TYPED)
            return Report(WORKING, session=session, prompted=True, heard=typed, in_turn=True)
        if event == "PreToolUse":
            return Report(WORKING, question=MAY_COME, in_turn=True)
        if event == "PostToolBatch":
            return Report(WORKING, question=NONE, heard=_has_answered(said), in_turn=True)
        if event == "Stop":
            # Older versions don't say what is still running.
            tasks = said.get("background_tasks")
            kinds = {task.get("type") for task in tasks or []}
            return Report(
                WORKING if kinds.intersection(STILL_AT_WORK) else DONE,
                session=session,
                question=NONE,
                said=str(said.get("last_assistant_message") or ""),  # nor do they give this
                alone=tasks is not None and not kinds.intersection(MAY_ASK),
                in_turn=False,
            )
        if event == "StopFailure":
            why = "stopped: Claude Code had an error"
            return Report(NEEDS_YOU, question=NONE, why=why, in_turn=False)
        if event == "Interrupt":
            return Report(READY, question=NONE, in_turn=False)
        if event == "SessionEnd" and said.get("reason") not in ("clear", "resume"):
            return Report(STOPPED)
        return None


def _has_answered(said: Mapping[str, Any]) -> bool:
    """Whether one of the steps that ended was a question to the owner."""
    calls = said.get("tool_calls")
    calls = calls if isinstance(calls, list) else []
    return any(isinstance(call, dict) and call.get("tool_name") == "AskUserQuestion" for call in calls)


def _what_it_wants(said: Mapping[str, Any]) -> str:
    """What a permission question is about. Empty if it can't be told."""
    tool, given = str(said.get("tool_name") or ""), said.get("tool_input")
    given = given if isinstance(given, dict) else {}
    if tool == "AskUserQuestion":
        with contextlib.suppress(KeyError, IndexError, TypeError):
            return f'"{given["questions"][0]["question"]}"'
        return "has a question for you"
    if tool == "ExitPlanMode":
        return "has a plan for you to approve"
    if tool in ("Bash", "PowerShell") and given.get("command"):
        return f"wants to run {' '.join(str(given['command']).split())}"
    file = given.get("file_path") or given.get("notebook_path")
    if tool in ("Edit", "Write", "NotebookEdit") and file:
        return f"wants to change {PureWindowsPath(str(file)).name}"  # which takes / too
    return f"wants to use {tool}" if tool else ""


def _own_folder() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude").expanduser()


def _model_of_a_new_one(folder: Path) -> list[str]:
    """What gives a conversation that's picked up the model a new one would have.

    By itself it keeps the one it had, even if the owner's settings name another. Only
    ANTHROPIC_MODEL counts over that, and an option here would count over ANTHROPIC_MODEL.
    """
    usual, rules = _settings_for(folder)
    found = [*usual, *rules]
    variables = [one["env"] for one in found if isinstance(one.get("env"), dict)]
    if any(env.get("ANTHROPIC_MODEL") for env in (os.environ, *variables)):
        return []
    named = [one["model"] for one in found if one.get("model") and isinstance(one["model"], str)]
    return ["--model", named[-1] if named else "default"]


def _settings_for(folder: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The owner's and the project's settings, and the company's. The last that says something counts."""
    policy = [
        _own_folder() / "remote-settings.json",
        POLICY_FOLDER / "managed-settings.json",
        *sorted(POLICY_FOLDER.glob("managed-settings.d/*.json")),
    ]
    managed = _in_registry() if sys.platform == "win32" else _in_preferences()
    main = None if sys.platform == "win32" else worktrees.main_of(folder)
    usual = [
        _own_folder() / "settings.json",
        folder / ".claude" / "settings.json",
        # In a worktree it reads the main checkout's too, except on Windows.
        *([main / ".claude" / "settings.local.json"] if main else []),
        folder / ".claude" / "settings.local.json",
    ]
    return [_read(path) for path in usual], [*(_read(path) for path in policy), *managed]


def _in_preferences() -> list[dict[str, Any]]:
    name = "com.anthropic.claudecode.plist"
    found = []
    for path in (PREFERENCES_FOLDER / name, *PREFERENCES_FOLDER.glob(f"*/{name}")):  # or per user
        with contextlib.suppress(OSError, ValueError, ExpatError):
            found.append(plistlib.loads(path.read_bytes()))
    return [one for one in found if isinstance(one, dict)]


def _in_registry() -> list[dict[str, Any]]:
    import winreg  # only on Windows

    found = []
    for whose in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        with contextlib.suppress(OSError, ValueError, TypeError):
            with winreg.OpenKey(whose, REGISTRY_KEY) as key:
                found.append(json.loads(winreg.QueryValueEx(key, "Settings")[0]))
    return [one for one in found if isinstance(one, dict)]


def _limits(limits: Limits, folder: Path) -> dict[str, list[str]]:
    """Claude Code's rules for them. Those that refuse count over any that allow."""
    if limits.lead:
        ask = _commands(*MERGING, *ANY_MERGE, *ANY_PUSH)
        return {"ask": ask, "deny": [f"Edit({_inside(folder)})"]}
    if limits.stays:
        push = ("git push *", "git -* push", "git -* push *origin*", *TO_ALL)
        return {"deny": _commands(*MERGING, *push)}
    # The usual names too, as an agent has no business there and the real one may not be known.
    names = dict.fromkeys(name for name in (limits.main, "main", "master") if name)
    to_main = [f"{push}{end.format(name)}" for push in PUSH for name in names for end in TO_MAIN]
    return {"deny": _commands(*MERGING, *to_main, *TO_ALL)}


def _only_reads(reads: Reads) -> dict[str, list[str]]:
    """Its rules for one that only reads. They hold for searching and for links too."""
    never = [*reads.never, *(f"{name}/**" for name in reads.never_in)]
    return {"allow": [_may_read(reads.folder)],
            "deny": [f"Read(//**/{_any_case(name)})" for name in never]}


def _any_case(name: str) -> str:
    """A rule minds capitals, and the files of a Mac and Windows don't."""
    return re.sub(r"[a-z]", lambda one: f"[{one[0]}{one[0].upper()}]", name.lower())


def _commands(*patterns: str) -> list[str]:
    """In both shells. On Windows, refusing something in Bash alone would turn PowerShell off."""
    return [f"{shell}({pattern})" for shell in ("Bash", "PowerShell") for pattern in patterns]


def _may_read(folder: Path) -> str:
    """Claude Code's rule for reading everything in a folder without asking."""
    return f"Read({_inside(folder)})"


def _inside(folder: PurePath) -> str:
    """Everything in a folder, as Claude Code's rules write it."""
    return f"{_place(folder)}/**"


def _place(path: PurePath) -> str:
    """One file or folder, as they write it."""
    place = path.as_posix()
    if path.drive:  # C:/tools is written //c/tools
        place = f"/{path.drive[0].lower()}{place[len(path.drive):]}"
    place = f"/{place}"
    with contextlib.suppress(ValueError):
        place = f"~/{path.relative_to(Path.home()).as_posix()}"
    return re.sub(r"([\\\[\]*?])", r"\\\1", place)  # or they'd stand for other letters


def _read(path: Path) -> dict[str, Any]:
    try:
        found = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


MODULE = Claude
