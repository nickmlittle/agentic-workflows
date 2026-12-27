"""The module with a stand-in for cmux, which does what cmux 2.0.0 was seen to do."""

import base64
import json
import os
import re
import signal
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
from contracts import AWKWARD, TerminalContract

from ae import agents, checks, process, terminals, tools
from ae.errors import AeError
from ae.settings import data_dir
from ae.terminals import cmux

pytestmark = pytest.mark.old

on_a_mac = pytest.mark.skipif(sys.platform == "win32", reason="cmux only runs on macOS")

# Says what reached it, then stays open as an AI tool does.
PROGRAM = f"""#!{sys.executable}
import json, os, sys, time
said = {{"args": sys.argv[1:], "folder": os.getcwd(), "env": dict(os.environ)}}
with open(os.environ["SAYS_TO"] + ".new", "w", encoding="utf-8") as file:
    json.dump(said, file)
os.rename(os.environ["SAYS_TO"] + ".new", os.environ["SAYS_TO"])
time.sleep(60)
"""
RULE = "\u2500" * 80
# On a line of its own, Claude Code takes in such a path a moment after the paste.
AN_IMAGE = re.compile(r"""^[\s\ufeff]*["']?(/|\\\\|[A-Za-z]:\\).*\.(png|jpe?g|gif|webp)["']?[\s\ufeff]*$""", re.I | re.M)
# Then Enter chooses from its list of emoji or files, or makes a new line.
ENTER_IS_TAKEN = re.compile(r"""(^|\s):\w{2,}$|\\$|(^|\s)@("[^"]*"|\S*/)$""")
SHIMS = "/x/share/cmux-tui/builds/{}/shims"


class Refused(Exception):
    def __init__(self, code, message="no", status=1):
        super().__init__(message)
        self.code, self.status = code, status


