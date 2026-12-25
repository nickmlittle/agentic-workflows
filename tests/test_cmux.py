"""The module with a stand-in for cmux, which does what cmux 0.65.2 was seen to do."""

import json
import os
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


class Refused(Exception):
    pass


class StandInCmux:
    def __init__(self, folder):
        self.folder = folder
        self.count = 0
        self.calls = []
        self.typed = {}  # surface -> messages
        self.running = {}  # surface -> program
        self.windows = {"window-1": {}}  # window -> workspace -> its title, group and surfaces
        self.groups = {}  # id -> what's known of it
        self.current = "window-1"
        self.selected = "the owner's"
        self.focused = []
        self.drops = 0  # how many of the next long requests to drop
        self.starts = True
        self.hangs_up_after = ""  # a method it does, without saying so
        self.warns = ""
        self.refuses = {}  # method, or "paste" -> what it says
        self.before = {}  # the same -> what to do first
        self.is_running = True
        self.is_inside = True  # whether `ae` was started in it
        self.in_file = None  # who may control it, in its own file
        self.in_window = None  # and as chosen in its settings window
        self.goes_by = "cmuxOnly"  # what the running one has taken up
        self.takes_up = True
        self.managed = False
        self.is_old = False
        self.opened_with = []  # the environment, for each time the app was opened

    def new_id(self, kind):
        self.count += 1
        return f"{kind}-{self.count}"

    # As the program

    def run(self, args, text):
        self.calls.append((args, text))
        if args == ["--version"]:
            return "cmux 0.65.2 (113) [abc]\n", 0
        if args[0] in ("config", "socket-status"):
            return self.own(*args)
        if not self.is_running or self.goes_by == "off":
            return "Error: Socket not found at /x/cmux.sock", 1
        if not self.is_inside and self.goes_by not in ("automation", "allowAll"):
            return "ERROR: Access denied - only processes started inside cmux can connect", 1
        method = args[1] if args[0] == "rpc" else args[0]
        self.before.get(method, lambda: None)()
        size = len(json.dumps(text, ensure_ascii=False).encode()) if text else 0
        if size > 4096 and self.drops:
            self.drops -= 1
            return "Error: Socket closed before reply", 1
        try:
            if method in self.refuses:
                raise Refused(self.refuses[method])
            if args[0] == "rpc":
                assert args[2:] == ["-"]
                do = getattr(self, method.replace(".", "_"))
                return json.dumps(do(**json.loads(text))), 0
            return self.paste(args[1:], text), 0
        except Refused as refusal:
            return f"Error: {refusal}", 1

    def own(self, *args):
        """What it does without connecting to the one that's running."""
        if self.is_old:
            return f"Error: Unknown config subcommand '{args[1]}'. Run 'cmux config --help'.", 1
        if args == ("socket-status", "--json"):
            mode = self.goes_by if self.is_running else self.in_window or "cmuxOnly"
            return json.dumps({"managed": self.managed, "configured_mode": mode}), 0
        assert args[2] == "automation.socketControlMode"
        if args[1] == "get":
            assert args[3:] == ("--json",)
            value = self.in_file or self.in_window or "cmuxOnly"
            return json.dumps({"configured": self.in_file is not None, "value": value}), 0
        if args[1] in self.refuses:
            return f"Error: {self.refuses[args[1]]}", 1
        self.in_file = {"set": args[3:], "unset": (None,)}[args[1]][0]
        self.take_up()
        return "OK\n", 0

    def take_up(self):
        if self.is_running and self.takes_up:
            self.goes_by = self.in_file or self.in_window or "cmuxOnly"

    def open_app(self, args):
        end = args.index("/usr/bin/open")
        assert args[:2] == ["env", "-i"] and args[end + 1] == "-g"
        self.opened_with.append(dict(each.split("=", 1) for each in args[2:end]))
        self.is_running = True
        self.take_up()

    def paste(self, args, text):
        assert args[0::2] == ["--workspace", "--surface", "--submit"] and args[5] == "-"
        workspace, surface = args[1], args[3]
        if surface not in self.workspace(workspace)[1]["surfaces"]:
            raise Refused("not_found: Terminal surface not found")
        self.typed[surface].append(text)
        if self.hangs_up_after == "paste":
            raise Refused("Socket closed before reply")
        return "OK"

    # What it's asked

    def workspace(self, wanted):
        for window, workspaces in self.windows.items():
            if wanted in workspaces:
                return window, workspaces[wanted]
        raise Refused("not_found: Workspace not found")

    def system_tree(self, all_windows):
        assert all_windows
        return {
            "windows": [
                {
                    "id": window,
                    "current": window == self.current,
                    "workspaces": [
                        {"id": name, "panes": [{"surfaces": [{"id": s} for s in each["surfaces"]]}]}
                        for name, each in workspaces.items()
                    ],
                }
                for window, workspaces in self.windows.items()
            ]
        }

    def workspace_group_list(self, window_id):
        return {"groups": [each for each in self.groups.values() if each["window"] == window_id]}

    def workspace_group_create(self, window_id, name, cwd, external_id):
        for group in self.workspace_group_list(window_id)["groups"]:
            if group["external_id"] == external_id:
                return {"group": group}
        group = {"id": self.new_id("group"), "name": name, "external_id": external_id}
        self.groups[group["id"]] = {**group, "window": window_id, "cwd": cwd, "members": []}
        return {"group": self.groups[group["id"]]}

    def workspace_create(
        self, window_id, title, cwd, focus, group_id, group_placement, initial_command
    ):
        assert len(initial_command) < 3000 and focus is False
        if group_id not in self.groups:
            raise Refused("not_found: Workspace group not found")
        assert self.groups[group_id]["window"] == window_id
        workspace, surface = self.new_id("workspace"), self.new_id("surface")
        members = self.groups[group_id]["members"]
        members.insert(0 if group_placement == "top" else len(members), workspace)
        self.windows[window_id][workspace] = {"title": title, "surfaces": [surface]}
        self.typed[surface] = []
        if self.starts:
            env = {
                "HOME": os.environ["HOME"],
                "PATH": "/usr/bin:/bin",  # shorter than the owner's
                "SHELL": "/bin/zsh",
                "CMUX_AGENT_COMMAND_SHIM_ROOT": f"/x/cmux-cli-shims/{surface}",
                "SAYS_TO": str(self.folder / surface),
            }
            program = subprocess.Popen(["/bin/sh", "-c", initial_command], cwd="/", env=env)
            self.running[surface] = program
            threading.Thread(target=self._when_it_ends, args=(surface,), daemon=True).start()
        if self.hangs_up_after == "workspace.create":
            self.said(surface)
            raise Refused("Socket closed before reply")
        return {"workspace_id": workspace, "surface_id": surface, "window_id": window_id}

    def _when_it_ends(self, surface):
        self.running[surface].wait()
        self._remove(surface)

    def _remove(self, surface):
        for workspaces in self.windows.values():
            for name, each in list(workspaces.items()):
                if surface in each["surfaces"]:
                    each["surfaces"].remove(surface)
                    if not each["surfaces"]:
                        del workspaces[name]
                        self._leave_group(name)

    def _leave_group(self, workspace):
        for name, group in list(self.groups.items()):
            if workspace in group["members"]:
                group["members"].remove(workspace)
                if not group["members"]:
                    del self.groups[name]

    def end(self, surface):
        if surface in self.running:
            self.running[surface].send_signal(signal.SIGTERM)
            self.running[surface].wait()
        self._remove(surface)

    def workspace_close(self, workspace_id, force):
        assert force
        for surface in list(self.workspace(workspace_id)[1]["surfaces"]):
            self.end(surface)
        return {}

    def surface_close(self, workspace_id, surface_id, force):
        assert force
        if self.workspace(workspace_id)[1]["surfaces"] == [surface_id]:
            raise Refused("invalid_state: Cannot close the last surface")
        self.end(surface_id)
        return {}

    def workspace_select(self, workspace_id):
        self.workspace(workspace_id)
        self.selected = workspace_id
        return {}

    def surface_focus(self, workspace_id, surface_id):
        self.focused.append(surface_id)
        return {}

    def window_focus(self, window_id):
        self.focused.append(window_id)
        return {}

    # For the tests

    def titles(self):
        return [each["title"] for all_in in self.windows.values() for each in all_in.values()]

    def said(self, surface):
        path = self.folder / surface
        end = time.monotonic() + 10
        while not path.exists():
            assert time.monotonic() < end, "the program never started"
            time.sleep(0.01)
        return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def app(tmp_path, monkeypatch):
    folder = tmp_path / "says"
    folder.mkdir()
    standin, really_run = StandInCmux(folder), process._execute

    def execute(args, cwd, text, timeout=None, without=()):
        if "/usr/bin/open" in args:
            standin.open_app(args)
            return subprocess.CompletedProcess(args, 0, "", "")
        if args[0] != "cmux":
            return really_run(args, cwd, text, timeout, without)
        said, status = standin.run(args[1:], text)
        output = (said, standin.warns) if status == 0 else ("", said)
        return subprocess.CompletedProcess(args, status, *output)

    monkeypatch.setattr(process, "_execute", execute)
    monkeypatch.setattr(cmux, "_program", lambda: "cmux")
    monkeypatch.setattr(cmux, "TAKES_UP_WITHIN", 0.2)
    monkeypatch.delenv("CMUX_SURFACE_ID", raising=False)  # these tests may run in cmux
    programs = tmp_path / "programs"
    programs.mkdir()
    program = programs / "standin"
    program.write_text(PROGRAM, encoding="utf-8")
    program.chmod(0o755)
    path = ["/x/cmux-cli-shims/whoever-runs-ae", str(programs), os.environ["PATH"]]
    monkeypatch.setenv("PATH", os.pathsep.join(path))
    yield standin
    for surface in list(standin.running):
        standin.end(surface)


