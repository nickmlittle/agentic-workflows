"""The install scripts, with a stand-in for uv. GitHub also runs them for real."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ae import files, settings

pytestmark = pytest.mark.skipif(sys.platform == "linux", reason="It installs on a Mac or Windows")

WINDOWS = sys.platform == "win32"
REPO = Path(__file__).resolve().parents[1]
FLAGS = {"--folder": "-Folder", "--uv": "-Uv", "--python": "-Python", "--yes": "-Yes"}

UV = """
import json, os, sys
from pathlib import Path

here = Path(__file__).parent
args = sys.argv[1:]
names = ("UV_TOOL_DIR", "UV_TOOL_BIN_DIR", "UV_CACHE_DIR", "UV_PYTHON_INSTALL_DIR",
         "UV_PYTHON_DOWNLOADS")
with (here / "calls.txt").open("a") as calls:
    calls.write(json.dumps([args, {n: os.environ.get(n) for n in names}]) + "\\n")
if (here / "refuses").exists():
    sys.exit(126)
if args[:2] == ["python", "find"] and (here / "no-python").exists():
    sys.exit(2)
installed = here / "installed"
if args[:2] == ["tool", "list"] and installed.exists():
    print("agentic-workflows v0.1.0")
if args[:1] == ["run"]:
    import subprocess
    sys.exit(subprocess.call([sys.executable, *args[args.index("python") + 1:]]))
if args[:2] == ["tool", "install"]:
    installed.touch()
    if (here / "opens.py").exists():
        import subprocess
        (here / "opened.txt").write_text(str(subprocess.call([sys.executable, here / "opens.py"])))
    folder = Path(os.environ["UV_TOOL_BIN_DIR"])
    folder.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        (folder / "ae.cmd").write_text(f'@echo %*>>"{here / "ran.txt"}"\\n@exit /b 0\\n')
    else:
        (folder / "ae").write_text(f'#!/bin/sh\\necho "$@" >>"{here / "ran.txt"}"\\nexit 0\\n')
        (folder / "ae").chmod(0o755)
"""


def program(folder, name, python="", code=0):
    """A program that runs a Python file, or only exits."""
    folder.mkdir(parents=True, exist_ok=True)
    if WINDOWS:
        path = folder / f"{name}.cmd"
        does = f'@"{sys.executable}" "{python}" %*' if python else f"@exit /b {code}"
        path.write_text(f"{does}\n")
    else:
        path = folder / name
        does = f'exec "{sys.executable}" "{python}" "$@"' if python else f"exit {code}"
        path.write_text(f"#!/bin/sh\n{does}\n")
        path.chmod(0o755)
    return path


class Laptop:
    def __init__(self, home, root):
        self.home, self.root = home, root
        self.path = []
        self.env = {}
        script = root / "uv parts" / "uv.py"
        script.parent.mkdir()
        script.write_text(UV)
        self.parts = script.parent
        self.uv = program(root / "uv here", "uv", script)

    def install(self, *options):
        if WINDOWS:
            return self.powershell(REPO / "install.ps1", *(FLAGS.get(o, o) for o in options))
        return self.run("/bin/bash", REPO / "install.sh", *options)

    def powershell(self, script, *options):
        start = ("powershell", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File")
        return self.run(*start, script, *options)

    def run(self, *command):
        """Run it with only the system's programs and `self.path` on the PATH."""
        system = ["/usr/bin", "/bin"]
        if WINDOWS:
            system = [str(Path(shutil.which(name)).parent) for name in ("powershell", "git")]
        env = {k: v for k, v in os.environ.items() if not k.startswith(("UV_", "XDG_", "ZDOT"))}
        # Windows takes either spelling, but not both at once.
        env = {k: v for k, v in env.items() if k.upper() != "PATH"}
        env.update(self.env, SHELL="/bin/zsh")
        env["PATH"] = os.pathsep.join([*map(str, self.path), *system])
        done = subprocess.run(
            [str(part) for part in command], cwd=self.root, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, errors="replace", timeout=60,
        )
        done.said = done.stdout + done.stderr
        return done

    def calls(self, *start):
        file = self.parts / "calls.txt"
        lines = file.read_text().splitlines() if file.exists() else []
        found = [json.loads(line) for line in lines]
        return [call for call in found if call[0][: len(start)] == list(start)]

    @property
    def memory(self):
        file = self.home / ".config" / "ae" / "install.txt"
        if not file.exists():
            return None
        lines = file.read_text(encoding="utf-8-sig").splitlines()
        return dict(line.split("=", 1) for line in lines if not line.startswith("#"))


