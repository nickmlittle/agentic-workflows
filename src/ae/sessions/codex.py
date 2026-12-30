"""Codex, through its own `codex app-server`: a message on each line, as JSON.

`codex app-server generate-ts --out folder` writes down what it understands.
"""

from __future__ import annotations

import base64
import contextlib
import json
import os
import re
import shlex
import sys
import threading
import time
from concurrent.futures import Future
from concurrent.futures import TimeoutError as TooLate
from dataclasses import replace
from importlib import metadata
from pathlib import Path
from typing import Any, Iterator, Mapping

from ae.errors import AeError
from ae.sessions import (
    CHOICE, EDIT, FAILED, FINISHED, HELPER, INTERRUPTED, LIMIT, OTHER, PERMISSION, PLAIN, READ, RUN,
    SIGNED_OUT, STARTS_WITHIN, WEB, Answer, Asks, Heard, NoSuchSession, Session, SessionTool, Start, Used,
    _real, named, new_id, reason, use,
)
from ae.rules import commands
from ae.rules.lead import FROM_AE
from ae.service import shown
from ae.sessions import never
from ae.sessions.program import WINDOWS, Program
from ae.settings import AUTO, data_dir

MAC = sys.platform == "darwin"
ANSWERS_WITHIN = 30  # seconds
AGAIN_AFTER = 0.5
# "untrusted" asks before anything but looking. A yes counts for that one thing, which then
# isn't held back by the sandbox. Unless it's told who to ask, Codex may have a model of its own
# say yes in the owner's place. With "auto" that's left to Codex.
PERMISSIONS = {
    "ask": {"approvalPolicy": "untrusted", "sandbox": "read-only", "approvalsReviewer": "user"},
    "auto": {"approvalPolicy": "on-request", "sandbox": "workspace-write"},
}
LIMITS = ("usageLimitExceeded", "sessionBudgetExceeded", "apiKeySpendLimitExceeded",
          "projectSpendLimitExceeded", "organizationSpendLimitExceeded", "gatewaySpendLimitExceeded")
# Something in a message that isn't as this version of ae knows it. The rest may be fine.
UNREADABLE = (AttributeError, KeyError, TypeError, ValueError)
# How ae's sandbox is called in Codex's settings. While it has one of its own by name, a command that
# the owner's rules always allow stays in it too. With `sandbox`, those get out.
PROXY = "network_proxy"  # what holds an agent to this laptop. Codex calls it experimental
PROFILE = "ae-worker"
# Codex is only given an agent's tools when a conversation begins, and keeps them with it. So ae notes which
# conversations began with this one, to see that one that's resumed for it doesn't have it.
ADDED = "look"
MOST_CARRIED = 200_000  # characters of what was said that go on to a new conversation
# The system's own. The agent can choose another, which can be a program it wrote itself.
SHELLS = tuple(f"{folder}/{name}" for folder in ("/bin", "/usr/bin") for name in ("bash", "zsh", "sh"))


class Refused(AeError):
    """Codex answered a request with an error."""


class Codex(SessionTool):
    name = "codex"
    label = "Codex"
    command = "codex"
    how_to_install = "See https://developers.openai.com/codex"

    def _begin(self, path: Path, start: Start, session: str) -> Session:
        return CodexSession(self, path, start, session)