@pytest.fixture
def module(app):
    return cmux.Cmux()


@pytest.fixture
def open_agent(module, tmp_path):
    def run(name="shop-login", project="shop", message=AWKWARD, **env):
        launch = tools.Launch(("standin", message), tmp_path, {"AE_AGENT": name, **env})
        return module.open(terminals.Opening(name, tmp_path / project, launch))

    return run


def surface_of(window):
    return window.split("/")[0]


@on_a_mac
class TestCmux(TerminalContract):
    @pytest.fixture
    def module(self, module, app):
        module.app = app
        return module

    def launched(self, module, window):
        said = module.app.said(surface_of(window))
        return tools.Launch(("standin", *said["args"]), Path(said["folder"]), said["env"])

    def typed(self, module, window):
        return module.app.typed[surface_of(window)]


# Opening


@on_a_mac
def test_a_projects_agents_are_grouped_with_the_lead_on_top(open_agent, app):
    open_agent("shop-login")
    open_agent("shop-basket")
    open_agent("shop-lead")
    open_agent("blog-post", project="blog")

    groups = {group["name"]: group["members"] for group in app.groups.values()}
    titles = {name: each["title"] for name, each in app.windows["window-1"].items()}
    assert [titles[name] for name in groups["shop"]] == ["shop-lead", "shop-login", "shop-basket"]
    assert [titles[name] for name in groups["blog"]] == ["blog-post"]


