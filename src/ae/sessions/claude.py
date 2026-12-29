"""Claude Code, through Anthropic's Agent SDK and the owner's own copy of Claude Code.

The SDK is only imported once a session starts. It needs compiled parts, which a laptop may
refuse, and the rest of ae has to work then.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import re
import shutil
import tempfile
import threading
import uuid
from concurrent.futures import Future
from concurrent.futures import TimeoutError as TooLate
from dataclasses import replace
from pathlib import Path
from typing import Any, AsyncIterator, Mapping, Sequence

from ae.errors import AeError
from ae.sessions import (
    CHOICE, EDIT, FAILED, FINISHED, HELPER, INTERRUPTED, LIMIT, OTHER, PERMISSION, READ, RUN, SEARCH,
    SIGNED_OUT, STARTS_WITHIN, WEB, Answer, Asks, Heard, NoSuchSession, Session, SessionTool, Start, Tool,
    Used, _is_in, _real, named, new_id, reason, use,
)
from ae.rules import commands, secrets
from ae.service import shown
from ae.sessions.program import WINDOWS, NotTaken, Program
from ae.settings import AUTO
from ae.tools.claude import _any_case, _commands, _inside, _place, _settings_for

ANSWERS_WITHIN = 10  # seconds, to a message or an interrupt
# Its reasons to ask that can be only about how a command is written. Any other is about what it does. It gives
# none for some of those, but also none for what the owner's own settings say to ask about.
AS_WRITTEN = re.compile(r"(This command requires approval|.*can't be checked before it runs)\.?|", re.DOTALL)
NOBODY_ANSWERS = (
    "That wasn't done. ae couldn't keep the question open for the owner after the turn ended, and nobody said no to it. "
    "Go on without it, or say what you couldn't do and why.")
NOT_YOURS = (
    "You can't do that yourself. It names something that only ae does, such as a push or a merge. Nothing was run. If it only has the words "
    "for that in it, such as in a commit's message, write those differently.")
CANT_LOOK = "ae couldn't look whether this may run."
LONGEST_REASON = 300  # letters. The page takes something much longer for output, and not for a refusal

# Its tools: what each does, and what it's given that says so.
DOES = {
    "Bash": (RUN, "command"),
    "PowerShell": (RUN, "command"),
    "Read": (READ, "file_path"),
    "Edit": (EDIT, "file_path"),
    "Write": (EDIT, "file_path"),
    "NotebookEdit": (EDIT, "notebook_path"),
    "Grep": (SEARCH, "pattern"),
    "Glob": (SEARCH, "pattern"),
    "WebFetch": (WEB, "url"),
    "WebSearch": (WEB, "query"),
    "Task": (HELPER, "description"),
    "Agent": (HELPER, "description"),
}
ITS_PROXIES = ("http_proxy", "https_proxy", "all_proxy", "no_proxy")
ASKS = "AskUserQuestion"
OURS = "ae"  # what ae's own tools are kept under
# What one that may not edit has besides ae's own. No other of its tools, and no add-ons of the
# owner's, as those could change something too.
ONLY_LOOKS = ("Bash", "PowerShell", "Read", "Grep", "Glob", "WebFetch", "WebSearch", "Task", "Agent",
              "Skill", "TaskStop")
ONLY_FILES = ("Read", "Grep", "Glob")  # for one that runs nothing
WRITES = ("Edit", "Write")
HELPERS = ("Task", "Agent")
SHELLS = ("Bash", "PowerShell")
LOOKS_WITHIN = 30  # seconds, for what a step could show. Claude Code itself waits for 60
CAN_SHOW = (*SHELLS, "Read", "Grep")  # what's in a file
ON_THE_WEB = ("WebFetch", "WebSearch")
# Where it can get Claude from instead, and what the variables for that begin with.
PROVIDERS = {
    "CLAUDE_CODE_USE_BEDROCK": ("AWS_",),
    "CLAUDE_CODE_USE_VERTEX": ("GOOGLE_", "CLOUDSDK_"),
    "CLAUDE_CODE_USE_FOUNDRY": ("AZURE_",),
}
# How long each part of the allowance is for, in hours.
ALLOWANCES = {"five_hour": 5, "seven_day": 168}


class Claude(SessionTool):
    name = "claude"
    label = "Claude Code"
    command = "claude"
    judges = True  # its auto mode
    runs_instead = True
    how_to_install = "See https://code.claude.com/docs/en/setup"

    def no_sandbox(self) -> str:
        return "Claude Code has no sandbox on Windows." if WINDOWS else ""

    def _begin(self, path: Path, start: Start, session: str) -> Session:
        try:
            import claude_agent_sdk  # noqa: F401
        except ImportError as error:
            raise AeError(
                f"This laptop couldn't load what ae needs for Claude Code: {error}",
                "Install ae again. If the laptop refuses it, ask whoever manages it.",
            ) from error
        try:
            return ClaudeSession(self, path, start, session)
        except AeError as error:
            if start.permissions != "auto" or not start.limits.judged or "--permission-mode" not in str(error):
                raise
            return ClaudeSession(self, path, replace(start, permissions="ask"), session)  # it's from before auto mode


class ClaudeSession(Session):
    label = Claude.label
    _is_judged = False  # its commands, by Claude Code itself, as far as it last said
    _told_otherwise = False

    def __init__(self, tool: Claude, path: Path, start: Start, session: str) -> None:
        super().__init__()
        # Without this, Python prints what the SDK logs.
        logging.getLogger("claude_agent_sdk").addHandler(logging.NullHandler())
        self._tool = tool
        if start.permissions == "auto" and start.limits.judged and any(_only_a_companys(start.folder, one) for one in (
                "allowManagedHooksOnly", "disableAllHooks", "allowManagedPermissionRulesOnly")):
            start = replace(start, permissions="ask")  # or nothing of ae's would hold there
        self._start = start
        self._waiting: dict[str, asyncio.Future] = {}  # questions
        self._given: dict[str, Mapping[str, Any]] = {}  # what came with them
        self._looked: dict[str, tuple[shown.Held, str]] = {}  # what each step of this turn could show and the folder it's in, by its own id
        self._helpers: dict[str, tuple[str, str]] = {}  # at work now: the step that started each, and what it's for
        self._shut: Sequence[Path] = ()  # what its rules keep shut from the start on
        self._message = ""  # the one it's writing
        self._writing: dict[str, list[str]] = {}  # message -> its texts that aren't whole yet
        self._limits: dict[int, dict[str, float]] = {}
        self._reached = self._until = 0.0
        self._model = ""
        self._error = ""
        self._has_said = False
        # A turn begins with `send`, and Claude Code says so a moment later. Before that it
        # would take an interrupt as one for nothing, and go on to do what was sent.
        self._at_work = self._interrupted = self._interrupt_next = False
        self._sent: dict[str, str] = {}  # what it doesn't have yet: Claude Code's id for it -> ae's
        self._unanswered = False  # something was sent, and no turn has ended since that was about it
        self._talks = True  # the SDK, with Claude Code

        wanted = session or str(uuid.uuid4())
        self._loop = asyncio.new_event_loop()
        self._ready: Future[None] = Future()
        self._files = Path(tempfile.mkdtemp(prefix="ae-session-"))  # for as long as it runs
        try:
            self._shut = shown.at_start(start.limits.secrets_in)
            command = _command(path, start, session, wanted, self._files, bool(tool.no_sandbox()), self._shut)
            self._transport = _transport(command, start, self._loop, self)
        except BaseException:
            self._loop.close()
            shutil.rmtree(self._files, ignore_errors=True)
            raise
        self._program = self._transport.program
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        try:
            self._ready.result(STARTS_WITHIN)
        except BaseException as error:
            self.stop()
            if isinstance(error, AeError) or not isinstance(error, Exception):
                raise
            raise self._why_not(error, session) from error
        self._begins(wanted)

    def _why_not(self, error: Exception, session: str) -> AeError:
        found = getattr(error, "data", None)
        found = found if isinstance(found, dict) else {}
        said = " ".join(map(str, found.get("errors") or [])) or reason(
            self._program.complaints, str(error)
        )
        if session and (
            found.get("startup_failure_reason") == "resume_target_not_found"
            or "No conversation found" in said
        ):
            return NoSuchSession(f"Claude Code doesn't have the conversation {session}.")
        return AeError(f"Claude Code didn't start. {said}")

    # The SDK works in a thread of its own

    def _run(self) -> None:
        why = "Claude Code ended by itself."
        try:
            why = self._loop.run_until_complete(self._talk()) or why
        except Exception as error:  # an SDK that failed mustn't leave the session open
            why = f"Claude Code stopped working: {error}"
            if not self._ready.done():
                self._ready.set_exception(error)
        finally:
            self._program.stop()
            shutil.rmtree(self._files, ignore_errors=True)
            self._ends(why)
            with contextlib.suppress(Exception):
                self._loop.run_until_complete(self._loop.shutdown_asyncgens())
                self._loop.run_until_complete(self._loop.shutdown_default_executor())
            self._loop.close()

    async def _talk(self) -> str:
        from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ClaudeSDKError, HookMatcher

        options = ClaudeAgentOptions(can_use_tool=self._may_it)
        if self._start.limits.secrets_in:
            # Claude Code runs much that only looks without asking ae. This it always asks, also for its helpers.
            options.hooks = {"PreToolUse": [HookMatcher("|".join(CAN_SHOW), [self._before])]}
        elif self._start.limits.judged and self._start.permissions == "auto":
            options.hooks = {"PreToolUse": [HookMatcher("|".join((*SHELLS, *ON_THE_WEB)), [self._before_judging])]}
        if self._start.tools:
            options.mcp_servers = {OURS: _server(self._start.tools)}
        self._client = ClaudeSDKClient(options, self._transport)
        await self._client.connect()
        try:
            account = (await self._client.get_server_info() or {}).get("account") or {}
            # Another provider, such as Amazon's, has a sign-in of its own that this doesn't tell of.
            if account.get("tokenSource") == "none" and account.get("apiProvider") == "firstParty" and (
                account.get("apiKeySource") in (None, "none")
            ):
                self._ready.set_exception(self._tool.signed_out())
                return ""
            self._ready.set_result(None)
            while True:
                try:
                    async for message in self._client.receive_messages():
                        # What isn't as this version of ae knows it. The rest may be fine.
                        with contextlib.suppress(AttributeError, KeyError, TypeError, ValueError):
                            self._hear(message)
                    return ""
                except ClaudeSDKError as error:
                    if type(error).__name__ == "MessageParseError":
                        continue  # one it can't read. The next may be fine
                    return f"Claude Code ended by itself. {reason(self._program.complaints, str(error))}"
        finally:
            self._talks = False
            with contextlib.suppress(Exception):
                await self._client.disconnect()

    def _in_loop(self, work) -> Any:
        """Have the SDK do something, and wait until it has."""
        try:
            handed = asyncio.run_coroutine_threadsafe(work, self._loop)
        except RuntimeError as error:  # it has just closed
            work.close()
            raise NotTaken("Claude Code isn't running any more.") from error
        try:
            return handed.result(ANSWERS_WITHIN)
        except AeError:
            raise
        except TooLate as error:
            handed.cancel()
            raise AeError(f"Claude Code didn't answer within {ANSWERS_WITHIN:g} seconds.") from error
        except Exception as error:
            raise AeError(f"Claude Code didn't answer. {error}".strip()) from error

    # What we say

    def _send(self, text: str, id: str) -> None:
        before, self._unanswered = self._unanswered, True
        its = str(uuid.uuid4())  # it would pass over one that it has had
        self._sent[its] = id
        try:
            self._in_loop(self._query(text, its))
        except AeError:
            self._unanswered = before  # or a turn would be kept open for it
            raise

    async def _query(self, text: str, id: str) -> None:
        if not self._talks:  # it can still have been handed to the loop, which only tidies up now
            raise NotTaken("Claude Code isn't running any more.")

        async def one() -> AsyncIterator[dict[str, Any]]:
            yield {"type": "user", "message": {"role": "user", "content": text}, "parent_tool_use_id": None, "uuid": id}

        await self._client.query(one())

    def _interrupt(self) -> None:
        with self._lock:
            if self._in_turn and not self._at_work:
                self._interrupt_next = True
                return
            self._interrupted = self._at_work  # without a turn, it's only for its helpers
        self._in_loop(self._client.interrupt())

    def _answer(self, asked: Asks, answer: Answer) -> None:
        from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny

        if not self._talks or self._program.has_gone():  # the SDK writes it later, and wouldn't say
            raise NotTaken("Claude Code isn't running any more.")
        given = self._given.pop(asked.id)
        if answer.yes is False:
            result: Any = PermissionResultDeny(message=answer.note.strip() or "The owner said no.")
        elif asked.about == CHOICE:
            chosen = {question: ", ".join(words) for question, words in answer.choices.items()}
            result = PermissionResultAllow(updated_input={**given, "answers": chosen})
        else:
            instead = {"command": answer.instead} if answer.instead and asked.what == RUN else {}
            result = PermissionResultAllow(updated_input={**given, **_at(asked, given, answer.place), **instead})
        waiting = self._waiting.pop(asked.id)

        def settle() -> None:
            if not waiting.done():
                waiting.set_result(result)

        try:
            self._loop.call_soon_threadsafe(settle)
        except RuntimeError as error:  # it has just closed
            raise NotTaken("Claude Code isn't running any more.") from error

    # What it says

    async def _before(self, told: Mapping[str, Any], id: str | None, _: Any) -> dict[str, Any]:
        """Before each step that could show a file that's shut. Its rules know some of them, and give no reason.

        If this failed or took too long, Claude Code would go on. It can be told not to, but older ones then don't start.
        """
        try:
            held = await asyncio.wait_for(
                self._could_show(told["tool_name"], told["tool_input"], str(told.get("cwd") or self._start.folder)), LOOKS_WITHIN)
        except Exception:
            held = shown.CANT_LOOK
        if id:
            self._looked[id] = held, str(told.get("cwd") or "")
        if not held.no and not held.asks:
            return {}
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny" if held.no else "ask",
            "permissionDecisionReason": held.no or held.asks}}

    async def _before_judging(self, told: Mapping[str, Any], id: str | None, _: Any) -> dict[str, Any]:
        """Before each command and page in auto mode, also a helper's. There Claude Code lets most go without asking `_may_it`.

        It says that it begins in auto mode also if that isn't there, such as for an older model or as a company turned it
        off. What it tells here is how it really is.
        """
        limits, command = self._start.limits, str(told["tool_input"].get("command") or "")
        self._is_judged = told.get("permission_mode") == "auto"
        if told["tool_name"] not in SHELLS:
            return {}
        how, why = "ask", ""  # as without that mode
        if self._is_judged:
            try:
                why = NOT_YOURS if commands.is_one_of(command, limits.never) else await asyncio.wait_for(
                    asyncio.to_thread(limits.judged.refused, command, told["tool_name"] == "PowerShell",
                                      str(told.get("cwd") or self._start.folder)), LOOKS_WITHIN)
                if not why:
                    return {}
                how = "deny"
            except Exception:
                why = CANT_LOOK
        reason = {"permissionDecisionReason": why} if why else {}
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": how, **reason}}

    async def _could_show(self, tool: str, given: Mapping[str, Any], at: str) -> shown.Held:
        what, about = _action(tool, given)
        folders = self._start.limits.secrets_in
        if not folders or tool not in CAN_SHOW:
            return shown.NOTHING
        if what == RUN:
            return await asyncio.to_thread(shown.command, about, at, folders, tool == "PowerShell")
        if what == READ:
            return await asyncio.to_thread(shown.reading, about, at, folders)
        known = None if _only_a_companys(self._start.folder, "allowManagedPermissionRulesOnly") else self._shut
        return await asyncio.to_thread(shown.searching, about, str(given.get("path") or ""), at, folders, known)

    async def _may_it(self, tool: str, given: dict[str, Any], context: Any) -> Any:
        from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny

        # Its rules have refused these by now, unless a company's policy keeps ae's from counting.
        command = str(given.get("command") or "") if _action(tool, given)[0] == RUN else ""
        if commands.is_one_of(command, self._start.limits.never):
            return PermissionResultDeny(message="You can't do that yourself.")
        what, about = _action(tool, given)
        if self._start.limits.sandbox:
            settled = self._held(tool, what, about, given, str(context.decision_reason or ""), str(context.blocked_path or ""))
            if settled is not None:
                if settled:
                    return PermissionResultDeny(message=settled)
                return PermissionResultAllow(updated_input=given)
        elif what == EDIT and not self._start.limits.may_change(self._start.folder, about):
            return PermissionResultDeny(message="You can't change that file.")
        elif tool in HELPERS and not self._start.limits.edits:
            # In a copy of the project, or in the cloud, it would have limits of its own.
            if given.get("isolation"):
                return PermissionResultDeny(message="A helper can only work here, without `isolation`.")
            return PermissionResultAllow(updated_input=given)
        looked, at = self._looked.pop(str(getattr(context, "tool_use_id", "") or ""), (None, ""))
        if looked is None:  # such as when a company lets no hooks run but its own
            looked = await self._could_show(tool, given, str(self._start.folder))
        if looked.no:
            return PermissionResultDeny(message=looked.no)
        id = new_id()
        waiting = self._waiting[id] = self._loop.create_future()
        self._given[id] = given
        question = _question(id, tool, given, context)
        if question.what == RUN:
            question = replace(question, begins=at)
        if looked.asks:  # which came as Claude Code's reason too
            own = str(given.get("description") or "") if question.detail == looked.asks else question.detail
            question = replace(question, note=looked.asks, detail=own)
        if helper := getattr(context, "agent_id", None):
            question = replace(question, helper=self._helpers.get(helper, ("", ""))[1])
        self._ask(question)
        try:
            return await waiting
        finally:  # answered, or it doesn't wait any more, such as after an interrupt
            self._waiting.pop(id, None)
            self._given.pop(id, None)
            self._drop(id)

    def _held(
        self, tool: str, what: str, about: str, given: Mapping[str, Any], why: str = "", blocked: str = ""
    ) -> str | None:
        """For one with a sandbox: why it can't do this, empty if it can, and None if that's for the owner.

        `why` is Claude Code's own reason to ask, and `blocked` the place that it asks about, if it's about one.
        """
        limits, folder = self._start.limits, self._start.folder
        if tool == ASKS:
            return None
        if not limits.runs and (what == RUN or tool in HELPERS):
            return "You run nothing here. To read, search and write files, use your tools for that."
        if what == EDIT:
            return "" if limits.may_change(folder, about) else "You can't change that file."
        if what in (READ, SEARCH):
            place = about if what == READ else str(given.get("path") or ".")
            return "" if limits.sandbox.may_read(folder / place) else "You can't read that."
        if tool in HELPERS:
            return "A helper can only work here, without `isolation`." if given.get("isolation") else ""
        judged = None if self._is_judged else limits.judged
        if what == WEB and limits.sandbox.network and (not judged or judged.network):
            return None if limits.judged and self._is_judged else ""  # then Claude Code asks only after it blocked some
        if what == RUN and self._tool.no_sandbox():
            if limits.unasked(about, tool == "PowerShell"):
                return ""
            if judged and not self._told_otherwise:
                self._told_otherwise = True
                return judged.otherwise
            return None if limits.edits else "You only read. One plain command that looks is fine, such as `git diff`."
        return _asked_first(tool, what, limits.edits, why, not (blocked or given.get("dangerouslyDisableSandbox")))

    def _hear(self, message: Any) -> None:
        import claude_agent_sdk as sdk

        # A helper's own steps. What it's for was told when it began.
        if getattr(message, "parent_tool_use_id", None):
            return
        if isinstance(message, sdk.ResultMessage):
            self._result(message)
        elif isinstance(message, sdk.RateLimitEvent):
            self._allowance(message.rate_limit_info)
        elif isinstance(message, sdk.StreamEvent):
            self._begins_work()
            self._some_words(message.event)
        elif isinstance(message, sdk.AssistantMessage):
            self._begins_work()
            if message.error:  # its words are about the error
                self._error = message.error
                return
            self._runs_on(message.model)
            for block in message.content:
                if isinstance(block, sdk.TextBlock):
                    started = self._writing.get(message.message_id or "")
                    id = started.pop(0) if started else f"{message.message_id}:{new_id()}"
                    self._has_said = True
                    self._said(id, block.text)
                elif isinstance(block, sdk.ToolUseBlock) and block.name != ASKS:  # that's told as a question
                    ours = block.name.removeprefix(f"mcp__{OURS}__")
                    what, about = (
                        named(self._start.tools, ours, block.input) if ours != block.name
                        else _action(block.name, block.input)
                    )
                    self._doing(block.id, what, about)
        elif isinstance(message, sdk.UserMessage) and message.uuid in self._sent:  # it says back what it takes in
            if id := self._sent.pop(message.uuid):
                self._tell(Heard(id))
        elif isinstance(message, sdk.UserMessage):
            for block in message.content if isinstance(message.content, list) else []:
                if isinstance(block, sdk.ToolResultBlock):
                    if not block.is_error and any(block.tool_use_id == step for step, _ in self._helpers.values()):
                        self._aside.add(block.tool_use_id)  # it has only begun, and says so itself when it's over
                    else:
                        self._did(block.tool_use_id, not block.is_error, _words(block.content))
        elif isinstance(message, sdk.TaskStartedMessage):
            if message.task_type == "local_agent":
                self._helpers[message.task_id] = message.tool_use_id or "", message.description or ""
        elif isinstance(message, (sdk.TaskUpdatedMessage, sdk.TaskNotificationMessage)):  # there may be only one of the two
            if message.status in sdk.TERMINAL_TASK_STATUSES and (over := self._helpers.pop(message.task_id, None)):
                if over[0] in self._aside:
                    self._did(over[0], message.status == "completed")
        elif isinstance(message, sdk.SystemMessage) and message.subtype == "init":
            self._begins(str(message.data.get("session_id") or ""))
            self._runs_on(message.data.get("model"))
            self._begins_work()
        elif type(message).__name__ == "ConversationResetMessage":  # it was told to forget it all
            self._begins(message.new_conversation_id)

    def _runs_on(self, model: Any) -> None:
        if isinstance(model, str) and model and not model.startswith("<"):  # what it says itself has no real one
            self._model = model

    def _begins_work(self) -> None:
        with self._lock:
            if self._at_work:
                return
            self._turn_begins()
            self._at_work = True
            self._has_said, self._error, self._reached = False, "", 0.0
            if not self._interrupt_next:
                return
            self._interrupt_next, self._interrupted = False, True
        self._loop.create_task(self._interrupt_now())

    async def _interrupt_now(self) -> None:
        with contextlib.suppress(Exception):  # it has just ended
            await self._client.interrupt()

    def _some_words(self, event: Mapping[str, Any]) -> None:
        kind, index = event.get("type"), event.get("index")
        id = f"{self._message}:{index}"
        if kind == "message_start":
            self._message = str((event.get("message") or {}).get("id") or new_id())
        elif kind == "content_block_start" and (event.get("content_block") or {}).get("type") == "text":
            self._writing.setdefault(self._message, []).append(id)
        elif kind == "content_block_delta" and (event.get("delta") or {}).get("type") == "text_delta":
            self._saying(id, str(event["delta"].get("text") or ""))

    def _allowance(self, info: Any) -> None:
        windows = info.raw.get("unifiedWindows")
        windows = windows if isinstance(windows, dict) else {}
        for name, hours in ALLOWANCES.items():
            window = windows.get(name)
            if isinstance(window, dict):
                self._limits[hours] = {
                    "hours": hours,
                    "used": float(window.get("utilization") or 0),
                    "until": float(window.get("resetsAt") or 0),
                }
        if info.status == "rejected":
            self._reached, self._until = 1.0, float(info.resets_at or 0)

    def _result(self, result: Any) -> None:
        with self._lock:
            own = (result.origin or {}).get("kind") == "task-notification"
            if own and self._unanswered and not result.num_turns:
                # Resumed after something it left running was ended, it first has an empty turn
                # about that. What was sent comes after it, and an interrupt is meant for that.
                self._interrupt_next = self._interrupt_next or self._interrupted
                self._at_work = self._interrupted = False
                return
            self._unanswered = False
            self._begins_work()  # some commands of its own answer with nothing else
            interrupted = self._interrupted or str(result.terminal_reason or "").startswith("aborted")
            why = str(result.result or " ".join(map(str, result.errors or [])))
            if not result.is_error and not self._has_said and not interrupted:
                self._said(new_id(), why)
            used = result.usage or {}
            into = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
            self._tell(Used(
                sum(int(used.get(name) or 0) for name in into),
                int(used.get("output_tokens") or 0),
                tuple(self._limits[hours] for hours in sorted(self._limits)),
                int(used.get("cache_read_input_tokens") or 0),
                self._model,
                "" if self._start.effort == AUTO else self._start.effort,  # it doesn't tell which one it takes itself
            ))
            self._writing.clear()
            self._looked.clear()
            self._refuse_the_rest()
            self._at_work = self._interrupted = self._interrupt_next = False
            if interrupted:
                self._turn_ends(INTERRUPTED)
            elif not result.is_error:
                self._turn_ends(FINISHED)
            elif self._error == "authentication_failed":
                self._turn_ends(SIGNED_OUT, why)
            elif self._reached:
                self._turn_ends(LIMIT, why, self._until)
            else:
                self._turn_ends(FAILED, why)


    def _refuse_the_rest(self) -> None:
        """The questions that the owner can't answer once the turn is over, as nothing says that a helper waits for them.
        If something does all the same, it goes on."""
        from claude_agent_sdk import PermissionResultDeny

        for id, waiting in list(self._waiting.items()):
            if id in self._questions and self._questions[id].helper is None:
                self._drop(id)
                if not waiting.done():
                    waiting.set_result(PermissionResultDeny(message=NOBODY_ANSWERS))


def _command(
    path: Path, start: Start, session: str, wanted: str, files: Path, no_sandbox: bool = False, shut: Sequence[Path] = ()
) -> list[str]:
    """What the SDK itself would run. "default" is passed too, as it may otherwise start in auto mode.

    Longer things go in `files`, as Windows takes only so much in a command, and `claude` can be a
    .cmd there, to which some characters mean something else.
    """
    mode = {"ask": "default", "auto": "auto"}[start.permissions]
    command = [str(path), "--output-format", "stream-json", "--input-format", "stream-json", "--verbose"]
    command += ["--include-partial-messages", "--replay-user-messages", "--permission-prompt-tool", "stdio"]
    command += ["--permission-mode", mode, "--resume" if session else "--session-id", wanted]
    if start.model != AUTO:
        command += ["--model", start.model]
    if start.effort != AUTO:
        command += ["--effort", start.effort]

    def in_file(name: str, text: str) -> str:
        (files / name).write_text(text, encoding="utf-8", newline="\n")
        return str(files / name)

    if start.instructions:
        command += ["--append-system-prompt-file", in_file("instructions.txt", start.instructions)]
    if start.tools:
        servers = {"mcpServers": {OURS: {"type": "sdk", "name": OURS}}}
        command += ["--mcp-config", in_file("tools.json", json.dumps(servers))]
    box = start.limits.sandbox
    if box:
        tools = [one for one in ONLY_LOOKS if box.network or one not in ON_THE_WEB]
        tools += [*WRITES, "NotebookEdit", ASKS] if start.limits.edits else []
        if not start.limits.runs:
            tools = [*ONLY_FILES, *(WRITES if start.limits.edits else ()), ASKS]
        command += ["--strict-mcp-config", "--tools", ",".join(tools)]
    elif not start.limits.edits:
        also = WRITES if start.limits.writes_in else ()
        command += ["--strict-mcp-config", "--tools", ",".join((*ONLY_LOOKS, *also))]
    rules = _rules(start, no_sandbox, shut)
    settings: dict[str, Any] = {"permissions": rules} if rules else {}
    if start.env or start.without or start.not_for_commands:  # also here, as the owner's own settings can set them again
        settings["env"] = _variables(start)
    if box:
        # They run outside of the sandbox, and can run a script or settings that the agent may change.
        settings["disableAllHooks"] = True
    if box and not no_sandbox:
        opened, commands_out = _opened(start)
        rules["deny"] += commands_out
        settings["sandbox"] = _sandbox(start, opened)
    if settings:
        command += ["--settings", in_file("settings.json", json.dumps(settings))]
    return command


def _variables(start: Start) -> dict[str, str]:
    """An empty one counts as not set. What Claude Code signs in with stays, so its commands have that too."""
    # What it gives its commands in place of the usual proxies is its sandbox's own. It reads no others itself.
    odd = [name for name in start.not_for_commands if name.lower() not in ITS_PROXIES]
    if not start.without:
        return {**dict.fromkeys(odd, ""), **start.env}
    found = [one for some in _settings_for(start.folder) for one in some]
    chosen = {name for one in (os.environ, *(_dict(each.get("env")) for each in found)) for name in PROVIDERS if one.get(name)}
    its = ("ANTHROPIC_", "CLAUDE_", *(prefix for name in chosen for prefix in PROVIDERS[name]))
    helpers = " ".join(str(each.get("apiKeyHelper") or "") for each in found)
    without = [name for name in start.without if not name.upper().startswith(its) and name not in helpers]
    return {**dict.fromkeys((*without, *odd), ""), **start.env}


def _sandbox(start: Start, opened: Sequence[Path]) -> dict[str, Any]:
    """Claude Code's settings for it. What's refused in here counts over what any other settings allow."""
    box = start.limits.sandbox
    return {
        "enabled": True,
        "failIfUnavailable": True,
        "autoAllowBashIfSandboxed": True,
        "allowUnsandboxedCommands": False,
        "allowAppleEvents": False,
        "filesystem": {
            "disabled": False,
            "allowWrite": [str(_real(path)) for path in box.writes],
            "denyWrite": [str(path) for path in (*map(_real, box.keeps), *opened)],
            "denyRead": [str(_real(path)) for path in box.hides],
        },
        "network": {
            "allowedDomains": ["*"] if box.network else [],
            "strictAllowlist": not box.network,
            # Also what the owner allowed for themselves, as Claude Code adds those up.
            "deniedDomains": [] if box.network else ["*"],
            "allowAllUnixSockets": False,
            "allowLocalBinding": box.network or box.localhost,
        },
    }


def _opened(start: Start) -> tuple[list[Path], list[str]]:
    """What other settings would open in the sandbox: places to write, and commands that run outside it.

    Claude Code adds up the lists in the owner's settings, the project's and ae's. So what those
    allow has to be refused by name.
    """
    box, folder = start.limits.sandbox, start.folder
    usual, policies = _settings_for(folder)
    places, outside = [], []
    for found in (*usual, *policies):
        own = _dict(found.get("sandbox"))
        rules = _dict(found.get("permissions"))
        network = _dict(own.get("network"))
        if network.get("allowUnixSockets") or network.get("allowMachLookup"):
            raise _too_open("They let its commands talk to other programs (`allowUnixSockets` or `allowMachLookup`).")
        if not box.network and (network.get("httpProxyPort") or network.get("socksProxyPort")):
            raise _too_open("They have its commands use a proxy of yours (`httpProxyPort` or `socksProxyPort`).")
        outside += _texts(own.get("excludedCommands"))
        places += _texts(_dict(own.get("filesystem")).get("allowWrite")) + _texts(rules.get("additionalDirectories"))
        for rule in _texts(rules.get("allow")):
            if change := re.fullmatch(r"(?:Edit|Write|NotebookEdit)\((.+)\)", rule):
                # In a rule, // is the top of the disk and / the folder of the settings.
                place = change[1]
                places.append(place[1:] if place.startswith("//") else place.lstrip("/") if place[0] == "/" else place)
    shut = []
    for place in places:
        plain = re.split(r"[*?\[{]", place, maxsplit=1)[0]
        at = _real(folder / Path(plain).expanduser())
        if plain != place and not plain.endswith(("/", "\\")):
            at = at.parent  # it's the beginning of a name
        for mine in map(_real, box.writes):
            if _is_in(mine, at) and mine != at:
                raise _too_open(f"They let it write in all of {at}.")
        if not any(_is_in(at, _real(mine)) for mine in box.writes):
            shut.append(at)
    return shut, _commands(*outside)


def _too_open(why: str) -> AeError:
    return AeError(
        f"The settings of Claude Code open more than an agent may have here. {why}",
        "Take that out of Claude Code's settings, or choose another AI tool for this.",
    )


def _dict(found: Any) -> dict[str, Any]:
    return found if isinstance(found, dict) else {}


def _texts(found: Any) -> list[str]:
    return [one for one in found if isinstance(one, str) and one] if isinstance(found, list) else []


def _only_a_companys(folder: Path, what: str) -> bool:
    """Whether a company's policy lets only its own rules or hooks count."""
    _, policies = _settings_for(folder)
    return any(policy.get(what) is True for policy in policies)


