"""Every test gets its own home, settings and data folder, never the owner's."""

import functools
import os
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

# Before `ae` is imported: on GitHub, Typer would colour what the tests read.
os.environ["TERM"] = "dumb"

from own_home import nobodys_home, own_threads  # noqa: F401
from standin_tailscale import stood_in  # noqa: F401
from standins import StandInGh, StandInTerminal, StandInTool
from typer.testing import CliRunner

from ae import owner, process, terminals, tools
from ae.cli import app
from ae.rules import workflow

pytest.register_assert_rewrite("contracts", "session_contract")

GIT_IDENTITY = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@users.noreply.github.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@users.noreply.github.com",
    "GIT_CONFIG_NOSYSTEM": "1",
}
# Or git tidies up in the background after a commit. That's one more program to start, and its
# files come and go while a repo is copied.
NO_TIDYING = {
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "maintenance.auto",
    "GIT_CONFIG_VALUE_0": "false",
}


OLD = re.compile(r"^pytestmark = \[?\s*pytest\.mark\.old\b", re.M)


def pytest_ignore_collect(collection_path, config):
    """Without the terminal ae's tests, don't load them either: that takes seconds on GitHub."""
    if "not old" in config.getoption("markexpr") and collection_path.suffix == ".py":
        return bool(OLD.search(collection_path.read_text(encoding="utf-8"))) or None


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_auto_num_workers(config):
    """Only the run of every test takes as many at once as `--maxprocesses` lets it. Several agents may run the
    set, or a few files, on one laptop at the same time."""
    everything = Path(__file__).parent
    if any((config.invocation_params.dir / arg).resolve() == everything for arg in config.args):
        return None  # as many as there are processors
    return min(8, os.cpu_count() or 1)


@functools.lru_cache(maxsize=None)
def is_held():
    """Whether these tests run in a Mac's sandbox, as when ae checks a change to itself."""
    if sys.platform != "darwin":
        return False
    try:
        return bool(subprocess.run(["/bin/ps", "-p", "1"], capture_output=True).returncode)
    except PermissionError:
        return True


def pytest_runtest_setup(item):
    if item.get_closest_marker("unheld") and is_held():
        pytest.skip("a Mac's sandbox doesn't let it look at other programs, or have a sandbox of its own")


@pytest.fixture
def home_folder(tmp_path):
    return tmp_path / "home"


@pytest.fixture(autouse=True)
def home(home_folder, monkeypatch):
    home = home_folder
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR", "AE_REPO", "AE_AGENT", "AE_RUN"):
        monkeypatch.delenv(name, raising=False)
    for name, value in {**GIT_IDENTITY, **NO_TIDYING}.items():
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
    runner = CliRunner()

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


@pytest.fixture(scope="session")
def made_once(tmp_path_factory):
    """A folder that's filled the first time it's asked for. Starting git is slow on Windows, so
    tests copy a repo from there instead of making it."""
    made = {}

    def get(name, fill=None):
        if name not in made:
            folder = tmp_path_factory.mktemp(name)
            fill(folder)
            made[name] = folder
        return made[name]

    return get


@pytest.fixture
def repo(home, git, made_once):
    """A real repo called `shop` in the projects folder, with one commit."""

    def fill(folder):
        git("init", "-b", "main", cwd=folder)
        (folder / "readme.txt").write_text("hello\n", encoding="utf-8")
        git("add", ".", cwd=folder)
        git("commit", "-m", "First", cwd=folder)

    path = home / "Projects" / "shop"
    shutil.copytree(made_once("repo", fill), path)
    return path


@pytest.fixture
def origin(home, repo, git, made_once):
    """What `repo` was pushed to. It stands in for GitHub."""

    def fill(folder):
        bare, pushed = folder / "origin.git", folder / "repo"
        shutil.copytree(made_once("repo"), pushed)  # not `repo`, which a test may have changed
        git("init", "--bare", "-b", "main", str(bare), cwd=folder)
        git("config", "receive.autogc", "false", cwd=bare)  # NO_TIDYING isn't passed on to it
        git("remote", "add", "origin", str(bare), cwd=pushed)
        git("push", "-u", "origin", "main", cwd=pushed)

    made, path = made_once("pushed", fill), home / "origin.git"
    shutil.copytree(made / "origin.git", path)
    # What the push changed in the repo.
    ours, pushed = repo / ".git", made / "repo" / ".git"
    shutil.copy(pushed / "config", ours / "config")
    for place in ("refs/remotes", "logs/refs/remotes"):
        shutil.copytree(pushed / place, ours / place)
    git("config", "remote.origin.url", str(path), cwd=repo)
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


@pytest.fixture
def tree(tmp_path, home):
    """A worktree of a repo called `shop`, on the branch task/one."""
    main, tree = tmp_path / "shop", tmp_path / "shop-1"

    def git(*words, at=main):
        return subprocess.run(["git", *words], cwd=at, check=True, capture_output=True, text=True).stdout.strip()

    main.mkdir()
    git("init", "-qb", "main")
    git("commit", "-qm", "First", "--allow-empty")
    git("branch", "packed")
    git("pack-refs", "--all")
    git("branch", "loose")
    git("worktree", "add", "-q", str(tree), "-b", "task/one")
    return tree


@pytest.fixture
def asks_first(monkeypatch):
    """Has ae ask before every merge, as it does where something isn't quite fine. For tests of what happens to that
    question and after it. Work that's surely fine merges by itself: that's in `test_merges_by_itself`. A test that's
    about that too calls `asks_first.clear()`."""
    on, really = [True], workflow._why_ask
    monkeypatch.setattr(workflow, "_why_ask", lambda work: "A test has the owner asked." if on else really(work))
    return on