@on_a_mac
def test_opening_leaves_the_owner_where_they_are(open_agent, app):
    open_agent()

    assert (app.selected, app.focused) == ("the owner's", [])


@on_a_mac
def test_a_project_has_one_group_whichever_window_the_owner_uses(open_agent, app):
    open_agent("shop-one")
    app.windows["window-2"] = {}
    app.current = "window-2"

    open_agent("shop-two")

    assert len(app.groups) == 1
    assert app.windows["window-2"] == {}


@on_a_mac
def test_two_projects_with_the_same_name_are_kept_apart(open_agent, app):
    open_agent("shop-one", project="shop")
    open_agent("shop-two", project="old/shop")

    assert [group["name"] for group in app.groups.values()] == ["shop", "shop"]


@on_a_mac
def test_a_group_that_goes_meanwhile_is_made_again(open_agent, app):
    """As when the project's last agent ends just then."""
    app.before["workspace.create"] = lambda: (app.before.clear(), app.groups.clear())

    open_agent()

    assert app.titles() == ["shop-login"]
    assert len(app.groups) == 1


@on_a_mac
def test_a_long_first_message_arrives_whole(open_agent, app):
    message = f"{AWKWARD}\n" * 1000
    app.drops = 1

    window = open_agent(message=message)

    assert app.said(surface_of(window))["args"] == [message]


@on_a_mac
def test_the_agent_gets_the_owners_programs_and_its_own_stand_ins(open_agent, app):
    window = open_agent()

    path = app.said(surface_of(window))["env"]["PATH"].split(":")
    assert path[0] == f"/x/cmux-cli-shims/{surface_of(window)}"
    assert "/x/cmux-cli-shims/whoever-runs-ae" not in path
    assert path[1].endswith("programs")