def _rules(start: Start, no_sandbox: bool = False, shut: Sequence[Path] = ()) -> dict[str, list[str]]:
    """Those that refuse count over any of the owner's that allow. `shut` is what's shut by its own place."""
    allow = [f"mcp__{OURS}"] if start.tools else []
    for place in start.limits.may_read:
        allow.append(f"Read({_inside(place) if place.is_dir() else _place(place)})")
    deny = _commands(*start.limits.never)
    if box := start.limits.sandbox:
        deny += [f"Read({place})" for path in box.hides for place in (_place(path), _inside(path))]
        deny += [f"Read({_place(_real(folder))}/**/{_any_case(name)})"
                 for folder in box.hides_in for name in box.hides_named]
        deny += [] if start.limits.edits else [*WRITES, "NotebookEdit"]
        deny += [] if start.limits.runs else [*SHELLS, *HELPERS]
        # So that `_may_it` is asked, also about what the owner's own rules allow anywhere.
        ask = [*WRITES, "NotebookEdit", *HELPERS]
        if no_sandbox and start.permissions != "auto":  # in that mode they'd all be a question, and ae's hook is asked instead
            ask += SHELLS
        return {"allow": allow, "deny": deny, "ask": ask}
    if not start.limits.edits:
        deny += ["NotebookEdit"] if start.limits.writes_in else [*WRITES, "NotebookEdit"]
    # `Grep` leaves out what these name, and a command that names one is refused too.
    deny += [f"Read({place})" for path in shut for place in (_place(path), _inside(path))]
    deny += [f"Read({_place(_real(folder))}/**/{_any_case(name)})"
             for folder in start.limits.secrets_in for name in secrets.ENV_FILES]
    for folder in map(_place, map(_real, start.limits.shut_in)):
        deny += [f"Read({folder}/**/{_any_case(name)})" for name in start.limits.shut_files]
        deny += [f"Read({folder}/**/{_any_case(name)}/**)" for name in start.limits.shut_folders]
    # Also if the owner's own rules allow it anywhere: only then is ae asked where it is.
    ask = list(WRITES) if start.limits.writes_in and not start.limits.edits else []
    ask += [] if start.limits.edits else HELPERS  # for `_may_it`
    if start.limits.secrets_in and any(_only_a_companys(start.folder, one) for one in ("allowManagedHooksOnly", "disableAllHooks")):
        ask += SHELLS  # as `_before` may not be asked then
    return {name: rules for name, rules in (("allow", allow), ("deny", deny), ("ask", ask)) if rules}


