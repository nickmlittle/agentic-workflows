"""What `scripts/try_sessions.py` prints is passed on, so it can't say whose laptop it was."""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from ae import sessions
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
    assert said.startswith("Can't open ~")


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
])
def test_names_no_folder_server_or_laptop(script, home, monkeypatch, said):
    for name, value in (("USERNAME", "robin"), ("USERDOMAIN", "SHOP"), ("COMPUTERNAME", "ROBIN-LAPTOP")):
        monkeypatch.setenv(name, value)
    # Written apart above, or the privacy check would find them there.
    said = said.replace("{Users}", "Users").replace("{at}", "@")
    printed = script.plain(said, r"D:\shop.example\ae" if "\\" in said else "D:/shop.example/ae").lower()
    assert not [word for word in ("robin", "shop", "secret") if word in printed], printed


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


def test_a_uv_that_may_not_run_is_said_plainly(script, home, monkeypatch, tmp_path, capfd):
    gone = tmp_path / "shop" / "uv"
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", str(gone), "--folder", str(tmp_path)])
    assert script.main() == 1
    printed = "".join(capfd.readouterr())
    assert printed.splitlines()[-1].startswith("FAIL  ") and str(tmp_path) not in printed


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
    assert ("FAIL" in capfd.readouterr().out) == (not only)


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
    assert "Claude Code: not tried. It isn't signed in" in printed
    assert "Codex: not tried. It isn't installed" in printed
    assert printed.endswith("There was nothing to try.\n")
    assert "passed" not in printed and "Everything worked" not in printed


def test_one_that_passed_does_not_speak_for_the_other(script, one_there, monkeypatch, capfd):
    monkeypatch.setattr(script.Try, "steps", lambda self, folder: self.say(True, "answers"))
    script.main()
    printed = capfd.readouterr().out
    assert "Claude Code: passed\nCodex: not tried. It isn't installed" in printed
    assert printed.endswith("Only a part was tried.\n")


def test_a_sign_in_that_ran_out_is_not_tried_and_a_failure_is_failed(script, one_there, monkeypatch, capfd):
    def steps(self, folder):
        self.session = self.tool.start(sessions.Start("a", folder, (folder,)))
        self.listen()
        self.turn(self.model)

    monkeypatch.setattr(script.Try, "steps", steps)
    for told, line in (("signed out", "Claude Code: not tried."), ("fail", "Claude Code: FAILED")):
        monkeypatch.setattr("sys.argv", ["try_sessions.py", "--here", "--model", told])
        assert script.main() == (1 if told == "fail" else 0)
        assert line in capfd.readouterr().out


def test_leaves_nothing_in_the_folder_it_was_given(script, home, monkeypatch, tmp_path):
    folder = tmp_path / "ae"
    folder.mkdir()
    monkeypatch.setattr(script.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=b""))
    monkeypatch.setattr("sys.argv", ["try_sessions.py", "--uv", "uv", "--folder", str(folder)])
    assert script.main() == 0
    assert not list(folder.iterdir())
