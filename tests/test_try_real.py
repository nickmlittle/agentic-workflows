"""`scripts/try_real.py` can merge into the real main, and runs beside the ae that the owner uses."""

import importlib.util
import os
import signal
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from ae import owner, sessions, settings, worktrees
from ae.commands import app
from ae.errors import AeError
from ae.rules import worker
from ae.service import checks, desk, merging, work
from ae.service.store import Store
from ae.sessions import program

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "try_real.py"
AT_GITHUB = "https://github.com/someone/agentic-workflows.git"
MINE, PRIVATE = "1+robin@users.noreply.github.com", "@".join(("robin", "shop.example"))


@pytest.fixture
def script(monkeypatch):
    """What it changes in ae is put back after the test."""
    spec = importlib.util.spec_from_file_location("try_real", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for where, name in ((worker, "REMEMBERS"), (desk, "_setup_of")):
        monkeypatch.setattr(where, name, getattr(where, name))
    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR", "VIRTUAL_ENV", "PATH"):
        monkeypatch.setenv(name, os.environ.get(name, ""))
    monkeypatch.delenv("AE_CONFIG_DIR")
    monkeypatch.delenv("AE_DATA_DIR")
    # It looks at the whole laptop, where other tests may be trying just that.
    monkeypatch.setattr(program, "end_leftovers", lambda: None)
    return module


@pytest.fixture
def checkout(script, home, repo, origin, git, monkeypatch):
    """The owner's own copy, where commits have a no-reply address. Anywhere else they'd have a private one."""
    for name in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        monkeypatch.delenv(name)
    git("config", "--global", "user.name", "Robin Private", cwd=home)
    git("config", "--global", "user.email", PRIVATE, cwd=home)
    git("config", "--global", f"url.{origin.as_posix()}.insteadOf", AT_GITHUB, cwd=home)
    git("config", "user.name", "robin", cwd=repo)
    git("config", "user.email", MINE, cwd=repo)
    git("config", "remote.origin.url", AT_GITHUB, cwd=repo)
    monkeypatch.setattr(script, "REPO", repo)
    monkeypatch.setattr(sessions.SessionTool, "find", lambda self: Path("tool"))
    monkeypatch.setattr(merging, "_repo_of", lambda main: AT_GITHUB)
    return repo


def begins(script, home):
    yours = script.whats_yours()
    own = script.its_folder(home / "ae-real", yours)
    script.apart(own, yours)
    script.make(own)
    script.set_up(own)
    return own


def all_in(folder):
    return {str(path.relative_to(folder)): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


# Who may start it, and where.


def test_an_agent_cannot_start_it(script, home, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["try_real.py"])
    monkeypatch.setattr(owner, "is_here", lambda *streams: not os.environ.get("AE_AGENT"))
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    assert script.main() == 1
    assert "Only the owner" in capsys.readouterr().out and not (home / "ae-real").exists()


@pytest.mark.git
def test_a_folder_that_it_did_not_make_is_never_used(script, checkout, home):
    theirs = home / "ae-real"
    theirs.mkdir()
    with pytest.raises(AeError, match="didn't make it"):
        script.its_folder(theirs, script.whats_yours())
    (theirs / "letters.txt").write_text("Dear Robin")
    with pytest.raises(AeError, match="didn't make it"):
        script.its_folder(theirs, script.whats_yours())
    assert all_in(theirs) == {"letters.txt": b"Dear Robin"}


@pytest.mark.git
@pytest.mark.parametrize("place", [
    ".", "..", ".config/ae", ".config/ae/real", ".config", ".local/share/ae/x", "Projects", "Projects/new", "Projects/shop/new",
])
def test_it_is_never_in_or_around_what_is_the_owners(script, checkout, home, place):
    with pytest.raises(AeError, match="which is yours"):
        script.its_folder(home / place, script.whats_yours())


@pytest.mark.git
def test_a_link_to_what_is_the_owners_is_no_way_in(script, checkout, home):
    try:
        (home / "ae-real").symlink_to(home / "Projects", target_is_directory=True)
    except OSError:
        pytest.skip("Windows didn't let it make a link")
    with pytest.raises(AeError, match="which is yours"):
        script.its_folder(home / "ae-real", script.whats_yours())


# The whole of it, in its own order.


@pytest.fixture
def started(script, checkout, home, monkeypatch):
    """Start it as the owner does. `does` has what happens at each step that a test can't really do."""
    settings.save_settings(settings.Settings(tool="codex", projects_folder=str(home / "Projects")))
    settings.save_project("shop", settings.ProjectSettings(check_command="npm test"))
    does, steps = {}, []

    def step(name):
        def run(*given):
            steps.append((name, settings.config_dir(), settings.data_dir(), (home / "ae-real").exists()))
            does.get(name, lambda: None)()
        return run

    monkeypatch.setattr(owner, "is_here", lambda *streams: not os.environ.get("AE_AGENT"))
    monkeypatch.delenv("AE_AGENT", raising=False)
    # Only for the script: on Windows, Python wouldn't find git if it took it for a Mac.
    monkeypatch.setattr(script, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(sys, "argv", ["try_real.py"])
    monkeypatch.setattr("builtins.input", step("enter"))
    monkeypatch.setattr(script, "try_the_checks", step("checks"))
    monkeypatch.setattr(script, "run", step("run"))
    return lambda **more: (does.update(more), steps.clear(), script.main(), list(steps))[2:]


def leaves(home):
    return {name: all_in(home / name) for name in (".config", "Projects")}


@pytest.mark.git
def test_until_enter_nothing_is_made_or_started(started, home, capsys):
    before = leaves(home)

    def leave():
        assert "This is real" in capsys.readouterr().out  # it was said by then
        raise KeyboardInterrupt

    code, steps = started(enter=leave)
    assert code == 1 and [name for name, *_ in steps] == ["enter"]
    assert leaves(home) == before and not (home / "ae-real").exists() and not (home / ".local").exists()


@pytest.mark.git
def test_after_enter_it_only_uses_its_own_places(started, home):
    before, own = leaves(home), home / "ae-real"
    code, steps = started()
    assert code == 0 and leaves(home) == before and not (home / ".local").exists()
    assert steps == [(name, own / "settings", own / "data", name != "enter") for name in ("enter", "checks", "run")]


@pytest.mark.git
def test_a_second_start_meanwhile_leaves_the_first_alone(script, started, home, capsys):
    script.make(home / "ae-real")
    with app.files.lock(home / "ae-real" / "lock", 1):
        code, steps = started()
    assert code == 1 and [name for name, *_ in steps] == ["enter"]
    assert "being started already" in capsys.readouterr().out and not (home / "ae-real" / "projects").exists()


@pytest.mark.git
def test_the_owners_usual_ae_folders_count_whatever_is_set(script, checkout, home, monkeypatch):
    monkeypatch.setenv("AE_CONFIG_DIR", str(home / "elsewhere"))
    monkeypatch.setenv("AE_DATA_DIR", str(home / "elsewhere"))
    shut = script.whats_yours()["ae"]
    assert {(home / name).resolve() for name in ("elsewhere", ".config/ae", ".local/share/ae")} == set(shut)


# What it makes.


@pytest.mark.git
def test_everything_is_in_its_own_folder(script, checkout, home):
    settings.save_settings(settings.Settings(tool="codex", projects_folder=str(home / "Projects")))
    settings.save_project("shop", settings.ProjectSettings(check_command="npm test"))
    real, code = home / ".config" / "ae", home / "Projects"
    before = all_in(real), all_in(code)

    own = begins(script, home)

    assert (all_in(real), all_in(code)) == before
    assert not (home / ".local" / "share" / "ae").exists()
    assert settings.config_dir() == own / "settings" and settings.data_dir() == own / "data"
    assert settings.load_settings().tool == "claude" and settings.load_settings().projects_path == own / "projects"
    assert worktrees.main_checkouts() == [own / "projects" / script.NAME]
    kept = settings.load_project(script.NAME)
    assert kept.check_command == script.CHECKS and kept.tickets == "files" and not kept.local_main


@pytest.mark.git
def test_its_commits_never_have_the_laptops_usual_address(script, checkout, home, git):
    clone = begins(script, home) / "projects" / script.NAME
    git("commit", "--allow-empty", "-m", "Try", cwd=clone)
    assert git("log", "-1", "--format=%an %ae %cn %ce", cwd=clone).strip() == f"robin {MINE} robin {MINE}"


@pytest.mark.git
def test_without_a_no_reply_address_it_does_not_begin(script, checkout, home, git):
    git("config", "--unset", "user.email", cwd=checkout)
    with pytest.raises(AeError, match="no-reply") as refused:
        begins(script, home)
    assert PRIVATE not in str(refused.value)
    assert not (home / "ae-real" / "projects").exists()


@pytest.mark.git
@pytest.mark.parametrize("name", ["GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"])
def test_an_address_from_the_environment_counts_too(script, checkout, home, monkeypatch, name):
    begins(script, home)
    monkeypatch.setenv(name, PRIVATE)
    with pytest.raises(AeError, match="no-reply"):
        script.set_up(home / "ae-real")


@pytest.mark.git
def test_the_same_command_goes_on_with_what_is_there(script, checkout, home, git, monkeypatch):
    own = begins(script, home)
    clone = own / "projects" / script.NAME
    git("branch", "1-the-gate", cwd=clone)
    chosen = settings.Settings(tool="codex", projects_folder=str(own / "projects"))
    settings.save_settings(chosen)
    settings.project_notes_path(script.NAME).write_text("Changed")
    git("commit", "--allow-empty", "-m", "Later", cwd=checkout)
    git("push", "origin", "main", cwd=checkout)

    for name in ("AE_CONFIG_DIR", "AE_DATA_DIR"):  # as the next start finds it
        monkeypatch.delenv(name)
    assert begins(script, home) == own

    assert "1-the-gate" in git("branch", cwd=clone) and settings.load_settings() == chosen
    assert settings.project_notes_path(script.NAME).read_text() == "Changed"
    assert git("log", "-1", "--format=%s", cwd=clone).strip() == "Later"  # what the lead reads is up to date


@pytest.mark.git
def test_half_a_copy_is_made_again(script, checkout, home):
    own = home / "ae-real"
    (own / "cloning" / ".git").mkdir(parents=True)
    (own / script.MADE).write_text("")
    begins(script, home)
    assert (own / "projects" / script.NAME / "readme.txt").exists() and not (own / "cloning").exists()


# What's different in this ae.


@pytest.mark.git
def test_the_owners_real_ae_is_shut_for_agents(script, checkout, home, monkeypatch):
    monkeypatch.setenv("VIRTUAL_ENV", str(home / "venv"))
    monkeypatch.setenv("PATH", os.pathsep.join([str(home / "venv" / "bin"), os.environ["PATH"]]))
    clone = begins(script, home) / "projects" / script.NAME
    shut = checks._profile(clone, home / "cache", home / "temporary", False).split("(deny file-read* file-write* ")[1].split("\n")[0]
    for place in (home / ".config" / "ae", home / ".local" / "share" / "ae", home / "ae-real" / "data"):
        assert f"(subpath {checks._quoted(place.resolve())})" in shut
    assert str(home / "venv") not in os.environ["PATH"] and "VIRTUAL_ENV" not in os.environ
    assert desk._setup_of(clone) == script.SETUP and desk._setup_of(checkout) == ""


@pytest.mark.git
def test_what_it_proposes_goes_to_github_with_the_right_commands(script, checkout, home):
    begins(script, home)
    (settings.data_dir() / "service").mkdir(parents=True)
    store = Store(settings.data_dir() / "service" / "ae.db")
    try:
        store.know([script.NAME])
        state = store.state()
        lead = desk.Desk(store, state["projects"][0], state["conversations"][0]["id"])
        assert not store.switched(state["projects"][0]["id"])  # that's asked here too
        lead._offer_work({"leaves_out": "Those marked unheld."})
        store.answer(next(one["id"] for one in store.state()["decisions"] if one["kind"] == "switch"), ["yes"])
        agreed = lead._agreed({"what": "A button", "right": ["It copies"]}, {})
    finally:
        store.close()
    assert (agreed["lands"], agreed["into"], agreed["network"]) == ("github", "main", False)
    assert (agreed["setup"], agreed["checks"]) == (script.SETUP, script.CHECKS)


def test_it_says_what_is_real_before_anything_starts(script, home):
    said = " ".join(script.what_it_is(home / "ae-real").split())
    for words in ("This is real", "your allowance", "real main on GitHub", "aren't changed", "Codex reviews",
                  "Ctrl-C to stop", f"rm -rf {script.shlex.quote(str(home / 'ae-real'))}"):
        assert words in said


# Whether the checks pass.


@pytest.fixture
def ran(monkeypatch):
    """What was run, with what each says. The real sandbox can't be tried inside another one."""
    asked, says = [], {}

    def run(command, folder, cache, network=False):
        assert folder.is_dir()
        asked.append((command, network))
        return says.get(command, checks.Ran(0, "SKIPPED [41] tests/conftest.py:66: a Mac's sandbox doesn't let it\n"
                                            "SKIPPED [3] tests/x.py:1: only on Windows\n====== 5434 passed, 44 skipped in 170.32s (0:02:50) ======", 9.0, ""))

    monkeypatch.setattr(checks, "run", run)
    return asked, says


@pytest.mark.git
def test_the_checks_are_tried_once(script, checkout, home, ran, capsys):
    own = begins(script, home)
    for _ in range(2):
        script.try_the_checks(own)
        said = capsys.readouterr().out
        assert "5434 passed" in said and "41 more can't run in the sandbox" in said
    assert ran[0] == [(script.SETUP, True), (script.CHECKS, False)]
    assert not (own / "trying-the-checks").exists()


@pytest.mark.git
def test_if_they_fail_nothing_starts_and_the_next_time_they_are_tried_again(script, checkout, home, ran):
    own = begins(script, home)
    ran[1][script.CHECKS] = checks.Ran(1, "1 failed", 9.0, "It ended with 1.")
    for _ in range(2):
        with pytest.raises(AeError, match="1 failed"):
            script.try_the_checks(own)
        assert not (own / "trying-the-checks").exists()
    assert len(ran[0]) == 4


# Stopping.


@pytest.mark.git
@pytest.mark.unheld
def test_ctrl_c_while_the_checks_run_ends_them_and_leaves_nothing(script, checkout, home, monkeypatch):
    own = begins(script, home)
    writes = "import itertools\nfor one in itertools.count():\n open(f'{one}.txt', 'w').close()\n if not one: print('on', flush=True)"

    def run(command, folder, cache, network=False):
        going, ended = threading.Event(), []
        program.Program([sys.executable, "-c", writes], folder, "checks", lambda line: going.set(), ended.append, spoken_to=False)
        assert going.wait(20)
        raise KeyboardInterrupt

    monkeypatch.setattr(checks, "run", run)
    with pytest.raises(KeyboardInterrupt):
        script.try_the_checks(own)
    assert not (own / "trying-the-checks").exists() and not (own / script.CHECKED).exists()


@pytest.mark.git
def test_ctrl_c_stops_it(script, checkout, home, capsys):
    begins(script, home)
    shown = []

    def show(url):
        shown.append(url)
        signal.raise_signal(signal.SIGINT)

    script.run(show, 0)
    assert "#code=" in shown[0] and "Stopping" in capsys.readouterr().out
    assert not app._address_file().exists()


def test_how_long_everything_took_comes_from_its_own_records(script, checkout, home, monkeypatch, capsys):
    monkeypatch.setattr(script, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)
    monkeypatch.setattr(sys, "argv", ["try_real.py", "--times", str(home / "times.csv")])
    own = home / "ae-real"
    own.mkdir()
    (own / script.MADE).touch()
    store = Store(own / "data" / "service" / "ae.db")
    store.over(store.begins("push"), "finished")
    store.close()
    assert script.main() == 0 and "1 row:" in capsys.readouterr().out
    assert "push" in (home / "times.csv").read_text(encoding="utf-8")


def test_the_script_can_be_read_about_without_starting_it(home):
    done = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert done.returncode == 0 and "real main" in done.stdout
