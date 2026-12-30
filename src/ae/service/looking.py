"""A picture of a page that an agent made, for the agent. See docs/agents-see-screens.md.

No browser starts inside an agent's sandbox, so ae takes the picture outside it. What makes the page is an agent's code,
so there's one way to do that: in a container that's shut, on a Mac with Docker. The page's server and the browser both
run in there, with no network and no folder of this laptop. What's sent in are the files of the agent's folder that git
doesn't ignore and that don't usually hold secrets. Where that can't be had, ae says why and takes no picture: it never
tries another way.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence
from urllib.parse import quote, urlsplit

from ae import process
from ae.errors import AeError
from ae.rules import secrets

NONE, SCREENSHOTS, STEER = "none", "screenshots", "steer"
IMAGE = "ae-screens:1"
LABEL = "ae.screens"
MARK = "ae-picture "
DOCKERFILE = """FROM python:3.12-slim-bookworm
ENV PLAYWRIGHT_BROWSERS_PATH=/browsers
RUN pip install --root-user-action ignore playwright==1.60.0 \\
 && playwright install --with-deps --only-shell chromium \\
 && rm -rf /var/lib/apt/lists/* && useradd --create-home pwuser
USER pwuser
"""
SHUT = (
    "--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
    "--user", "pwuser", "--memory", "3g", "--memory-swap", "3g", "--pids-limit", "1024", "--shm-size", "512m",
    "--tmpfs", "/work:exec,mode=1777,size=1g", "--tmpfs", "/tmp:exec,mode=1777,size=1g",
    "--tmpfs", "/owner:exec,mode=1777,size=512m", "--env", "HOME=/owner",
)
WITHIN = 150  # seconds for one picture, and in there it ends by itself a little before
BUILDS_WITHIN = 20 * 60
MOST_SAID = 40 * 1024 * 1024  # bytes that are taken from a container
MOST_PACKED = 200 * 1024 * 1024
MOST_FILES = 20_000
MOST_STEPS = 20
SMALLEST, LARGEST = 200, 4000  # pixels, for either side
PNG = b"\x89PNG\r\n\x1a\n"
# A drawing is a single file, so this is all that serves it.
DRAWING_COMMAND, DRAWING_ADDRESS = "python3 -m http.server 8000 --bind 127.0.0.1", "http://127.0.0.1:8000/"

NOT_HERE = "ae can only look at a screen on a Mac, with Docker. There's no other way on this system."
NO_DOCKER = "Docker isn't installed, and without it ae can't look at a screen."
NOT_RUNNING = "Docker isn't running, so ae can't look at a screen."
NO_IMAGE = "What ae looks at a screen with isn't made yet. The owner makes it with `ae screens set-up`."
NO_PAGE = "This project doesn't say how its page is started with made-up data. The owner says it in its settings."

# Runs in the container. Its input is a line that says what to do, and then the files.
SCRIPT = r'''
import base64, io, json, signal, socket, subprocess, sys, tarfile, time, urllib.parse
signal.alarm(120)

def done(**said):
    print("\n%s" % MARK + json.dumps(said), flush=True)
    sys.exit(0)

asked = json.loads(sys.stdin.buffer.readline())
tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read())).extractall("/work", filter="data")
log = open("/tmp/page.log", "wb")
server = subprocess.Popen(["sh", "-c", asked["command"]], cwd="/work", stdin=subprocess.DEVNULL, stdout=log, stderr=log)
where = urllib.parse.urlsplit(asked["address"])
until = time.time() + 30
while True:
    try:
        socket.create_connection((where.hostname, where.port or 80), timeout=1).close()
        break
    except OSError:
        if server.poll() is not None or time.time() > until:
            tail = open("/tmp/page.log", "rb").read()[-1500:].decode("utf-8", "replace")
            done(problem="Its page didn't start: nothing answered at the address. It said: " + tail)
        time.sleep(0.2)
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as play:
        page = play.chromium.launch().new_page(viewport={"width": asked["width"], "height": asked["height"]})
        page.set_default_timeout(10000)
        page.goto("%s://%s%s" % (where.scheme, where.netloc, asked["path"]))
        for step in asked["steps"]:
            if "click" in step:
                page.click(step["click"])
            elif "fill" in step:
                page.fill(step["fill"], step["text"])
            else:
                page.keyboard.press(step["press"])
        page.wait_for_timeout(500)
        picture = page.screenshot()
except Exception as error:
    done(problem="The browser couldn't do that: %s" % str(error)[:1500])
done(picture=base64.b64encode(picture).decode())
'''.replace("MARK", repr(MARK))


def why_not(platform: str = "", which: Any = shutil.which, run: Any = subprocess.run) -> str:
    """Why ae can't take a picture on this laptop, or nothing. It only asks."""
    if (platform or sys.platform) != "darwin":
        return NOT_HERE
    docker = which("docker")
    if not docker:
        return NO_DOCKER
    try:
        if run([docker, "version"], capture_output=True, timeout=process.QUICK).returncode:
            return NOT_RUNNING
        if run([docker, "image", "inspect", IMAGE], capture_output=True, timeout=process.QUICK).returncode:
            return NO_IMAGE
    except (OSError, subprocess.TimeoutExpired):
        return NOT_RUNNING
    return ""


def set_up() -> None:
    """Makes the image. It fetches from the internet, so only the owner's own command does this."""
    if sys.platform != "darwin":
        raise AeError(NOT_HERE)
    docker = shutil.which("docker")
    if not docker:
        raise AeError(NO_DOCKER, "It's never required: ae goes on without pictures.")
    ran = subprocess.run([docker, "build", "--label", LABEL, "--tag", IMAGE, "-"], input=DOCKERFILE.encode(),
                         timeout=BUILDS_WITHIN)
    if ran.returncode:
        raise AeError("Docker couldn't make it. What it said is above.", "See that Docker is running, and try again.")


def address_problem(address: str) -> str:
    """Why a page's address can't be that, or nothing."""
    try:
        parts = urlsplit(address)
        port = parts.port
    except ValueError:
        parts, port = None, None
    if not (parts and address.isprintable() and parts.scheme == "http" and parts.hostname in ("127.0.0.1", "localhost")
            and port and parts.username is None):
        return "Give an address on this laptop with its port, such as http://127.0.0.1:8000/"
    return ""


def asked_for(given: Mapping[str, Any], mode: str) -> tuple[int, int, str, list[dict[str, str]]]:
    """The width, height, path and steps that an agent asked for, checked."""
    sizes = []
    for name in ("width", "height"):
        size = given.get(name)
        if type(size) is not int or not SMALLEST <= size <= LARGEST:
            raise AeError(f"Give `{name}` in pixels, from {SMALLEST} to {LARGEST}.")
        sizes.append(size)
    path = given.get("path") or "/"
    if not (isinstance(path, str) and path.startswith("/") and not path.startswith("//") and path.isprintable()):
        raise AeError("`path` begins with one `/`: it's a path on the project's own page.")
    steps = given.get("steps") or []
    if steps and mode != STEER:
        raise AeError("The owner lets you take screenshots, not steer the browser. Leave `steps` out.")
    shapes = ({"click"}, {"fill", "text"}, {"press"})
    if not (isinstance(steps, list) and len(steps) <= MOST_STEPS and all(
            isinstance(one, dict) and set(one) in shapes and all(isinstance(value, str) for value in one.values())
            for one in steps)):
        raise AeError(f'`steps` is up to {MOST_STEPS} of {{"click": selector}}, {{"fill": selector, "text": words}} '
                      'or {"press": key}.')
    return sizes[0], sizes[1], path, steps


# What's sent in.


def _git(folder: Path, *what: str) -> bytes:
    safe = ("git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")
    code, said = process.exactly([*safe, *what], folder, process.QUICK)
    if code:
        raise AeError("git can't tell which files are in your folder.")
    return said


def _goes(name: str) -> bool:
    return not secrets.may_hold(name)


def pack(folder: Path, only: Sequence[str] = ()) -> tuple[bytes, str]:
    """The files to send in, as a tar, and a mark of what's in them. `only` names them, or else git does.

    ae reads these outside the sandbox, so what an agent put in its folder mustn't lead it out: no link is followed,
    also not one in place of a folder, and a file with another name elsewhere is left out."""
    names = only or os.fsdecode(_git(folder, "ls-files", "-co", "--exclude-standard", "-z")).split("\0")
    packed, marks, size = io.BytesIO(), {}, 0
    with tarfile.open(fileobj=packed, mode="w") as tar:
        for name in sorted(set(filter(None, names))):
            if not _goes(name):
                continue
            content = _read(folder, name, MOST_PACKED - size)
            if content is None:
                continue
            size += len(content[0])
            if size > MOST_PACKED or len(marks) >= MOST_FILES:
                raise AeError("The project's files are too many or too large to send to the browser.")
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(content[0]), content[1]
            tar.addfile(entry, io.BytesIO(content[0]))
            marks[name] = _blob(content[0])
    return packed.getvalue(), _mark(marks)


def _read(folder: Path, name: str, most: int) -> tuple[bytes, int] | None:
    """A file's content, up to a byte more than `most`, and its mode. None for all that isn't a plain file of its own."""
    parts = name.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    held: list[int] = []
    try:
        held.append(os.open(folder, os.O_RDONLY | os.O_DIRECTORY))
        for part in parts[:-1]:
            held.append(os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=held[-1]))
        held.append(os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=held[-1]))
        is_ = os.fstat(held[-1])
        if not stat.S_ISREG(is_.st_mode) or is_.st_nlink != 1:
            return None
        with open(held[-1], "rb", closefd=False) as file:
            return file.read(max(most, 0) + 1), 0o755 if is_.st_mode & 0o100 else 0o644
    except OSError:
        return None  # it's gone, or it's a link
    finally:
        for one in held:
            os.close(one)


def _blob(content: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()  # as git names it


def _mark(marks: Mapping[str, str]) -> str:
    return hashlib.sha256("".join(f"{name}\0{marks[name]}\n" for name in sorted(marks)).encode("utf-8", "surrogateescape")).hexdigest()


def mark_of_commit(folder: Path, sha: str) -> str:
    """The mark that `pack` gives a folder that holds just this commit."""
    marks = {}
    for line in os.fsdecode(_git(folder, "ls-tree", "-r", "-z", "--full-tree", sha)).split("\0"):
        about, _, name = line.partition("\t")
        if name and about.startswith("100") and _goes(name):
            marks[name] = about.split()[2]
    return _mark(marks)


# The picture.


def take(packed: bytes, command: str, address: str, width: int, height: int, path: str = "/",
         steps: Sequence[Mapping[str, str]] = (), within: float = WITHIN) -> bytes:
    """A PNG of the page. Ask `why_not` first."""
    docker = shutil.which("docker")
    if not docker:
        raise AeError(NO_DOCKER)
    name = f"ae-look-{uuid.uuid4().hex[:12]}"
    asked = {"command": command, "address": address, "path": path, "width": width, "height": height, "steps": list(steps)}
    words = [docker, "run", "--rm", "--interactive", "--init", "--pull", "never", "--log-driver", "none",
             "--name", name, "--label", LABEL, *SHUT, IMAGE, "python3", "-I", "-c", SCRIPT]
    with tempfile.TemporaryFile() as given:
        given.write(json.dumps(asked).encode() + b"\n" + packed)
        given.seek(0)
        program = subprocess.Popen(words, stdin=given, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        clock = threading.Timer(within, program.kill)
        clock.start()
        try:
            said = program.stdout.read(MOST_SAID)
        finally:
            clock.cancel()
            program.kill()  # nothing, if it has ended
            program.wait()
            program.stdout.close()
            # It goes by itself once it ends. This is for one that was cut off.
            try:
                subprocess.run([docker, "rm", "--force", name], capture_output=True, timeout=process.QUICK)
            except (OSError, subprocess.TimeoutExpired):
                pass
    return read_answer(said)


def read_answer(said: bytes) -> bytes:
    """The picture in what a container said. An agent's code ran in there, so nothing of it is taken on trust."""
    lines = [line for line in said.decode("utf-8", "replace").splitlines() if line.startswith(MARK)]
    try:
        answer = json.loads(lines[-1][len(MARK):])
        if "problem" in answer:
            raise AeError(str(answer["problem"])[:2000])
        picture = base64.b64decode(answer["picture"], validate=True)
        if picture.startswith(PNG):
            return picture
    except (IndexError, KeyError, TypeError, ValueError, binascii.Error):
        pass
    raise AeError("No picture came back from the browser. It may have taken too long.")


# Where pictures are kept: with ae's own data, which no agent can read or write.

NAMED = re.compile(r"[0-9a-f]{64}\.png")
TASK = re.compile(r"[\w-]+")
RECORDS = "looks.jsonl"
SHOWN_TO_A_REVIEWER = 6


def _place(data: Path, task: str) -> Path:
    if not TASK.fullmatch(task):
        raise AeError("That isn't a piece of work.")
    return data / "screens" / task


def record(data: Path, task: str, about: Mapping[str, Any], picture: bytes = b"") -> None:
    """One try at looking: the picture, or why there's none."""
    place = _place(data, task)
    place.mkdir(parents=True, exist_ok=True)
    name = ""
    if picture:
        name = f"{hashlib.sha256(picture).hexdigest()}.png"
        (place / name).write_bytes(picture)
    with open(place / RECORDS, "a", encoding="utf-8") as file:
        file.write(json.dumps({**about, "picture": name}) + "\n")


def records(data: Path, task: str) -> list[dict[str, Any]]:
    try:
        lines = (_place(data, task) / RECORDS).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    found = []
    for line in lines:
        try:
            found.append(json.loads(line))
        except ValueError:  # ae was stopped while it wrote
            pass
    return found


def kept(data: Path, task: str, name: str) -> bytes | None:
    if not NAMED.fullmatch(name):
        return None
    try:
        return (_place(data, task) / name).read_bytes()
    except (OSError, AeError):
        return None


def for_a_reviewer(data: Path, task: str) -> list[tuple[str, bytes]]:
    """The last pictures that others took, each with what it is."""
    found = []
    for one in [one for one in records(data, task) if one.get("picture")][-SHOWN_TO_A_REVIEWER:]:
        if content := kept(data, task, one["picture"]):
            shows = f", to show: {one['shows']}" if one.get("shows") else ""
            steps = f", after {one['steps']} steps" if one.get("steps") else ""
            found.append((f"{one['width']}×{one['height']} of {one['path']}{steps}{shows}, taken by the {one['by']}", content))
    return found


def hand_over(temporary: Path, picture: bytes) -> Path:
    """A copy for an agent to read. The agent can write in that folder, so it's a new file, never one that's there."""
    place = temporary.resolve() / f"screen-{uuid.uuid4().hex}.png"
    with open(place, "xb") as file:
        file.write(picture)
    return place


# What an agent gets.


@dataclass(frozen=True)
class Looks:
    """What one agent can have pictures of."""

    mode: str
    folder: Path  # its worktree, or the copy that it reads
    data: Path  # ae's
    task: str
    by: str  # what the agent does
    command: str = ""  # the project's, which starts its page with made-up data
    address: str = ""
    drawings: Sequence[str] = ()  # the files that a designer is asked for, as named in its folder

    def about(self) -> str:
        what = "one of the files that you make" if self.drawings else "the project's page, started with made-up data"
        how = " `steps` click, fill in and press keys first." if self.mode == STEER else ""
        return (f"Get a picture of {what}, in a browser, at the size you name. Read the file that's named in the "
                f"answer.{how} The browser has no network, and nothing but your folder's files.")

    def takes(self) -> dict[str, Any]:
        number = {"type": "integer", "minimum": SMALLEST, "maximum": LARGEST}
        text = {"type": "string"}
        takes: dict[str, Any] = {"width": number, "height": number}
        if self.drawings:
            takes["file"] = {"type": "string", "enum": list(self.drawings)}
        else:
            takes["path"] = {**text, "description": "On the page, such as /settings."}
            takes["shows"] = {**text, "description": "If it shows one of the differences that you'll name in `differs`, "
                                                     "that one, in the same words."}
        if self.mode == STEER:
            takes["steps"] = {"type": "array", "items": {"type": "object", "properties": {
                "click": text, "fill": text, "text": text, "press": text}, "additionalProperties": False}}
        return {"type": "object", "properties": takes, "additionalProperties": False,
                "required": ["width", "height", *(["file"] if self.drawings else [])]}

    def __call__(self, temporary: Path, given: Mapping[str, Any]) -> str:
        width, height, path, steps = asked_for(given, self.mode)
        command, address, only = self.command, self.address, ()
        if self.drawings:
            file = given.get("file")
            if file not in self.drawings:
                raise AeError("Name one of the files that you were asked for, as `file`.")
            command, address, path, only = DRAWING_COMMAND, DRAWING_ADDRESS, f"/{quote(file)}", (file,)
        shows = given.get("shows")
        about = {"width": width, "height": height, "path": path, "steps": len(steps), "by": self.by,
                 "shows": shows.strip()[:500] if isinstance(shows, str) else ""}
        try:
            if why := why_not() or ("" if command and address else NO_PAGE):
                raise AeError(why)
            packed, mark = pack(self.folder, only)
            picture = take(packed, command, address, width, height, path, steps)
        except (AeError, OSError) as error:
            record(self.data, self.task, {**about, "why": str(error)})
            raise AeError(str(error), "Don't try another way. Go on without it, and say in `unchecked` that you "
                                      "haven't seen it.") from error
        record(self.data, self.task, {**about, "why": "", "tree": mark}, picture)
        return f"The picture is in {hand_over(temporary, picture)}. Read it to see it."
