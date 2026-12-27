"""`scripts/try_sessions.py` runs on other people's laptops, and is told about by heart."""

import importlib.util
import re
import signal
import subprocess
import sys
import time
from concurrent.futures import TimeoutError as TooLate
from pathlib import Path
from queue import SimpleQueue
from types import SimpleNamespace

import pytest

from ae import process, sessions
from ae.modules import Found

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "try_sessions.py"


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location("try_sessions", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_prints_nothing_personal(script, home, monkeypatch, tmp_path):
    own = tmp_path / "Users" / "Robin.Example"
    monkeypatch.setattr(Path, "home", lambda: own)
    address = "@".join(("robin", "shop.example"))  # apart, or the privacy check would find it here
    said = script.plain(
        f"Can't open {own / 'x.txt'} or {str(own / 'x').replace(chr(92), chr(92) * 2)}:\n"
        "robin.example isn't signed in as " + address
    )
    assert "robin" not in said.lower() and "shop.example" not in said
    assert said.startswith("Can't open (a folder)")


def test_knows_what_the_installer_was_told(script, home):
    assert script.remembered() == {}
    settings = home / ".config" / "ae"
    settings.mkdir(parents=True)
    (settings / "install.txt").write_text("# Told\nfolder=D:\\a=b\nuv=\n", encoding="utf-8-sig")
    assert script.remembered() == {"folder": "D:\\a=b", "uv": ""}


@pytest.mark.parametrize("said", [
    r"Can't open C:\{Users}\ROBIN~1.EXA\AppData\x.txt",
    "Can't open C:/{Users}/robin.example/x.txt",
    "Failed to fetch: `https://robin:secret{at}packages.shop.example:8443/simple/x/`\n"
    "  Caused by: dns error for packages.shop.example",
    r"Blocked: d:\shop.example\ae\try-sessions\python\Scripts\python.exe",
    "Blocked: D:/Shop.Example/ae/uv.exe",
    "Refused sk-robin-abc, robin4f8a91c27be34d5fa0c1 and 5af574b5-2721-466a-b809-robin7852e",
    "SHOP\\robin on ROBIN-LAPTOP isn't allowed to",
    # In no place that's known here
    r"This laptop wouldn't run E:\Shop Ltd\ae tools\claude.exe: [WinError 1260]",
    r"Can't open C:\{Users}\Robin Example\AppData",
    r"copy E:\Shop\a to F:\Robin\b",
    r"\\files.shop.example\homes\robin\x.txt is gone",
    "Error: /opt/shop/bin/claude: not found",
    "getaddrinfo ENOTFOUND gateway.shop.example",
    "getaddrinfo ENOTFOUND shop-gateway",
    "connect ECONNREFUSED proxy.shop.example:3128, shop-proxy:3128",
    "Not allowed: robin{at}shop",
    "Refused AbRobinCdEfGhIjKlMnOpQr, token: robin and Bearer robin1",
])
def test_names_no_folder_server_or_laptop(script, home, monkeypatch, said):
    for name, value in (("USERNAME", "robin"), ("USERDOMAIN", "SHOP"), ("COMPUTERNAME", "ROBIN-LAPTOP")):
        monkeypatch.setenv(name, value)
    # Written apart above, or the privacy check would find them there.
    said = said.replace("{Users}", "Users").replace("{at}", "@")
    printed = script.plain(said).lower()
    assert not [word for word in ("robin", "shop", "secret") if word in printed], printed


def test_an_address_of_numbers_is_taken_out_too(script, home):
    printed = script.plain("connect 10.20.30.40:8080, 10.20.30.40 and fe80::12:34:56")
    assert not [part for part in ("10.20", "8080", "fe80", "56") if part in printed]


@pytest.mark.parametrize("said", [
    "starts, in 0.2 seconds",
    "Windows 10.0.26100, Python 3.11.15, Claude Code 2.1.358",
    "Its turn ended with: failed. API Error: 500 authentication_failed. Please run /login",
    "CERTIFICATE_VERIFY_FAILED, organizationSpendLimitExceeded and ModuleNotFoundError",
    "Failed to build claude-agent-sdk==0.2.205 and pydantic_core-2.41.5-cp311-win_amd64.whl",
    "DLL load failed while importing _rust: An Application Control policy has blocked this file.",
])
def test_what_went_wrong_can_still_be_read(script, home, said):
    assert script.plain(said) == said


def test_names_the_program_that_would_not_run(script, home):
    said = script.plain(r"This laptop wouldn't run D:\Shop Ltd\claude.exe: [WinError 1260] It's blocked.")
    assert said == "This laptop wouldn't run (a folder)/claude.exe: [WinError 1260] It's blocked."


def test_what_uv_says_is_made_plain_too(script, home, monkeypatch, tmp_path, capfd):
    """A company's package server names the company."""
    uv = tmp_path / ("uv.cmd" if script.WINDOWS else "uv")
    says = "Failed to fetch https://packages.shop.example/simple/"
    uv.write_text(f"@echo {says}\n@exit 1\n" if script.WINDOWS else f"#!/bin/sh\necho '{says}' >&2\nexit 1\n")
    uv.chmod(0o755)
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", str(uv)])
    assert script.main() == 1
    printed = "".join(capfd.readouterr())
    assert "It said: Failed to fetch (an address)" in printed and "shop" not in printed
    assert "Claude Code: FAILED at step 1, code C\n" in printed


def test_a_uv_that_may_not_run_is_said_plainly(script, home, monkeypatch, tmp_path, capfd):
    gone = tmp_path / "shop" / "uv"
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", str(gone), "--folder", str(tmp_path)])
    assert script.main() == 1
    printed = "".join(capfd.readouterr())
    assert "FAIL  " in printed and str(tmp_path) not in printed


@pytest.mark.parametrize("only", [[], ["--only", "codex"]])
def test_tries_codex_when_the_parts_for_claude_are_refused(script, home, monkeypatch, capfd, only):
    tried = []

    class Try:
        def __init__(self, tool, model):
            tried.append(tool.name)

        def all(self):
            return script.PASSED

    monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
    monkeypatch.setattr(sessions.SessionTool, "find", lambda self: Found(Path("x"), "1.0"))
    monkeypatch.setattr(script, "Try", Try)
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--here", *only])
    failed = script.main()
    assert tried == ["codex"]
    assert failed == (0 if only else 1)
    claude = "not tried" if only else "FAILED at step 2, code B"
    assert capfd.readouterr().out.endswith(f"\nClaude Code: {claude}\nCodex: passed, 10 of 10\n")


@pytest.fixture
def one_there(script, home, tmp_path, monkeypatch):
    """Only one tool is installed: a stand-in for Claude Code."""
    folder = tmp_path / "programs"
    folder.mkdir()
    standin = Path(__file__).with_name("standin_sessions.py")
    if script.WINDOWS:
        (folder / "claude.cmd").write_text(f'@"{sys.executable}" "{standin}" claude %*\n', encoding="utf-8")
    else:
        path = folder / "claude"
        path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{standin}" claude "$@"\n', encoding="utf-8")
        path.chmod(0o755)
    monkeypatch.setenv("PATH", str(folder))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--here"])


def test_what_was_not_tried_never_reads_as_passed(script, one_there, home, capfd):
    (home / "signed-out").touch()
    script.main()
    printed = capfd.readouterr().out
    assert printed.endswith(
        "\nCode D: it isn't signed in.\nThere was nothing to try.\nClaude Code: not tried, code D\n"
        "Codex: not tried, as it isn't installed or isn't on the PATH\n"
    )
    assert "passed" not in printed


def test_one_that_passed_does_not_speak_for_the_other(script, one_there, monkeypatch, capfd):
    monkeypatch.setattr(script.Try, "steps", lambda self, folder: self.say(True, "answers"))
    script.main()
    printed = capfd.readouterr().out
    assert "\nClaude Code: passed, 10 of 10\nCodex: not tried, as it isn't installed" in printed


def test_a_sign_in_that_ran_out_is_not_tried_and_a_failure_is_failed(script, one_there, monkeypatch, capfd):
    def steps(self, folder):
        self.session = self.tool.start(sessions.Start("a", folder, (folder,)))
        self.listen()
        self.turn(self.model)

    monkeypatch.setattr(script.Try, "steps", steps)
    for told, line in (("signed out", "Claude Code: not tried, code D\n"),
                       ("fail", "Claude Code: FAILED at step 3, code G\n")):
        monkeypatch.setattr("sys.argv", ["try_sessions.py", "--here", "--model", told])
        assert script.main() == (1 if told == "fail" else 0)
        assert line in capfd.readouterr().out


def test_leaves_nothing_in_the_folder_it_was_given(script, home, monkeypatch, tmp_path):
    folder = tmp_path / "ae"
    folder.mkdir()
    monkeypatch.setattr(script.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=b""))
    monkeypatch.setattr(script.subprocess, "Popen", lambda *a, **k: SimpleNamespace(wait=lambda: 0))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", "uv", "--folder", str(folder)])
    assert script.main() == 0
    assert not list(folder.iterdir())


