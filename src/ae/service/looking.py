"""Pictures of a page that an agent made, for the agent. See docs/agents-see-screens.md.

No browser starts inside an agent's sandbox, so ae takes the pictures outside it. What makes the page is an agent's code,
so there's one way to do that: in a container that's shut, on a Mac with its own Docker Desktop. The page's server and
the browser both run in there, with no network and no folder of this laptop. What's sent in is what the owner named as the
files of the page, also those git doesn't track, but none that usually holds secrets and no link. Where that can't be had,
ae says why and takes no picture: it never tries another way.

What a project needs beyond Python's standard library is made ready once the owner has said yes to the project's set-up,
and may be fetched from the internet then: see `make_ready`. `ae screens set-up` does the same by hand.

The container can stay open, so that an agent clicks through a screen, and the owner tries one at the merge question: see
`Screen`.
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
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence
from urllib.parse import quote, urlsplit

from ae import process, sessions
from ae.errors import AeError
from ae.rules import secrets
from ae.service import shut

SCREENSHOTS, STEER = "screenshots", "steer"
IMAGE = "ae-screens:2"
PROJECT_IMAGE = "ae-screens-project"
LABEL = "ae.screens"
MARK = "ae-picture "
DID = "ae-did-a-step"  # what the container says after each step
# git, as a page may need it, and Node, from its own image.
DOCKERFILE = """FROM node:22-bookworm-slim AS node
FROM python:3.12-slim-bookworm
ENV PLAYWRIGHT_BROWSERS_PATH=/browsers
RUN pip install --root-user-action ignore playwright==1.60.0 \\
 && playwright install --with-deps --only-shell chromium \\
 && apt-get update && apt-get install -y --no-install-recommends git \\
 && rm -rf /var/lib/apt/lists/* && useradd --create-home pwuser
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \\
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
USER pwuser
"""
# A project's own, on top of that: its set-up command runs once, with the network, over a copy of what was committed. A
# page gets the files the owner named for it and no other, so that copy mustn't stay in the image: it's only lent to the
# one step (a mount is in no layer), and of the folder it ran in, that step keeps just the packages.
PROJECT_DOCKERFILE = f"""FROM {IMAGE}
USER root
RUN --mount=type=bind,source=code,target=/ae-code --mount=type=bind,source=set-up.sh,target=/ae-set-up.sh \\
    cp -a /ae-code /ready && cd /ready && sh /ae-set-up.sh && cd / \\
    && find /ready -mindepth 1 -depth ! -path '*/node_modules/*' ! -path '*/.venv/*' ! -name node_modules ! -name .venv \\
    \\( ! -type d -o -empty \\) -delete
USER pwuser
"""
SHUT = (
    "--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
    "--user", "pwuser", "--memory", "3g", "--memory-swap", "3g", "--pids-limit", "1024", "--shm-size", "512m",
    "--tmpfs", "/work:exec,mode=1777,size=2g", "--tmpfs", "/tmp:exec,mode=1777,size=1g",
    "--tmpfs", "/owner:exec,mode=1777,size=512m", "--env", "HOME=/owner",
)
WITHIN = 180  # seconds for one picture, and in there it ends by itself a little before
BUILDS_WITHIN = 20 * 60
MOST_SAID = 40 * 1024 * 1024  # bytes that are taken from a container
MOST_PACKED = 200 * 1024 * 1024
MOST_FILES = 20_000
TOO_MUCH = "The project's files are too many or too large to send to the browser."
MOST_STEPS = 20
FEWEST_FRAMES, MOST_FRAMES = 2, 8
SOONEST, LATEST, USUALLY = 50, 2000, 200  # milliseconds from one frame to the next
SMALLEST, LARGEST = 200, 4000  # pixels, for either side
# Folders whose files never go along where git doesn't track them: what set-up makes ready is in the image.
NEVER_NEW = (".git", "node_modules", "__pycache__", ".venv")
PNG = b"\x89PNG\r\n\x1a\n"
# A drawing is a single file, so this is all that serves it.
DRAWING_COMMAND, DRAWING_ADDRESS = "python3 -m http.server 8000 --bind 127.0.0.1", "http://127.0.0.1:8000/"

NOT_HERE = "ae can only look at a screen on a Mac, with Docker. There's no other way on this system."
NO_DOCKER = "Docker isn't installed, and without it ae can't look at a screen."
NOT_RUNNING = "Docker isn't running, so ae can't look at a screen."
NOT_LOCAL = ("ae uses only the Docker Desktop on this Mac itself, and can't find it. So it can't look at a screen: it "
             "sends nothing to a Docker that may be on another machine.")
NO_IMAGE = "What ae looks at a screen with isn't made yet. ae makes it when a project is set up."
NOT_READY = ("This project's set-up for looking at a screen isn't made yet, or has changed since. The owner can press Try "
             "again on the project's set-up, which makes it.")
NOT_OPEN = "No screen is open. Get a picture without `go_on` first: that loads the page."
NO_PAGE = ("This project's app isn't set up for agents to see. Its lead finds how it starts and asks the owner once, with "
           "`offer_work`.")
IDLE = 15 * 60  # seconds that a screen stays open with nothing done on it

# Runs in the container. Its input is a line that says what to do, then the files, and for a screen that stays open a
# line for each thing that's done on it.
SCRIPT = r'''
import base64, io, json, os, shutil, signal, socket, subprocess, sys, tarfile, time, urllib.parse
signal.alarm(160)

def say(**said):
    print("\n%s" % MARK + json.dumps(said), flush=True)

def done(**said):
    say(**said)
    sys.exit(0)

asked = json.loads(sys.stdin.buffer.readline())
tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read(asked["size"]))).extractall("/work", filter="data")
# What the project's set-up made ready beside its code. Node's packages are copied, as tools write in there.
for folder, inside, _ in os.walk("/ready"):
    for name in [one for one in inside if one in ("node_modules", ".venv", ".git")]:
        inside.remove(name)
        to = os.path.join("/work", os.path.relpath(folder, "/ready"), name)
        if name != ".git" and os.path.isdir(os.path.dirname(to)) and not os.path.lexists(to):
            if name == "node_modules":
                shutil.copytree(os.path.join(folder, name), to, symlinks=True)
            else:
                os.symlink(os.path.join(folder, name), to)
log = open("/tmp/page.log", "wb")
server = subprocess.Popen(["sh", "-c", asked["command"]], cwd="/work", stdin=subprocess.DEVNULL, stdout=log, stderr=log)
where = urllib.parse.urlsplit(asked["address"])
until = time.time() + 90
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
        phone = {"device_scale_factor": 3, "is_mobile": True, "has_touch": True} if asked.get("phone") else {}
        page = play.chromium.launch().new_page(viewport={"width": asked["width"], "height": asked["height"]}, **phone)
        page.set_default_timeout(10000)
        answered = [0]  # how its server answered for the page that's shown

        def heard(response):
            if response.request.is_navigation_request() and response.frame == page.main_frame:
                answered[0] = response.status

        page.on("response", heard)

        def shot():
            return base64.b64encode(page.screenshot()).decode()

        def do(steps):
            """Why one of them couldn't be done, or nothing. Each that is done is said at once, as what comes after can fail
            or be cut off."""
            for count, step in enumerate(steps):
                try:
                    if "click" in step:
                        page.click(step["click"])
                    elif "fill" in step:
                        page.fill(step["fill"], step["text"])
                    else:
                        page.keyboard.press(step["press"])
                except Exception as error:
                    return {"problem": "Step %d couldn't be done: %s" % (count + 1, str(error)[:1500])}
                print("\n%s" % DID, flush=True)
            return {}

        def seen(wanted, wait):
            """A picture, or several of a movement, each with the milliseconds since the first began."""
            if not wanted.get("frames"):
                page.wait_for_timeout(wait)
                answer = {"picture": shot()}
            else:
                began, frames = time.monotonic(), []
                for number in range(wanted["frames"]):
                    due = number * wanted["every"] / 1000 - (time.monotonic() - began)
                    if due > 0:
                        page.wait_for_timeout(due * 1000)
                    frames.append([round((time.monotonic() - began) * 1000), shot()])
                answer = {"frames": frames}
            if answered[0] >= 400:
                return {"problem": "Its server answered %d for that page, so there's no picture of it." % answered[0]}
            return answer

        page.goto("%s://%s%s" % (where.scheme, where.netloc, asked["path"]))
        failed = do(asked["steps"])
        if failed:
            done(**failed)
        first = seen(asked, 500)
        if "problem" in first:
            done(**first)
        say(**first)
        while asked["open"]:
            signal.alarm(asked["open"])
            line = sys.stdin.buffer.readline()
            if not line:
                break
            act = json.loads(line)
            if "steps" in act:  # an agent's: what couldn't be done is told
                say(**(do(act["steps"]) or seen(act, 500)))
                continue
            try:
                if "click" in act:
                    page.mouse.click(*act["click"])
                elif "type" in act:
                    page.keyboard.type(act["type"])
                elif "press" in act:
                    page.keyboard.press(act["press"])
                else:
                    page.mouse.wheel(0, act["scroll"])
            except Exception:
                pass  # what's shown next says what came of it
            say(**seen({}, 250))
except Exception as error:
    done(problem="The browser couldn't do that: %s" % str(error)[:1500])
'''.replace("MARK", repr(MARK)).replace("DID", repr(DID))


def _sockets() -> list[Path]:
    """Where Docker Desktop on a Mac answers."""
    return [Path.home() / ".docker" / "run" / "docker.sock", Path("/var/run/docker.sock")]


def _environment() -> dict[str, str]:
    """Without what would lead `docker` to another daemon or builder than the one that's named."""
    kept = {name: value for name, value in os.environ.items() if not name.startswith(("DOCKER_", "BUILDX_"))}
    return {**kept, "BUILDX_BUILDER": "default"}


def _local(which: Any, run: Any, sockets: Sequence[Path] | None) -> tuple[list[str], str]:
    """The words that reach the Docker Desktop on this Mac and no other daemon, or why there are none. The owner's own
    choice of context or `DOCKER_HOST` isn't gone by: it can name another machine."""
    docker = which("docker")
    if not docker:
        return [], NO_DOCKER
    socket = next((one for one in (_sockets() if sockets is None else sockets) if one.is_socket()), None)
    if not socket:
        return [], NOT_LOCAL
    words = [docker, "--host", f"unix://{socket}"]
    try:
        said = run([*words, "info", "--format", "{{.OperatingSystem}}"], capture_output=True, timeout=process.QUICK,
                   env=_environment())
    except (OSError, subprocess.TimeoutExpired):
        return [], NOT_RUNNING
    if said.returncode:
        return [], NOT_RUNNING
    if said.stdout.strip() != b"Docker Desktop":
        return [], NOT_LOCAL
    return words, ""


def project_image(project: str, setup: str) -> str:
    """What a project's pictures are taken in: with a set-up command, an image of its own."""
    if not setup.strip():
        return IMAGE
    made = f"{PROJECT_DOCKERFILE}\0{project}\0{setup.strip()}"  # with the recipe: an older one's image isn't used
    named = hashlib.sha256(made.encode("utf-8", "surrogateescape")).hexdigest()
    return f"{PROJECT_IMAGE}:{named[:16]}"


def never() -> bool:
    """Whether this laptop can't take pictures at all, as far as that's known without asking Docker anything."""
    return sys.platform != "darwin" or not shutil.which("docker")


def why_not(platform: str = "", which: Any = shutil.which, run: Any = subprocess.run,
            sockets: Sequence[Path] | None = None, image: str = IMAGE) -> str:
    """Why ae can't take a picture on this laptop, or nothing. It only asks."""
    if (platform or sys.platform) != "darwin":
        return NOT_HERE
    words, why = _local(which, run, sockets)
    if why:
        return why
    try:
        for wanted, missing in ((IMAGE, NO_IMAGE), (image, NOT_READY)):
            if run([*words, "image", "inspect", wanted], capture_output=True, timeout=process.QUICK,
                   env=_environment()).returncode:
                return missing
            if image == IMAGE:
                break
    except (OSError, subprocess.TimeoutExpired):
        return NOT_RUNNING
    return ""


def set_up(projects: Sequence[tuple[str, Path, str]] = (), say: Callable[[str], None] = lambda words: None) -> list[str]:
    """Makes the image, and one for each project that has a set-up command, given as its name, its main folder and the
    command. It fetches from the internet, so only the owner's own command does this. It gives back what couldn't be made.

    A project's command sees what's committed in its main folder and nothing else of the laptop, without the files that
    usually hold secrets. It runs with the network."""
    if sys.platform != "darwin":
        raise AeError(NOT_HERE)
    words, why = _local(shutil.which, subprocess.run, None)
    if why:
        raise AeError(why, "It's never required: ae goes on without pictures.")

    def build(tag: str, context: bytes) -> bool:
        return not subprocess.run([*words, "build", "--label", LABEL, "--tag", tag, "-"], input=context,
                                  timeout=BUILDS_WITHIN, env=_environment()).returncode

    if not build(IMAGE, DOCKERFILE.encode()):
        raise AeError("Docker couldn't make it. What it said is above.", "See that Docker is running, and try again.")
    failed = []
    for name, folder, command in projects:
        say(f"Making {name} ready, with the network, over what's committed in {folder}:\n  {command.strip()}")
        try:
            if not build(project_image(name, command), set_up_context(folder, command)):
                failed.append(f"{name}: Docker couldn't make it. What it said is above.")
        except (AeError, OSError, subprocess.TimeoutExpired) as error:
            failed.append(f"{name}: {error}")
    return failed


def make_ready(project: str, folder: Path, command: str, stop: threading.Event) -> str:
    """The images that this project's pictures are taken in, made if they aren't yet, with the network. What it said
    where that didn't work, and nothing where it did. The owner's yes to the set-up is what lets it: the command runs the
    code of the packages that it fetches."""
    words, why = _local(shutil.which, subprocess.run, None)
    if why:
        raise AeError(why)
    images = [(IMAGE, DOCKERFILE.encode())]
    if command.strip():
        images.append((project_image(project, command), set_up_context(folder, command)))
    for tag, context in images:
        if said := _built(words, tag, context, stop):
            return said
    return ""


def _built(words: Sequence[str], tag: str, context: bytes, stop: threading.Event) -> str:
    with tempfile.TemporaryFile() as given, tempfile.TemporaryFile() as heard:
        given.write(context)
        given.seek(0)
        program = subprocess.Popen([*words, "build", "--label", LABEL, "--tag", tag, "-"], stdin=given, stdout=heard,
                                   stderr=subprocess.STDOUT, env=_environment())
        end = time.monotonic() + BUILDS_WITHIN
        while program.poll() is None:
            if stop.wait(0.2) or time.monotonic() > end:
                program.kill()
        program.wait()
        if not program.returncode:
            return ""
        heard.seek(max(heard.seek(0, os.SEEK_END) - 4_000, 0))
        return heard.read().decode("utf-8", "replace") or "Docker said nothing."


def set_up_context(folder: Path, command: str) -> bytes:
    """What Docker is given to make a project's image: the recipe, the command, and what's committed."""
    listed = os.fsdecode(_git(folder, "ls-tree", "-r", "-l", "-z", "--full-tree", "HEAD"))
    files = [("Dockerfile", PROJECT_DOCKERFILE.encode(), 0o644),
             ("set-up.sh", f"set -e\n{command.strip()}\n".encode(), 0o644)]
    files += [(f"code/{name}", content, mode) for name, content, mode in _committed(folder, _plain(listed), _Room())]
    if len(files) == 2:
        raise AeError("Nothing is committed in its main folder.")
    return _tar(files)[0]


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


def path_of(address: str) -> str:
    """The page that the project's address names, which is shown where no other is asked for."""
    parts = urlsplit(address)
    return (parts.path or "/") + (f"?{parts.query}" if parts.query else "")


def own(folder: Path, named: Sequence[str]) -> list[str]:
    """Which of the named files git doesn't track, such as the owner's data, for them to see before they say yes."""
    try:
        names = _names(folder, named, "--others")
    except AeError:
        return []
    return [name for name in names if _goes(name) and not set(name.split("/")[:-1]) & set(NEVER_NEW)][:20]


def declared(files: str) -> list[str]:
    """The files and folders that the owner named for the page, as they typed them: with a comma between them."""
    return [one.strip().rstrip("/") for one in files.split(",") if one.strip()]


def files_problem(files: str) -> str:
    """Why those can't be the files of a page, or nothing."""
    for one in declared(files):
        if not one.isprintable() or "\\" in one or any(part in ("", ".", "..") for part in one.split("/")):
            return "Name files and folders inside the project, with a comma between them, such as demo.py, web"
    return ""


def asked_for(given: Mapping[str, Any], mode: str, usual: str = "/") -> tuple[int, int, str, list[dict[str, str]]]:
    """The width, height, path and steps that an agent asked for, checked."""
    sizes = []
    for name in ("width", "height"):
        size = given.get(name)
        if type(size) is not int or not SMALLEST <= size <= LARGEST:
            raise AeError(f"Give `{name}` in pixels, from {SMALLEST} to {LARGEST}.")
        sizes.append(size)
    path = given.get("path") or usual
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


def motion_for(given: Mapping[str, Any]) -> tuple[int, int]:
    """How many frames of a movement an agent asked for, and how far apart, checked. Without any, it's one picture."""
    frames, every = given.get("frames"), given.get("every", USUALLY)
    if frames is None:
        return 0, 0
    if type(frames) is not int or not FEWEST_FRAMES <= frames <= MOST_FRAMES:
        raise AeError(f"`frames` is from {FEWEST_FRAMES} to {MOST_FRAMES}.")
    if type(every) is not int or not SOONEST <= every <= LATEST:
        raise AeError(f"`every` is the time from one frame to the next, from {SOONEST} to {LATEST} milliseconds.")
    return frames, every


# What's sent in.


def _git(folder: Path, *what: str) -> bytes:
    safe = ("git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")
    code, said = process.exactly([*safe, *what], folder, process.QUICK)
    if code:
        raise AeError("git can't tell which files are in your folder.")
    return said


def _goes(name: str) -> bool:
    return not secrets.may_hold(name)


def _names(folder: Path, named: Sequence[str], *which: str) -> list[str]:
    listed = _git(folder, "--literal-pathspecs", "ls-files", "-z", *which, "--", *named)
    return [name for name in os.fsdecode(listed).split("\0") if name]


class _Room:
    """What can still be sent in. It's counted as the files are collected, so that no more than that is held in memory."""

    def __init__(self) -> None:
        self.size, self.files = MOST_PACKED, MOST_FILES

    def fill(self, size: int) -> None:
        self.size -= size
        self.files -= 1
        if self.size < 0 or self.files < 0:
            raise AeError(TOO_MUCH)


def _untracked(folders: Sequence[Path], named: Sequence[str], but: Iterable[str],
               room: _Room) -> dict[str, tuple[bytes, int]]:
    """What git doesn't track among the named files, also where it's told to ignore it, from the first of those folders
    that has it as a plain file."""
    found: dict[str, tuple[bytes, int]] = {}
    skip, never = set(but), [f"--exclude={name}/" for name in NEVER_NEW]
    for place, folder in enumerate(folders):
        try:
            names = _names(folder, named, "--others")
        except AeError:
            if not place:
                raise
            continue  # one of the other folders has gone
        names = [name for name in names
                 if name not in skip and name not in found and not set(name.split("/")[:-1]) & set(NEVER_NEW)]
        # Code with such a name, or in such a folder, counts where git ignores it, as for all else in ae. Each folder says
        # that for its own files.
        held = set(shut.of(names, folder, shut.main_of(folder)))
        for name in names:
            if name not in held and _goes(name) and (content := _read(folder, name, room.size)) is not None:
                room.fill(len(content[0]))
                found[name] = content
    return found


def pack(folder: Path, only: Sequence[str] = (), named: Sequence[str] = (),
         also: Sequence[Path] = ()) -> tuple[bytes, dict[str, Any]]:
    """The files to send in, as a tar, and marks of what's in them. `only` is what ae itself names, as a drawing. Else
    it's what the owner named for the page (`named`): what git tracks of it in this folder, and what it doesn't track,
    such as the owner's data, from this folder or else from the `also` ones, as a copy has links in place of that.

    ae reads these outside the sandbox, so what an agent put in its folder mustn't lead it out: no link is followed,
    also not one in place of a folder, and a file with another name elsewhere is left out. None that usually holds
    secrets goes.

    The mark `tree` is of what git tracks, and `with_new` has the new files too that it isn't told to ignore. So one of
    them is the mark of the commit that this folder becomes. `untracked` names what went along that git doesn't track."""
    tracked = set(only) if only or not named else set(_names(folder, named, "--cached"))
    room, files = _Room(), {}
    for name in sorted(tracked):
        if _goes(name) and (content := _read(folder, name, room.size)) is not None:
            room.fill(len(content[0]))
            files[name] = content
    marks = {name: _blob(content) for name, (content, _) in files.items()}
    with_new = dict(marks)
    others: dict[str, tuple[bytes, int]] = {}
    if named and not only:
        others = _untracked((folder, *also), named, tracked, room)
        files.update(others)
        new = set(_names(folder, named, "--others", "--exclude-standard"))
        with_new.update({name: _blob(content) for name, (content, _) in others.items() if name in new})
        there = tracked | set(files)
        if missing := [one for one in named if not any(name == one or name.startswith(f"{one}/") for name in there)]:
            raise AeError(f"There's nothing that can go along for {', '.join(missing)}, which the project names for its "
                          "page. A file that usually holds secrets never goes, nor does a link.")
    packed = _tar((name, *content) for name, content in sorted(files.items()))[0]
    untracked = {"untracked": sorted(others)} if others else {}
    return packed, {"tree": _mark(marks), "with_new": _mark(with_new), **untracked}


def pack_of_commit(folder: Path, sha: str, named: Sequence[str], also: Sequence[Path] = ()) -> bytes:
    """The same files as this commit has them, whatever is in the folder by now, with what git doesn't track of them, as
    `pack` has it."""
    listed = _listed(folder, sha, named)
    room = _Room()
    files = _committed(folder, listed, room)
    others = _untracked((folder, *also), named, listed, room) if named and folder.is_dir() else {}
    if not listed and not others:
        raise AeError("The commit has none of the files that the project names for its page.")
    return _tar(sorted([*files, *((name, *content) for name, content in others.items())]))[0]


def _tar(files: Iterable[tuple[str, bytes, int]]) -> tuple[bytes, str]:
    """A tar of files, each with its name, content and mode, and the mark of what's in it."""
    packed, marks, size = io.BytesIO(), {}, 0
    with tarfile.open(fileobj=packed, mode="w") as tar:
        for name, content, mode in files:
            size += len(content)
            if size > MOST_PACKED or len(marks) >= MOST_FILES:
                raise AeError(TOO_MUCH)
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(content), mode
            tar.addfile(entry, io.BytesIO(content))
            marks[name] = _blob(content)
    return packed.getvalue(), _mark(marks)


def one_file(name: str, content: bytes) -> bytes:
    return _tar([(name, content, 0o644)])[0]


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


def mark_of_commit(folder: Path, sha: str, named: Sequence[str]) -> str:
    """The mark that `pack` gives a folder that holds just this commit."""
    return _mark({name: blob for name, (blob, _, _) in _listed(folder, sha, named).items()})


def _listed(folder: Path, sha: str, named: Sequence[str]) -> dict[str, tuple[str, int, int]]:
    """The plain files of a commit among those named, each with git's name for its content, its mode and its size."""
    listed = (_git(folder, "--literal-pathspecs", "ls-tree", "-r", "-l", "-z", "--full-tree", sha, "--", *named)
              if named else b"")
    return _plain(os.fsdecode(listed))


def _plain(listed: str) -> dict[str, tuple[str, int, int]]:
    found = {}
    for line in listed.split("\0"):
        about, _, name = line.partition("\t")
        if name and about.startswith("100") and _goes(name):
            mode, _, blob, size = about.split()
            found[name] = (blob, 0o755 if mode == "100755" else 0o644, int(size))
    return found


def _committed(folder: Path, listed: Mapping[str, tuple[str, int, int]], room: _Room) -> list[tuple[str, bytes, int]]:
    """Those files with their content. git says their sizes first, so none is read where they don't all fit."""
    for _, _, size in listed.values():
        room.fill(size)
    return [(name, _git(folder, "cat-file", "blob", blob), mode) for name, (blob, mode, _) in sorted(listed.items())]


# The picture.


class Screen:
    """A page in its shut container, as a picture. Where it stays open (`live`), clicks, keys, scrolling and steps go in,
    and pictures of what came of them come out. Nothing else passes, so the code in there runs nowhere but there.

    `frames` are those of the last answer, each with its milliseconds, and `picture` is the last of them."""

    def __init__(self, packed: bytes, command: str, address: str, width: int, height: int, path: str = "/",
                 steps: Sequence[Mapping[str, str]] = (), live: bool = False, within: float = WITHIN,
                 image: str = IMAGE, frames: int = 0, every: int = 0, stop: threading.Event | None = None,
                 phone: bool = False) -> None:
        words, why = _local(shutil.which, subprocess.run, None)
        if why:
            raise AeError(why)
        self._docker, self._name = words, f"ae-look-{uuid.uuid4().hex[:12]}"
        asked = {"command": command, "address": address, "path": path, "width": width, "height": height,
                 "steps": list(steps), "size": len(packed), "open": IDLE if live else 0, "frames": frames,
                 "every": every, **({"phone": True} if phone else {})}
        self._program = subprocess.Popen(
            [*words, "run", "--rm", "--interactive", "--init", "--pull", "never", "--log-driver", "none",
             "--name", self._name, "--label", LABEL, *SHUT, image, "python3", "-I", "-c", SCRIPT],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=_environment())
        self.frames: list[tuple[int, bytes]] = []
        over = threading.Event()
        if stop:
            threading.Thread(target=self._until, args=(stop, over), daemon=True).start()
        try:
            self._hear(json.dumps(asked).encode() + b"\n" + packed, within)
        except BaseException:
            self.close()
            raise
        finally:
            over.set()

    def _until(self, stop: threading.Event, over: threading.Event) -> None:
        while not over.is_set():
            if stop.wait(0.2):
                self._program.kill()
                return

    @property
    def picture(self) -> bytes:
        return self.frames[-1][1]

    def _hear(self, said: bytes, within: float) -> None:
        """Say that to it, and keep the pictures that it answers with."""
        clock = threading.Timer(within, self._program.kill)
        clock.start()
        heard, did, size = b"", [], 0
        try:
            try:
                self._program.stdin.write(said)
                self._program.stdin.flush()
            except (OSError, ValueError):
                pass  # it has ended, and what it said first says why
            while size < MOST_SAID and (line := self._program.stdout.readline(MOST_SAID - size)):
                size += len(line)
                if line.startswith(MARK.encode()):
                    heard = line
                    break
                if line.strip() == DID.encode():
                    did.append(line)
        finally:
            clock.cancel()
        self.frames = read_frames(b"".join([*did, heard]))

    def do(self, act: Mapping[str, Any], within: float = 60.0) -> bytes:
        self._hear(json.dumps(act).encode() + b"\n", within)
        return self.picture

    def ended(self) -> bool:
        return self._program.poll() is not None

    def close(self) -> None:
        self._program.kill()  # nothing, if it has ended
        self._program.wait()
        for pipe in (self._program.stdin, self._program.stdout):
            try:
                pipe.close()
            except OSError:
                pass
        # It goes by itself once it ends. This is for one that was cut off.
        try:
            subprocess.run([*self._docker, "rm", "--force", self._name], capture_output=True, timeout=process.QUICK,
                           env=_environment())
        except (OSError, subprocess.TimeoutExpired):
            pass


class NoPicture(AeError):
    """Nothing came of it to see. The first `done` of the steps were done all the same."""

    def __init__(self, problem: str, done: int = 0) -> None:
        super().__init__(problem)
        self.done = done


class Stopped(NoPicture):
    """The container told what went wrong, so its screen may still be open."""


def read_frames(said: bytes) -> list[tuple[int, bytes]]:
    """The pictures in what a container said, each with its milliseconds. An agent's code ran in there, so nothing of it
    is taken on trust."""
    every = said.decode("utf-8", "replace").splitlines()
    done = min(every.count(DID), MOST_STEPS)
    lines = [line for line in every if line.startswith(MARK)]
    try:
        answer = json.loads(lines[-1][len(MARK):])
        if "problem" in answer:
            raise Stopped(str(answer["problem"])[:2000], done)
        told = answer["frames"] if "frames" in answer else [[0, answer["picture"]]]
        frames = [(int(at), base64.b64decode(picture, validate=True)) for at, picture in told[:MOST_FRAMES]]
        if frames and all(picture.startswith(PNG) for _, picture in frames):
            return frames
    except (IndexError, KeyError, TypeError, ValueError, binascii.Error):
        pass
    raise NoPicture("No picture came back from the browser. It may have taken too long.", done)


# Where pictures are kept: with ae's own data, which no agent can read or write.

NAMED = re.compile(r"[0-9a-f]{64}\.png")
TASK = re.compile(r"[\w-]+")
RECORDS = "looks.jsonl"
SHOWN_TO_A_REVIEWER = 6


def _place(data: Path, task: str) -> Path:
    if not TASK.fullmatch(task):
        raise AeError("That isn't a piece of work.")
    return data / "screens" / task


def record(data: Path, task: str, about: Mapping[str, Any], picture: bytes = b"",
           before: Sequence[bytes] = ()) -> None:
    """One try at looking: the picture, or why there's none. `before` are the frames of a movement that it ends."""
    place = _place(data, task)
    place.mkdir(parents=True, exist_ok=True)
    names = []
    for each in (*before, picture) if picture else ():
        names.append(f"{hashlib.sha256(each).hexdigest()}.png")
        (place / names[-1]).write_bytes(each)
    with open(place / RECORDS, "a", encoding="utf-8") as file:
        more = {"frames": names} if before else {}
        file.write(json.dumps({**about, **more, "picture": names[-1] if names else ""}) + "\n")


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
            moving = f", the last of {len(one['frames'])} of a movement" if one.get("frames") else ""
            found.append((f"{one['width']}×{one['height']} of {one['path']}{steps}{moving}{shows}, taken by the {one['by']}",
                          content))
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
    """What one agent can have pictures of. The screen it has open is its own, till `close`."""

    mode: str
    folder: Path  # its worktree, or the copy that it reads
    data: Path  # ae's
    task: str  # without one, as for the lead, nothing is kept
    by: str  # what the agent does
    command: str = ""  # the project's, which starts its page with made-up data
    address: str = ""
    drawings: Sequence[str] = ()  # the files that a designer is asked for, as named in its folder
    files: Sequence[str] = ()  # what the owner named for the page: nothing else of the folder goes in
    also: Sequence[Path] = ()  # folders that have what git doesn't track of those, where this one is a copy
    image: str = IMAGE  # the project's, where its page needs a set-up
    now: Any = None  # what counts now of command, address, files and image, as the owner may say yes to others
    _held: dict[str, Any] = field(default_factory=dict, compare=False, repr=False)
    _lock: Any = field(default_factory=threading.Lock, compare=False, repr=False)

    def about(self) -> str:
        what = "one of the files that you make" if self.drawings else "the project's page, started with made-up data"
        how = (" `steps` click, fill in and press keys first. The screen stays open: with `go_on`, the steps are done on "
               "it as it is now, and without `go_on` it's loaded anew, with your files as they are by then."
               if self.mode == STEER else "")
        has = ("the file you name" if self.drawings
               else f"of your folder only what the owner named for the page ({', '.join(self.files)}), also new files, but "
                    "none that usually holds secrets and no link")
        return (f"Get a picture of {what}, in a browser, at the size you name. It comes with the answer.{how} To judge a "
                f"movement, ask for `frames`: several pictures, one after another. The browser has no network, and {has}.")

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
        takes["go_on"] = {"type": "boolean", "description": "Keep the screen that's open, with nothing loaded anew. Leave "
                                                            "`width`, `height` and `path` out."}
        takes["frames"] = {"type": "integer", "minimum": FEWEST_FRAMES, "maximum": MOST_FRAMES,
                           "description": "So many pictures of a movement, the first right after the last step."}
        takes["every"] = {"type": "integer", "minimum": SOONEST, "maximum": LATEST,
                          "description": f"Milliseconds from one frame to the next. Else {USUALLY}."}
        return {"type": "object", "properties": takes, "additionalProperties": False,
                "required": ["file"] if self.drawings else []}

    def close(self) -> None:
        """The agent has ended."""
        self._held["closed"] = True
        self._shut()

    def _shut(self) -> None:
        screen = self._held.pop("screen", None)
        if screen:
            screen.close()

    def __call__(self, temporary: Path | None, given: Mapping[str, Any]) -> str:
        mode = self.mode
        frames, every = motion_for(given)
        with self._lock:
            self._follow()
            if given.get("go_on"):
                return self._go_on(temporary, mode, given, frames, every)
            return self._load(temporary, mode, given, frames, every)

    def _load(self, temporary: Path | None, mode: str, given: Mapping[str, Any], frames: int, every: int) -> str:
        command, address, only, image = self.command, self.address, (), self.image
        width, height, path, steps = asked_for(given, mode, path_of(address) if address else "/")
        if self.drawings:
            file = given.get("file")
            if file not in self.drawings:
                raise AeError("Name one of the files that you were asked for, as `file`.")
            command, address, path, only = DRAWING_COMMAND, DRAWING_ADDRESS, f"/{quote(file)}", (file,)
            image = IMAGE
        about = {"width": width, "height": height, "path": path, "steps": len(steps), "by": self.by, "shows": _shows(given)}
        self._shut()
        try:
            if why := why_not(image=image) or ("" if command and address and (only or self.files) else NO_PAGE):
                raise AeError(why)
            packed, marks = pack(self.folder, only, self.files, self.also)
            screen = Screen(packed, command, address, width, height, path, steps, live=True, image=image,
                            frames=frames, every=every)
        except (AeError, OSError) as error:
            did = steps[:getattr(error, "done", 0)]
            raise self._failed({**about, "steps": len(did), "did": did}, error) from error
        about = {**about, **marks, "did": steps}
        self._held.update(screen=screen, about=about)
        if self._held.get("closed"):  # the agent ended while it loaded
            self._shut()
        return self._answer(temporary, about, screen.frames)

    def _go_on(self, temporary: Path | None, mode: str, given: Mapping[str, Any], frames: int, every: int) -> str:
        screen, about = self._held.get("screen"), self._held.get("about")
        if not screen or screen.ended():
            self._shut()
            raise AeError(NOT_OPEN)
        if given.get("path"):
            raise AeError("`go_on` keeps the screen as it is, so leave `path` out.")
        *_, steps = asked_for({"width": about["width"], "height": about["height"], "steps": given.get("steps")}, mode)
        did = [*about["did"], *steps]
        now = {**about, "did": did, "steps": len(did), "shows": _shows(given)}
        try:
            screen.do({"steps": steps, "frames": frames, "every": every}, within=WITHIN)
        except Stopped as error:
            did = [*about["did"], *steps[:error.done]]
            self._held["about"] = {**about, "did": did, "steps": len(did)}
            self._keep({**now, "did": did, "steps": len(did), "why": str(error)})
            raise AeError(str(error), f"The screen is still open, with {error.done} of those steps done. See it with `go_on` "
                                      "and no steps, or leave `go_on` out to load it anew.") from error
        except (AeError, OSError) as error:
            self._shut()
            did = [*about["did"], *steps[:getattr(error, "done", 0)]]
            raise self._failed({**now, "did": did, "steps": len(did)}, error) from error
        self._held["about"] = now
        return self._answer(temporary, now, screen.frames)

    def _follow(self) -> None:
        """A screen that was opened the old way is shut, so that nothing taken back stays in it."""
        if not self.now:
            return
        new = self.now()
        if new != (self.command, self.address, list(self.files), self.image):
            self._shut()
            self.command, self.address, self.files, self.image = new

    def _keep(self, about: Mapping[str, Any], pictures: Sequence[bytes] = ()) -> None:
        if self.task:
            record(self.data, self.task, about, pictures[-1] if pictures else b"", pictures[:-1])

    def _failed(self, about: Mapping[str, Any], error: Exception) -> AeError:
        self._keep({**about, "why": str(error)})
        return AeError(str(error), "Don't try another way. Go on without it, and say in `unchecked` that you haven't "
                                   "seen it.")

    def _answer(self, temporary: Path | None, about: Mapping[str, Any], frames: Sequence[tuple[int, bytes]]) -> str:
        pictures = [picture for _, picture in frames]
        self._keep({**about, "why": ""}, pictures)
        places = ", ".join(str(hand_over(temporary, picture)) for picture in pictures) if temporary else ""
        if len(frames) == 1:
            said = (f"The picture is in {places}. It comes with this answer too." if places
                    else "The picture comes with this answer.")
        else:
            said = (f"{len(frames)} frames, taken {', '.join(str(at) for at, _ in frames)} ms after the first began, come "
                    "with this answer in that order." + (f" They're also in {places}." if places else ""))
        return sessions.Pictured(said, pictures)


def _shows(given: Mapping[str, Any]) -> str:
    shows = given.get("shows")
    return shows.strip()[:500] if isinstance(shows, str) else ""