@pytest.fixture
def laptop(home, tmp_path):
    return Laptop(home, tmp_path)


def test_installs_in_the_usual_places(laptop):
    laptop.path = [laptop.uv.parent]
    done = laptop.install()
    assert done.returncode == 0, done.said
    ((args, env),) = laptop.calls("tool", "install")
    assert args[-1] == str(REPO)
    assert env["UV_TOOL_BIN_DIR"] == str(laptop.home / ".local" / "bin")
    assert args[args.index("--no-binary-package") + 1] == "claude-agent-sdk"  # or it's 150 MB
    assert env["UV_TOOL_DIR"] is None and env["UV_CACHE_DIR"] is None
    assert env["UV_PYTHON_DOWNLOADS"] == "never"


@pytest.mark.parametrize("updating", [False, True])
def test_has_the_new_ae_take_its_old_extension_out_of_vs_code(laptop, updating):
    """Also in an update, where the update.py that runs can be from before there was anything to take out."""
    laptop.path = [laptop.uv.parent]
    if updating:
        laptop.env["AE_UPDATING"] = str(laptop.root / "next")

    done = laptop.install()

    assert done.returncode == 0, done.said
    assert "remove-vscode" in (laptop.parts / "ran.txt").read_text().split()


def test_a_folder_holds_everything_and_is_remembered(laptop):
    folder = laptop.root / "allowed tools" / "ae"
    first = laptop.install("--folder", str(folder), "--uv", str(laptop.uv))
    again = laptop.install()
    assert first.returncode == again.returncode == 0, first.said + again.said
    installs = laptop.calls("tool", "install")
    assert len(installs) == 2
    for _, env in installs:
        assert env["UV_TOOL_DIR"] == str(folder / "tools")
        assert env["UV_TOOL_BIN_DIR"] == str(folder / "bin")
        assert env["UV_CACHE_DIR"] == str(folder / "cache")
        assert env["UV_PYTHON_INSTALL_DIR"] == str(folder / "python")
    assert laptop.memory == {"folder": str(folder), "uv": str(laptop.uv), "python": ""}
    # Only the app's data goes elsewhere, and its lock is there from the start.
    assert [one.name for one in (laptop.home / ".local").rglob("*") if one.is_file()] == ["lock"]


def test_a_relative_folder_is_remembered_in_full(laptop):
    assert laptop.install("--folder", "allowed", "--uv", str(laptop.uv)).returncode == 0
    assert laptop.memory["folder"] == str(laptop.root / "allowed")


@pytest.mark.parametrize("folder", ["../{}/allowed", "./allowed/", "allowed/x/.."])
def test_knows_its_own_ae_however_the_folder_was_written(laptop, folder):
    folder = folder.format(laptop.root.name)
    first = laptop.install("--folder", folder, "--uv", str(laptop.uv))
    assert first.returncode == 0, first.said
    laptop.path = [laptop.root / "allowed" / "bin"]
    again = laptop.install()
    assert again.returncode == 0, again.said
    assert "Another ae" not in again.said


def test_uses_the_python_it_is_given(laptop):
    python = program(laptop.root / "python here", "python")
    done = laptop.install("--uv", str(laptop.uv), "--python", str(python))
    assert done.returncode == 0, done.said
    ((args, env),) = laptop.calls("tool", "install")
    assert args[args.index("--python") + 1] == str(python)
    assert env["UV_PYTHON_DOWNLOADS"] == "never"
    assert laptop.memory["python"] == str(python)


@pytest.mark.parametrize("code, reason", [(3, "older than Python 3.10"), (126, "wouldn't run")])
def test_stops_at_a_python_that_will_not_do(laptop, code, reason):
    python = program(laptop.root, "python", code=code)
    done = laptop.install("--uv", str(laptop.uv), "--python", str(python), "--yes")
    assert done.returncode == 1 and reason in done.said
    assert not laptop.calls("tool", "install") and laptop.memory is None