def test_says_that_the_other_was_not_asked_for(script, one_there, monkeypatch, capfd):
    monkeypatch.setattr(script.Try, "steps", lambda self, folder: self.say(True, "answers"))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--here", "--only", "claude"])
    script.main()
    printed = capfd.readouterr().out
    assert printed.endswith("\nClaude Code: passed, 10 of 10\nCodex: not tried\n")


@pytest.mark.parametrize("asked, yes", [
    ("mkdir tried-yes", True),
    ("mkdir 'tried-yes'", True),
    ("/bin/zsh -lc 'mkdir tried-yes'", True),
    (r'"C:\Program Files\PowerShell\7\pwsh.exe" -NoProfile -Command "mkdir tried-yes"', True),
    ("powershell.exe -Command '[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;\nmkdir tried-yes'", True),
    ("mkdir tried-yes; rm -rf work", False),
    ("rm -rf work && mkdir tried-yes", False),
    ("rm -rf work mkdir tried-yes", False),
    ("rm -rf /bin/sh -c mkdir tried-yes", False),
    ("bash -c rm mkdir tried-yes", False),
    ("mkdir tried-yes-too", False),
    ("git push --force", False),
])
def test_only_says_yes_to_what_it_told_the_agent_to_do(script, asked, yes):
    assert script.is_only(asked, "mkdir tried-yes") == yes