@on_a_mac
def test_only_the_agent_gets_its_name(open_agent, app):
    """Or a terminal the owner opens beside it would seem to be the agent."""
    open_agent()

    (made,) = (text for args, text in app.calls if args[1:2] == ["workspace.create"])
    assert "AE_AGENT" not in made


@on_a_mac
def test_nothing_is_left_of_what_started_it(open_agent, app):
    seen = []
    folder = data_dir() / "cmux"
    app.before["workspace.create"] = lambda: seen.extend(
        stat.S_IMODE(path.stat().st_mode) for path in folder.rglob("*")
    )

    open_agent()

    assert sorted(seen) == [0o600, 0o700]
    assert list(folder.iterdir()) == []


@on_a_mac
def test_one_that_does_not_start_is_closed_and_cannot_start_later(open_agent, app, monkeypatch):
    monkeypatch.setattr(cmux, "OPENS_WITHIN", 0.3)
    app.starts = False

    with pytest.raises(AeError, match="didn't start standin"):
        open_agent()

    assert app.titles() == []
    assert list((data_dir() / "cmux").iterdir()) == []


@on_a_mac
def test_one_that_cmux_starts_without_saying_so_does_not_stay(open_agent, app):
    """Or trying again would put a second agent in the same worktree."""
    app.hangs_up_after = "workspace.create"

    with pytest.raises(AeError, match="didn't answer"):
        open_agent()

    (program,) = app.running.values()
    program.wait(5)
    assert list((data_dir() / "cmux").iterdir()) == []


@on_a_mac
def test_one_whose_start_time_cannot_be_asked_does_not_stay(open_agent, app, monkeypatch):
    def fail(pid):
        raise AeError("ps didn't answer")

    monkeypatch.setattr(process, "began", fail)

    with pytest.raises(AeError, match="ps didn't answer"):
        open_agent()

    (program,) = app.running.values()
    program.wait(5)
    assert app.titles() == []


@on_a_mac
def test_one_that_cmux_starts_late_ends_at_once(open_agent, app, tmp_path):
    late = []
    create = app.workspace_create
    app.workspace_create = lambda **asked: late.append(asked) or {}

    with pytest.raises(KeyError):
        open_agent()
    create(**late[0])

    (program,) = app.running.values()
    assert program.wait(5) != 0
    assert list(app.folder.iterdir()) == []


@on_a_mac
def test_the_owners_settings_for_their_shell_reach_the_agent(open_agent, app, home):
    (home / ".zshrc").write_text("export TOOL_SETTINGS=/x/mine\ncd /\n", encoding="utf-8")

    window = open_agent()

    assert app.said(surface_of(window))["env"]["TOOL_SETTINGS"] == "/x/mine"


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
def test_a_long_message_that_cmux_drops_is_sent_again_and_arrives_once(open_agent, module, app):
    window = open_agent()
    app.drops = 4

    module.send(window, "é" * agents.LONGEST)

    assert app.typed[surface_of(window)] == ["é" * agents.LONGEST]


@on_a_mac
@pytest.mark.parametrize("text", ["hello", "x" * 3900, "é" * 1900], ids=len)
def test_a_message_cmux_always_reads_is_not_sent_twice(open_agent, module, app, text):
    """If it gets no answer, cmux may have typed it."""
    window = open_agent()
    app.hangs_up_after = "paste"

    with pytest.raises(AeError, match="didn't answer"):
        module.send(window, text)

    assert app.typed[surface_of(window)] == [text]


@on_a_mac
def test_a_message_that_is_not_entered_does_not_count_as_sent(open_agent, module, app):
    window = open_agent()
    app.warns = "warning: text was pasted but the submit key was not sent (surface_busy)"

    with pytest.raises(AeError, match="didn't enter it"):
        module.send(window, "hello")


@on_a_mac
@pytest.mark.parametrize(
    ("cmux_says", "ae_says"),
    [
        ("paste: the agent prompt in X holds text someone is typing, so nothing", "half-typed"),
        ("paste: X is waiting on a question or dialog, so nothing was sent.", "asking the owner"),
    ],
)
def test_nothing_is_typed_over_the_owner_or_into_a_question(
    open_agent, module, app, cmux_says, ae_says
):
    window = open_agent()
    app.refuses["paste"] = cmux_says

    with pytest.raises(AeError, match=ae_says):
        module.send(window, "hello")

    assert not [args for args, _ in app.calls if "--force" in args]


