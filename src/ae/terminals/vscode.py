"""VS Code, through ae's own extension in `ae/vscode_extension`.

The extension listens in each VS Code window and says how to reach it in a file in the
data folder. An agent's id is that window, its tab there, and its process and when that began.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import zlib
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence
from xml.sax.saxutils import quoteattr

from ae import files, hook, process
from ae.errors import AeError
from ae.modules import Found
from ae.settings import data_dir
from ae.terminals import TYPES_WITHIN, Opening, Terminal

PROTOCOL = 1  # as in extension.js
EXTENSION = Path(__file__).resolve().parent.parent / "vscode_extension"
ANSWERS_WITHIN = 5  # seconds
OPENS_WITHIN = 28  # for all of opening an agent. Less than the core allows.
WINDOW_WITHIN = 20  # for a new window, as part of that
ENDS_WITHIN = 6  # for an AI tool to end after its tab has closed
LOOK_EVERY = 0.2
AGENTS_OWN = ("AE_AGENT", "AE_RUN", "AE_TAB")  # not for the owner's own terminals

# Where it is when `code` isn't on the PATH.
USUAL_PLACES = {
    "darwin": (
        "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
        "~/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
    ),
    "win32": (
        r"%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd",
        r"%ProgramFiles%\Microsoft VS Code\bin\code.cmd",
    ),
}.get(sys.platform, ())

TASKS = "Task Manager" if sys.platform == "win32" else "Activity Monitor"
NO_ANSWER = "Look at VS Code. If it asks whether you trust the folder, answer it and try again."
SET_UP_AGAIN = "Run `ae setup`, then `Developer: Reload Window` in VS Code when its agents are done."


class Gone(AeError):
    """Nothing is listening there any more."""


@dataclass(frozen=True)
class Window:
    file: Path
    port: int
    key: str
    pid: int  # the extension's process
    protocol: int
    folders: tuple[str, ...]
    opens: str  # what to open to come back to it

    @property
    def name(self) -> str:
        return self.file.stem

    def ask(self, do: str, within: float = ANSWERS_WITHIN, **details: Any) -> dict[str, Any]:
        """Have the extension do something, or nothing at all if it can't in time."""
        if self.protocol != PROTOCOL:
            raise AeError("The ae extension in VS Code is from another version.", SET_UP_AGAIN)
        # It stops before we do, so that it never does what we've given up on.
        before = (time.time() + within * 0.85) * 1000
        # Checked first, as Windows takes two seconds to say that nobody is listening.
        if not _is_running(self.pid):
            files.remove(self.file)
            raise Gone("That VS Code window isn't open.")
        body = json.dumps({"do": do, "before": before, **details})
        # Not urllib, which could send this through a company's proxy.
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=within)
        try:
            connection.request("POST", "/", body, {"Authorization": f"Bearer {self.key}"})
            response = connection.getresponse()
            answer = json.loads(response.read())
            refused = answer.get("refused")
        except ConnectionRefusedError as error:
            raise Gone("That VS Code window isn't open.") from error
        except (OSError, http.client.HTTPException, ValueError, AttributeError) as error:
            raise AeError("VS Code isn't answering.", NO_ANSWER) from error
        finally:
            connection.close()
        if response.status != 200:
            raise AeError(str(refused or "VS Code refused, and didn't say why."))
        return answer


@dataclass(frozen=True)
class Agent:
    window: str
    tab: str
    pid: int
    began: str

    @property
    def is_running(self) -> bool:
        if not _is_running(self.pid):
            return False
        # The system gives a number that's free again to another program. If it can't be
        # told, it's the agent: taking it for ended could lose its work.
        began = _began(self.pid)
        return not (began and self.began) or began == self.began