class StandInCmux:
    def __init__(self, folder):
        self.folder = folder
        self.count = 0
        self.calls = []
        self.version = "2.0.0"
        self.workspaces = {}  # id -> its name, group and tabs, in the order of the sidebar
        self.terminals = {}  # id -> what's typed in its box, the messages it took, and so on
        self.running = {}  # terminal -> program
        self.groups = {}  # id -> name
        self.focused = []
        self.starts = True
        self.is_running = True
        self.wont_end = False
        self.says_nothing_after = ""  # something it does, without saying so
        self.warns = "cmux: warning: this cmux belongs to another app\n"
        self.before = {}  # what it's asked -> what to do first
        self.shown = []  # each time its app was opened or brought to the front

    def new_id(self, kind):
        self.count += 1
        return f"{kind}_{self.count}"

    # As the program

    def run(self, args):
        self.calls.append(args)
        if args == ["--version"]:
            return f"cmux {self.version} (f8be962; ghostty ccec94a)\napp 1bdce09\n", "", 0
        if cmux._is_too_old(cmux.Found(Path(), self.version)):
            return "", 'cmux: unknown option "--json"', 2
        ours, theirs = args, []
        if "--" in args:
            at = args.index("--")
            ours, theirs = args[:at], args[at + 1 :]
        assert ours[-1] == "--json"
        what, *rest = ours[:-1]
        try:
            if not self.is_running:
                raise Refused("socket.unreachable", "no cmux session is running", 3)
            asked, do = self._what(what, rest, theirs)
            self.before.get(asked, lambda: None)()
            answer = do()
            if self.says_nothing_after == asked:
                raise Refused("transport", "connection closed", 3)
            return json.dumps(answer), self.warns, 0
        except Refused as refusal:
            wrong = json.dumps({"code": refusal.code, "message": str(refusal), "details": {}})
            return "", f"{self.warns}{wrong}\n", refusal.status

    def _what(self, what, rest, theirs):
        """What it's asked in a few words, and what does that."""
        if what == "workspace":
            if rest[0] == "list":
                assert rest[1:] in ([], ["--tree"])
                return "workspace list", self.list
            if rest[0] == "create":
                assert rest[1] == "--name" and rest[3:] == ["--empty"]
                return "workspace create", lambda: self.create(rest[2])
            if rest[0] == "group":
                return self._what_group(rest[1:])
            name, verb, *more = rest
            if verb == "run":
                assert more == ["--on-exit", "close"]
                return "workspace run", lambda: self.start(name, theirs)
            assert not more
            return f"workspace {verb}", lambda: getattr(self, f"workspace_{verb}")(name)
        if what == "tab":
            assert rest[1:] == ["focus"]
            return "tab focus", lambda: self.focused.append(rest[0]) or self.changed()
        assert what == "terminal"
        name, verb, *more = rest
        if verb == "write":
            assert more[0] == "--bytes-base64"
            return "terminal write", lambda: self.write(name, base64.b64decode(more[1]).decode())
        if verb == "state":
            assert more == ["read"]
            return "terminal state", lambda: self.state(name)
        assert not more
        return f"terminal {verb}", lambda: getattr(self, f"terminal_{verb}")(name)

    def _what_group(self, rest):
        if rest == ["list"]:
            return "group list", lambda: [{"id": id, "name": n} for id, n in self.groups.items()]
        if rest[0] == "create":
            assert rest[1] == "--name"
            return "group create", lambda: self.create_group(rest[2])
        group, verb, *more = rest
        if group not in self.groups:
            raise Refused("resource.not_found", f'no workspace_group "{group}"')
        if verb == "delete":
            return "group delete", lambda: self.delete_group(group)
        assert verb == "add" and more[0::2] == ["--workspace", "--index"]
        return "group add", lambda: self.add(group, more[1], int(more[3]))

    # What it's asked

    @staticmethod
    def changed(**value):
        return {"generation": "g", "replayed": False, "revision": "1", "value": value}

    def list(self):
        return [
            {
                "id": id,
                "name": one["name"],
                "group_id": one["group"],
                "panes": [{"tabs": [{"id": tab, "content_id": t} for tab, t in one["tabs"].items()]}],
            }
            for id, one in self.workspaces.items()
        ]

    def workspace(self, wanted):
        if wanted not in self.workspaces:
            raise Refused("selector.not_found", f'no workspace matches "{wanted}"')
        return self.workspaces[wanted]

    def terminal(self, wanted):
        if wanted not in self.terminals:
            raise Refused("selector.not_found", f'no terminal matches "{wanted}"')
        return self.terminals[wanted]

    def create(self, name):
        id = self.new_id("ws")
        self.workspaces[id] = {"name": name, "group": None, "tabs": {}}
        return self.changed(kind="workspace", workspace_id=id)

    def create_group(self, name):
        id = self.new_id("grp")
        self.groups[id] = name
        return self.changed(id=id, name=name)

    def delete_group(self, group):
        del self.groups[group]
        for one in self.workspaces.values():
            one["group"] = None if one["group"] == group else one["group"]
        return self.changed(id=group)

    def add(self, group, workspace, index):
        moved = self.workspace(workspace)
        del self.workspaces[workspace]
        moved["group"] = group
        there = list(self.workspaces.items())
        members = [at for at, (_, one) in enumerate(there) if one["group"] == group]
        at = [*members, members[-1] + 1 if members else 0][min(index, len(members))]
        there.insert(at, (workspace, moved))
        self.workspaces = dict(there)
        return self.changed(group_id=group)

    def start(self, workspace, command):
        tabs = self.workspace(workspace)["tabs"]
        assert len(json.dumps(command)) < 3000
        terminal = self.new_id("term")
        tabs[self.new_id("tab")] = terminal
        self.terminals[terminal] = {"half": "", "hint": "", "took": [], "asks": False, "box": True}
        if self.starts:
            env = {
                "HOME": os.environ["HOME"],
                "PATH": "/usr/bin:/bin",  # shorter than the owner's
                "SHELL": "/bin/zsh",
                "CMUX_TUI_AGENT_SHIMS": SHIMS.format("its-own"),
                "SAYS_TO": str(self.folder / terminal),
            }
            program = subprocess.Popen(command, cwd="/", env=env)
            self.running[terminal] = program
            threading.Thread(target=self._when_it_ends, args=(terminal,), daemon=True).start()
        if self.says_nothing_after == "workspace run":
            self.said(terminal)
        return self.changed(kind="terminal", terminal_id=terminal, workspace_id=workspace)

    def _when_it_ends(self, terminal):
        self.running[terminal].wait()
        self._remove(terminal)

    def _remove(self, terminal):
        for id, one in list(self.workspaces.items()):
            left = {tab: content for tab, content in one["tabs"].items() if content != terminal}
            if left != one["tabs"]:
                one["tabs"] = left
                if not left:
                    self.workspaces.pop(id, None)  # and its group stays

    def end(self, terminal):
        if terminal in self.running:
            self.running[terminal].send_signal(signal.SIGTERM)
            self.running[terminal].wait()
        self._remove(terminal)

    def workspace_close(self, workspace):
        """What runs in it goes on, out of sight."""
        self.workspace(workspace)
        del self.workspaces[workspace]
        return self.changed()

    def workspace_focus(self, workspace):
        self.workspace(workspace)
        self.focused.append(workspace)
        return self.changed()

    def terminal_close(self, terminal):
        self.terminal(terminal)
        if self.wont_end:
            self._remove(terminal)
        else:
            self.end(terminal)
        del self.terminals[terminal]
        return self.changed()

    def terminal_show(self, terminal):
        asks = self.terminal(terminal)["asks"]
        program = self.running.get(terminal)
        extra = {"program_status": [{"state": "blocked" if asks else "done"}]} if asks is not None else {}
        running = bool(program) and program.poll() is None
        return {"id": terminal, "running": running, "tab_id": self.tab_of(terminal), "extra": extra}

    def state(self, terminal):
        now = self.terminal(terminal)
        rows = ["\x1b[?2004h\u23fa Done.", ""]
        if now["box"]:
            rows += [RULE, f"\u276f\xa0{now['half']}\x1b[2m{now['hint']}\x1b[0m", RULE, "  manual mode on"]
        shown = "\r\n".join(rows).encode()
        return {"cols": 80, "rows": 24, "state_base64": base64.b64encode(shown).decode()}

    def write(self, terminal, keys):
        now = self.terminal(terminal)
        if self.tab_of(terminal) is None:
            raise Refused("terminal.closed", f"terminal {terminal} is closed")
        assert keys.startswith("\x1b[200~") and keys.endswith("\x1b[201~\r")
        text = now["half"] + keys[len("\x1b[200~") : -len("\x1b[201~\r")]
        if AN_IMAGE.search(text) or ENTER_IS_TAKEN.search(text):
            now["half"] = text
        else:
            now["took"].append(text[:-1] if text.endswith(" ") else text)  # it leaves that out
            now["half"] = ""
        return self.changed()

    # For the tests

    def tab_of(self, terminal):
        tabs = (each for one in self.workspaces.values() for each in one["tabs"].items())
        return next((tab for tab, content in tabs if content == terminal), None)

    def names(self):
        return [one["name"] for one in self.workspaces.values()]

    def said(self, terminal):
        path = self.folder / terminal
        end = time.monotonic() + 10
        while not path.exists():
            assert time.monotonic() < end, "the program never started"
            time.sleep(0.01)
        return json.loads(path.read_text(encoding="utf-8"))

    def asked(self):
        """Its commands so far, by their words up to the first option."""
        return [" ".join(args[: next(i for i, a in enumerate(args) if a[:1] == "-")])
                for args in self.calls if args != ["--version"]]