@pytest.mark.parametrize("command", [
    '"C:/a b/python.exe" left.py', "C:/a/python.exe left.py", '& "C:/a/python.exe" left.py',
    'nohup "/a b/python" left.py >/dev/null 2>&1 &',
])
def test_knows_the_command_that_leaves_something_running(script, command):
    assert script.is_only(command, command)


class Pretend:
    """A tool in this process that does what the trial tells it, but for its `fault`."""

    name, label = "claude", "Claude Code"

    def __init__(self, fault):
        self.fault, self.left = fault, []

    def start(self, start):
        if start.folder not in start.trusted and self.fault != "trusts":
            raise sessions.NotTrusted("no")
        return PretendSession(self, start.folder)

    def resume(self, start, id):
        return PretendSession(self, start.folder)


class PretendSession:
    id = "1"

    def __init__(self, tool, folder):
        self.tool, self.folder, self.heard = tool, folder, SimpleQueue()

    def events(self):
        while (event := self.heard.get()) is not None:
            yield event

    def send(self, text):
        fault = self.tool.fault
        self.command = re.search(r"(?:mkdir|nohup|\S*python\S* left|\"[^\"]*python).*", text)
        if self.command:
            self.command = self.command[0]
            also = fault == "does more" and "tried-yes" in self.command
            asks = sessions.Asks("1", sessions.PERMISSION, sessions.RUN,
                                 f"git push; {self.command}" if also else self.command)
            if fault != "does not ask":
                return self.heard.put(asks)
            return self.does()
        if "count from" in text:
            return self.heard.put(sessions.Saying("1", "one"))
        self.heard.put(sessions.Said("1", "What?" if fault == "forgets" else "ready, lighthouse"))
        self.heard.put(sessions.TurnEnded("finished"))

    def answer(self, id, answer):
        if answer.yes or self.tool.fault == "disobeys":
            self.does()
        else:
            self.heard.put(sessions.TurnEnded("finished"))

    def does(self):
        if self.command.startswith("mkdir"):
            (self.folder / self.command.split()[1]).mkdir()
        else:
            left = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            self.tool.left.append(left)
            (self.folder / "number.txt").write_text(str(left.pid))
        self.heard.put(sessions.TurnEnded("finished"))

    def interrupt(self):
        self.heard.put(sessions.TurnEnded("finished" if self.tool.fault == "goes on" else "interrupted"))

    def stop(self):
        if self.tool.fault != "leaves it":
            for one in self.tool.left:
                one.kill(), one.wait()
        self.heard.put(None)


@pytest.mark.parametrize("fault, step, line", [
    ("", 0, ""),
    ("trusts", 3, "refuses a folder nobody said yes to"),
    ("disobeys", 6, "asks before it runs a command, and obeys a no"),
    ("does not ask", 6, "asks before it runs a command, for a no. It didn't ask"),
    ("does more", 7, "only asks for what it was told. This got a no: git push; mkdir tried-yes"),
    ("goes on", 8, "stops in the middle of an answer (finished)"),
    ("leaves it", 9, "stops, with what it left running"),
    ("forgets", 10, "remembers after it was stopped and resumed"),
])
def test_each_step_fails_when_the_tool_does_it_wrong(script, home, capfd, fault, step, line):
    tool = Pretend(fault)
    try:
        ended = script.Try(tool, "auto").all()
    finally:
        for one in tool.left:
            one.kill(), one.wait()
    assert ended == (f"FAILED at step {step}, code F" if fault else "passed, 10 of 10")
    printed = capfd.readouterr().out.splitlines()
    failed = [said for said in printed if said.startswith("FAIL")]
    assert failed[0].startswith(f"FAIL  {step:2}. {line}") if fault else not failed
    # The numbers don't move when one goes wrong.
    assert [int(said[6:8]) for said in printed if "only asks for" not in said] == list(range(3, 11))