class VSCode(Terminal):
    name = "vscode"
    label = "VS Code"
    how_to_install = "See https://code.visualstudio.com/download"
    adds = "the ae extension"

    def find(self) -> Found | None:
        program = _program()
        if program is None:
            return None
        try:
            done = process.run([program, "--version"], timeout=process.QUICK)
        except (AeError, OSError):
            return Found(Path(program))
        said = done.stdout.split()
        return Found(Path(program), said[0] if said and done.returncode == 0 else "")

    def setup_question(self) -> str:
        if _installed_version() == _version():
            return ""
        return "Add the ae extension to VS Code? It opens agents and shows which one needs you."

    def set_up(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            pack(Path(folder) / "ae.vsix")
            # From inside the folder: on Windows `code` is a script, and trips over some paths.
            done = _code("--install-extension", "ae.vsix", "--force", cwd=Path(folder), timeout=60)
        if _installed_version() != _version():
            why = (done.stderr or done.stdout).strip()
            raise AeError(
                f"VS Code didn't install the ae extension. {why}".strip(),
                "If your company decides which extensions are allowed, choose another terminal.",
            )

    def open(self, opening: Opening) -> str:
        end = time.monotonic() + OPENS_WITHIN
        command = _direct(opening.launch.command)
        window = _window_with(opening.project) or _open_window(opening.project)
        answer = window.ask(
            "open",
            within=min(ANSWERS_WITHIN * 2, max(end - time.monotonic(), 0.1)),
            name=opening.agent,
            command=command,
            folder=str(opening.launch.folder),
            # VS Code may have been started from somewhere with a shorter PATH.
            env={"PATH": os.environ.get("PATH", ""), **opening.launch.env},
        )
        return f"{window.name}/{answer['tab']}/{answer['pid']}/{_began(answer['pid'])}"

    def send(self, window: str, text: str) -> None:
        agent = _parts(window)
        # For when the owner is using that agent: the extension runs it once they stop.
        retry = hook.command(hook.DELIVER)
        _find(agent).ask(
            "send", within=TYPES_WITHIN * 0.95, tab=agent.tab, text=text, retry=retry
        )

    def focus(self, window: str) -> None:
        agent = _parts(window)
        there = _find(agent)
        there.ask("focus", tab=agent.tab)
        if there.opens:
            _bring_up(Path(there.opens))

    def close(self, window: str) -> None:
        agent = _parts(window)
        with suppress(Gone):
            _find(agent).ask("close", tab=agent.tab)
        # Its tab goes first. The folder it works in may be about to go too.
        end = time.monotonic() + ENDS_WITHIN
        while agent.is_running:
            if time.monotonic() > end:
                raise AeError(
                    f"The agent is still running, as process {agent.pid}.",
                    "Close its tab in VS Code if it's still there, and try again.",
                )
            time.sleep(0.05)

    def is_open(self, window: str) -> bool:
        agent = _parts(window)
        try:
            return _find(agent).ask("has", within=2, tab=agent.tab)["open"]
        except AeError as error:
            if not agent.is_running:
                return False
            # The extension may only be restarting, with the agent still there.
            if isinstance(error, Gone):
                raise AeError(
                    f"VS Code isn't answering, but the agent still runs, as process {agent.pid}.",
                    "If its tab is still in VS Code, try again in a moment. If VS Code has crashed, "
                    f"the owner can end process {agent.pid} in {TASKS}, and then try again.",
                ) from None
            raise


def _parts(window: str) -> Agent:
    name, tab, pid, began = window.split("/")
    return Agent(name, tab, int(pid), began)


def _find(agent: Agent) -> Window:
    there = _read(_folder() / f"{agent.window}.json")
    if there is None:
        raise Gone("That VS Code window isn't open.")
    return there


def _folder() -> Path:
    return data_dir() / "vscode"


def _read(path: Path) -> Window | None:
    try:
        said = json.loads(files.read(path))
        return Window(
            path,
            int(said["port"]),
            str(said["key"]),
            int(said["pid"]),
            int(said["protocol"]),
            tuple(said["folders"]),
            str(said["opens"]),
        )
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _window_with(project: Path) -> Window | None:
    """The window that has the project open, if there is one."""
    wanted = _same(project)
    for window in filter(None, map(_read, sorted(_folder().glob("*.json")))):
        if wanted in map(_same, window.folders):
            try:
                window.ask("hello")
            except Gone:
                continue
            return window
    return None


def _same(folder: str | Path) -> str:
    return os.path.normcase(os.path.realpath(folder))


def _open_window(project: Path) -> Window:
    end = time.monotonic() + WINDOW_WITHIN
    _bring_up(project)
    while time.monotonic() < end:
        window = _window_with(project)
        if window:
            return window
        time.sleep(LOOK_EVERY)
    if not _installed_version():
        raise AeError("VS Code doesn't have the ae extension.", "Run `ae setup`.")
    raise AeError(f"VS Code opened {project.name}, but the ae extension isn't answering.", NO_ANSWER)


def _bring_up(path: Path) -> None:
    """Open a folder or workspace, or go to the window that has it."""
    folder, name = (path, ".") if path.is_dir() else (path.parent, path.name)
    done = _code("--new-window", name, cwd=folder, timeout=WINDOW_WITHIN)
    if done.returncode:
        raise AeError(f"VS Code didn't open {path}. {done.stderr.strip()}".strip())


def _code(
    *args: str, cwd: Path | None = None, timeout: float = process.QUICK
) -> subprocess.CompletedProcess[str]:
    program = _program()
    if program is None:
        raise AeError("VS Code isn't installed, or ae can't find it.", VSCode.how_to_install)
    return process.run([program, *args], cwd=cwd, timeout=timeout, without=AGENTS_OWN)


def _program() -> str | None:
    usual = (os.path.expanduser(os.path.expandvars(place)) for place in USUAL_PLACES)
    return shutil.which("code") or next(filter(None, map(shutil.which, usual)), None)


def _direct(command: Sequence[str]) -> list[str]:
    """The command with the whole path of its program, for starting it without a shell."""
    path = shutil.which(command[0])
    if path is None:
        raise AeError(f"{command[0]} isn't installed, or isn't on the PATH.")
    if Path(path).suffix.lower() in (".cmd", ".bat"):
        return [*_behind(Path(path)), *command[1:]]
    return [path, *command[1:]]


def _behind(script: Path) -> list[str]:
    """What npm's little scripts for Windows start.

    Starting the script itself would break a message at its first new line, and could run
    part of it as a command.
    """
    found = re.search(r'"%(?:~dp0|dp0%)\\([^"%]+)"\s+%\*', _text(script))
    program = script.parent / found[1] if found else None
    if program is None or not program.is_file():
        raise AeError(
            f"{script} is a script, which can't be given a message safely.",
            "Install the tool in another way, so that it's a program ending in .exe.",
        )
    if program.suffix.lower() == ".exe":
        return [str(program)]
    beside = script.parent / "node.exe"
    node = str(beside) if beside.is_file() else shutil.which("node")
    if node is None:
        raise AeError(f"{script.stem} needs Node.js, which isn't on the PATH.")
    return [node, str(program)]


def _text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def pack(path: Path) -> None:
    """Write the extension as VS Code installs it: a zip with two files that describe it."""
    about = json.loads((EXTENSION / "package.json").read_text(encoding="utf-8"))
    about["version"] = _version()
    engine = about["engines"]["vscode"]
    names = {"Id": about["name"], "Version": about["version"], "Publisher": about["publisher"]}
    identity = " ".join(f"{name}={quoteattr(value)}" for name, value in names.items())
    manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" {identity}/>
    <DisplayName>{about["displayName"]}</DisplayName>
    <Description>{about["description"]}</Description>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value={quoteattr(engine)}/>
    </Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json"/>
  </Assets>
</PackageManifest>
"""
    types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".js" ContentType="application/javascript"/>
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
</Types>
"""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as package:
        package.writestr("[Content_Types].xml", types)
        package.writestr("extension.vsixmanifest", manifest)
        package.writestr("extension/package.json", json.dumps(about, indent=2))
        package.write(EXTENSION / "extension.js", "extension/extension.js")


def _version() -> str:
    """Different whenever the extension is, so nobody has to remember to change it."""
    contents = b"".join((EXTENSION / name).read_bytes() for name in ("package.json", "extension.js"))
    return f"{PROTOCOL}.0.{zlib.crc32(contents)}"


def _installed_version() -> str:
    """Empty when it isn't installed."""
    about = json.loads((EXTENSION / "package.json").read_text(encoding="utf-8"))
    wanted = f"{about['publisher']}.{about['name']}@"
    for line in _code("--list-extensions", "--show-versions").stdout.splitlines():
        if line.strip().startswith(wanted):
            return line.strip()[len(wanted) :]
    return ""


if sys.platform == "win32":
    import ctypes

    def _is_running(pid: int) -> bool:
        return bool(_began(pid))

    def _began(pid: int) -> str:
        """Empty if it isn't running."""
        kernel = ctypes.WinDLL("kernel32")
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        kernel.GetProcessTimes.argtypes = (ctypes.c_void_p, *[ctypes.c_void_p] * 4)
        kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
        handle = kernel.OpenProcess(0x101000, False, pid)  # to wait for it, and to ask when
        if not handle:
            return ""
        try:
            if kernel.WaitForSingleObject(handle, 0) != 0x102:  # it has ended
                return ""
            times = [ctypes.c_uint64() for _ in range(4)]
            if not kernel.GetProcessTimes(handle, *map(ctypes.byref, times)):
                return ""
            return str(times[0].value)
        finally:
            kernel.CloseHandle(handle)

else:

    def _is_running(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass  # it's there, but not ours
        return True

    def _began(pid: int) -> str:
        """Empty if it isn't running, or in a sandbox, where macOS doesn't let `ps` run."""
        # The same wherever the laptop is, and in whatever language.
        ask = ["env", "TZ=UTC0", "LC_ALL=C", "ps", "-o", "lstart=", "-p", str(pid)]
        return "-".join(process.run(ask, timeout=process.QUICK).stdout.split())


MODULE = VSCode