@pytest.fixture
def app(tmp_path, monkeypatch):
    folder = tmp_path / "says"
    folder.mkdir()
    program = tmp_path / "cmux.app" / "Contents" / "Resources" / "bin" / "cmux"
    program.parent.mkdir(parents=True)
    program.touch()
    standin, really_run = StandInCmux(folder), process._execute

    def execute(args, cwd, text, timeout=None, without=()):
        if "/usr/bin/open" in args:
            standin.shown.append(args)
            standin.is_running = True
            return subprocess.CompletedProcess(args, 0, "", "")
        if args[0] != str(program):
            return really_run(args, cwd, text, timeout, without)
        said, wrong, status = standin.run(args[1:])
        return subprocess.CompletedProcess(args, status, said, wrong)

    monkeypatch.setattr(process, "_execute", execute)
    monkeypatch.setattr(cmux, "_programs", lambda: [str(program)])
    monkeypatch.delenv("CMUX_TUI_TERMINAL_ID", raising=False)  # these tests may run in cmux
    programs = tmp_path / "programs"
    programs.mkdir()
    tool = programs / "standin"
    tool.write_text(PROGRAM, encoding="utf-8")
    tool.chmod(0o755)
    path = [SHIMS.format("whoever-runs-ae"), str(programs), os.environ["PATH"]]
    monkeypatch.setenv("PATH", os.pathsep.join(path))
    yield standin
    for terminal in list(standin.running):
        standin.end(terminal)


@pytest.fixture
def module(app):
    return cmux.Cmux()


@pytest.fixture
def open_agent(module, tmp_path):
    def run(name="shop-login", project="shop", message=AWKWARD, **env):
        launch = tools.Launch(("standin", message), tmp_path, {"AE_AGENT": name, **env})
        return module.open(terminals.Opening(name, tmp_path / project, launch))

    return run


def terminal_of(window):
    return window.split("/")[0]


@on_a_mac
class TestCmux(TerminalContract):
    @pytest.fixture
    def module(self, module, app):
        module.app = app
        return module

    def launched(self, module, window):
        said = module.app.said(terminal_of(window))
        return tools.Launch(("standin", *said["args"]), Path(said["folder"]), said["env"])

    def typed(self, module, window):
        return module.app.terminals[terminal_of(window)]["took"]


# Opening


@on_a_mac
def test_a_projects_agents_are_grouped_with_the_lead_on_top(open_agent, app):
    open_agent("shop-login")
    open_agent("shop-basket")
    open_agent("shop-lead")
    open_agent("blog-post", project="blog")

    grouped = [(app.groups[one["group"]], one["name"]) for one in app.workspaces.values()]
    assert [name for group, name in grouped if group == "shop"] == [
        "shop-lead", "shop-login", "shop-basket",
    ]
    assert [name for group, name in grouped if group == "blog"] == ["blog-post"]


@on_a_mac
def test_opening_leaves_the_owner_where_they_are(open_agent, app):
    open_agent()

    assert (app.focused, app.shown) == ([], [])