class CodexSession(Session):
    label = Codex.label

    def __init__(self, tool: Codex, path: Path, start: Start, session: str) -> None:
        super().__init__()
        self._start, self._path = start, path
        self._folder = start.folder
        self._effort = {} if start.effort == AUTO else {"effort": start.effort}
        self._requests: dict[int, Future] = {}
        self._last = 0
        self._asked: dict[str, tuple[Any, str, Mapping[str, Any]]] = {}  # question -> its own id for it
        self._changes: dict[str, str] = {}  # of files, by the action that makes them
        self._changing: dict[str, tuple[str, ...]] = {}  # which files
        self._turn = ""
        self._profile = f"{PROFILE}-{new_id()}"  # so that no settings are there for it already
        self._idle = threading.Event()
        self._sending = threading.Lock()
        self._tokens = [0, 0, 0]  # in, out, and of those that went in the cached ones
        self._model = self._thinks = ""
        self._limits: dict[int, dict[str, float]] = {}
        # What it says while it starts waits until the start is over.
        self._program = Program([str(path), "app-server"], start.folder, start.name, self._hear, self._gone,
                                env={**_without(start), **start.env})
        try:
            self._starts(tool, start, session)
        except BaseException:
            self.stop()
            raise

    def _starts(self, tool: Codex, start: Start, session: str) -> None:
        self._request("initialize", {
            "clientInfo": {"name": "ae", "title": "ae", "version": metadata.version("agentic-workflows")},
            "capabilities": {"experimentalApi": bool(start.tools), "requestAttestation": False},
        }, STARTS_WITHIN)
        self._write({"method": "initialized"})
        account = self._request("account/read", {"refreshToken": False})
        if account.get("requiresOpenaiAuth") and not account.get("account"):
            raise tool.signed_out()
        wanted = {"cwd": str(start.folder), **PERMISSIONS[start.permissions]}
        if start.model != AUTO:
            wanted["model"] = start.model
        if start.instructions:
            wanted["developerInstructions"] = start.instructions
        if not start.limits.edits:
            wanted["sandbox"] = "read-only"
        if start.limits.sandbox:
            self._sandbox_is_ready()
            del wanted["sandbox"]
            # It can't ask to get out of it. What it can't do in there, it can't do.
            wanted.update(approvalPolicy="never", approvalsReviewer="user",
                          config=self._sandbox(start, self._profile))
        if start.limits.never or start.limits.sandbox or start.limits.secrets_in:
            wanted["config"] = {**wanted.get("config", {}), **self._held(wanted)}
        adds = any(one.name == ADDED for one in start.tools)
        # Nothing to carry over where it has the tool, or where nothing was said.
        said = self._earlier(session) if session and adds and not _began_with_it(session) else []
        if session and not said:
            with _known(session):
                begun = self._request(
                    "thread/resume", {**wanted, "threadId": session, "excludeTurns": True}, STARTS_WITHIN
                )
        else:
            tools = [
                {"type": "function", "name": one.name, "description": one.about, "inputSchema": dict(one.takes)}
                for one in start.tools
            ]
            begun = self._request(
                "thread/start", {**wanted, **({"dynamicTools": tools} if tools else {})}, STARTS_WITHIN
            )
            if said:
                self._request("thread/inject_items", {"threadId": begun["thread"]["id"], "items": said})
        self._model = str(begun.get("model") or "")
        self._thinks = str(self._effort.get("effort") or begun.get("reasoningEffort") or "")
        if (start.limits.never or start.limits.secrets_in) and not self._hook(begun["thread"]["id"], "trusted"):
            raise AeError("This version of Codex can't be kept from what a lead may not do.",
                          "Update Codex, or choose Claude Code in `ae setup`.")
        if start.limits.sandbox and (begun.get("activePermissionProfile") or {}).get("id") != self._profile:
            raise AeError("Codex didn't take the sandbox that this agent needs.",
                          "Update Codex, or choose Claude Code. A company's rules for Codex can refuse it too.")
        if self._only_here(wanted) and not self._has_proxy(begun["thread"]["id"]):
            raise AeError("Codex didn't keep the network shut for this agent.", "Update Codex, or choose Claude Code.")
        if start.limits.sandbox and any(
                hook["enabled"] and hook["trustStatus"] != "untrusted" for hook in self._others(begun["thread"]["id"])):
            raise AeError("Codex didn't switch off the owner's hooks, which run outside of its sandbox.",
                          "Update Codex, or choose Claude Code.")
        if adds and (said or not session):
            _note_that_it_has_it(begun["thread"]["id"])
        self._begins(begun["thread"]["id"])

    def _earlier(self, thread: str) -> list[dict[str, Any]]:
        """What the two said in a conversation, to go on with in a new one. Not what was run, or what came of it."""
        with _known(thread):
            read = self._request("thread/read", {"threadId": thread, "includeTurns": True}, STARTS_WITHIN)
        said = []
        try:
            for item in (item for turn in read["thread"]["turns"] for item in turn["items"]):
                if item["type"] == "userMessage":
                    words = "\n".join(part["text"] for part in item["content"] if part["type"] == "text")
                    said.append(("user", "input_text", words))
                elif item["type"] == "agentMessage":
                    said.append(("assistant", "output_text", item["text"]))
        except UNREADABLE as error:
            raise AeError("ae can't read this Codex conversation, to go on with it where it has the newer tools.",
                          "Update Codex, or choose Claude Code.") from error
        said = [one for one in said if one[2]]
        if not said:
            return []
        # The first says what the work is. After it, the newest count most.
        kept, left = [], MOST_CARRIED - len(said[0][2])
        for one in reversed(said[1:]):
            left -= len(one[2])
            if left < 0:
                break
            kept.append(one)
        gone = len(said) - 1 - len(kept)
        note = (f"{FROM_AE} This goes on from an earlier conversation, in a new one, so that you have the tools you're "
                "given now. What the two of you said there follows. What you ran, and what came of it, isn't in it: "
                "look again before you rely on it." + (f" {gone} older messages are left out." if gone else ""))
        return [{"type": "message", "role": role, "content": [{"type": kind, "text": words}]}
                for role, kind, words in (("user", "input_text", note), said[0], *reversed(kept))]

    def _sandbox_is_ready(self) -> None:
        """On Windows somebody has to set it up once. The one that needs no setting up leaves the network
        open, and can't keep an agent from reading anything."""
        if WINDOWS and self._request("windowsSandbox/readiness", {}).get("status") != "ready":
            raise AeError("Codex's sandbox isn't set up on this laptop, so an agent can't be held to its folder.",
                          "Open `codex` in a terminal and choose the sandbox that needs an administrator.")

    def _sandbox(self, start: Start, profile: str) -> dict[str, Any]:
        """Codex adds the owner's settings and the project's to what ae gives. So what those open is shut here.

        It only counts the project's once a conversation has begun there, so this looks at each by itself.
        """
        try:
            told = self._request("config/read", {"cwd": str(start.folder), "includeLayers": True})
            found = [_dict(layer["config"]) for layer in told["layers"]]
            ruled = _dict(self._request("configRequirements/read", {}).get("requirements")).get("network")
        except (Refused, KeyError, TypeError) as error:
            raise AeError("ae can't see which settings Codex would add to an agent's sandbox.",
                          "Update Codex, or choose Claude Code.") from error
        proxies = [_dict(_dict(one.get("features")).get(PROXY)) for one in found]
        lets_out = ruled or any(set(proxy) - {"enabled"} for proxy in proxies) or _has_network_rule(start.folder)
        return {
            **_profile(start, profile, self._path, here=not lets_out),
            # The programs of add-ons run outside of the sandbox, and can be the project's own. Codex wants
            # the rest of it too, as it doesn't know a project's yet.
            "mcp_servers": {name: {**_dict(server), "enabled": False} for one in reversed(found)
                            for name, server in _dict(one.get("mcp_servers")).items()},
        }

    def _held(self, wanted: Mapping[str, Any]) -> dict[str, Any]:
        """Settings with a hook that refuses what this agent may never run, whatever the owner's rules allow.

        Codex runs a hook only once it's trusted, by a number for what's in it. It gives that number in
        a conversation, so this begins one that isn't kept. Trusting all hooks at once would be
        simpler, but the project can have some that the owner never looked at.
        """
        add_ons = self._start.limits.edits and not self._start.limits.sandbox
        hooks = {"PreToolUse": [{"hooks": [never.hook(self._start.limits.never, add_ons, self._start.limits.secrets_in)]}]}
        given = {**wanted, "ephemeral": True, "config": {**wanted.get("config", {}), "hooks": hooks}}
        first = self._request("thread/start", given, STARTS_WITHIN)["thread"]["id"]
        ours = self._hook(first)
        state: dict[str, Any] = {ours["key"]: {"trusted_hash": ours["currentHash"]}} if ours else {}
        if self._start.limits.sandbox:
            # The owner's own run outside of it, and can run a script or settings that the agent may change.
            state.update({hook["key"]: {"enabled": False} for hook in self._others(first)})
        held = {"hooks": {**hooks, "state": state}}
        if self._only_here(wanted) and not self._has_proxy(first):
            profile = wanted["config"]["permissions"][self._profile]
            held["permissions"] = {self._profile: {**profile, "network": {"enabled": False}}}
        self._request("thread/unsubscribe", {"threadId": first})
        return held

    def _only_here(self, wanted: Mapping[str, Any]) -> bool:
        """Whether it gets this laptop's own servers and nothing beyond."""
        config = wanted.get("config", {})
        return bool(config.get("features", {}).get(PROXY)) and config["permissions"][self._profile]["network"]["enabled"]

    def _has_proxy(self, thread: str) -> bool:
        """Without it, what lets an agent reach this laptop lets it reach everything. Codex may still change it."""
        listed = self._request("experimentalFeature/list", {"threadId": thread, "names": [PROXY]})["data"]
        return any(one["name"] == PROXY and one["enabled"] for one in listed)

    def _others(self, thread: str) -> list[dict[str, Any]]:
        """Hooks that aren't from ae. A company's can't be switched off."""
        listed = self._request("hooks/list", {"threadId": thread})["data"]
        return [hook for each in listed for hook in each["hooks"]
                if hook["source"] != "sessionFlags" and not hook.get("isManaged")]

    def _hook(self, thread: str, status: str = "") -> dict[str, Any] | None:
        """The one that ae gave, if this conversation has it and it's as wanted."""
        listed = self._request("hooks/list", {"threadId": thread})["data"]
        for one in (hook for each in listed for hook in each["hooks"]):
            if one["source"] == "sessionFlags" and one["enabled"] and status in ("", one["trustStatus"]):
                return one
        return None

    def _gone(self, code: int) -> None:
        why = f"Codex ended by itself. {reason(self._program.complaints, f'Its exit code was {code}.')}"
        self._idle.set()
        with self._lock:
            waiting = list(self._requests.values())
            self._requests.clear()
        for one in waiting:
            one.set_exception(AeError(why))
        self._ends(why)

    # What we say

    def _write(self, message: Mapping[str, Any]) -> None:
        self._program.write(json.dumps(message))

    def _request(self, method: str, given: Mapping[str, Any], within: float = ANSWERS_WITHIN) -> dict[str, Any]:
        """Never from the thread that hears the answer."""
        try:
            return self._post(method, given).result(within)
        except TooLate as error:
            raise AeError(f"Codex didn't answer within {within:g} seconds.") from error

    def _post(self, method: str, given: Mapping[str, Any]) -> Future[dict[str, Any]]:
        """Without waiting for the answer."""
        answer: Future[dict[str, Any]] = Future()
        with self._lock:
            self._last += 1
            id = self._last
            self._requests[id] = answer
        try:
            self._write({"id": id, "method": method, "params": given})
        except AeError:
            with self._lock:
                self._requests.pop(id, None)
            raise
        return answer

    def _send(self, text: str, id: str) -> None:
        self._takes(text)
        if id:  # it has one at once, also while a command runs, and keeps it if it's stopped
            self._tell(Heard(id))

    def _takes(self, text: str) -> None:
        given = self._message(text)
        with self._sending:
            if self._turn:
                try:
                    self._request("turn/steer", {**given, "expectedTurnId": self._turn})
                    return
                except Refused:
                    pass  # it has just ended, or takes nothing now
            self._idle.clear()
            begun = self._request("turn/start", {**given, **self._effort})
            with self._lock:
                # It can be over already, and then this would be taken for one that goes on.
                if self._in_turn and not self._turn:
                    self._turn = begun["turn"]["id"]

    def _message(self, text: str) -> dict[str, Any]:
        return {"threadId": self.id, "input": [{"type": "text", "text": text, "text_elements": []}]}

    def _interrupt(self) -> None:
        with self._sending:  # or its turn may not have a name yet
            turn = self._turn
        until = time.monotonic() + ANSWERS_WITHIN
        # Codex loses one that comes in the first moments of a turn, so it's told until it has ended.
        while turn and turn == self._turn and not self._over.is_set():
            self._post("turn/interrupt", {"threadId": self.id, "turnId": turn})
            if self._idle.wait(AGAIN_AFTER):
                return
            if time.monotonic() > until:
                raise AeError("Codex didn't stop answering.", "Stop the agent, and resume it.")

    def _answer(self, asked: Asks, answer: Answer) -> None:
        id, method, given = self._asked.pop(asked.id)
        yes = answer.yes is not False
        if method == "item/tool/requestUserInput":
            chosen = {
                one["id"]: {"answers": list(answer.choices.get(one["question"], ()))} if yes else {"answers": []}
                for one in given["questions"]
            }
            result: dict[str, Any] = {"answers": chosen}
        elif method == "item/permissions/requestApproval":
            result = {"permissions": given["permissions"] if yes else {}, "scope": "turn"}
        elif method == "mcpServer/elicitation/request":
            result = {"action": "accept" if yes else "decline", "content": {} if yes else None, "_meta": None}
        else:
            result = {"decision": "accept" if yes else "decline"}
        note = answer.note.strip()
        if note and not yes and self._turn:
            # A no has no place for a reason. So that goes first, or it would go on without.
            told = f"{FROM_AE} {note}" if answer.from_ae else note  # it comes as a message, like the owner's
            self._post("turn/steer", {**self._message(told), "expectedTurnId": self._turn})
        self._write({"id": id, "result": result})

    # What it says

    def _hear(self, line: str) -> None:
        try:
            message = json.loads(line)
        except ValueError:
            self._program.complaints.append(line)
            return
        if not isinstance(message, dict):
            return
        method, given = message.get("method"), message.get("params") or {}
        if method and "id" in message:
            try:
                self._is_asked(message["id"], method, given)
            except UNREADABLE:  # or it would wait for an answer forever
                self._write({"id": message["id"], "error": {"code": -32602, "message": "ae can't read that"}})
        elif method:
            # Its helpers have conversations of their own.
            if given.get("threadId") in (None, self.id):
                with contextlib.suppress(*UNREADABLE):
                    self._notice(method, given)
        else:
            with self._lock:
                answer = self._requests.pop(message.get("id"), None)
            if answer and "error" in message:
                answer.set_exception(Refused(f"Codex said no: {(message['error'] or {}).get('message')}"))
            elif answer:
                answer.set_result(message.get("result") or {})

    def _notice(self, method: str, given: Mapping[str, Any]) -> None:
        if method == "turn/started":
            with self._lock:
                self._turn = given["turn"]["id"]
                self._tokens = [0, 0, 0]
                self._idle.clear()
                self._turn_begins()
        elif method == "item/agentMessage/delta":
            self._saying(given["itemId"], given["delta"])
        elif method == "item/started":
            self._item(given["item"], False)
        elif method == "item/completed":
            self._item(given["item"], True)
        elif method == "thread/tokenUsage/updated":
            last = given["tokenUsage"]["last"]
            self._tokens[0] += last["inputTokens"]
            self._tokens[1] += last["outputTokens"]
            self._tokens[2] += last.get("cachedInputTokens") or 0
        elif method == "model/rerouted":
            self._model = str(given["toModel"])
        elif method == "account/rateLimits/updated":
            self._allowance(given["rateLimits"])
        elif method == "serverRequest/resolved":
            for question, (id, _, _) in list(self._asked.items()):
                if id == given["requestId"]:
                    self._asked.pop(question, None)
                    self._drop(question)
        elif method == "turn/completed":
            self._completed(given["turn"])

    def _item(self, item: Mapping[str, Any], over: bool) -> None:
        id, kind = item["id"], item["type"]
        if kind == "agentMessage":
            if over:
                self._said(id, item["text"])
            return
        action = _action(item)
        if kind == "dynamicToolCall":
            action = named(self._start.tools, item["tool"], item.get("arguments"))
        if action is None:
            return
        if kind == "fileChange":
            self._changes[id] = _changes(item)
            self._changing[id] = _all_files(item)
        with self._lock:
            if id not in self._actions and (action[1] or over):  # a search has no words at first
                self._doing(id, *action)
            if over:
                self._changes.pop(id, None)
                self._changing.pop(id, None)
                worked = item.get("status", "completed") == "completed" and not item.get("exitCode")
                self._did(id, worked, _output(item))

    def _allowance(self, found: Mapping[str, Any]) -> None:
        for window in (found.get("primary"), found.get("secondary")):
            if window and window.get("windowDurationMins"):
                hours = round(window["windowDurationMins"] / 60)
                self._limits[hours] = {
                    "hours": hours,
                    "used": window["usedPercent"] / 100,
                    "until": float(window.get("resetsAt") or 0),
                }

    def _completed(self, turn: Mapping[str, Any]) -> None:
        with self._lock:
            self._turn = ""
            for question, (_, _, given) in list(self._asked.items()):  # it says so itself, but later
                if given.get("turnId") == turn["id"]:
                    self._asked.pop(question, None)
                    self._drop(question)
            limits = tuple(self._limits[hours] for hours in sorted(self._limits))
            if self._in_turn:
                into, out, cached = self._tokens
                self._tell(Used(into, out, limits, cached, self._model, self._thinks))
            error = turn.get("error") or {}
            why, info = str(error.get("message") or ""), error.get("codexErrorInfo")
            if turn["status"] == "interrupted":
                self._turn_ends(INTERRUPTED)
            elif turn["status"] == "completed":
                self._turn_ends(FINISHED)
            elif info == "unauthorized":
                self._turn_ends(SIGNED_OUT, why)
            elif info in LIMITS:
                full = [one["until"] for one in limits if one["used"] >= 1]
                self._turn_ends(LIMIT, why, max(full, default=0))
            else:
                self._turn_ends(FAILED, why)
            self._idle.set()

    def _is_asked(self, id: Any, method: str, given: Mapping[str, Any]) -> None:
        if method == "item/tool/call":  # not in this thread, as it can take a while
            threading.Thread(target=self._use, args=(id, given["tool"], given["arguments"]), daemon=True).start()
            return
        if self._never(method, given):
            self._write({"id": id, "result": {"decision": "decline"}})
            return
        if self._start.limits.sandbox and method == "item/permissions/requestApproval":
            self._write({"id": id, "result": {"permissions": {}, "scope": "turn"}})
            return
        held = self._could_show(method, given)
        if held.no:  # its hook has refused these by now, but for what's typed into a program that's running
            self._refuses(id, held.no)
            return
        asks = _question(method, given, self._folder, self._changes.get(given.get("itemId") or "", ""))
        if asks and held.asks:
            asks = replace(asks, note=" ".join(filter(None, (asks.note, held.asks))))
        if asks:
            with self._lock:
                self._asked[asks.id] = (id, method, given)
                self._ask(asks)
        elif method == "item/tool/requestUserInput":
            self._write({"id": id, "result": {"answers": {}}})
        elif method == "mcpServer/elicitation/request":
            self._write({"id": id, "result": {"action": "decline", "content": None, "_meta": None}})
        else:  # such as for a token, which ae never handles
            self._write({"id": id, "error": {"code": -32601, "message": f"ae can't answer {method}"}})

    def _use(self, id: Any, name: str, given: Any) -> None:
        worked, said = use(self._start.tools, name, given)
        seen = [{"type": "inputImage", "imageUrl": f"data:image/png;base64,{base64.b64encode(picture).decode()}"}
                for picture in getattr(said, "pictures", ())]
        with contextlib.suppress(AeError):  # it has gone meanwhile
            self._write({"id": id, "result": {
                "contentItems": [{"type": "inputText", "text": str(said)}, *seen], "success": worked}})

    def _could_show(self, method: str, given: Mapping[str, Any]) -> shown.Held:
        """Of the files that are shut to it."""
        folders, command = self._start.limits.secrets_in, str(given.get("command") or "")
        if not folders or not command or method != "item/commandExecution/requestApproval":
            return shown.NOTHING
        typed = given.get("kind") == "writeStdin"
        return shown.command(command if typed else _plain(command), str(given.get("cwd") or self._folder), folders, WINDOWS)

    def _refuses(self, id: Any, why: str) -> None:
        if self._turn:  # as in `_answer`
            self._post("turn/steer", {**self._message(f"{FROM_AE} {why}"), "expectedTurnId": self._turn})
        self._write({"id": id, "result": {"decision": "decline"}})

    def _never(self, method: str, given: Mapping[str, Any]) -> bool:
        """What this agent can't do, so the owner isn't asked."""
        if method == "item/fileChange/requestApproval":
            files = self._changing.get(given.get("itemId") or "", ())
            if given.get("grantRoot"):  # a yes would count for more in there
                files = (*files, str(Path(given["grantRoot"], "any")))
            return not self._start.limits.may_change(self._folder, *files)
        command = _plain(str(given.get("command") or ""))
        return method == "item/commandExecution/requestApproval" and (
            # In a sandbox it only asks to get out of it.
            bool(self._start.limits.sandbox) or commands.is_one_of(command, self._start.limits.never)
        )