def test_stops_when_uv_is_refused_and_offers_no_other(laptop):
    (laptop.parts / "refuses").touch()
    laptop.path = [laptop.uv.parent]
    done = laptop.install("--yes")
    assert done.returncode == 1 and "wouldn't run" in done.said
    assert "Download" not in done.said and laptop.memory is None


def test_does_not_download_uv_without_asking(laptop):
    done = laptop.install()
    assert done.returncode == 1 and "Download it from astral.sh" in done.said
    assert not (laptop.home / ".local").exists()


def test_does_not_download_python_without_asking(laptop):
    (laptop.parts / "no-python").touch()
    done = laptop.install("--uv", str(laptop.uv))
    assert done.returncode == 1 and "Let uv download it?" in done.said
    assert not laptop.calls("tool", "install")


@pytest.mark.parametrize("already", [None, "never"])
def test_downloads_python_once_agreed_unless_the_laptop_says_never(laptop, already):
    (laptop.parts / "no-python").touch()
    if already:
        laptop.env["UV_PYTHON_DOWNLOADS"] = already
    assert laptop.install("--uv", str(laptop.uv), "--yes").returncode == 0
    ((_, env),) = laptop.calls("tool", "install")
    assert env["UV_PYTHON_DOWNLOADS"] == already


def test_shows_another_ae_and_asks_before_changing_anything(laptop):
    other = program(laptop.root / "old", "ae")
    before = other.read_text()
    laptop.path = [other.parent]
    options = ("--folder", str(laptop.root / "new"), "--uv", str(laptop.uv))
    done = laptop.install(*options)
    assert done.returncode == 1 and str(other) in done.said
    assert not (laptop.root / "new").exists() and not laptop.calls("tool", "install")
    done = laptop.install(*options, "--yes")
    assert done.returncode == 0, done.said
    assert other.read_text() == before


def test_leaves_another_ae_that_is_where_this_one_goes(laptop):
    other = program(laptop.home / ".local" / "bin", "ae")
    laptop.path = [other.parent]
    before = other.read_text()
    done = laptop.install("--uv", str(laptop.uv), "--yes")
    assert done.returncode == 1 and "another ae" in done.said
    assert other.read_text() == before and not laptop.calls("tool", "install")


def test_stops_at_a_folder_it_cannot_use(laptop):
    (laptop.root / "file").write_text("")
    done = laptop.install("--folder", str(laptop.root / "file"), "--uv", str(laptop.uv))
    assert done.returncode == 1 and "Can't write to" in done.said


@pytest.mark.skipif(not WINDOWS, reason="uv changes the PATH on Windows")
def test_asks_uv_to_change_the_path_on_windows(laptop):
    laptop.install("--uv", str(laptop.uv))
    assert laptop.calls("tool", "update-shell")


@pytest.mark.skipif(not WINDOWS, reason="a Mac's script has its own environment")
def test_leaves_an_open_powershell_window_as_it_was(laptop):
    script = laptop.root / "window.ps1"
    script.write_text(
        "$env:UV_CACHE_DIR = 'mine'\n"
        f"& '{REPO / 'install.ps1'}' -Folder '{laptop.root / 'allowed'}' -Uv '{laptop.uv}'\n"
        "Write-Host \"code=$LASTEXITCODE\"\n"
        "Get-ChildItem Env:UV_* | ForEach-Object { Write-Host \"left $($_.Name)=$($_.Value)\" }\n"
    )
    done = laptop.powershell(script)
    assert "code=0" in done.stdout, done.said
    left = [line for line in done.stdout.splitlines() if line.startswith("left ")]
    assert left == ["left UV_CACHE_DIR=mine"]