def _server(tools: Sequence[Tool]) -> Any:
    from claude_agent_sdk import create_sdk_mcp_server, tool

    def made(one: Tool) -> Any:
        @tool(one.name, one.about, dict(one.takes))
        async def run(given: dict[str, Any]) -> dict[str, Any]:
            worked, said = await asyncio.to_thread(use, tools, one.name, given)
            return {"content": [{"type": "text", "text": said}], "is_error": not worked}

        return run

    return create_sdk_mcp_server(OURS, tools=[made(one) for one in tools])


def _transport(command: list[str], start: Start, loop: asyncio.AbstractEventLoop, session: ClaudeSession):
    """In place of the SDK's own, which passes on all our variables and only ends Claude Code itself."""
    from claude_agent_sdk import ProcessError, Transport

    class Lines(Transport):
        def __init__(self) -> None:
            self.code: int | None = None
            self.lines: asyncio.Queue[str | None] = asyncio.Queue()
            self.program = Program(
                command, start.folder, start.name, self._put, self._ended,
                env={**_variables(start), "CLAUDE_CODE_ENTRYPOINT": "sdk-py"},
            )

        def _put(self, line: str | None) -> None:
            with contextlib.suppress(RuntimeError):  # nobody listens any more
                loop.call_soon_threadsafe(self.lines.put_nowait, line)

        def _ended(self, code: int) -> None:
            self.code = code
            self._put(None)

        async def connect(self) -> None:
            pass  # it's running already

        async def write(self, data: str) -> None:
            for line in data.splitlines():
                self.program.write(line)

        async def read_messages(self) -> AsyncIterator[dict[str, Any]]:
            while (line := await self.lines.get()) is not None:
                try:
                    message = json.loads(line)
                except ValueError:
                    self.program.complaints.append(line)
                    continue
                if isinstance(message, dict):
                    yield message
            if not session._stopping:  # or the SDK would wait for an answer that never comes
                raise ProcessError("Claude Code ended.", exit_code=self.code)

        async def end_input(self) -> None:
            pass

        async def close(self) -> None:
            await asyncio.to_thread(self.program.stop)

        def is_ready(self) -> bool:
            return self.code is None

    return Lines()