def _without(start: Start) -> dict[str, str]:
    """An agent's commands can look at what Codex itself was started with. So it only gets what it signs in with:
    its own, and what the owner's settings for it name."""
    try:
        named = (_home() / "config.toml").read_text(encoding="utf-8", errors="replace")
    except OSError:
        named = ""
    its = ("OPENAI_", "CODEX_", *(("AWS_",) if "amazon-bedrock" in named else ()))
    return {name: "" for name in start.without
            if not name.upper().startswith(its) and not re.search(rf"\b{re.escape(name)}\b", named)}


@contextlib.contextmanager
def _known(thread: str) -> Iterator[None]:
    try:
        yield
    except Refused as error:
        if any(words in str(error) for words in ("no rollout found", "not found", "not loaded", "invalid thread")):
            raise NoSuchSession(f"Codex doesn't have the conversation {thread}.") from error
        raise


def _began_with_it(thread: str) -> bool:
    return (data_dir() / "codex-looks" / thread).exists()


def _note_that_it_has_it(thread: str) -> None:
    if PLAIN.fullmatch(thread):
        with contextlib.suppress(OSError):  # then it's carried over once more than it had to be
            (data_dir() / "codex-looks").mkdir(parents=True, exist_ok=True)
            (data_dir() / "codex-looks" / thread).touch()


