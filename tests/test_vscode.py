"""The real extension, run by Node in a stand-in for VS Code (`standin_vscode.js`)."""

import http.client
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

import pytest
from contracts import AWKWARD, TerminalContract

from ae import agents, process, terminals, tools
from ae.clock import tick
from ae.errors import AeError
from ae.settings import data_dir
from ae.terminals import vscode

NODE = shutil.which("node")
STANDIN = Path(__file__).with_name("standin_vscode.js")

pytestmark = [
    pytest.mark.old,
    pytest.mark.skipif(
        NODE is None and not os.environ.get("CI"), reason="These need Node.js"
    ),
]


class StandInWindow:
    def __init__(self, folder, session):
        # In the order of the real thing: the extension, then what VS Code tells it.
        self.folder = Path(folder)
        self.program = subprocess.Popen(
            [NODE, str(STANDIN), str(vscode.EXTENSION / "extension.js"), session, str(folder)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        assert self._hear() == "ready"

    def _hear(self):
        line = self.program.stdout.readline()
        assert line, "the stand-in for VS Code stopped"
        return json.loads(line)

    def do(self, what, **details):
        self.start(what, **details)
        return self._hear()

    def start(self, what, **details):
        self.program.stdin.write(json.dumps({"do": what, **details}) + "\n")
        self.program.stdin.flush()

    def finish(self):
        return self._hear()

    def terminal(self, name):
        return next(item for item in self.do("terminals") if item["name"] == name)

    def messages(self, name):
        """What an AI tool would take as messages: a paste, then Enter."""
        typed = self.terminal(name)["typed"]
        found = re.findall("\x1b\\[200~(.*?)\x1b\\[201~\r", typed, re.S)
        assert typed == "".join(f"\x1b[200~{text}\x1b[201~\r" for text in found)
        return [text.replace("\r", "\n") for text in found]

    def end(self):
        self.program.stdin.close()
        self.program.wait(10)
        self.program.stdout.close()


class StandInCode:
    """The `code` program."""

    def __init__(self):
        self.windows = {}
        self.calls = []
        self.installed = ""
        self.allows_extensions = True
        self.opens_windows = True

    def run(self, args, cwd, without):
        self.calls.append((args, cwd, without))
        if args == ["--version"]:
            return "1.99.0\nabc\narm64\n", 0
        if args[0] == "--list-extensions":
            mine = f"agentic-workflows.ae@{self.installed}\n" if self.installed else ""
            return f"someone.else@1.0.0\n{mine}", 0
        if args[0] == "--install-extension":
            if self.allows_extensions:
                with zipfile.ZipFile(cwd / args[1]) as package:
                    about = json.loads(package.read("extension/package.json"))
                self.installed = about["version"]
            return "", 0 if self.allows_extensions else 1
        assert args == ["--new-window", "."]
        if self.opens_windows and str(cwd) not in self.windows:
            self.window(cwd)
        return "", 0

    def window(self, folder):
        self.windows[str(folder)] = StandInWindow(folder, f"session {len(self.windows)}")
        return self.windows[str(folder)]


@pytest.fixture
def code(monkeypatch):
    standin, really_run = StandInCode(), process._execute

    def execute(args, cwd, text, timeout=None, without=()):
        if args[0] != "code":
            return really_run(args, cwd, text, timeout, without)
        said, status = standin.run(args[1:], cwd, without)
        return subprocess.CompletedProcess(args, status, said, "" if status == 0 else "not allowed")

    monkeypatch.setattr(process, "_execute", execute)
    monkeypatch.setattr(vscode, "_program", lambda: "code")
    yield standin
    for window in standin.windows.values():
        window.end()


@pytest.fixture
def programs(tmp_path, monkeypatch):
    """A folder on the PATH, with the program that the shared tests start in it."""
    folder = tmp_path / "programs"
    folder.mkdir()
    program = folder / ("standin.exe" if sys.platform == "win32" else "standin")
    program.write_text("", encoding="utf-8")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")
    return folder


@pytest.fixture
def shop(tmp_path):
    folder = tmp_path / "shop"
    folder.mkdir()
    return folder


@pytest.fixture
def module(code, programs, shop):
    return vscode.VSCode()


@pytest.fixture
def window(code, shop):
    return code.window(shop)


@pytest.fixture
def open_agent(module, shop, tmp_path):
    def run(name="shop-login", project=shop, **env):
        launch = tools.Launch(("standin", AWKWARD), tmp_path, {"AE_AGENT": name, **env})
        return module.open(terminals.Opening(name, project, launch))

    return run


def _all_terminals(code):
    return [item for window in code.windows.values() for item in window.do("terminals")]


class TestVSCode(TerminalContract):
    @pytest.fixture
    def module(self, module, code):
        module.code = code
        return module

    def _name(self, module, window):
        tab = window.split("/")[1]
        return next(t["name"] for t in _all_terminals(module.code) if t["env"]["AE_TAB"] == tab)

    def launched(self, module, window):
        tab = window.split("/")[1]
        (found,) = (t for t in _all_terminals(module.code) if t["env"]["AE_TAB"] == tab)
        program = Path(found["shellPath"])
        assert program.is_absolute()
        return tools.Launch((program.stem, *found["shellArgs"]), Path(found["cwd"]), found["env"])

    def typed(self, module, window):
        name = self._name(module, window)
        return next(iter(module.code.windows.values())).messages(name)


# Opening


def test_an_agent_opens_in_its_projects_window(code, open_agent, tmp_path, shop, window):
    other = code.window(tmp_path)

    open_agent()

    assert [item["name"] for item in window.do("terminals")] == ["shop-login"]
    assert other.do("terminals") == []
    assert not [args for args, *_ in code.calls if "--new-window" in args]


def test_a_window_is_opened_when_the_project_has_none(code, open_agent, shop, monkeypatch):
    monkeypatch.setenv("AE_AGENT", "shop-lead")

    open_agent()
    open_agent("shop-other")

    assert list(code.windows) == [str(shop)]
    (call,) = (call for call in code.calls if "--new-window" in call[0])
    assert "AE_AGENT" in call[2]  # or the owner's own terminals there would seem an agent's


def test_an_agent_opened_by_another_gets_its_own_name(open_agent, window, monkeypatch):
    monkeypatch.setenv("AE_AGENT", "shop-lead")

    open_agent("shop-login")

    assert window.terminal("shop-login")["env"]["AE_AGENT"] == "shop-login"


def test_a_new_agent_leaves_the_cursor_and_is_never_started_again_by_vs_code(open_agent, window):
    window.do("own", name="mine")
    window.do("owner", at="mine")

    open_agent()

    opened = window.terminal("shop-login")
    beside = -2
    assert opened["location"] == {"viewColumn": beside, "preserveFocus": True}
    assert opened["isTransient"] is True
    assert opened["shown"] == 0
    assert window.do("cursor") == "mine"


def test_the_first_agent_does_not_seem_to_be_in_use(open_agent, module, window):
    """As when the lead is in the panel, with no file open."""
    window.do("own", name="lead")
    window.do("owner", at="lead")

    module.send(open_agent(), "hello")

    assert window.messages("shop-login") == ["hello"]
    assert (window.do("active"), window.do("cursor")) == ("lead", "lead")


def test_opening_gives_up_before_the_core_does(open_agent, window, monkeypatch):
    """Or the same agent could be opened again meanwhile, and one of the two forgotten."""
    assert vscode.OPENS_WITHIN < agents.OPENS_WITHIN
    monkeypatch.setattr(vscode, "OPENS_WITHIN", 1)
    look = vscode._window_with
    monkeypatch.setattr(vscode, "_window_with", lambda project: (time.sleep(0.6), look(project))[1])
    begun = time.monotonic()
    slow = vscode.Window.ask

    def ask(self, do, within=5, **details):
        if do == "open":
            assert time.monotonic() - begun + within <= 1.1
        return slow(self, do, within, **details)

    monkeypatch.setattr(vscode.Window, "ask", ask)

    assert open_agent()


def test_agents_share_a_column():
    """VS Code gives each a new one if it locks theirs, which it does unless it's told not to."""
    manifest = json.loads((vscode.EXTENSION / "package.json").read_text(encoding="utf-8"))
    defaults = manifest["contributes"]["configurationDefaults"]

    assert defaults["workbench.editor.autoLockGroups"] == {"terminalEditor": False}


def test_without_the_extension_it_says_to_run_setup(code, open_agent, monkeypatch):
    code.opens_windows = False
    monkeypatch.setattr(vscode, "WINDOW_WITHIN", 0.3)

    with pytest.raises(AeError) as error:
        open_agent()

    assert "ae setup" in error.value.next_step


def test_two_windows_with_the_same_session_are_told_apart(code, open_agent, module, tmp_path, shop):
    """VS Code gives every window this one when its telemetry is switched off."""
    code.windows[str(shop)] = StandInWindow(shop, "someValue.sessionId")
    agent = open_agent()
    code.windows["other"] = StandInWindow(tmp_path, "someValue.sessionId")

    assert module.is_open(agent)


def test_a_window_is_found_by_a_folder_added_to_it(open_agent, tmp_path, window, code):
    window.do("folders", folders=[str(tmp_path / "blog"), str(tmp_path)])

    open_agent(project=tmp_path)

    assert window.terminal("shop-login")
    assert len(code.windows) == 1


def test_a_folder_not_yet_trusted_is_explained(code, open_agent, module, monkeypatch):
    module.set_up()
    code.opens_windows = False
    monkeypatch.setattr(vscode, "WINDOW_WITHIN", 0.3)

    with pytest.raises(AeError) as error:
        open_agent()

    assert "trust" in error.value.next_step


def test_a_window_that_crashed_does_not_get_in_the_way(code, open_agent, shop, window):
    window.program.kill()
    window.program.wait()
    code.windows.clear()

    assert open_agent()
    assert len(list((data_dir() / "vscode").glob("*.json"))) == 1


def test_a_tool_that_is_not_there_opens_nothing(module, shop, window, tmp_path):
    launch = tools.Launch(("no-such-tool",), tmp_path)

    with pytest.raises(AeError, match="no-such-tool isn't installed"):
        module.open(terminals.Opening("shop-login", shop, launch))

    assert window.do("terminals") == []


def test_a_tool_that_does_not_start_leaves_no_tab(module, shop, window, tmp_path, programs):
    name = "unstartable.exe" if sys.platform == "win32" else "unstartable"
    shutil.copy(next(programs.iterdir()), programs / name)
    launch = tools.Launch(("unstartable",), tmp_path)

    with pytest.raises(AeError, match="couldn't start unstartable"):
        module.open(terminals.Opening("shop-login", shop, launch))

    time.sleep(0.3)
    assert window.do("terminals") == []


# npm's scripts for Windows

NPM_SCRIPT = r"""@ECHO off
GOTO start
:find_dp0
SET dp0=%~dp0
EXIT /b
:start
SETLOCAL
CALL :find_dp0
{last}
"""
NODE_LINE = (
    r'endLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\tool\cli.js" %*'
)


@pytest.fixture
def npm_script(tmp_path, monkeypatch):
    def write(last, behind):
        folder = tmp_path / "npm"
        (folder / "tool").mkdir(parents=True)
        script = folder / "claude.cmd"
        script.write_text(NPM_SCRIPT.format(last=last), encoding="utf-8")
        (folder / "tool" / behind).write_text("", encoding="utf-8")
        monkeypatch.setattr(vscode.shutil, "which", lambda name: str(script if name == "claude" else name))
        if sys.platform != "win32":  # where a backslash is part of a name
            (folder / rf"tool\{behind}").write_text("", encoding="utf-8")
        return folder

    return write


def test_what_an_npm_script_starts_is_started_directly(npm_script):
    folder = npm_script(r'"%dp0%\tool\claude.exe"   %*', "claude.exe")

    assert vscode._direct(["claude", AWKWARD]) == [str(folder / r"tool\claude.exe"), AWKWARD]


def test_an_npm_script_for_javascript_is_started_with_node(npm_script):
    folder = npm_script(NODE_LINE, "cli.js")

    assert vscode._direct(["claude", AWKWARD]) == ["node", str(folder / r"tool\cli.js"), AWKWARD]


def test_any_other_script_is_refused(npm_script):
    npm_script("something %*", "claude.exe")

    with pytest.raises(AeError, match="can't be given a message safely"):
        vscode._direct(["claude", AWKWARD])


# Messages


def test_a_stuck_window_gives_up_in_time_and_types_nothing_later(open_agent, module, window):
    agent = open_agent()
    window.start("freeze", seconds=4)
    time.sleep(0.2)

    begun = time.monotonic()
    with pytest.raises(AeError, match="isn't answering"):
        module.send(agent, "hello")
    assert time.monotonic() - begun < terminals.TYPES_WITHIN

    window.finish()
    time.sleep(1)
    assert window.terminal("shop-login")["typed"] == ""


def test_a_stuck_terminal_gives_up_in_time_and_types_nothing_later(open_agent, module, window):
    """The extension answers, but the window it types in doesn't."""
    agent = open_agent()
    window.do("slow", seconds=3.5)

    begun = time.monotonic()
    with pytest.raises(AeError):
        module.send(agent, "hello")
    assert time.monotonic() - begun < terminals.TYPES_WITHIN

    time.sleep(1.5)
    assert window.terminal("shop-login")["typed"] == ""


def test_enter_is_not_typed_once_ae_has_given_up(open_agent, module, window):
    """A question could be on screen by then, and Enter would approve it."""
    agent = open_agent()
    window.do("stall", seconds=3.5)  # from the moment the message is handed over

    begun = time.monotonic()
    with pytest.raises(terminals.NotEntered):
        module.send(agent, "hello")
    assert time.monotonic() - begun < terminals.TYPES_WITHIN

    time.sleep(1.8)
    assert window.terminal("shop-login")["typed"] == "\x1b[200~hello\x1b[201~"


def test_a_message_that_was_not_entered_is_told_apart(open_agent, module, monkeypatch):
    """By the extension's own words, which are the only sign of it."""
    words = "VS Code was too slow. The message was not entered."
    extension = Path(vscode.__file__).parent.parent / "vscode_extension" / "extension.js"
    assert f"throw new Refusal('{words}')" in extension.read_text(encoding="utf-8")
    agent = open_agent()

    def refuse(says):
        def ask(*_, **__):
            raise AeError(says)
        monkeypatch.setattr(vscode.Window, "ask", ask)

    refuse(words)
    with pytest.raises(terminals.NotEntered):
        module.send(agent, "hello")
    refuse("VS Code was too slow. Nothing was typed.")
    with pytest.raises(AeError) as refused:
        module.send(agent, "hello")
    assert not isinstance(refused.value, terminals.NotEntered)


def test_enter_waits_until_the_message_has_been_taken_in(open_agent, module, window):
    module.send(open_agent(), "hello")

    pasted, entered = window.terminal("shop-login")["times"]
    assert entered - pasted >= 290


def test_the_longest_message_is_typed_in_time(open_agent, module, window):
    agent = open_agent()

    begun = time.monotonic()
    module.send(agent, "x" * agents.LONGEST)

    assert time.monotonic() - begun < terminals.TYPES_WITHIN
    assert window.messages("shop-login") == ["x" * agents.LONGEST]


def test_nothing_is_typed_while_the_owner_is_using_that_agent(open_agent, module, window):
    agent, other = open_agent("shop-login"), open_agent("shop-other")
    window.do("owner", at="shop-login")

    with pytest.raises(AeError, match="owner is using"):
        module.send(agent, "hello")
    module.send(other, "hello")

    assert window.messages("shop-login") == []
    assert window.messages("shop-other") == ["hello"]


@pytest.mark.parametrize(
    "do, gone",
    [
        ("owner", {"at": "shop-login", "focused": False}),
        ("owner", {"at": "shop-login", "active": False}),
        ("owner", {"at": "mine"}),
        ("file", {"agent": "shop-login"}),
    ],
    ids=["to another program", "to have lunch", "to another tab", "to a file"],
)
def test_a_message_that_waited_for_the_owner_is_typed_when_they_leave(
    standin_tool, module, monkeypatch, shop, window, do, gone
):
    monkeypatch.setattr(standin_tool, "start", lambda start: tools.Launch(("standin",), start.folder))
    window.do("own", name="mine")
    agent = agents.launch(standin_tool, tools.Start("shop-login", shop), shop, module)
    ready = tools.Report("ready", first=True)
    agents.hear(agent.name, agent.run, ready, tick())
    window.do("owner", at="shop-login")

    sent = agents.send("shop-login", "hello")
    assert (sent.outcome, len(sent.agent.held)) == (agents.HELD, 1)
    assert "owner is using" in sent.reason

    window.do(do, **gone)
    end = time.monotonic() + 10
    while agents.get(agent.name).held and time.monotonic() < end:
        time.sleep(0.1)
    assert window.messages("shop-login") == ["[message from an unnamed sender] hello"]


def test_an_agent_is_not_in_use_while_the_owner_is_in_a_file(open_agent, module, window):
    agent = open_agent()
    window.do("owner", at="shop-login")
    window.do("file", agent="shop-login")

    module.send(agent, "hello")

    assert window.messages("shop-login") == ["hello"]


def test_an_agent_moved_to_the_panel_is_in_use_whatever_file_is_open(open_agent, module, window):
    """VS Code then doesn't say which of the two the owner is typing in."""
    agent = open_agent()
    window.do("owner", at="shop-login")
    window.do("file")

    with pytest.raises(AeError, match="owner is using"):
        module.send(agent, "hello")


# Seeing, going to and closing


def test_an_agent_that_ended_is_seen_as_closed(open_agent, module, window):
    agent = open_agent()

    window.do("crash", name="shop-login")
    time.sleep(0.3)

    assert not module.is_open(agent)


def test_an_agent_is_still_known_after_the_extension_restarts(open_agent, module, window):
    agent = open_agent()

    window.do("stop")
    with pytest.raises(AeError, match="isn't answering") as error:  # rather than "closed"
        module.is_open(agent)
    # The way out if VS Code has crashed. ae never ends it by itself.
    pid = str(vscode._parts(agent).pid)
    assert pid in str(error.value) and pid in error.value.next_step

    window.do("start")
    assert module.is_open(agent)
    module.send(agent, "hello")
    assert window.messages("shop-login") == ["hello"]


def test_agents_of_a_window_that_was_closed_are_closed(open_agent, module, code, shop):
    agent = open_agent()

    code.windows.pop(str(shop)).end()
    time.sleep(0.3)

    begun = time.monotonic()
    assert not module.is_open(agent)
    assert time.monotonic() - begun < 1
    module.close(agent)


@pytest.mark.parametrize("problem", ["no answer", "another version"])
def test_an_agent_that_has_ended_is_closed_whatever_its_window_says(
    open_agent, module, code, shop, monkeypatch, problem
):
    """Or it could never be opened again. Another program may have the window's old number."""
    agent = open_agent()

    def refuse(*args, **details):
        raise AeError(problem)

    monkeypatch.setattr(vscode.Window, "ask", refuse)
    with pytest.raises(AeError, match=problem):
        module.is_open(agent)

    code.windows.pop(str(shop)).end()
    monkeypatch.setattr(vscode, "_find", lambda agent: vscode.Window(None, 0, "", 0, 0, (), ""))
    time.sleep(0.3)
    assert not module.is_open(agent)


def test_an_agent_is_not_taken_for_ended_where_ps_cannot_run(open_agent, module, window, monkeypatch):
    """As in a sandbox on a Mac, which an AI tool may run `ae` in."""
    execute = process._execute

    def sandboxed(args, *rest):
        if args[0] == "env":
            return subprocess.CompletedProcess(args, 126, "", "env: ps: Operation not permitted")
        return execute(args, *rest)

    before = open_agent()
    monkeypatch.setattr(process, "_execute", sandboxed)
    agent = open_agent("shop-other")

    for each in (before, agent):
        assert module.is_open(each)
        module.send(each, "hello")
    window.do("stop")
    for each in (before, agent):
        with pytest.raises(AeError, match="isn't answering"):
            module.is_open(each)
    window.do("start")
    module.close(before)
    module.close(agent)
    assert window.do("terminals") == []


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform == "win32", reason="Windows doesn't say it in words")
def test_when_a_process_began_is_the_same_in_every_time_zone(monkeypatch):
    began = set()
    for zone in ("UTC0", "XXX-9"):
        monkeypatch.setenv("TZ", zone)
        began.add(process.began(os.getpid()))

    assert len(began) == 1 and began != {""}


@pytest.mark.unheld
def test_another_program_with_the_same_number_is_not_the_agent(open_agent, module, code, shop):
    """As after the laptop restarts."""
    window, tab, _, began = open_agent().split("/")
    agent = f"{window}/{tab}/{os.getpid()}/{began}"
    code.windows.pop(str(shop)).end()

    assert not module.is_open(agent)
    module.close(agent)


def test_closing_an_agent_that_does_not_end_says_so(open_agent, module, window, monkeypatch):
    agent = open_agent()
    window.do("linger", seconds=2)
    monkeypatch.setattr(vscode, "ENDS_WITHIN", 0.3)

    for _ in range(2):  # again, once its tab has gone
        with pytest.raises(AeError, match="still running"):
            module.close(agent)

    monkeypatch.setattr(vscode, "ENDS_WITHIN", 6)
    module.close(agent)


def test_closing_waits_for_the_agent_to_end_and_leaves_the_rest(open_agent, module, window):
    window.do("own", name="mine")
    agent = open_agent()
    open_agent("shop-other")
    window.do("linger", seconds=0.8)

    module.close(agent)

    assert not vscode._parts(agent).is_running
    assert [item["name"] for item in window.do("terminals")] == ["mine", "shop-other"]


def test_going_to_an_agent_brings_its_window_up(open_agent, module, code, shop, window):
    agent = open_agent()

    module.focus(agent)

    assert window.do("cursor") == "shop-login"
    assert (code.calls[-1][0], Path(code.calls[-1][1])) == (["--new-window", "."], shop)


# Who may connect


def _address():
    (path,) = (data_dir() / "vscode").glob("*.json")
    return path, json.loads(path.read_text(encoding="utf-8"))


def _post(port, body, **headers):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    connection.request("POST", "/", json.dumps(body), headers)
    return connection.getresponse().status


def test_only_someone_with_the_key_is_heard(window):
    _, address = _address()

    assert _post(address["port"], {"do": "hello"}) == 401
    assert _post(address["port"], {"do": "hello"}, Authorization="Bearer " + "0" * 64) == 401
    assert _post(address["port"], {"do": "hello"}, Authorization=f"Bearer {address['key']}") == 200
    assert _post(address["port"], {"do": "valueOf"}, Authorization=f"Bearer {address['key']}") == 404


@pytest.mark.skipif(sys.platform == "win32", reason="On Windows the user folder is private")
def test_only_the_owner_can_read_the_key(window):
    path, _ = _address()

    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_it_listens_on_the_laptop_only(window):
    assert window.do("listening") == "127.0.0.1"


def test_the_key_goes_when_the_window_does(window, code, shop):
    window.do("stop")

    assert not list((data_dir() / "vscode").glob("*"))


def test_an_extension_from_another_version_says_what_to_do(open_agent, module, monkeypatch):
    agent = open_agent()
    monkeypatch.setattr(vscode, "PROTOCOL", 99)

    with pytest.raises(AeError) as error:
        module.send(agent, "hello")

    assert "ae setup" in error.value.next_step


# The sidebar


def test_the_sidebar_shows_what_ae_list_shows(standin_tool, module, monkeypatch, shop, window):
    monkeypatch.setattr(standin_tool, "start", lambda start: tools.Launch(("standin",), start.folder))
    window.do("own", name="mine")
    agent = agents.launch(standin_tool, tools.Start("shop-login", shop), shop, module)

    seen = []
    for event in (None, "started", "asked", "step", "question", "step over", "finished", "ended"):
        if event:
            report = standin_tool.report(event, {})
            agents.hear(agent.name, agent.run, report, tick())
        sidebar = window.do("sidebar")
        (item,) = sidebar["items"]
        assert (item["label"], item["description"]) == ("shop-login", agents.get(agent.name).doing)
        assert sidebar["badge"] == (item["description"] == "needs you")
        seen.append(item["description"])

    assert set(seen) == {"starting", "ready", "working", "needs you", "done", "stopped"}
    assert sidebar["warnings"] == ["shop-login needs you"]


def test_the_sidebar_shows_a_slow_start_as_needing_the_owner(
    standin_tool, module, monkeypatch, shop, window
):
    monkeypatch.setattr(standin_tool, "start", lambda start: tools.Launch(("standin",), start.folder))
    monkeypatch.setattr(agents, "STARTS_WITHIN", 0.5)
    agents.launch(standin_tool, tools.Start("shop-login", shop), shop, module)
    time.sleep(0.7)

    assert window.do("sidebar")["items"][0]["description"] == "needs you"


def test_the_sidebar_does_not_take_an_older_run_for_this_one(open_agent, window):
    agents.record_path("shop-login").parent.mkdir(parents=True, exist_ok=True)
    record = {"run": "before", "doing": "needs you", "held": []}
    agents.record_path("shop-login").write_text(json.dumps(record), encoding="utf-8")

    open_agent(AE_RUN="now")

    assert window.do("sidebar")["items"][0]["description"] == "unknown"


def test_going_to_the_next_agent_that_needs_the_owner(open_agent, window):
    agents.record_path("a").parent.mkdir(parents=True, exist_ok=True)
    for name, doing in (("a", "working"), ("b", "needs you"), ("c", "needs you")):
        record = {"run": name, "doing": doing, "held": []}
        agents.record_path(name).write_text(json.dumps(record), encoding="utf-8")
        open_agent(name, AE_RUN=name)
    window.do("sidebar")
    window.do("owner", at="a")

    seen = []
    for _ in range(3):
        window.do("command", name="ae.next")
        seen.append(window.do("active"))

    assert seen == ["b", "c", "b"]


@pytest.mark.parametrize("message, shown", [("Fix the login", "needs you"), ("", "ready")])
def test_the_sidebar_shows_a_first_message_that_never_goes_in(
    standin_tool, module, monkeypatch, shop, window, message, shown
):
    monkeypatch.setattr(standin_tool, "start", lambda start: tools.Launch(("standin",), start.folder))
    monkeypatch.setattr(agents, "STARTS_WITHIN", 0.8)
    start = tools.Start("shop-login", shop, message)
    agent = agents.launch(standin_tool, start, shop, module)
    agents.hear(agent.name, agent.run, tools.Report("ready", first=True), tick())
    assert window.do("sidebar")["items"][0]["description"] == "ready"
    time.sleep(1)

    assert window.do("sidebar")["items"][0]["description"] == shown


# Setting up


def test_setting_up_adds_the_extension_once(module, code):
    assert "ae extension" in module.setup_question()

    module.set_up()

    assert module.setup_question() == ""
    assert code.installed == vscode._version()


def test_a_changed_extension_is_offered_again(module, code):
    code.installed = "1.0.1"

    assert module.setup_question()


def test_a_company_that_blocks_the_extension_is_reported(module, code):
    code.allows_extensions = False

    with pytest.raises(AeError) as error:
        module.set_up()

    assert "not allowed" in str(error.value)
    assert "another terminal" in error.value.next_step


def test_vs_code_is_found_with_its_version(module):
    assert module.find().version == "1.99.0"


@pytest.mark.skipif(sys.platform not in ("darwin", "win32"), reason="Not a supported system")
def test_vs_code_is_found_when_code_is_not_on_the_path(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    program = tmp_path / ("code.cmd" if sys.platform == "win32" else "code")
    monkeypatch.setattr(vscode, "USUAL_PLACES", (str(tmp_path / "no" / "code"), str(tmp_path / "at" / program.name)))
    assert vscode._program() is None

    (tmp_path / "at").mkdir()
    shutil.copy(sys.executable, tmp_path / "at" / program.name)
    assert vscode._program() == str(tmp_path / "at" / program.name)
