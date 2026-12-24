"""Every test gets its own home, settings and data folder, never the owner's."""

import inspect
import subprocess

import pytest
from typer.testing import CliRunner

from ae.cli import app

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
    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR", "AE_REPO"):
        monkeypatch.delenv(name, raising=False)
    for name, value in GIT_IDENTITY.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / "gitconfig"))
    return home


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