def _dict(found: Any) -> dict[str, Any]:
    return found if isinstance(found, dict) else {}


def _home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def _has_network_rule(folder: Path) -> bool:
    """Whether the owner or the project allows Codex a site by a rule of its own, which counts in any sandbox."""
    places = (_home(), Path("/etc/codex"), *(place / ".codex" for place in (folder, *folder.parents)))
    try:
        return any("network_rule" in rules.read_text(encoding="utf-8", errors="replace")
                   for place in places for rules in place.glob("rules/*.rules"))
    except OSError:
        return True


def _profile(start: Start, name: str, program: Path, here: bool = True) -> dict[str, Any]:
    """Codex's settings for the sandbox. What's named more exactly counts over what it's in.

    `program` is Codex itself. `here` is whether servers on this laptop can be opened without opening more.
    """
    box = start.limits.sandbox
    files = {str(_real(path)): "write" for path in box.writes}
    files.update({str(_real(path)): "read" for path in box.keeps})
    files.update({_as_named(str(_real(path))): "deny" for path in box.hides})
    for place in map(_real, box.hides):
        if place in _real(program).parents:  # its own tools for files are the same program, in the sandbox
            files[str(place / _real(program).relative_to(place).parts[0])] = "read"
    if MAC:  # what's typed in the owner's terminals. That shuts one that a command opens for itself too
        files["/dev/ttys*"] = "deny"
    for folder in box.hides_in:
        files.update({f"{_as_named(_real(folder).as_posix())}/**/{name}": "deny" for name in box.hides_named})
    # Not tried on Windows, so not there.
    here = here and box.localhost and not box.network and not WINDOWS
    return {
        **({"features": {PROXY: True}} if here else {}),
        "default_permissions": name,
        "permissions": {name: {
            "extends": ":read-only", "filesystem": files, "network": {
                "enabled": True, "allow_local_binding": True} if here else {"enabled": box.network}}},
        "notify": [],  # a program of the owner's, which would run outside of it
        # A login shell would read the owner's own settings again, with what `env` takes away.
        "allow_login_shell": False,
        "shell_environment_policy": {"inherit": "all", "exclude": [*start.without, *start.not_for_commands],
                                     "set": dict(start.env)},
        **({"windows": {"sandbox": "elevated"}} if WINDOWS else {}),
    }