@on_a_mac
def test_a_group_is_known_by_more_than_its_name(open_agent, app):
    """The owner may rename one, or have another with that name."""
    app.create_group("shop")
    open_agent("shop-one")
    (ours,) = {one["group"] for one in app.workspaces.values()}
    app.groups[ours] = "My shop"

    open_agent("shop-two")
    open_agent("shop-three", project="old/shop")

    assert sorted(app.groups.values()) == ["My shop", "shop", "shop"]
    assert [one["group"] for one in app.workspaces.values()].count(ours) == 2


@on_a_mac
def test_a_group_the_owner_deleted_is_made_again(open_agent, app):
    open_agent("shop-one")
    app.delete_group(*app.groups)

    open_agent("shop-two")

    assert list(app.groups.values()) == ["shop"]


@on_a_mac
@pytest.mark.parametrize("found", ["", "[]", "{"], ids=["empty", "not what ae writes", "cut off"])
def test_a_note_of_the_groups_that_cannot_be_read_is_written_again(open_agent, app, found):
    note = data_dir() / "cmux-groups.json"
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(found, encoding="utf-8")

    open_agent()

    assert list(json.loads(note.read_text(encoding="utf-8")).values()) == list(app.groups)


@on_a_mac
def test_two_opened_at_once_share_a_group(open_agent, app):
    opening = [threading.Thread(target=open_agent, args=(f"shop-{n}",)) for n in range(4)]
    for one in opening:
        one.start()
    for one in opening:
        one.join()

    assert len(app.names()) == 4 and list(app.groups.values()) == ["shop"]


@on_a_mac
def test_the_last_agents_group_goes_with_it(open_agent, module, app):
    one, two = open_agent("shop-one"), open_agent("shop-two")
    open_agent("blog-post", project="blog")
    app.create_group("the owner's own, and empty")

    module.close(one)
    assert "shop" in app.groups.values()
    module.close(two)

    assert list(app.groups.values()) == ["blog", "the owner's own, and empty"]


@on_a_mac
def test_a_group_whose_agents_ended_by_themselves_goes_with_the_next_close(open_agent, module, app):
    gone = open_agent("shop-one")
    app.end(terminal_of(gone))
    assert list(app.groups.values()) == ["shop"]

    module.close(gone)

    assert app.groups == {}


@on_a_mac
def test_a_group_stays_when_the_owner_has_something_in_it(open_agent, module, app):
    window = open_agent()
    app.add(*app.groups, app.create("the owner's")["value"]["workspace_id"], 0)

    module.close(window)

    assert list(app.groups.values()) == ["shop"] and app.names() == ["the owner's"]


@on_a_mac
def test_a_group_that_cannot_be_removed_does_not_fail_the_close(open_agent, module, app):
    def refuse():
        raise Refused("operation.failed")

    window = open_agent()
    app.before["group delete"] = refuse

    module.close(window)

    assert not module.is_open(window)


@on_a_mac
def test_a_long_first_message_arrives_whole(open_agent, app):
    message = f"{AWKWARD}\n" * 1000

    window = open_agent(message=message)

    assert app.said(terminal_of(window))["args"] == [message]


@on_a_mac
def test_the_agent_gets_the_owners_programs_and_its_own_stand_ins(open_agent, app):
    window = open_agent()

    path = app.said(terminal_of(window))["env"]["PATH"].split(":")
    assert path[0] == SHIMS.format("its-own")
    assert SHIMS.format("whoever-runs-ae") not in path
    assert path[1].endswith("programs")


@on_a_mac
def test_only_the_agent_gets_its_name(open_agent, app):
    """Or a terminal the owner opens beside it would seem to be the agent."""
    open_agent()

    assert not [args for args in app.calls if "AE_AGENT" in " ".join(args)]


@on_a_mac
def test_nothing_is_left_of_what_started_it(open_agent, app):
    seen = []
    folder = data_dir() / "cmux"
    app.before["workspace create"] = lambda: seen.extend(
        stat.S_IMODE(path.stat().st_mode) for path in folder.rglob("*")
    )

    open_agent()

    assert sorted(seen) == [0o600, 0o700]
    assert list(folder.iterdir()) == []


def nothing_is_left(app):
    return app.names() == [] and list((data_dir() / "cmux").iterdir()) == []


@on_a_mac
def test_one_that_does_not_start_is_closed_and_cannot_start_later(open_agent, app, monkeypatch):
    monkeypatch.setattr(cmux, "OPENS_WITHIN", 0.3)
    app.starts = False

    with pytest.raises(AeError, match="didn't start standin"):
        open_agent()

    assert nothing_is_left(app) and app.terminals == {}


@on_a_mac
@pytest.mark.parametrize("asked", ["group list", "group create", "group add", "workspace run"])
def test_a_refusal_halfway_leaves_no_workspace(open_agent, app, asked):
    def refuse():
        raise Refused("operation.failed", "the disk is full")

    app.before[asked] = refuse

    with pytest.raises(AeError, match="cmux refused. the disk is full"):
        open_agent()

    assert nothing_is_left(app)