@on_a_mac
def test_a_cmux_that_drops_everything_is_given_up_on_in_time(open_agent, module, app):
    window = open_agent()
    app.drops = 10**9
    app.before["paste"] = lambda: time.sleep(0.05)

    begun = time.monotonic()
    with pytest.raises(AeError):
        module.send(window, "é" * agents.LONGEST)

    assert time.monotonic() - begun < terminals.TYPES_WITHIN
    assert app.typed[surface_of(window)] == []


@on_a_mac
def test_a_stuck_cmux_is_given_up_on_in_time_and_never_given_the_message(
    open_agent, module, app, tmp_path, monkeypatch
):
    window = open_agent()
    stuck = tmp_path / "stuck"
    script = '#!/bin/sh\necho "$@" >> "$0.calls"\n[ -z "$1" ] || exec sleep 30\n'
    stuck.write_text(script, encoding="utf-8")
    stuck.chmod(0o755)
    subprocess.run([str(stuck)], timeout=20)  # macOS can be slow to start a new program
    monkeypatch.setattr(cmux, "_program", lambda: str(stuck))

    begun = time.monotonic()
    with pytest.raises(AeError, match="isn't answering"):
        module.send(window, "hello")

    assert time.monotonic() - begun < terminals.TYPES_WITHIN
    assert "paste" not in Path(f"{stuck}.calls").read_text(encoding="utf-8")


# What the owner does with it


@on_a_mac
def test_closing_an_agent_leaves_what_the_owner_added_beside_it(open_agent, module, app):
    window = open_agent()
    (workspace,) = app.windows["window-1"].values()
    workspace["surfaces"].append("the owner's own")

    module.close(window)

    assert workspace["surfaces"] == ["the owner's own"]
    assert not module.is_open(window)


@on_a_mac
def test_an_agent_the_owner_moved_is_still_found(open_agent, module, app):
    window = open_agent()
    app.windows["window-2"] = {"elsewhere": app.windows["window-1"].popitem()[1]}

    module.send(window, "hello")
    module.focus(window)

    assert app.typed[surface_of(window)] == ["hello"]
    assert (app.selected, app.focused) == ("elsewhere", [surface_of(window), "window-2"])


@on_a_mac
def test_an_agent_that_ends_by_itself_is_seen_to(open_agent, module, app):
    window = open_agent()
    app.end(surface_of(window))

    assert not module.is_open(window)


@on_a_mac
def test_what_cmux_brings_back_after_a_restart_is_not_the_agent(open_agent, module, app):
    """The same tab, with something else in it that ae didn't start."""
    window = open_agent()
    app.end(surface_of(window))
    app.windows["window-1"]["back"] = {"title": "", "surfaces": [surface_of(window)]}
    surface = surface_of(window)

    for gone in (window, f"{surface}/{os.getpid()}/Thu-Jan-1-00:00:00-1970"):
        assert not module.is_open(gone)
        for attempt in (lambda: module.send(gone, "hello"), lambda: module.focus(gone)):
            with pytest.raises(AeError, match="isn't open"):
                attempt()
        module.close(gone)

    assert app.typed[surface] == []
    assert "back" in app.windows["window-1"]


@on_a_mac
def test_without_a_start_time_it_goes_by_cmux(open_agent, module, app, monkeypatch):
    """As in a sandbox where `ps` can't run. The number may since be another program's."""
    monkeypatch.setattr(process, "began", lambda pid: "")
    window = open_agent()
    assert module.is_open(window)

    app.end(surface_of(window))
    other = f"{surface_of(window)}/{os.getpid()}/"

    assert not module.is_open(other)
    module.close(other)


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
    app.workspace_close = lambda **_: app._remove(surface_of(window)) or {}

    with pytest.raises(AeError, match="still running"):
        module.close(window)


# Starting ae from any terminal


@pytest.fixture
def outside(app):
    """`ae` in another terminal, which cmux doesn't listen to."""
    app.is_inside = False
    return app


def test_it_is_off_until_the_owner_says_yes_and_the_question_says_what_changes(module, outside):
    now = module.anywhere()

    assert (now.says, now.by_ae, now.why_not) == ("a terminal in cmux", False, "")
    for words in ("only listens to programs started in it", "Every other app running as you",
                  "reading its terminals and typing into them", "turn it off again"):
        assert words in now.question
    assert outside.in_file is None


