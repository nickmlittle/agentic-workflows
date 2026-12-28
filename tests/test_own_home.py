"""The guard that keeps tests out of the owner's real ae folders, tried on small tests of its own.

Each runs in a pytest of its own, where the "real" home is a throwaway one.
"""

import os
import subprocess
import sys
from pathlib import Path

import patience
import pytest

# It keeps an owner's laptop safe from the tests, so it's left to when these files change.
pytestmark = pytest.mark.slow

START = """
import os, shutil, threading, time
from pathlib import Path

import own_home
from ae import agents, settings

own_home.WAITS = 0.3
REAL = Path({real!r})


def in_a_thread(work):
    threading.Thread(target=work, daemon=True).start()
"""


@pytest.fixture
def owner_home(tmp_path):
    """With a lead in it, which has to stay as it is."""
    real = tmp_path / "owner"
    for path in (real / ".local/share/ae/agents/harbor-shop-lead.json", real / ".config/ae/config.json"):
        path.parent.mkdir(parents=True)
        path.write_text("the owner's", encoding="utf-8")
    return real


@pytest.fixture
def run(tmp_path, owner_home):
    """Runs these tests. Afterwards the owner's folders have to be as they were."""

    def files():
        folders = (owner_home / ".local/share/ae", owner_home / ".config/ae")
        return {path: path.is_file() and path.read_bytes()
                for folder in folders for path in folder.rglob("*")}

    def run(tests, **env):
        file = tmp_path / "test_small.py"
        file.write_text(START.format(real=str(owner_home)) + tests, encoding="utf-8")
        before = files()
        done = subprocess.run(
            # In a folder of its own, or it would first clear out what earlier runs left in pytest's.
            [sys.executable, "-m", "pytest", "-p", "own_home", "-p", "no:cacheprovider", "-q",
             f"--basetemp={tmp_path / 'small'}", str(file)],
            cwd=tmp_path, capture_output=True, encoding="utf-8", errors="replace", timeout=60,
            env={**os.environ, "HOME": str(owner_home), "USERPROFILE": str(owner_home),
                 "PYTHONPATH": str(Path(__file__).parent), "PYTHONUTF8": "1", **env},
        )
        assert files() == before
        done.said = " ".join((done.stdout + done.stderr).split())
        return done

    return run


def test_all_tests_have_the_guard(request):
    assert {"nobodys_home", "own_threads"} <= set(request.fixturenames)


@pytest.mark.parametrize("use", [
    "(REAL / '.config/ae/config.json').read_text()",
    "(REAL / '.config/ae/config.json').write_text('mine')",
    "(REAL / '.local/share/ae/agents/harbor-shop-lead.json').unlink()",
    "(REAL / '.local/share/ae/new').mkdir()",
    "os.listdir(REAL / '.local/share/ae')",
    "os.replace(__file__, REAL / '.local/share/ae/agents/harbor-shop-lead.json')",
    "os.chdir(REAL); open('.config/ae/config.json')",
    "shutil.rmtree(REAL / '.local')",
    "os.rename(REAL / '.config', REAL / 'moved')",
])
def test_one_that_would_use_the_real_folders_fails_and_is_named(run, use):
    done = run(f"def test_a_stray():\n    {use}\n\ndef test_a_good_one():\n    pass\n")

    assert done.returncode == 1, done.said
    assert "test_small.py::test_a_stray would have used" in done.said
    assert "outside its own home" in done.said
    assert "2 passed" not in done.said and "test_a_good_one would" not in done.said


def test_reading_them_while_the_test_file_is_loaded_fails_too(run):
    done = run("settings.load_settings()\n\ndef test_a_good_one():\n    pass\n")

    assert done.returncode != 0, done.said
    assert "Something outside a test would have used" in done.said


def test_folders_that_the_owner_chose_themselves_are_real_too(run, tmp_path):
    chosen = tmp_path / "chosen"
    chosen.mkdir()

    done = run(f"def test_a_stray():\n    (Path({str(chosen)!r}) / 'new').mkdir()\n", AE_DATA_DIR=str(chosen))

    assert done.returncode == 1, done.said
    assert "test_a_stray would have used" in done.said and list(chosen.iterdir()) == []


def test_it_fails_too_if_the_error_was_swallowed_in_a_thread(run):
    done = run("""
def test_a_stray():
    def work():
        try:
            (REAL / '.config/ae/config.json').read_text()
        except BaseException:
            pass
    in_a_thread(work)
""")

    assert done.returncode == 1, done.said
    assert "test_a_stray would have used" in done.said


@pytest.mark.timing
def test_a_test_waits_for_its_threads_with_its_own_settings_still_there(run, tmp_path):
    """As when the panel goes to an agent: the test has seen enough before its record is saved."""
    done = run("""
own_home.WAITS = 10


def test_that_ends_early(tmp_path, monkeypatch):
    monkeypatch.setenv("AE_DATA_DIR", str(tmp_path / "data"))
    def work():
        time.sleep(0.1)
        agents.folder().mkdir(parents=True)
        Path(%r).write_text(str(agents.folder()))
    in_a_thread(work)
""" % str(tmp_path / "where.txt"))

    assert done.returncode == 0, done.said
    assert "test_that_ends_early0" in (tmp_path / "where.txt").read_text()


def test_a_thread_that_outlives_its_test_fails_it_and_never_gets_to_the_real_folders(run):
    done = run("""
go_on, tried = threading.Event(), threading.Event()


def test_that_leaves_one_behind():
    def still_at_work():
        go_on.wait(60)
        try:
            settings.save_settings(settings.Settings())
        finally:
            tried.set()
    in_a_thread(still_at_work)


def test_the_next():
    go_on.set()
    assert patience.comes(tried)
""")

    assert done.returncode == 1, done.said
    assert "test_that_leaves_one_behind ended with a thread still at work" in done.said
    assert "in still_at_work" in done.said  # where it is
    # It's caught during the next test, but isn't that one's.
    assert "test_that_leaves_one_behind would have used" in done.said
    assert "test_the_next would" not in done.said


def test_a_test_that_stops_the_clock_is_not_waited_for_for_ever(run):
    done = run("""
def test_that_leaves_one_behind(monkeypatch):
    in_a_thread(threading.Event().wait)
    monkeypatch.setattr(time, "monotonic", lambda: 100.0)
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
""")

    assert done.returncode == 1, done.said
    assert "test_that_leaves_one_behind ended with a thread still at work" in done.said


def test_between_tests_ae_does_not_find_the_owners_folders(run):
    done = run("""
def test_without_a_home():
    assert REAL not in settings.config_dir().parents
    assert REAL not in settings.data_dir().parents
    assert REAL != Path.home()
""", AE_CONFIG_DIR="", AE_DATA_DIR="")

    assert done.returncode == 0, done.said