@on_a_mac
def test_one_that_cmux_starts_without_saying_so_does_not_stay(open_agent, app):
    """Or trying again would put a second agent in the same worktree."""
    app.says_nothing_after = "workspace run"

    with pytest.raises(AeError, match="connection closed"):
        open_agent()

    (program,) = app.running.values()
    program.wait(5)
    assert nothing_is_left(app)


@on_a_mac
def test_one_whose_start_time_cannot_be_asked_does_not_stay(open_agent, app, monkeypatch):
    def fail(pid):
        raise AeError("ps didn't answer")

    monkeypatch.setattr(process, "began", fail)

    with pytest.raises(AeError, match="ps didn't answer"):
        open_agent()

    (program,) = app.running.values()
    program.wait(5)
    assert nothing_is_left(app)


@on_a_mac
def test_one_that_cmux_starts_late_ends_at_once(open_agent, app):
    late, really = [], app.start
    app.start = lambda workspace, command: late.append(command) or app.changed()

    with pytest.raises(KeyError):
        open_agent()
    really(app.create("late")["value"]["workspace_id"], late[0])

    (program,) = app.running.values()
    assert program.wait(5) != 0
    assert list(app.folder.iterdir()) == []


@on_a_mac
def test_the_owners_settings_for_their_shell_reach_the_agent(open_agent, app, home):
    (home / ".zshrc").write_text("export TOOL_SETTINGS=/x/mine\ncd /\n", encoding="utf-8")

    window = open_agent()

    assert app.said(terminal_of(window))["env"]["TOOL_SETTINGS"] == "/x/mine"


def test_opening_gives_up_before_the_core_does():
    assert cmux.OPENS_WITHIN + cmux.ANSWERS_WITHIN <= agents.OPENS_WITHIN


@on_a_mac
def test_a_tool_that_is_not_there_opens_nothing(module, app, tmp_path):
    launch = tools.Launch(("no-such-tool",), tmp_path)

    with pytest.raises(AeError, match="no-such-tool isn't installed"):
        module.open(terminals.Opening("shop-login", tmp_path / "shop", launch))

    assert app.calls == []


# Messages


@on_a_mac
def test_the_longest_message_arrives_whole(open_agent, module, app):
    window = open_agent()

    module.send(window, "é" * agents.LONGEST)

    assert app.terminals[terminal_of(window)]["took"] == ["é" * agents.LONGEST]


@on_a_mac
@pytest.mark.parametrize(
    "path",
    ["/x/shot.png", "/x/a shot.JPEG", r"/x/a\ shot.jpg", "'/x/shot.gif'", '"/x/shot.webp"',
     r"C:\x\shot.png", r"\\x\y\shot.png", "/x/one.png /x/two.png"],
)
def test_a_picture_on_a_line_of_its_own_does_not_leave_the_message_in_the_box(
    open_agent, module, app, path
):
    """What the owner typed next would be added to it."""
    window = open_agent()

    module.send(window, f"{path}\nSee these:\n \t{path} \r\n\ufeff{path}\ufeff\rand docs/x.png")

    assert app.terminals[terminal_of(window)]["half"] == ""
    assert app.terminals[terminal_of(window)]["took"] == [
        f"`{path}`\nSee these:\n \t`{path}` \r\n\ufeff`{path}`\ufeff\rand docs/x.png"
    ]


@on_a_mac
@pytest.mark.parametrize(
    "end", ["The label is :done", "Use port\n:80", "It's in C:\\tea\\", "See @/x/", 'Look at @"/x/a shot.png"']
)
def test_how_a_message_ends_does_not_leave_it_in_the_box(open_agent, module, app, end):
    window = open_agent()

    module.send(window, end)

    assert app.terminals[terminal_of(window)]["half"] == ""
    assert app.terminals[terminal_of(window)]["took"] == [end]


@on_a_mac
@pytest.mark.parametrize("line", ["Shot: /x/a.png", "- /x/a.png", "x/a.png", "/x/a.png is it", "/x/a.pdf"])
def test_any_other_line_arrives_as_it_is(open_agent, module, app, line):
    window = open_agent()

    module.send(window, f"See:\n{line}")

    assert app.terminals[terminal_of(window)]["took"] == [f"See:\n{line}"]


@on_a_mac
def test_a_message_cannot_end_the_paste_and_press_keys(open_agent, module, app):
    window = open_agent()

    module.send(window, "one\x1b[201~\rtwo")

    assert app.terminals[terminal_of(window)]["took"] == ["one\rtwo"]


