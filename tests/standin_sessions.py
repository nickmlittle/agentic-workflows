"""Stand-ins for Claude Code and Codex, each speaking its tool's own protocol.

    python standin_sessions.py claude|codex <what it's started with>

Most tests have them in their own process instead: see `InProcess` in `session_contract.py`.
What they were sent decides what they do, the same for both. See `Agent`. The shapes are those
of Claude Code 2.1.358 and Codex 0.180.0, as they came out of the real ones.
"""

import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from fnmatch import fnmatchcase
from pathlib import Path

SLEEPS = "import time; time.sleep(60)"
# What it starts can't have its own input: that's being read here, and Windows would wait for that.
NOTHING = subprocess.DEVNULL


class Stopped(Exception):
    """The turn was interrupted."""


class Agent:
    """What it's told: one of these, and what comes after it.

    say TEXT        long            run COMMAND     edit FILE       choose
    leave           fail            limit           signed out      crash           quit
    vanish
    odd             helper          loud            recall          env
    deaf            told            tools           use TOOL {...}
    aside COMMAND   forget COMMAND  forgotten       (Claude Code: a helper that asks as the turn ends)
    With a sandbox it runs a command without asking, as the real ones do. What the sandbox then keeps it
    from is up to them, and isn't simulated. For a file it is.
    always COMMAND  (Codex: one that the owner's own rules allow, so it doesn't ask)
    """

    takes = 0.05  # seconds, for a turn to begin

    def __init__(self, out, folder):
        """`out` gets each line it says. `folder` is only given to one without its own program."""
        self.out, self.folder, self.gone = out, folder, False
        self.stopped, self.busy = threading.Event(), threading.Event()
        self.answers, self.waiting = {}, {}
        self.deaf = False
        self.added = []

    def put(self, message):
        self.out(json.dumps(message))

    def end(self):
        """In a program of its own, this is for the system to do."""
        self.gone = True
        self.stopped.set()

    def really_begins(self):
        """An interrupt before this is lost."""
        time.sleep(self.takes)
        self.stopped.clear()
        if self.gone:
            self.stopped.set()

    def begin(self, text):
        self.busy.set()
        self.stopped.clear()
        threading.Thread(target=self.turn, args=(text,), daemon=True).start()

    def ask(self, id, put):
        """Waits for the answer to a question. Raises if the turn is interrupted."""
        answered = self.waiting[id] = threading.Event()
        put()
        while not answered.wait(0.01):
            if self.stopped.is_set():
                self.drop(id)
                raise Stopped
        return self.answers.pop(id)

    def turn(self, text):
        self.note(text)
        self.opens()
        self.takes_in(text)
        error = ""
        try:
            word, _, rest = text.partition(" ")
            getattr(self, f"do_{word}", self.do_wonder)(rest)
            while self.added:
                self.takes_in(more := self.added.pop(0))
                self.says(f"also: {more}")
        except Stopped:
            error = "interrupted"
        except KeyError as asked_for:
            error = asked_for.args[0]
        self.busy.clear()
        self.closes(error)

    def takes_in(self, text):
        """What it says of it, if it does."""

    # What it was told before, so that one that's resumed remembers it

    def note(self, text):
        with self.memory().open("a", encoding="utf-8") as file:
            file.write(json.dumps(text) + "\n")

    def memory(self):
        folder = Path.home() / "standin-sessions"
        folder.mkdir(exist_ok=True)
        return folder / f"{self.session}.jsonl"

    # What it can be told

    def do_wonder(self, _):
        self.says("I don't know what to do with that.")

    def do_say(self, text):
        self.says(text)

    def do_long(self, _):
        self.says("one two three", whole=False)
        if not self.stopped.wait(20):
            raise KeyError("nobody stopped it")  # or a stop button that does nothing would seem to work
        raise Stopped

    def do_deaf(self, _):
        """It doesn't take an interrupt any more."""
        self.deaf = True
        self.do_long("")

    def do_recall(self, _):
        lines = self.memory().read_text(encoding="utf-8").splitlines()
        self.says(" / ".join(map(json.loads, lines)))

    def do_env(self, _):
        self.says(json.dumps({"env": dict(os.environ), "args": sys.argv[2:], "folder": os.getcwd()}))

    def do_run(self, command):
        id = self.new("action")
        self.runs(id, command)
        if self.allowed(id, command):
            self.ran(id, command, *self.runs_it(command))
            self.says("done")
        else:
            self.says("not done")

    def do_told(self, _):
        self.says(self.instructions())

    def do_use(self, text):
        name, _, given = text.partition(" ")
        worked, said = self.use(name, json.loads(given))
        self.says(f"{'worked' if worked else 'failed'}: {said}")

    def runs_it(self, command):
        if self.folder is None:
            done = subprocess.run(command, shell=True, stdin=NOTHING, capture_output=True, text=True)
            return done.stdout, done.returncode
        word, _, rest = command.partition(" ")
        if word == "mkdir":
            (self.folder / rest).mkdir()
        return (rest, 0) if word == "echo" else ("", int(rest) if word == "exit" else 0)

    def do_loud(self, _):
        id = self.new("action")
        self.runs(id, "loud")
        self.ran(id, "loud", "x" * 50_000, 0)

    def do_leave(self, _):
        """As a command does that starts a server and goes. It says the server's number."""
        if self.folder is not None:
            return self.says("nothing real")
        starts = (
            "import subprocess, sys; no = subprocess.DEVNULL; print(subprocess.Popen("
            f"[sys.executable, '-c', {SLEEPS!r}], stdin=no, stdout=no, stderr=no).pid)"
        )
        own = {"creationflags": 0x8} if os.name == "nt" else {"start_new_session": True}
        shell = subprocess.run([sys.executable, "-c", starts], stdin=NOTHING, stdout=subprocess.PIPE,
                               text=True, **own)
        self.says(shell.stdout.strip())

    def do_fail(self, _):
        raise KeyError("fail")

    def do_limit(self, _):
        raise KeyError("limit")

    def do_signed(self, _):
        raise KeyError("signed out")

    def do_crash(self, _):
        self.says("one two", whole=False)
        sys.stderr.write("Something broke in here\n")
        sys.stderr.flush()
        os._exit(3)

    def do_quit(self, _):
        """It ends by itself with nothing under way."""
        self.says("bye")
        threading.Timer(0.2, os._exit, (3,)).start()

    def do_vanish(self, _):
        """It ends by itself while it waits for an answer."""
        threading.Timer(0.3, os._exit, (3,)).start()
        self.do_choose("")