def _asked_first(tool: str, what: str, edits: bool, why: str, as_written: bool = True) -> str:
    """The no to what Claude Code asks about in its sandbox, which is also all that's kept of it.

    There it asks about a command if it can't tell beforehand which files that touches, such as in a loop or
    with `> $TMPDIR/x <<EOF`. It also does with `; echo "exit=$?"` after a plain `git merge`, and gives no reason,
    so a builder took it that it may not merge. If it can be about that, and not about a place or about leaving the
    sandbox (`as_written`), this says to run the plain command, which is held to the same as any other. It can't be
    sure, as there's no reason either when the owner's own settings say to ask: then a plain one is refused. An agent
    isn't to look for a way around a no, so it names no other way to write one, and nothing to leave out that could
    change what it does. The page finds the refusal by its first words, up to 1,000 letters in all, and the reason
    by the words before it.
    """
    said = ["You can't do that here, and nobody can allow it."]
    if what == RUN:
        said.append("The command wasn't run.")
        if as_written and AS_WRITTEN.fullmatch(why.strip()):
            message = " or code in a commit's message" if edits else ""
            said.append(
                f"It can be only about how it's written, such as `; echo \"exit=$?\"` after a plain command{message}. "
                "If yours has something like that and the plain command does the same, run that by itself, once: you're "
                "told if it fails. If yours was plain already, or that's refused too, it's meant to be: don't write it "
                "another way.")
        said += ["To change a file, use your edit tool."] if edits else []
        said.append("To read or search files, use your tools for that.")
    else:
        said.append(f"{tool} wasn't used.")
    why = _only_the_reason(why)
    said.append(f"Claude Code asked because: {why}" if why else "Claude Code didn't say why it asked.")
    return " ".join(said)


