"""Every test gets its own home, settings and data folder, never the owner's."""

import inspect
import os
import subprocess
import sys
import types

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

# Before `ae` is imported: on GitHub, Typer would colour what the tests read.
os.environ["TERM"] = "dumb"

from standins import StandInGh, StandInTerminal, StandInTool
from typer.testing import CliRunner

from ae import owner, process, terminals, tools
from ae.cli import app

pytest.register_assert_rewrite("contracts")

GIT_IDENTITY = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@users.noreply.github.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@users.noreply.github.com",
    "GIT_CONFIG_NOSYSTEM": "1",
}


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR", "AE_REPO", "AE_AGENT", "AE_RUN"):
        monkeypatch.delenv(name, raising=False)
    for name, value in GIT_IDENTITY.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / "gitconfig"))
    return home


@pytest.fixture
def nameless(monkeypatch):
    """git has no name and email. What it's told goes in the test's own settings file."""
    for name in (*GIT_IDENTITY, "EMAIL"):
        if name != "GIT_CONFIG_NOSYSTEM":
            monkeypatch.delenv(name, raising=False)


@pytest.fixture
def ae():
    """Run `ae` as someone would, without a terminal attached."""

    # The version that runs on Python 3.9 has to be told to keep errors separate.
    asks = "mix_stderr" in inspect.signature(CliRunner).parameters
    runner = CliRunner(mix_stderr=False) if asks else CliRunner()

    def run(*args, **kwargs):
        return runner.invoke(app, list(args), **kwargs)

    return run


@pytest.fixture
def owner_types(monkeypatch):
    """The owner at a terminal, and the keys they press, all at once."""
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)
    with create_pipe_input() as keyboard:
        with create_app_session(input=keyboard, output=DummyOutput()):
            # Ctrl-C at the end, so a test that expects too few questions stops.
            yield lambda *keys: keyboard.send_text("".join(keys) + "\x03")


@pytest.fixture
def only_standins(monkeypatch, standin_tool, standin_terminal):
    """A laptop where the stand-ins are the only AI tool and terminal `ae` supports."""
    monkeypatch.setattr(tools, "NAMES", ("standin",))
    monkeypatch.setattr(terminals, "NAMES", ("standin",))


@pytest.fixture
def git():
    def run(*args, cwd):
        done = subprocess.run(
            ["git", *args], cwd=cwd, check=True, capture_output=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def repo(home, git):
    """A real repo called `shop` in the projects folder, with one commit."""
    path = home / "Projects" / "shop"
    path.mkdir(parents=True)
    git("init", "-b", "main", cwd=path)
    (path / "readme.txt").write_text("hello\n", encoding="utf-8")
    git("add", ".", cwd=path)
    git("commit", "-m", "First", cwd=path)
    return path


def _use(monkeypatch, kind, module):
    built = types.ModuleType(f"{kind.__name__}.{module.name}")
    built.MODULE = lambda: module
    monkeypatch.setitem(sys.modules, built.__name__, built)
    monkeypatch.setattr(kind, "NAMES", (*kind.NAMES, module.name))
    return module


@pytest.fixture
def standin_tool(monkeypatch):
    """An AI tool called "standin" that `ae.tools.get` finds, with the ae-lead skill."""
    tool = _use(monkeypatch, tools, StandInTool())
    tool.set_up()
    return tool


@pytest.fixture
def standin_terminal(monkeypatch):
    """A terminal called "standin" that `ae.terminals.get` finds."""
    return _use(monkeypatch, terminals, StandInTerminal())


@pytest.fixture
def gh(monkeypatch):
    """Answers every `gh` call made through `ae.process.run`; other programs are real."""
    stand_in, really_run = StandInGh(), process._execute

    def execute(args, cwd, text, *rest):
        if args[0] == "gh":
            return stand_in.run(args[1:], text)
        return really_run(args, cwd, text, *rest)

    monkeypatch.setattr(process, "_execute", execute)
    return stand_in