class Claude(Agent):
    def __init__(self, args, out, folder=None):
        super().__init__(out, folder)
        self.args, self.left, self.ids = args, False, {}
        self.sent, self.own_is_over = threading.Event(), threading.Event()
        self.used = {"input_tokens": 10, "cache_creation_input_tokens": 20,
                     "cache_read_input_tokens": 30, "output_tokens": 4}
        if "--resume" in args:
            self.session = args[args.index("--resume") + 1]
            self.left = self.memory().exists() and '"leave"' in self.memory().read_text(encoding="utf-8")
            if not self.memory().exists():
                error = f"No conversation found with session ID: {self.session}"
                self.out(error)
                self.result(is_error=True, subtype="error_during_execution", errors=[error],
                            startup_failure_reason="resume_target_not_found")
                sys.exit(1)
        else:
            self.session = args[args.index("--session-id") + 1]

    def end(self):
        super().end()
        self.own_is_over.set()

    def new(self, kind):
        return ("toolu_" if kind == "action" else "msg_") + uuid.uuid4().hex

    def put(self, message):
        super().put({**message, "session_id": self.session, "uuid": str(uuid.uuid4())})

    def take(self, message):
        kind = message["type"]
        if kind == "user":
            self.sent.set()
            text = message["message"]["content"]
            self.ids[text] = message["uuid"]
            if self.busy.is_set():
                self.added.append(text)
            else:
                self.begin(text)
        elif kind == "control_response":
            answer = message["response"]
            self.answers[answer["request_id"]] = answer["response"]
            self.waiting.pop(answer["request_id"]).set()
        elif kind == "control_request":
            asked, response = message["request"]["subtype"], {}
            if asked == "initialize":
                self.its_hooks = message["request"].get("hooks") or {}
                signed_in = not (Path.home() / "signed-out").exists()
                account = {"subscriptionType": "Claude Pro"} if signed_in else {"tokenSource": "none"}
                another = (Path.home() / "another-provider").exists()
                account["apiProvider"] = "bedrock" if another else "firstParty"
                response = {"commands": [], "account": account}
            elif asked == "interrupt" and self.deaf:
                return
            elif asked == "interrupt":
                self.stopped.set()  # with no turn under way, it does nothing
            self.put({"type": "control_response", "response": {
                "subtype": "success", "request_id": message["request_id"], "response": response}})
            if asked == "initialize" and self.left:
                threading.Thread(target=self.own_turn, daemon=True).start()

    def takes_in(self, text):
        assert "--replay-user-messages" in self.args
        self.out(json.dumps({"type": "user", "message": {"role": "user", "content": text}, "parent_tool_use_id": None,
                             "session_id": self.session, "uuid": self.ids[text], "isReplay": True}))

    def own_turn(self):
        """When it's resumed it has one first, about what it had left running. The real one doesn't
        wait for a message. Here it does for a moment, so that a test knows which comes first."""
        self.sent.wait(1)
        self.put({"type": "system", "subtype": "init", "model": "standin", "tools": [], "cwd": "."})
        time.sleep(self.takes)
        about = {"origin": {"kind": "task-notification"}}
        if (Path.home() / "answers-in-its-own-turn").exists():
            self.says("both at once")
            self.result(result="both at once", **about)
        else:
            self.result(result="", num_turns=0, **about)
            self.own_is_over.set()

    def drop(self, id):
        self.put({"type": "control_cancel_request", "request_id": id})

    def file(self, option):
        return Path(self.args[self.args.index(option) + 1]).read_text(encoding="utf-8")

    def instructions(self):
        return self.file("--append-system-prompt-file")

    def ours(self, method, **params):
        """A message to ae's own tools. The first is a handshake."""
        id = str(uuid.uuid4())
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if not method.startswith("notifications/"):
            message["id"] = id
        answer = self.ask(id, lambda: self.put({"type": "control_request", "request_id": id, "request": {
            "subtype": "mcp_message", "server_name": "ae", "message": message}}))
        return answer["mcp_response"].get("result")

    def meets_ours(self):
        assert json.loads(self.file("--mcp-config")) == {"mcpServers": {"ae": {"type": "sdk", "name": "ae"}}}
        self.ours("initialize", protocolVersion="2025-06-18", capabilities={},
                  clientInfo={"name": "standin", "version": "1"})
        self.ours("notifications/initialized")
        return self.ours("tools/list")["tools"]

    def do_tools(self, _):
        self.says(json.dumps([[one["name"], one["description"], one["inputSchema"]] for one in self.meets_ours()]))

    def use(self, name, given):
        self.meets_ours()
        id = self.new("action")
        self.uses(id, f"mcp__ae__{name}", given)
        result = self.ours("tools/call", name=name, arguments=given)
        said, bad = result["content"][0]["text"], bool(result.get("isError"))
        if pictures := [one for one in result["content"] if one["type"] == "image"]:
            said += f" [{len(pictures)} seen, {pictures[0]['mimeType']}]"
        self.used_it(id, said, bad=bad)
        return not bad, said

    def opens(self):
        if self.left:
            self.own_is_over.wait()
            self.left = False
        self.really_begins()
        self.put({"type": "system", "subtype": "init", "model": "standin", "tools": [], "cwd": os.getcwd()})

    def closes(self, error):
        info = {"status": "allowed", "unifiedWindows": {
            "five_hour": {"utilization": 0.25, "resetsAt": 1798373400, "status": "allowed"},
            "seven_day": {"utilization": 0.5, "resetsAt": 1798567200, "status": "allowed"}}}
        if error == "limit":
            info.update(status="rejected", resetsAt=1798373400, rateLimitType="five_hour")
        self.put({"type": "rate_limit_event", "rate_limit_info": info})
        words = {"fail": ("server_error", "API Error: 500"), "limit": ("rate_limit", "You've hit your limit"),
                 "signed out": ("authentication_failed", "Not logged in")}
        if error == "interrupted":
            self.result(is_error=True, subtype="error_during_execution", terminal_reason="aborted_streaming")
        elif error:
            kind, said = words[error]
            self.message([{"type": "text", "text": said}], error=kind)
            self.result(is_error=True, result=said, terminal_reason="api_error")
        else:
            self.result(result="", terminal_reason="completed")

    def result(self, **more):
        self.put({"type": "result", "subtype": "success", "is_error": False, "duration_ms": 1,
                  "duration_api_ms": 1, "num_turns": 1, "usage": getattr(self, "used", {}), **more})

    def message(self, content, id="", **more):
        self.put({"type": "assistant", "parent_tool_use_id": None, **more, "message": {
            "id": id or self.new("message"), "model": "standin", "role": "assistant", "content": content}})

    def says(self, text, whole=True):
        id = self.new("message")

        def stream(**event):
            self.put({"type": "stream_event", "parent_tool_use_id": None, "event": event})

        stream(type="message_start", message={"id": id})
        # Thinking comes first, and isn't something it says.
        stream(type="content_block_start", index=0, content_block={"type": "thinking", "thinking": ""})
        stream(type="content_block_delta", index=0, delta={"type": "thinking_delta", "thinking": "hm"})
        self.message([{"type": "thinking", "thinking": "hm", "signature": "s"}], id)
        stream(type="content_block_start", index=1, content_block={"type": "text", "text": ""})
        for part in text.partition(" "):
            if part:
                stream(type="content_block_delta", index=1, delta={"type": "text_delta", "text": part})
        if whole:
            self.message([{"type": "text", "text": text}], id)

    def uses(self, id, tool, given):
        self.message([{"type": "tool_use", "id": id, "name": tool, "input": given}])

    def used_it(self, id, output, bad=False, parent=None):
        self.put({"type": "user", "parent_tool_use_id": parent, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": id, "content": output, "is_error": bad}]}})

    def runs(self, id, command):
        self.uses(id, "Bash", {"command": command, "description": "Try it"})

    def ran(self, id, command, output, code):
        self.used_it(id, output, bad=bool(code))

    def may(self, tool, given, action, **more):
        id = str(uuid.uuid4())
        return self.ask(id, lambda: self.put({"type": "control_request", "request_id": id, "request": {
            "subtype": "can_use_tool", "tool_name": tool, "input": given, "tool_use_id": action, **more}}))

    def settings(self):
        return json.loads(self.file("--settings")) if "--settings" in self.args else {}

    at = "."  # where its shell is

    def do_go(self, folder):
        self.at = folder

    def do_power(self, command):
        id, given = self.new("action"), {"command": command, "description": "Try it"}
        self.uses(id, "PowerShell", given)
        self.steps(id, "PowerShell", given)

    def hooked(self, tool, given, action):
        """What ae's own hook says before a step: `allow` stands for nothing."""
        for one in self.its_hooks.get("PreToolUse", ()):
            if not re.fullmatch(one["matcher"], tool):
                continue
            id = str(uuid.uuid4())
            told = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": given, "permission_mode": self.mode(),
                    "cwd": str(Path(self.folder or ".", self.at).resolve())}
            said = self.ask(id, lambda: self.put({"type": "control_request", "request_id": id, "request": {
                "subtype": "hook_callback", "callback_id": one["hookCallbackIds"][0], "input": told, "tool_use_id": action}}))
            said = said.get("hookSpecificOutput", {})
            return said.get("permissionDecision", "allow"), said.get("permissionDecisionReason", "")
        return "allow", ""

    def mode(self):
        """It says `auto` as it begins also if it can't, and goes on without."""
        wanted = self.args[self.args.index("--permission-mode") + 1]
        return "default" if wanted == "auto" and (Path.home() / "no-auto").exists() else wanted

    def do_web(self, address):
        id, given = self.new("action"), {"url": address, "prompt": "x"}
        self.uses(id, "WebFetch", given)
        self.hooked("WebFetch", given, id)
        answer = self.may("WebFetch", given, id, decision_reason="3 consecutive actions were blocked.")
        self.used_it(id, answer.get("message", ""), bad=answer["behavior"] == "deny")

    in_a_row = 0  # blocked by its own judge

    def judged(self, id, command):
        """In auto mode: whether it runs. Its judge blocks what begins with `risky`, and has someone asked from the third in a row on."""
        given = {"command": command, "description": "Try it"}
        how, why = self.hooked("Bash", given, id)
        if how == "allow" and self.mode() == "auto":
            self.in_a_row = self.in_a_row + 1 if command.startswith("risky") else 0
            if self.in_a_row < 3:
                how, why = ("deny", "Blocked by the judge") if self.in_a_row else (how, why)
            else:
                how, why = "ask", f"{self.in_a_row} consecutive actions were blocked."
        if how == "ask":
            answer = self.may("Bash", given, id, decision_reason=why)
            how, why = answer["behavior"], answer.get("message", "")
        if how == "deny":
            self.used_it(id, why, bad=True)
        return how == "allow"

    def do_look(self, command):
        """A command that only looks. Without a word from its hooks it's run unasked."""
        id = self.new("action")
        self.runs(id, command)
        self.steps(id, "Bash", {"command": command, "description": "Try it"})

    def do_read(self, file):
        id, given = self.new("action"), {"file_path": file}
        self.uses(id, "Read", given)
        self.steps(id, "Read", given)

    def do_search(self, words):
        id, given = self.new("action"), {"pattern": words}
        self.uses(id, "Grep", given)
        self.steps(id, "Grep", given)

    def steps(self, id, tool, given):
        how, why = self.hooked(tool, given, id)
        if how == "ask":
            answer = self.may(tool, given, id, decision_reason=why)
            how, why = answer["behavior"], answer.get("message", "")
        self.used_it(id, why if how == "deny" else "looked", bad=how == "deny")

    def allowed(self, id, command):
        """Its rules that refuse come first, then the sandbox, then a question."""
        if self.settings().get("sandbox", {}).get("enabled"):
            shut = self.settings()["permissions"]["deny"]
            denied = [rule[5:-1] for rule in shut if rule.startswith("Bash(")]
            if "Bash" not in shut and not any(fnmatchcase(command, rule) or fnmatchcase(f"{command} ", rule) for rule in denied):
                return True
            self.used_it(id, "Permission denied", bad=True)
            return False
        if self.args[self.args.index("--permission-mode") + 1] == "auto" and self.its_hooks:
            return self.judged(id, command)
        answer = self.may("Bash", {"command": command, "description": "Try it"}, id)
        if answer["behavior"] == "allow":
            assert answer["updatedInput"]["command"] == command
            return True
        self.used_it(id, answer["message"], bad=True)
        self.says(f"told: {answer['message']}")
        return False

    def do_edit(self, file):
        id, given = self.new("action"), {"file_path": file, "old_string": "old", "new_string": "new"}
        self.uses(id, "Edit", given)
        self.used_it(id, "", bad=self.may("Edit", given, id)["behavior"] != "allow")

    def do_unsure(self, command):
        """It asks about some commands also in its sandbox, and says why."""
        id = self.new("action")
        self.runs(id, command)
        answer = self.may("Bash", {"command": command}, id, decision_reason="It can't be checked before it runs")
        self.used_it(id, answer.get("message", ""), bad=answer["behavior"] != "allow")

    def do_choose(self, _):
        id = self.new("action")
        given = {"questions": [{"question": "Which colour?", "header": "Colour", "multiSelect": False,
                                "options": [{"label": "Red", "description": "Warm"},
                                            {"label": "Blue", "description": "Cool"}]}]}
        self.uses(id, "AskUserQuestion", given)
        answer = self.may("AskUserQuestion", given, id)
        self.used_it(id, "")
        yes = answer["behavior"] == "allow"
        self.says(f"chosen: {answer['updatedInput']['answers']['Which colour?']}" if yes else "none chosen")

    def do_args(self, _):
        self.says(json.dumps(self.args))

    def do_odd(self, _):
        """What this version of ae doesn't know, and what it can't read."""
        self.put({"type": "something_new", "x": 1})
        self.put({"type": "assistant", "message": {"content": None}})
        self.out("not a message")
        self.says("still here")

    def do_helper(self, _):
        id, own = self.new("action"), self.new("action")
        self.uses(id, "Agent", {"description": "Look around", "prompt": "Look"})
        self.put({"type": "system", "subtype": "task_started", "task_id": f"a{id}", "tool_use_id": id,
                  "description": "Look around", "task_type": "local_agent"})
        self.put({"type": "assistant", "parent_tool_use_id": id, "message": {
            "id": "msg_h", "model": "standin", "role": "assistant", "content": [
                {"type": "text", "text": "a helper's own words"},
                {"type": "tool_use", "id": own, "name": "Read", "input": {"file_path": "x"}}]}})
        self.used_it(own, "", parent=id)
        # In the real one, 2.1.358, its end comes before what it gave back.
        self.put({"type": "system", "subtype": "task_updated", "task_id": f"a{id}", "patch": {"status": "completed"}})
        self.used_it(id, [{"type": "text", "text": "looked"}])

    def do_aside(self, command):
        """A helper that goes on after the turn, and has asked by then. Seen in the real one, 2.1.358."""
        id, helper, asked = self.new("action"), "a" + uuid.uuid4().hex[:16], threading.Event()
        self.uses(id, "Agent", {"description": "Look around", "prompt": "Look", "run_in_background": True})
        self.put({"type": "system", "subtype": "task_started", "task_id": helper, "tool_use_id": id,
                  "description": "Look around", "task_type": "local_agent"})
        self.used_it(id, "Async agent launched successfully.")

        def goes_on():
            request = str(uuid.uuid4())

            def asks():
                self.put({"type": "control_request", "request_id": request, "request": {
                    "subtype": "can_use_tool", "tool_name": "Bash", "input": {"command": command},
                    "tool_use_id": self.new("action"), "agent_id": helper}})
                asked.set()

            try:
                answer = self.ask(request, asks)
            except Stopped:  # an interrupt ends it, also after the turn, and nothing more is said of it
                return self.put({"type": "system", "subtype": "task_updated", "task_id": helper, "patch": {"status": "killed"}})
            self.put({"type": "system", "subtype": "task_updated", "task_id": helper, "patch": {"status": "completed"}})
            self.put({"type": "system", "subtype": "init", "model": "standin", "tools": [], "cwd": "."})
            self.says(f"helper: {answer['behavior']}")
            self.result(result="", origin={"kind": "task-notification"})

        threading.Thread(target=goes_on, daemon=True).start()
        asked.wait()
        self.says("started")

    def do_forget(self, command):
        """It ends its turn with a question open, and doesn't say that it's a helper's."""
        id = str(uuid.uuid4())
        self.waiting[id] = threading.Event()
        self.put({"type": "control_request", "request_id": id, "request": {
            "subtype": "can_use_tool", "tool_name": "Bash", "input": {"command": command}, "tool_use_id": self.new("action")}})
        self.says("started")
        self.forgot = id

    def do_forgotten(self, _):
        self.says(json.dumps(self.answers[self.forgot]))


class Codex(Agent):
    def __init__(self, args, out, folder=None):
        super().__init__(out, folder)
        assert args == ["app-server"], args
        self.session, self.name, self.asked = "", "", 0
        self.dropped = []

    def new(self, kind):
        return f"{kind}-{uuid.uuid4().hex}"

    def tell(self, method, **given):
        self.put({"method": method, "params": given})

    def about(self, method, **given):
        self.tell(method, threadId=self.session, turnId=self.name, **given)

    def take(self, message):
        id, method, given = message.get("id"), message.get("method"), message.get("params") or {}
        if method is None:
            self.answers[id] = message["result"]
            self.waiting.pop(id).set()
            self.about("serverRequest/resolved", requestId=id)
            return
        if method == "initialized":
            return
        result, then = {}, None
        if method == "account/read":
            there = not (Path.home() / "signed-out").exists()
            result = {"account": {"type": "chatgpt", "planType": "plus"} if there else None,
                      "requiresOpenaiAuth": not (Path.home() / "another-provider").exists()}
        elif method == "hooks/list":
            result = {"data": [{"cwd": ".", "hooks": self.hooks()}]}
        elif method in ("thread/start", "thread/resume"):
            self.settings = given
            self.session = given.get("threadId") or str(uuid.uuid4())
            if method == "thread/resume" and not self.memory().exists():
                return self.put({"id": id, "error": {
                    "code": -32600, "message": f"no rollout found for thread id {self.session}"}})
            named = (given.get("config") or {}).get("default_permissions")
            refused = (Path.home() / "no-sandbox").exists()
            result = {"thread": {"id": self.session}, "model": "standin", "reasoningEffort": "medium",
                      "activePermissionProfile": {"id": named} if named and not refused else None}
        elif method == "thread/read":
            assert given["includeTurns"]
            memory = self.memory().with_name(f"{given['threadId']}.jsonl")
            if not memory.exists():
                return self.put({"id": id, "error": {"code": -32600, "message": f"thread not loaded: {given['threadId']}"}})
            turns = [{"items": [{"type": "userMessage", "content": [{"type": "text", "text": json.loads(line)}]},
                                {"type": "agentMessage", "text": "noted"}]}
                     for line in memory.read_text(encoding="utf-8").splitlines()]
            result = {"thread": {"id": given["threadId"], "turns": turns}}
        elif method == "thread/inject_items":
            self.carried = given["items"]
        elif method == "config/read":
            settings = Path.home() / "codex-settings.json"
            kept = json.loads(settings.read_text()) if settings.exists() else {}
            assert given["includeLayers"]
            # It doesn't count what's in a project that it doesn't trust yet, but it will.
            result = {"config": kept if not kept.get("later") else {}, "layers": [
                {"config": kept, "disabledReason": "not trusted yet"} if kept.get("later") else {"config": kept}]}
            if (Path.home() / "old-codex").exists():
                result.pop("layers")
        elif method == "configRequirements/read":
            result = {"requirements": {"network": {"enabled": True}} if (Path.home() / "company").exists() else None}
        elif method == "experimentalFeature/list":
            asked = (self.settings.get("config") or {}).get("features", {})
            gone = Path.home() / "no-proxy"  # with "later" in it, only the first conversation has it
            has = not gone.exists() or gone.read_text() == "later" and self.settings.get("ephemeral")
            result = {"data": [{"name": name, "enabled": bool(asked.get(name) and has)} for name in given["names"]]}
        elif method == "windowsSandbox/readiness":
            result = {"status": "notConfigured" if (Path.home() / "no-sandbox").exists() else "ready"}
        elif method == "turn/start":
            self.effort = given.get("effort")
            self.name = self.new("turn")
            result = {"turn": {"id": self.name, "status": "inProgress"}}
            then = given["input"][0]["text"]
        elif method == "turn/steer":
            if not self.busy.is_set() or given["expectedTurnId"] != self.name:
                return self.put({"id": id, "error": {"code": -32600, "message": "no active turn to steer"}})
            self.added.append(given["input"][0]["text"])
        elif method == "turn/interrupt" and self.deaf:
            return
        elif method == "turn/interrupt":
            self.stopped.set()  # which is lost if it comes too soon. See `opens`
        self.put({"id": id, "result": result})
        if then:
            self.begin(then)

    def hooks(self):
        """The one that ae gave. A real one's number is of what's in it."""
        config = {} if (Path.home() / "no-hooks").exists() else (self.settings.get("config") or {}).get("hooks", {})
        given = config.get("PreToolUse")
        others = []
        if (Path.home() / "own-hooks").exists():  # the owner has one that they trusted, and their company too
            wanted = config.get("state", {}).get("user:0:0", {}).get("enabled", True)
            on = wanted or (Path.home() / "own-hooks").read_text() == "stay on"
            others = [{"key": f"{source}:0:0", "currentHash": "sha256:1", "source": source, "enabled": on or managed,
                       "isManaged": managed, "trustStatus": "managed" if managed else "trusted",
                       "is": {"command": "exit 0"}} for source, managed in (("user", False), ("mdm", True))]
        if not given:
            return others
        key, now = "flags:0:0", f"sha256:{hash(json.dumps(given))}"
        trusted = config.get("state", {}).get(key, {}).get("trusted_hash") == now
        return [*others, {"key": key, "currentHash": now, "source": "sessionFlags", "enabled": True,
                 "trustStatus": "trusted" if trusted else "untrusted", "is": given[0]["hooks"][0]}]

    def refused(self, id, command):
        for one in self.hooks():
            if one["trustStatus"] != "trusted":
                continue
            told = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}
            done = subprocess.run(one["is"]["command"], shell=True, input=json.dumps(told), capture_output=True,
                                  text=True)
            if done.returncode or '"deny"' in done.stdout:
                self.says("a hook blocked it")  # that's all it tells: no action was begun
                return True
        return False

    def do_run(self, command):
        if not self.refused(None, command):
            super().do_run(command)

    def do_always(self, command):
        id = self.new("action")
        if not self.refused(id, command):
            self.runs(id, command)
            self.ran(id, command, *self.runs_it(command))

    def drop(self, id):
        self.dropped.append(id)  # it only says so after the turn

    def opens(self):
        self.about("turn/started", turn={"id": self.name, "status": "inProgress"})
        self.really_begins()
        for id in self.dropped:
            self.about("serverRequest/resolved", requestId=id)
        self.dropped.clear()

    def closes(self, error):
        for _ in range(2):  # it counts each time it asked its model
            last = {"inputTokens": 30, "outputTokens": 2, "cachedInputTokens": 15}
            self.about("thread/tokenUsage/updated", tokenUsage={"last": last, "total": last})
        self.tell("account/rateLimits/updated", rateLimits={
            "primary": {"usedPercent": 100 if error == "limit" else 25, "windowDurationMins": 300,
                        "resetsAt": 1798373400},
            "secondary": {"usedPercent": 50, "windowDurationMins": 10080, "resetsAt": 1798567200}})
        words = {"fail": ("internalServerError", "500"), "limit": ("usageLimitExceeded", "You've hit your limit"),
                 "signed out": ("unauthorized", "Not logged in")}
        turn = {"id": self.name, "status": "completed", "error": None}
        if error == "interrupted":
            turn["status"] = "interrupted"
        elif error:
            info, said = words[error]
            turn.update(status="failed", error={"message": said, "codexErrorInfo": info})
        self.about("turn/completed", turn=turn)

    def item(self, over, **item):
        self.about("item/completed" if over else "item/started", item=item)

    def says(self, text, whole=True):
        thought, id = self.new("thought"), self.new("message")
        self.item(False, type="reasoning", id=thought, summary=[], content=[])
        self.item(True, type="reasoning", id=thought, summary=["hm"], content=[])
        self.item(False, type="agentMessage", id=id, text="")
        for part in text.partition(" "):
            if part:
                self.about("item/agentMessage/delta", itemId=id, delta=part)
        if whole:
            self.item(True, type="agentMessage", id=id, text=text)

    def runs(self, id, command):
        self.item(False, type="commandExecution", id=id, command=self.shell(command), status="inProgress")

    def shell(self, command):
        import shlex

        return f"/bin/zsh -lc {shlex.quote(command)}"

    def ran(self, id, command, output, code, status="completed"):
        self.item(True, type="commandExecution", id=id, command=self.shell(command), status=status,
                  aggregatedOutput=output, exitCode=code)

    def requests(self, method, **given):
        id, self.asked = self.asked, self.asked + 1  # from 0 in each process, as the real one does
        return self.ask(id, lambda: self.put({"id": id, "method": method, "params": {
            "threadId": self.session, "turnId": self.name, **given}}))

    def sandbox(self):
        """The files of the profile it's held to, or None."""
        config = self.settings.get("config") or {}
        name = config.get("default_permissions")
        return config["permissions"][name]["filesystem"] if name else None

    def allowed(self, id, command):
        if self.sandbox() is not None:
            assert self.settings["approvalPolicy"] == "never" and "sandbox" not in self.settings
            return True
        answer = self.requests("item/commandExecution/requestApproval", itemId=id,
                               command=self.shell(command), reason="Try it")
        if answer["decision"] == "accept":
            return True
        assert answer["decision"] == "decline"
        self.ran(id, command, "", None, "declined")
        # It goes on at once, with what was added before the answer came.
        for note in self.added:
            self.says(f"told: {note}")
        self.added.clear()
        return False

    def do_edit(self, file):
        id = self.new("action")
        item = {"type": "fileChange", "id": id, "changes": [
            {"path": file, "kind": {"type": "update"}, "diff": "@@ -1 +1 @@\n-old\n+new\n"}]}
        self.item(False, **item, status="inProgress")
        if self.sandbox() is not None:  # the longest name that it's in counts
            place = os.path.realpath(os.path.join(self.settings["cwd"], file))
            inside = [one for one in self.sandbox() if place == one or place.startswith(one + os.sep)]
            may = bool(inside) and self.sandbox()[max(inside, key=len)] == "write"
            return self.item(True, **item, status="completed" if may else "failed")
        yes = self.requests("item/fileChange/requestApproval", itemId=id)["decision"] == "accept"
        self.item(True, **item, status="completed" if yes else "declined")

    def do_choose(self, _):
        answer = self.requests("item/tool/requestUserInput", itemId="q", isBlocking=True, questions=[
            {"id": "colour", "header": "Colour", "question": "Which colour?", "isOther": True,
             "isSecret": False, "options": [{"label": "Red", "description": "Warm"},
                                            {"label": "Blue", "description": "Cool"}]}])
        chosen = answer["answers"]["colour"]["answers"]
        self.says(f"chosen: {', '.join(chosen)}" if chosen else "none chosen")

    def do_odd(self, _):
        self.about("something/new", x=1)
        self.item(False, type="somethingNew", id="n")
        self.about("item/agentMessage/delta")  # without what it's about
        self.out("not a message")
        self.says("still here")

    def do_helper(self, _):
        id = self.new("action")
        item = {"type": "collabAgentToolCall", "id": id, "tool": "spawnAgent", "prompt": "Look around"}
        self.item(False, **item, status="inProgress")
        self.tell("item/completed", threadId="another", turnId="t",
                  item={"type": "agentMessage", "id": "h", "text": "a helper's own words"})
        self.tell("turn/completed", threadId="another", turn={"id": "t", "status": "completed"})
        self.item(True, **item, status="completed")

    def instructions(self):
        return self.settings["developerInstructions"]

    def do_tools(self, _):
        self.says(json.dumps([
            [one["name"], one["description"], one["inputSchema"]] for one in self.settings["dynamicTools"]]))

    def use(self, name, given):
        id = self.new("action")
        item = {"type": "dynamicToolCall", "id": id, "tool": name, "arguments": given}
        self.item(False, **item, status="inProgress")
        answer = self.requests("item/tool/call", callId=id, tool=name, arguments=given)
        self.item(True, **item, status="completed" if answer["success"] else "failed", success=answer["success"],
                  contentItems=answer["contentItems"])
        said = answer["contentItems"][0]["text"]
        if pictures := [one for one in answer["contentItems"] if one["type"] == "inputImage"]:
            said += f" [{len(pictures)} seen, {pictures[0]['imageUrl'].partition(';')[0].removeprefix('data:')}]"
        return answer["success"], said

    def do_settings(self, _):
        self.says(json.dumps({**self.settings, "effort": self.effort}))

    def do_carried(self, _):
        """What was put into it from an earlier conversation."""
        self.says(json.dumps([[one["role"], one["content"][0]["text"]] for one in getattr(self, "carried", [])]))

    def do_secret(self, _):
        answer = self.requests("item/tool/requestUserInput", itemId="q", isBlocking=True, questions=[
            {"id": "p", "header": "P", "question": "Password?", "isOther": True, "isSecret": True,
             "options": None}])
        self.says(json.dumps(answer))

    def do_permissions(self, _):
        answer = self.requests("item/permissions/requestApproval", itemId="p", cwd=os.getcwd(),
                               reason=None, permissions={"network": {"enabled": True}})
        self.says(json.dumps(answer))

    def do_addon(self, _):
        answer = self.requests("mcpServer/elicitation/request", serverName="maps", mode="form",
                               message="Allow maps to look up a place?",
                               requestedSchema={"type": "object", "properties": {}})
        self.says(answer["action"])


TOOLS = {"claude": Claude, "codex": Codex}


def main():
    lock = threading.Lock()

    def out(line):
        with lock:
            sys.stdout.write(line + "\n")
            sys.stdout.flush()

    agent = TOOLS[sys.argv[1]](sys.argv[2:], out)
    for line in sys.stdin:
        agent.take(json.loads(line))


if __name__ == "__main__":
    if "--version" in sys.argv:
        print("9.9.9 (Stand-in)" if sys.argv[1] == "claude" else "codex-cli 9.9.9")
    else:
        main()