def _as_named(place: str) -> str:
    """Codex takes `app/[id]` for a pattern, which isn't that folder."""
    return place.replace("[", "[[]")


def _question(method: str, given: Mapping[str, Any], folder: Path, change: str) -> Asks | None:
    """None for what ae doesn't ask the owner. `change` is what it would do to files."""
    why = str(given.get("reason") or "")
    if method == "item/commandExecution/requestApproval":
        network = given.get("networkApprovalContext") or {}
        if network.get("host"):
            return Asks(new_id(), PERMISSION, WEB, str(network["host"]), why)
        command, typed = str(given.get("command") or ""), given.get("kind") == "writeStdin"
        elsewhere = str(given["cwd"]) if given.get("cwd") and not _same(given["cwd"], folder) else ""
        return Asks(new_id(), PERMISSION, RUN, (command if typed else _plain(command)) or "Something that Codex doesn't name", why,
                    usual=not typed and not elsewhere, where="" if typed else elsewhere,
                    note="This is typed into a program that's already running." if typed else "")
    if method == "item/fileChange/requestApproval":
        files, _, detail = change.partition("\n")
        if given.get("grantRoot"):
            detail = f"A yes may also count for later changes in {given['grantRoot']}\n{detail or why}"
        return Asks(new_id(), PERMISSION, EDIT, files or "Files that Codex doesn't name", detail or why)
    if method == "item/permissions/requestApproval":
        wanted = json.dumps(given["permissions"], ensure_ascii=False, indent=2)
        return Asks(new_id(), PERMISSION, OTHER, why or "More permissions", wanted)
    if method == "item/tool/requestUserInput":
        if any(one.get("isSecret") for one in given["questions"]):
            return None  # what ae is told is kept, so never a password
        return Asks(new_id(), CHOICE, questions=tuple(
            {
                "question": one["question"],
                "options": [
                    {"label": option["label"], "detail": option.get("description") or ""}
                    for option in one.get("options") or []
                ],
                "many": False,
            }
            for one in given["questions"]
        ))
    if method == "mcpServer/elicitation/request" and given.get("mode") != "url":
        if not (given.get("requestedSchema") or {}).get("properties"):  # only a yes or no
            return Asks(new_id(), PERMISSION, OTHER, str(given.get("message") or ""), given["serverName"])
    return None