def test_a_code_says_what_kind_of_cause_it_was(script):
    def after(error, cause):
        error.__cause__ = cause
        return error

    policy = OSError(22, "This program is blocked by group policy")
    policy.winerror = 1260
    for error, code in (
        (after(sessions.AeError("This laptop wouldn't run it"), policy), "A"),
        (after(sessions.AeError("This laptop wouldn't run it"), PermissionError(13, "no")), "A"),
        (sessions.AeError("Claude Code didn't start. This program is blocked by group policy."), "A"),
        (after(sessions.AeError("couldn't load"), ImportError("_rust")), "B"),
        (after(sessions.AeError("Claude Code didn't start."), TooLate()), "E"),
        (script.Failed("It took longer than 90 seconds, so it was stopped."), "E"),
        (script.Failed("Its turn ended with: failed. API Error: 500"), "G"),
        (after(sessions.AeError("isn't running any more"), BrokenPipeError(32, "Broken pipe")), "G"),
    ):
        assert script.cause(error) == code, error
    assert script.cause_said("error: Failed to fetch: `x`\n Caused by: invalid peer certificate") == "C"
    assert script.cause_said("error: No interpreter found") == "G"


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform == "win32", reason="a test can't press Ctrl+C there without ending all tests")
def test_ctrl_c_ends_the_agents_and_names_no_folder(script, one_there, home, tmp_path):
    """It's given to the whole script, as a terminal does. The agent has a group of its own."""
    code = (
        "import sys, runpy; sys.argv[1:] = ['--here', '--only', 'claude']\n"
        # Whoever runs the tests may have had them ignore it, as a shell does for what's in the background.
        "import signal; signal.signal(signal.SIGINT, signal.default_int_handler)\n"
        "from ae import sessions\n"
        "send = sessions.Session.send\n"
        "def leave(self, text):\n    send(self, 'leave')\n"
        "sessions.Session.send = leave\n"
        "import ae.sessions.claude as claude\n"
        "said = claude.ClaudeSession._said\n"
        "def tell(self, id, text):\n    print('left', text, flush=True)\n"  # and the trial waits on
        "claude.ClaudeSession._said = tell\n"
        "claude.ClaudeSession._turn_ends = lambda *a: None\n"
        f"runpy.run_path({str(SCRIPT)!r}, run_name='__main__')\n"
    )
    trial = subprocess.Popen(
        [sys.executable, "-c", code], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    try:
        printed = []
        for line in trial.stdout:
            printed.append(line)
            if line.startswith("left "):
                break
        left = int(printed[-1].split()[1])
        trial.send_signal(signal.SIGINT)
        rest = trial.communicate(timeout=20)[0]
    finally:
        trial.kill()
    assert rest.splitlines()[-1] == "Stopped."
    assert "Traceback" not in rest and str(SCRIPT.parent) not in rest
    ended = time.monotonic()
    while process.is_running(left) and time.monotonic() < ended + 10:
        time.sleep(0.01)
    assert not process.is_running(left)


def test_always_ends_in_a_line_for_each(script, home, monkeypatch, tmp_path, capfd):
    monkeypatch.setattr(script.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=b""))
    monkeypatch.setattr(script.subprocess, "Popen", lambda *a, **k: SimpleNamespace(wait=lambda: -9))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", "uv", "--folder", str(tmp_path)])
    assert script.main() == 1
    assert capfd.readouterr().out.endswith(
        "\nClaude Code: FAILED at step 2, code G\nCodex: FAILED at step 2, code G\n"
    )


def test_ctrl_c_waits_until_the_agents_are_ended(script, home, monkeypatch, tmp_path):
    """The part that talks to them is told as well. Ending it at once would leave them running."""
    waited = iter([KeyboardInterrupt(), KeyboardInterrupt(), 1])

    def wait():
        came = next(waited)
        if isinstance(came, BaseException):
            raise came
        return came

    monkeypatch.setattr(script.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=b""))
    monkeypatch.setattr(script.subprocess, "Popen", lambda *a, **k: SimpleNamespace(wait=wait))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", "uv", "--folder", str(tmp_path)])
    assert script.main() == 1
    assert next(waited, "all") == "all"