def _only_the_reason(why: str) -> str:
    """Without what it has of the command, and without what comes after it, as that can be how to write it differently."""
    why = re.sub(r"""(?<!\w)(?:'[^']+'|"[^"]+"|`[^`]+`|“[^”]+”)(?!\w)""", "…", " ".join(why.split()))
    first = re.split(r"(?<=[.!?…]) (?=[A-Z])", why, maxsplit=1)[0].rstrip(".")
    # Word by word, as one pattern for it all takes very long over a long word.
    return re.sub(r"[^\s…]+", lambda word: "…" if re.search(r"[/\\$<>*|;{}]", word[0]) else word[0], first)[:LONGEST_REASON]


def _action(tool: str, given: Mapping[str, Any]) -> tuple[str, str]:
    what, name = DOES.get(tool, (OTHER, ""))
    about = str(given.get(name) or "") if name else ""
    return what, about or tool


def _question(id: str, tool: str, given: Mapping[str, Any], context: Any) -> Asks:
    asked = given.get("questions")
    if tool == ASKS and isinstance(asked, list):
        return Asks(id, CHOICE, questions=tuple(
            {
                "question": str(one.get("question") or ""),
                "options": [
                    {"label": str(option.get("label") or ""), "detail": str(option.get("description") or "")}
                    for option in one.get("options") or []
                ],
                "many": bool(one.get("multiSelect")),
            }
            for one in asked
        ))
    what, about = _action(tool, given)
    if tool == "ExitPlanMode":
        return Asks(id, PERMISSION, what, "Go ahead with this plan", str(given.get("plan") or ""))
    if tool in ("Write", "NotebookEdit"):
        detail = "\n".join(f"+{line}" for line in str(given.get("content") or given.get("new_source") or "").splitlines())
    elif tool == "Edit":
        old, new = (str(given.get(name) or "").splitlines() for name in ("old_string", "new_string"))
        detail = "\n".join([*(f"-{line}" for line in old), *(f"+{line}" for line in new)])
        if given.get("replace_all"):
            detail = f"Everywhere in the file:\n{detail}"
    elif tool in DOES:
        detail = str(context.decision_reason or given.get("description") or given.get("prompt") or "")
    else:  # one of the owner's own add-ons, so all it's given
        detail = json.dumps(given, ensure_ascii=False, indent=2)
    return Asks(id, PERMISSION, what, about, detail, where=_where(tool, given) if what == SEARCH else "")


def _at(asked: Asks, given: Mapping[str, Any], place: str) -> dict[str, str]:
    """What it asked for, by the place where that really is."""
    if not place or asked.what not in (READ, SEARCH):
        return {}
    if asked.what == READ:
        return {"file_path": place}
    if asked.where == str(given.get("path") or ""):
        return {"path": place}
    folder, name = os.path.split(place)  # `Glob` had it in what it looks for, and `path` has to be a folder
    return {"path": folder, "pattern": name}


def _where(tool: str, given: Mapping[str, Any]) -> str:
    """The folder that it searches. What it looks for with `Glob` can begin with one itself."""
    pattern, path = str(given.get("pattern") or "") if tool == "Glob" else "", str(given.get("path") or "")
    if re.match(r"[/~\\]|[A-Za-z]:", pattern):
        return pattern
    return "/".join(filter(None, (path, pattern))) if "/" in pattern or "{" in pattern or ".." in pattern else path


def _words(content: Any) -> str:
    if isinstance(content, str):
        return content
    parts = content if isinstance(content, list) else []
    return "\n".join(str(part["text"]) for part in parts if isinstance(part, dict) and part.get("text"))


MODULE = Claude