@on_a_mac
@pytest.mark.parametrize(
    ("there", "ae_says"),
    [
        ({"half": "please do not"}, "half-typed"),
        ({"half": "[Pasted text #1 +20 lines]"}, "half-typed"),
        ({"asks": True}, "asking the owner"),
        ({"asks": True, "box": False}, "asking the owner"),
        ({"box": False}, "may be asking"),  # a menu, or a tool that doesn't tell cmux
        ({"asks": None, "box": False}, "may be asking"),
    ],
)
def test_nothing_is_typed_over_the_owner_or_into_a_question(open_agent, module, app, there, ae_says):
    window = open_agent()
    app.terminals[terminal_of(window)].update(there)

    with pytest.raises(AeError, match=ae_says):
        module.send(window, "hello")

    assert app.terminals[terminal_of(window)]["took"] == []
    assert "terminal write" not in " ".join(app.asked())


@on_a_mac
@pytest.mark.parametrize("asks", [False, None], ids=["says it's done", "says nothing"])
def test_a_tools_own_suggestion_is_not_half_typed(open_agent, module, app, asks):
    window = open_agent()
    app.terminals[terminal_of(window)].update(hint="Add a test for the basket", asks=asks)

    module.send(window, "hello")

    assert app.terminals[terminal_of(window)]["took"] == ["hello"]


@on_a_mac
def test_it_looks_right_before_it_types(open_agent, module, app):
    window = open_agent()
    app.calls.clear()

    module.send(window, "hello")

    terminal = f"terminal {terminal_of(window)}"
    assert app.asked() == [f"{terminal} show", f"{terminal} state read", f"{terminal} write"]


@on_a_mac
def test_a_message_that_may_have_been_typed_is_told_apart(open_agent, module, app):
    """Or a break would type its request again."""
    window = open_agent()
    app.says_nothing_after = "terminal write"
    with pytest.raises(terminals.NotEntered):
        module.send(window, "hello")
    assert app.terminals[terminal_of(window)]["took"] == ["hello"]

    app.says_nothing_after = "terminal state"  # before it types
    with pytest.raises(AeError) as refused:
        module.send(window, "hello")
    assert not isinstance(refused.value, terminals.NotEntered)
    assert app.terminals[terminal_of(window)]["took"] == ["hello"]


@on_a_mac
def test_a_slow_cmux_is_given_up_on_before_anything_is_typed(open_agent, module, app, monkeypatch):
    monkeypatch.setattr(cmux, "TYPES_WITHIN", 0.2)
    window = open_agent()
    app.before["terminal state"] = lambda: time.sleep(0.3)

    with pytest.raises(AeError, match="too slow"):
        module.send(window, "hello")

    assert app.terminals[terminal_of(window)]["took"] == []


@on_a_mac
def test_a_stuck_cmux_is_given_up_on_in_time_and_never_given_the_message(
    open_agent, module, app, tmp_path, monkeypatch
):
    window = open_agent()
    stuck = tmp_path / "stuck"
    script = '#!/bin/sh\n[ "$1" != --version ] || { echo cmux 2.0.0; exit; }\n'
    script += 'echo "$@" >> "$0.calls"\nexec sleep 30\n'
    stuck.write_text(script, encoding="utf-8")
    stuck.chmod(0o755)
    monkeypatch.setattr(cmux, "_programs", lambda: [str(stuck)])
    assert module.find().version == "2.0.0"  # macOS can be slow to start a new program

    begun = time.monotonic()
    with pytest.raises(AeError, match="isn't answering"):
        module.send(window, "hello")

    assert time.monotonic() - begun < terminals.TYPES_WITHIN
    assert "write" not in Path(f"{stuck}.calls").read_text(encoding="utf-8")


# What the owner does with it


@on_a_mac
def test_closing_an_agent_leaves_what_the_owner_added_beside_it(open_agent, module, app):
    window = open_agent()
    (workspace,) = app.workspaces.values()
    workspace["tabs"]["tab_own"] = "the owner's own"

    module.close(window)

    assert workspace["tabs"] == {"tab_own": "the owner's own"} and app.names() == ["shop-login"]
    assert not module.is_open(window)


@on_a_mac
def test_an_agent_the_owner_moved_is_still_found(open_agent, module, app):
    window = open_agent()
    app.workspaces["ws_own"] = {
        "name": "elsewhere", "group": None,
        "tabs": {"tab_own": "the owner's own", "tab_moved": terminal_of(window)},
    }
    del app.workspaces[next(iter(app.workspaces))]

    module.send(window, "hello")
    module.focus(window)

    assert app.terminals[terminal_of(window)]["took"] == ["hello"]
    assert app.focused == ["ws_own", "tab_moved"]


@on_a_mac
def test_going_to_an_agent_brings_cmux_to_the_front(open_agent, module, app, tmp_path, monkeypatch):
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    window = open_agent()

    module.focus(window)

    (args,) = app.shown
    assert args[-2:] == ["/usr/bin/open", str((tmp_path / "cmux.app").resolve())]
    assert args[:2] == ["env", "-i"] and "AE_AGENT" not in " ".join(args)