@pytest.mark.parametrize("in_file", [None, "cmuxOnly", "off"])
@pytest.mark.parametrize("in_window", [None, "off"])
def test_turning_it_off_puts_back_what_was_there(module, outside, in_file, in_window):
    outside.in_file, outside.in_window = in_file, in_window
    outside.take_up()

    assert "now be started from any terminal" in module.start_anywhere()
    assert outside.in_file == "automation"
    now = module.anywhere()
    assert (now.says, now.by_ae, now.question, now.why_not) == ("any terminal", True, "", "")

    assert "as it was before" in module.stop_anywhere()
    assert (outside.in_file, outside.in_window) == (in_file, in_window)
    assert module.anywhere().question and not module.anywhere().by_ae


@pytest.mark.parametrize(
    ("mode", "name"),
    [("automation", "Automation mode"), ("password", "Password mode"),
     ("allowAll", "Full open access"), ("something-new", "something-new")],
)
def test_what_the_owner_chose_in_cmux_is_left_alone_and_said(module, outside, mode, name):
    outside.in_file = mode

    now = module.anywhere()

    assert not now.question and not now.by_ae
    assert now.why_not == f"You chose {name} in cmux, so ae leaves it alone."
    for change in (module.start_anywhere, module.stop_anywhere):
        with pytest.raises(AeError, match="leaves it alone"):
            change()
    assert outside.in_file == mode


def test_a_choice_made_while_the_question_was_open_is_kept(module, outside):
    assert module.anywhere().question
    outside.in_file = "password"

    with pytest.raises(AeError, match="Password mode"):
        module.start_anywhere()

    assert outside.in_file == "password"


def test_a_cmux_that_an_organization_manages_is_left_alone(module, outside):
    outside.managed = True

    assert "Your organization manages" in module.anywhere().why_not
    with pytest.raises(AeError, match="Your organization manages"):
        module.start_anywhere()
    assert outside.in_file is None


def test_with_an_older_cmux_it_says_how_to_do_it_by_hand(module, outside):
    outside.is_old = True

    now = module.anywhere()

    assert not now.question
    assert "Update cmux" in now.why_not and "Socket Control Mode to Automation mode" in now.why_not
    with pytest.raises(AeError, match="Socket Control Mode"):
        module.start_anywhere()


def test_a_cmux_that_fails_without_a_word_is_not_taken_for_a_choice(module, outside, monkeypatch):
    monkeypatch.setattr(outside, "own", lambda *args: ("", 1))

    assert "didn't say why" in module.anywhere().why_not


def test_an_agent_can_change_nothing(module, outside, monkeypatch):
    monkeypatch.setenv("AE_AGENT", "shop-lead")

    for change in (module.start_anywhere, module.stop_anywhere):
        with pytest.raises(AeError, match="Only the owner"):
            change()

    assert outside.in_file is None


def test_a_change_that_cmux_refuses_leaves_nothing_behind(module, outside):
    outside.refuses["set"] = "The proposed config is invalid."

    with pytest.raises(AeError, match="proposed config is invalid"):
        module.start_anywhere()

    outside.in_file = "automation"  # the owner does it in cmux instead
    assert not module.anywhere().by_ae


@pytest.mark.parametrize("is_inside", [True, False])
def test_a_running_cmux_that_does_not_take_it_up_is_said_and_not_restarted(
    module, outside, is_inside
):
    outside.is_inside, outside.takes_up = is_inside, False

    assert "hasn't taken that up yet" in module.start_anywhere()

    assert outside.opened_with == []
    if not is_inside:
        with pytest.raises(terminals.ShutOut) as refused:
            cmux._ask("system.tree", all_windows=True)
        assert not refused.value.question  # or it would be asked again and again
        assert "when you next open it" in refused.value.next_step


def test_one_that_has_not_taken_up_turning_it_off_can_be_told_again(module, outside):
    module.start_anywhere()
    outside.takes_up = False
    outside.in_window = "automation"  # what cmux says until it's opened again

    assert "when you next open it" in module.stop_anywhere()

    assert outside.in_file is None and module.anywhere().by_ae