def _same(path: str, folder: Path) -> bool:
    try:
        return folder.samefile(path)
    except OSError:
        return False


def _action(item: Mapping[str, Any]) -> tuple[str, str] | None:
    """None for what isn't one, such as thinking."""
    kind = item["type"]
    if kind == "commandExecution":
        return RUN, _plain(item["command"])
    if kind == "fileChange":
        return EDIT, _files(item)
    if kind == "imageView":
        return READ, str(item["path"])
    if kind == "webSearch":
        return WEB, str(item.get("query") or "")
    if kind == "collabAgentToolCall":
        return HELPER, str(item.get("prompt") or item["tool"])
    if kind == "mcpToolCall":
        return OTHER, f"{item['server']}: {item['tool']}"
    if kind == "dynamicToolCall":
        return OTHER, str(item["tool"])
    return None


def _plain(command: str) -> str:
    """Without the shell that Codex puts around it."""
    try:
        parts = shlex.split(command)
    except ValueError:
        return command
    if len(parts) == 3 and parts[0] in SHELLS and parts[1] in ("-c", "-lc"):
        return parts[2]
    return command


def _files(item: Mapping[str, Any]) -> str:
    return ", ".join(str(one["path"]) for one in item.get("changes") or [])


def _all_files(item: Mapping[str, Any]) -> tuple[str, ...]:
    """Also where one is moved to."""
    kinds = [(one, one.get("kind") or {}) for one in item.get("changes") or []]
    return tuple(str(file) for one, kind in kinds for file in (one["path"], kind.get("move_path")) if file)


def _changes(item: Mapping[str, Any]) -> str:
    """The files, and then what changes in them."""
    changes = item.get("changes") or []
    diffs = [str(one.get("diff") or "").rstrip() for one in changes]
    if len(changes) > 1:
        diffs = [f"{one['path']}\n{diff}" for one, diff in zip(changes, diffs)]
    return "\n".join([_files(item), *diffs])


def _output(item: Mapping[str, Any]) -> str:
    if item["type"] == "commandExecution":
        return str(item.get("aggregatedOutput") or "")
    if item["type"] == "dynamicToolCall":
        return "\n".join(str(part.get("text") or "") for part in item.get("contentItems") or [])
    if item["type"] == "mcpToolCall":
        if item.get("error"):
            return str(item["error"].get("message") or "")
        parts = (item.get("result") or {}).get("content") or []
        return "\n".join(str(part["text"]) for part in parts if isinstance(part, dict) and part.get("text"))
    return ""


MODULE = Codex