@on_a_mac
def test_an_agent_whose_workspace_was_closed_is_said_and_can_still_be_closed(
    open_agent, module, app
):
    """cmux gives the owner half a minute to reopen it, and then ends it."""
    window = open_agent()
    app.workspace_close(*app.workspaces)

    assert module.is_open(window)
    for attempt in (lambda: module.focus(window), lambda: module.send(window, "hello")):
        with pytest.raises(AeError, match="closed in cmux") as closed:
            attempt()
        assert "ae close" in closed.value.next_step

    module.close(window)
    assert not module.is_open(window) and app.terminals == {}


@on_a_mac
def test_an_agent_that_ends_by_itself_is_seen_to(open_agent, module, app):
    window = open_agent()
    app.end(terminal_of(window))

    assert not module.is_open(window)


@pytest.mark.unheld
@on_a_mac
def test_another_program_with_its_number_is_not_the_agent(open_agent, module, app):
    window = open_agent()
    app.end(terminal_of(window))
    app.calls.clear()

    for gone in (window, f"{terminal_of(window)}/{os.getpid()}/Thu-Jan-1-00:00:00-1970"):
        assert not module.is_open(gone)
        for attempt in (lambda: module.send(gone, "hello"), lambda: module.focus(gone)):
            with pytest.raises(AeError, match="isn't open"):
                attempt()
        module.close(gone)

    assert not [asked for asked in app.asked() if asked.startswith("terminal")]


@on_a_mac
def test_without_a_start_time_it_goes_by_cmux(open_agent, module, app, monkeypatch):
    """As in a sandbox where `ps` can't run. The number may since be another program's."""
    monkeypatch.setattr(process, "began", lambda pid: "")
    window = open_agent()
    assert module.is_open(window)

    app.end(terminal_of(window))
    other = f"{terminal_of(window)}/{os.getpid()}/"

    assert not module.is_open(other)  # cmux still knows of it, as one that has ended
    module.close(other)
    del app.terminals[terminal_of(window)]
    assert not module.is_open(other)


@on_a_mac
@pytest.mark.parametrize("has_start_time", [True, False])
def test_an_agent_that_does_not_end_is_reported(
    open_agent, module, app, monkeypatch, has_start_time
):
    """Its workspace has gone, but the folder it works in may be about to go too."""
    if not has_start_time:
        monkeypatch.setattr(process, "began", lambda pid: "")
    window = open_agent()
    monkeypatch.setattr(cmux, "ENDS_WITHIN", 0.2)
    app.wont_end = True

    with pytest.raises(AeError, match="still running"):
        module.close(window)


# Starting cmux


def test_cmux_is_opened_behind_other_windows_when_it_is_not_running(module, app, monkeypatch):
    app.is_running = False
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    monkeypatch.setenv("CMUX_TUI_SOCKET", "/x/old.sock")

    module.get_ready()
    module.get_ready()

    (args,) = app.shown
    at = args.index("/usr/bin/open")
    given = dict(each.split("=", 1) for each in args[2:at])
    assert args[:2] == ["env", "-i"] and args[at + 1] == "-g"
    assert set(given) <= {"HOME", "USER", "LOGNAME", "SHELL", "TMPDIR", "PATH"}
    assert given["PATH"] == "/usr/bin:/bin:/usr/sbin:/sbin"


def test_ae_waits_until_cmux_answers(module, app):
    app.is_running, looked = False, []

    def look():
        looked.append(1)
        if len(looked) < 3:
            raise Refused("server.restoring", "still restoring", 3)

    app.before["workspace list"] = look

    module.get_ready()

    assert len(looked) == 3 and len(app.shown) == 1


def test_a_cmux_that_opens_too_slowly_is_said(module, app, monkeypatch):
    def refuse():
        raise Refused("server.restoring", "still restoring", 3)

    monkeypatch.setattr(cmux, "STARTS_WITHIN", 0.3)
    app.is_running, app.before["workspace list"] = False, refuse

    with pytest.raises(AeError, match="isn't answering yet"):
        module.get_ready()


def test_in_a_terminal_in_cmux_it_is_never_opened(module, app, monkeypatch):
    """It must be running, so something else is wrong."""
    monkeypatch.setenv("CMUX_TUI_TERMINAL_ID", "term_0")
    app.is_running = False

    with pytest.raises(AeError, match="isn't running"):
        module.get_ready()

    assert app.shown == []


def test_a_cmux_that_is_not_in_an_app_is_for_the_owner_to_open(module, app, tmp_path, monkeypatch):
    app.is_running = False
    monkeypatch.setattr(cmux, "_must_have", lambda: str(tmp_path / "cmux"))
    monkeypatch.setattr(process, "run", lambda args, **_: subprocess.CompletedProcess(
        args, 3, "", '{"code": "socket.unreachable", "message": "no session"}'))

    with pytest.raises(AeError, match="isn't running") as error:
        module.get_ready()

    assert "Open cmux" in error.value.next_step