@on_a_mac
def test_a_refusal_brings_the_question_that_would_change_it(open_agent, module, outside):
    with pytest.raises(terminals.ShutOut) as refused:
        open_agent()

    assert refused.value.question == module.anywhere().question
    assert (refused.value.terminal, outside.titles()) == ("cmux", [])

    module.start_anywhere()
    open_agent()
    assert outside.titles() == ["shop-login"]


@on_a_mac
def test_a_refusal_that_ae_cannot_change_says_why(open_agent, outside):
    outside.managed = True

    with pytest.raises(terminals.ShutOut) as refused:
        open_agent()

    assert not refused.value.question
    assert "Your organization manages" in refused.value.next_step


# Starting cmux


@on_a_mac
def test_cmux_is_opened_when_it_is_not_running_and_may_be_controlled(
    open_agent, outside, monkeypatch
):
    outside.is_running, outside.in_file = False, "automation"
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    monkeypatch.setenv("CMUX_SOCKET_MODE", "allowAll")

    open_agent()

    assert outside.titles() == ["shop-login"]
    (given,) = outside.opened_with
    assert set(given) <= {"HOME", "USER", "LOGNAME", "SHELL", "TMPDIR", "PATH"}
    assert given["PATH"] == "/usr/bin:/bin:/usr/sbin:/sbin"


@on_a_mac
@pytest.mark.parametrize("mode", ["cmuxOnly", "off"])
def test_one_that_would_not_listen_is_not_opened_but_asked_about(open_agent, module, outside, mode):
    outside.is_running, outside.in_file = False, mode

    with pytest.raises(terminals.ShutOut) as refused:
        open_agent()
    assert refused.value.question and outside.opened_with == []

    module.start_anywhere()
    open_agent()
    assert len(outside.opened_with) == 1 and outside.titles() == ["shop-login"]


@on_a_mac
def test_an_agent_waits_until_cmux_has_a_window(open_agent, outside):
    outside.is_running, outside.in_file = False, "automation"
    windows, outside.windows = outside.windows, {}
    looked = []

    def look():
        looked.append(1)
        if len(looked) == 3:
            outside.windows = windows

    outside.before["system.tree"] = look

    open_agent()

    assert outside.titles() == ["shop-login"]


@on_a_mac
def test_a_cmux_that_opens_too_slowly_is_said(open_agent, outside, monkeypatch):
    monkeypatch.setattr(cmux, "STARTS_WITHIN", 0.3)
    outside.is_running, outside.in_file = False, "automation"
    outside.open_app = lambda args: None

    with pytest.raises(AeError, match="isn't answering yet"):
        open_agent()

    assert list((data_dir() / "cmux").iterdir()) == []


@on_a_mac
def test_in_a_terminal_in_cmux_it_is_never_opened(open_agent, app, monkeypatch):
    """It must be running, so something else is wrong."""
    monkeypatch.setenv("CMUX_SURFACE_ID", "surface-0")
    app.refuses["system.tree"] = "Socket not found at /x/cmux.sock"

    with pytest.raises(AeError, match="isn't running, or"):
        open_agent()

    assert app.opened_with == []


# Without cmux


@on_a_mac
@pytest.mark.parametrize(
    ("cmux_says", "ae_says", "next_step"),
    [
        ("Socket not found at /x/cmux.sock", "isn't running, and only", "in a terminal in cmux"),
        ("Failed to connect to /x/cmux.sock", "isn't running, and only", "in a terminal in cmux"),
        (
            "ERROR: Access denied - only processes started inside cmux can connect",
            "only listens to programs started in it",
            "in a terminal in cmux",
        ),
    ],
)
def test_when_cmux_cannot_be_reached_it_says_why(open_agent, app, cmux_says, ae_says, next_step):
    app.refuses["system.tree"] = cmux_says

    with pytest.raises(AeError, match=ae_says) as error:
        open_agent()

    assert next_step in error.value.next_step
    assert list((data_dir() / "cmux").iterdir()) == []


@on_a_mac
def test_without_cmux_it_says_how_to_get_it(open_agent, app, module, monkeypatch):
    monkeypatch.setattr(cmux, "_program", lambda: None)

    assert module.find() is None
    with pytest.raises(AeError, match="isn't installed") as error:
        open_agent()
    assert error.value.next_step == module.how_to_install


def test_setup_says_it_is_not_for_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")

    look = checks._look(terminals.get("cmux"))

    assert (look.says, look.usable) == ("not available on Windows", False)