@pytest.mark.skipif(WINDOWS, reason="uv changes the PATH on Windows")
class TestShellStartupFile:
    def test_new_terminals_find_ae_and_the_line_is_added_once(self, laptop):
        folder = laptop.root / "it's $HOME"
        for _ in range(2):
            assert laptop.install("--folder", str(folder), "--uv", str(laptop.uv)).returncode == 0
        startup = laptop.home / ".zshrc"
        assert startup.read_text().count("export PATH") == 1
        found = subprocess.run(
            ["/bin/sh", "-c", f'. "{startup}"; command -v ae'], capture_output=True, text=True
        )
        assert found.stdout.strip() == str(folder / "bin" / "ae")

    def test_goes_after_a_line_that_puts_another_ae_first(self, laptop):
        other = program(laptop.home / "bin", "ae")
        startup = laptop.home / ".zshrc"
        laptop.path = [other.parent]
        line = 'export PATH="$HOME/bin:$PATH"\n'
        startup.write_text(line)
        for _ in range(2):
            laptop.install("--uv", str(laptop.uv), "--yes")
            startup.write_text(startup.read_text() + line)
        laptop.install("--uv", str(laptop.uv), "--yes")
        found = subprocess.run(
            ["/bin/sh", "-c", f'. "{startup}"; command -v ae'], capture_output=True, text=True
        )
        assert found.stdout.strip() == str(laptop.home / ".local" / "bin" / "ae")

    def test_adds_nothing_when_ae_is_already_found(self, laptop):
        laptop.path = [laptop.home / ".local" / "bin"]
        assert laptop.install("--uv", str(laptop.uv)).returncode == 0
        assert not (laptop.home / ".zshrc").exists()


# While the control panel is open