# Which cmux


@pytest.fixture
def installed(tmp_path, monkeypatch):
    """Programs called cmux that say a version, in the order ae looks at them."""

    def put(*versions):
        places = []
        for number, version in enumerate(versions):
            place = tmp_path / f"cmux-{number}-{version}"
            place.touch()
            places.append(str(place))
        monkeypatch.setattr(cmux, "_programs", lambda: places)
        return places

    def run(args, **_):
        name = Path(args[0]).name
        if not name.startswith("cmux-"):  # it's `ps`
            return subprocess.CompletedProcess(args, 0, "", "")
        asked.append(args[1:])
        version = name.split("-", 2)[2]
        return subprocess.CompletedProcess(args, 0, f"cmux {version} (113)\n" if version else "", "")

    asked = put.asked = []
    monkeypatch.setattr(process, "run", run)
    return put


def test_an_older_cmux_is_said_to_need_an_update(installed):
    installed("0.65.2")

    look = checks._look(terminals.get("cmux"))

    if sys.platform == "darwin":
        assert (look.says, look.usable, look.version) == ("too old", False, "0.65.2")
        assert look.help.startswith("ae needs cmux 2.0 or later, and this is 0.65.2. Update cmux.")


def test_nothing_is_asked_of_an_older_cmux(installed):
    installed("0.65.2")
    here = cmux.Cmux()

    for attempt in (here.get_ready, lambda: here.focus(f"term_1/{os.getpid()}/")):
        with pytest.raises(AeError, match="ae needs cmux 2.0 or later"):
            attempt()

    assert installed.asked == [["--version"]]


def test_a_new_one_is_found_behind_an_older_one(installed):
    _, new, _ = installed("0.65.2", "2.1.0", "3.0.0")

    found = cmux.Cmux().find()

    assert (str(found.path), found.version) == (new, "2.1.0")


@pytest.mark.parametrize("version", ["2.0.0-rc8", "10.1", "nightly", ""])
def test_other_versions_are_given_a_try(installed, version):
    installed(version)

    assert cmux.Cmux().find().version == version


def test_an_update_is_noticed_while_the_panel_is_open(installed, monkeypatch):
    (place,) = installed("0.65.2")
    with pytest.raises(AeError):
        cmux.Cmux().find()

    monkeypatch.setattr(process, "run", lambda args, **_: subprocess.CompletedProcess(
        args, 0, "cmux 2.0.0\n", ""))
    os.utime(place, (1, 1))

    assert cmux.Cmux().find().version == "2.0.0"


@on_a_mac
def test_the_cmux_it_runs_in_comes_first(tmp_path, monkeypatch):
    """Another one on this Mac has other workspaces."""
    places = {name: tmp_path / name / "cmux" for name in ("inside", "path", "usual")}
    for place in places.values():
        place.parent.mkdir()
        place.touch(0o755)
    monkeypatch.setenv("PATH", str(places["path"].parent))
    monkeypatch.setattr(cmux, "USUAL_PLACES", (str(tmp_path / "none" / "cmux"), str(places["usual"])))
    monkeypatch.delenv("CMUX_TUI_CLI", raising=False)
    assert cmux._programs() == [str(places["path"]), str(places["usual"])]

    monkeypatch.setenv("CMUX_TUI_CLI", str(places["inside"]))

    assert cmux._programs()[0] == str(places["inside"])


# Without cmux


@on_a_mac
def test_when_cmux_is_not_running_it_says_so(open_agent, app):
    app.is_running = False

    with pytest.raises(AeError, match="isn't running") as error:
        open_agent()

    assert "Open cmux" in error.value.next_step
    assert list((data_dir() / "cmux").iterdir()) == []


@pytest.mark.parametrize("said", ["", "not JSON", '{"code": 1}', "[]"])
def test_a_refusal_in_other_words_is_passed_on(said):
    assert str(cmux._problem(said)).startswith("cmux refused.")


@on_a_mac
def test_an_answer_ae_does_not_know_is_said(module, app, monkeypatch):
    monkeypatch.setattr(app, "run", lambda args: ("cmux 2.0.0", "", 0))

    with pytest.raises(AeError, match="that ae doesn't know"):
        module.get_ready()


@on_a_mac
def test_without_cmux_it_says_how_to_get_it(open_agent, app, module, monkeypatch):
    monkeypatch.setattr(cmux, "_programs", lambda: [])

    assert module.find() is None
    with pytest.raises(AeError, match="isn't installed") as error:
        open_agent()
    assert error.value.next_step == module.how_to_install


def test_setup_says_it_is_not_for_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")

    look = checks._look(terminals.get("cmux"))

    assert (look.says, look.usable) == ("not available on Windows", False)