@pytest.fixture
def open_panel():
    """Runs a program that would be a panel: its note has its number, and it keeps that open."""
    running = []

    def run(data):
        (data / "panels").mkdir(parents=True)
        program = subprocess.Popen(
            [sys.executable, "-c", "import os, sys; print(os.getpid(), flush=True);"
             "note = open(os.path.join(sys.argv[1], f'{os.getpid()}.txt'), 'w');"
             "print('open', flush=True); sys.stdin.read()", str(data / "panels")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        )
        running.append(program)
        number = program.stdout.readline().strip()
        program.stdout.readline()
        return program, data / "panels" / f"{number}.txt"

    yield run
    for program in running:
        program.kill()
        program.communicate()


@pytest.fixture
def data(laptop):
    return laptop.home / ".local" / "share" / "ae"


@pytest.mark.unheld
def test_says_to_close_an_open_panel_and_changes_nothing(laptop, open_panel, data):
    program, note = open_panel(data)

    done = laptop.install("--yes", "--uv", str(laptop.uv))

    assert done.returncode == 1
    assert "ae is open in another window" in done.said and "Close ae" in done.said
    assert "Agents can stay open" in done.said
    assert laptop.calls("tool", "install") == [] and laptop.memory is None
    assert program.poll() is None and note.exists()


def test_a_note_from_a_panel_that_is_gone_is_no_problem(laptop, open_panel, data):
    program, _ = open_panel(data)
    program.kill()
    program.wait()

    done = laptop.install("--yes", "--uv", str(laptop.uv))

    assert done.returncode == 0, done.said


def test_nor_is_another_program_that_has_its_number_now(laptop, data):
    (data / "panels").mkdir(parents=True)
    note = data / "panels" / f"{os.getpid()}.txt"
    note.write_text("An open ae panel.\n")
    os.utime(note, (1_000_000_000, 1_000_000_000))

    done = laptop.install("--yes", "--uv", str(laptop.uv))

    assert done.returncode == 0, done.said


@pytest.mark.unheld
def test_looks_where_ae_was_told_to_keep_its_data(laptop, open_panel):
    open_panel(laptop.root / "my data")
    laptop.env["AE_DATA_DIR"] = str(laptop.root / "my data")

    assert laptop.install("--yes", "--uv", str(laptop.uv)).returncode == 1


# While the app runs. It holds its lock, as `Service` does.


@pytest.fixture
def running_app():
    """A program that holds the app's lock, and can be killed."""
    running = []

    def run(data):
        (data / "service").mkdir(parents=True)
        (data / "service" / "address").write_text("127.0.0.1:8137")
        holds = ("import sys; from pathlib import Path; from ae import files\n"
                 "with files.lock(Path(sys.argv[1]), 0) as held: print(held, flush=True); sys.stdin.read()")
        app = subprocess.Popen([sys.executable, "-c", holds, str(data / "service" / "lock")],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        running.append(app)
        assert app.stdout.readline().strip() == "True"
        return app

    yield run
    for app in running:
        app.kill()
        app.communicate()


@pytest.mark.parametrize("where", ["usual", "chosen"])
def test_says_to_stop_a_running_app_and_works_once_it_was_killed(laptop, running_app, data, where):
    if where == "chosen":
        data = laptop.root / "my data"
        laptop.env["AE_DATA_DIR"] = str(data)
    app = running_app(data)

    done = laptop.install("--yes", "--uv", str(laptop.uv))

    assert done.returncode == 1
    assert "ae is running. Nothing was changed." in done.said and "Ctrl-C" in done.said
    assert laptop.calls("tool", "install") == [] and laptop.memory is None and app.poll() is None
    app.kill()
    app.wait()
    assert (data / "service" / "address").exists()
    done = laptop.install("--yes", "--uv", str(laptop.uv))
    assert done.returncode == 0, done.said


@pytest.mark.parametrize("told, where", [("~", ""), ("~/", ""), ("~/my data", "my data"), ("././~/my data", "my data")])
def test_knows_the_home_folder_in_where_the_data_is_as_ae_does(laptop, running_app, monkeypatch, told, where):
    monkeypatch.setenv("AE_DATA_DIR", told)
    assert settings.data_dir() == laptop.home / where
    laptop.env["AE_DATA_DIR"] = told
    running_app(laptop.home / where)

    done = laptop.install("--yes", "--uv", str(laptop.uv))

    assert done.returncode == 1 and "ae is running. Nothing was changed." in done.said, done.said
    assert laptop.calls("tool", "install") == [] and not (laptop.root / "~").exists()


@pytest.mark.skipif(WINDOWS, reason="Windows has the home folders of others beside your own, there or not")
def test_stops_if_nobody_has_the_home_folder_that_the_data_is_in(laptop):
    laptop.env["AE_DATA_DIR"] = "~nobody-of-that-name/ae"
    done = laptop.install("--yes", "--uv", str(laptop.uv))
    assert done.returncode == 1 and "nobody here has that name" in done.said
    assert laptop.calls("tool", "install") == []


@pytest.mark.parametrize("before", ["never opened", "opened before"])
def test_the_app_cannot_be_opened_while_it_installs(laptop, data, before):
    if before == "opened before":
        (data / "service").mkdir(parents=True)
        (data / "service" / "lock").touch()
    (laptop.parts / "opens.py").write_text(
        f"import sys; sys.path.insert(0, {str(REPO / 'src')!r})\n"
        "from ae import service\n"
        "from ae.errors import AeError\n"
        "service.PATIENCE = 0\n"
        "try: service.start(None, port=0)\n"
        "except AeError as error: sys.exit(3 if 'running already' in str(error) else 4)\n")
    done = laptop.install("--yes", "--uv", str(laptop.uv))
    assert done.returncode == 0, done.said
    assert (laptop.parts / "opened.txt").read_text() == "3"
    with files.lock(data / "service" / "lock", 0) as free:
        assert free  # it can once that's done


# For an update


def test_an_update_goes_in_a_folder_of_its_own_and_changes_nothing_else(laptop, data):
    """`update.py` runs the installer that came with the new code, and holds the app's lock itself meanwhile."""
    folder, new = laptop.root / "allowed", laptop.root / "allowed" / "ae" / "new one"
    assert laptop.install("--folder", str(folder), "--uv", str(laptop.uv), "--yes").returncode == 0
    laptop.path = [folder / "bin"]
    memory = laptop.home / ".config" / "ae" / "install.txt"

    def around():
        return {one: one.read_bytes() for place in (laptop.home, folder / "bin") for one in place.rglob("*")
                if one.is_file() and one.name != "lock"}

    was = around()
    assert memory in was
    laptop.env["AE_UPDATING"] = str(new)
    with files.lock(data / "service" / "lock", 0) as mine:
        assert mine
        done = laptop.install()
    assert done.returncode == 0, done.said
    (_, env) = laptop.calls("tool", "install")[-1]
    assert (env["UV_TOOL_DIR"], env["UV_TOOL_BIN_DIR"]) == (str(new / "tools"), str(new / "bin"))
    assert env["UV_CACHE_DIR"] == str(folder / "cache")
    assert around() == was and not laptop.calls("tool", "update-shell")[1:]
