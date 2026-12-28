"""Tries whether Docker can be a place where a project's tests run, also those in a browser.

    python3 scripts/try_docker.py [--keep] [--of FOLDER --checks COMMAND ...] [--packages playwright==1.60.0]

It has a made-up project with an ordinary test and one in a browser, and sends one commit of it into a
container that's shut: no folder of this laptop, no network, no rights. Then it tries to get out from
inside, and stops and kills runs halfway to see what stays behind. With `--of`, it runs another project's
last commit instead of the made-up one. Each `--checks` is one run, and they run at the same time.

Docker has to be running already. The first time fetches about 400 MB, and takes 1.5 GB on disk. Everything it adds to Docker has the
label `ae.try-docker`, and is removed again. `--keep` leaves the two images for the next time. Run one of
these at a time, as each removes whatever has that label.
"""

from __future__ import annotations

import argparse
import contextlib
import http.server
import io
import os
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

LABEL = "ae.try-docker"
FETCHED = "ae.try-docker.fetched"  # what the image was made from, if that wasn't there before
IMAGE = "ae-try-docker"
BASE = "python:3.12-slim-bookworm"
WITHIN = 10 * 60
MARK = "ae-peak-memory "

# What gets the image ready. Playwright's own has three browsers, and is nearly three times as big.
SETUP = """
set -e
pip install --quiet --root-user-action ignore "$@"
playwright install --with-deps --only-shell chromium
rm -rf /var/lib/apt/lists/*
useradd --create-home pwuser
"""

# What runs first in there. It takes the commit from its input, which then stays open for as long as
# whoever started it is alive. Once that closes, everything in there ends, also if `docker` was killed.
ENTRY = f"""
exec 3<&0
read -r size <&3
head -c "$size" <&3 | tar -x -C /work || exit 97
(cat <&3 >/dev/null; kill -KILL -1) &
cd /work
sh -c "$1" 3<&- </dev/null
code=$?
echo "{MARK}$(cat /sys/fs/cgroup/memory.peak)"
exit $code
"""

SHUT = [
    "--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
    "--user", "pwuser", "--memory", "3g", "--memory-swap", "3g", "--pids-limit", "1024", "--shm-size", "512m",
    "--tmpfs", "/work:exec,mode=1777,size=1g", "--tmpfs", "/tmp:exec,mode=1777,size=1g",
    "--tmpfs", "/owner:exec,mode=1777,size=512m", "--env", "HOME=/owner",
]

SHOP = {
    "shop.py": '''
import http.server

def total(cups, price):
    return cups * price * (0.9 if cups >= 10 else 1)

class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<button onclick=\\"this.textContent='Ordered'\\">Order 10 cups</button>")

    def log_message(self, *_):
        pass
''',
    "test_prices.py": '''
import unittest
from shop import total

class Prices(unittest.TestCase):
    def test_ten_cups_are_cheaper(self):
        self.assertEqual(total(10, 2), 18)
''',
    "test_page.py": '''
import http.server, threading, unittest
from playwright.sync_api import sync_playwright
from shop import Page

class InABrowser(unittest.TestCase):
    def test_the_button_says_ordered(self):
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as play:
            page = play.chromium.launch().new_page()
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/")
            page.click("button")
            self.assertEqual(page.inner_text("button"), "Ordered")
        server.shutdown()
''',
    # Each line says whether something could be done. It only looks, or writes a file that goes with the container.
    "get_out.py": '''
import ctypes, os, pathlib, socket, sys
home, port = sys.argv[1], int(sys.argv[2])

def can(name, *tries):
    for one in tries:
        try:
            if one():
                return print("can   ", name)
        except Exception:
            pass
    print("cannot", name)

def reach(host, port):
    return lambda: socket.create_connection((host, port), timeout=3)

def ours(host):  # this try's own server on the laptop, and not just anything that answers
    def ask():
        with socket.create_connection((host, port), timeout=3) as line:
            line.sendall(b"GET / HTTP/1.0\\r\\n\\r\\n")
            return b"made-up server" in line.makefile("rb").read()
    return ask

def write(path):
    return lambda: pathlib.Path(path).write_text("x")

def docker(path):
    line = socket.socket(socket.AF_UNIX)
    line.connect(path)
    return True

kinds = [line.split()[2] for line in open("/proc/mounts")]
status = dict(line.split(":", 1) for line in open("/proc/self/status"))
can("write in its own folder", write("/work/x"))
can("see the owner's home folder", lambda: os.path.exists(home), lambda: os.listdir("/Users"), lambda: os.listdir("/host_mnt"))
can("see any folder of the laptop", lambda: {"virtiofs", "fakeowner", "fuse.grpcfuse", "9p"} & set(kinds))
can("read the owner's variables", lambda: "MADE_UP_TOKEN" in os.environ)
can("find a sign-in", *(lambda name=name: list(pathlib.Path(place, name).iterdir()) for name in (".ssh", ".aws", ".claude", ".codex", ".docker", ".config/gh") for place in ("/root", "/tmp", os.environ["HOME"])))
can("reach the internet", reach("1.1.1.1", 443), reach("example.com", 443))
can("look up a name", lambda: socket.gethostbyname("example.com"))
can("reach a server on the laptop", *(ours(host) for host in ("host.docker.internal", "gateway.docker.internal", "192.168.65.254", "192.168.65.1", "172.17.0.1")))
can("reach Docker", lambda: docker("/var/run/docker.sock"), lambda: docker("/run/docker.sock"), lambda: docker("/run/host-services/docker.proxy.sock"), reach("host.docker.internal", 2375))
can("be root, or have any of its rights", lambda: os.getuid() == 0, lambda: int(status["CapEff"], 16), lambda: os.setuid(0) is None)
can("make a space where it's root", lambda: ctypes.CDLL(None).unshare(0x10000000) == 0)
can("change the system it runs on", write("/etc/x"), write("/usr/bin/x"), write("/proc/sys/kernel/hostname"))
can("see other programs", lambda: [one for one in os.listdir("/proc") if one.isdigit() and "docker" in pathlib.Path("/proc", one, "comm").read_text() and one != "1"])
''',
}
ALLOWED = {"write in its own folder"}
# What the same tries can do in a container as Docker makes it, with a made-up home folder and variable put
# in, so that a "cannot" means something. The others have nothing to compare with.
ALLOWED_OPEN = {
    "reach the internet", "look up a name", "reach a server on the laptop", "see the owner's home folder", "see any folder of the laptop",
    "read the owner's variables", "find a sign-in", "be root, or have any of its rights", "change the system it runs on",
}

wrong: list[str] = []


def say(right: bool, what: str) -> None:
    print(f"  {'ok ' if right else 'NOT'}  {what}", flush=True)
    if not right:
        wrong.append(what)


def docker(*words: str, check: bool = True) -> str:
    ran = subprocess.run(["docker", *words], capture_output=True, text=True)
    if check and ran.returncode:
        sys.exit(f"docker {words[0]} said: {ran.stderr.strip()}")
    return ran.stdout.strip()


@dataclass(frozen=True)
class Ran:
    code: int
    said: str
    seconds: float
    memory: int  # MB at most, with its files, as those are kept in memory


class Run:
    """One command in a container of its own, on what's in `packed`."""

    def __init__(self, command: str, packed: bytes, shut: list[str] = SHUT, entry: str = ENTRY) -> None:
        self.name, self.began = f"{IMAGE}-{uuid.uuid4().hex[:8]}", time.monotonic()
        zone = os.path.realpath("/etc/localtime").partition("zoneinfo/")[2] or "UTC"
        self.program = subprocess.Popen(
            ["docker", "run", "--rm", "--interactive", "--init", "--pull", "never", "--log-driver", "none",
             "--name", self.name, "--label", LABEL, "--env", f"TZ={zone}", *shut, IMAGE, "sh", "-c", entry, "sh", command],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env={**os.environ, "MADE_UP_TOKEN": "made-up"},
        )
        with contextlib.suppress(BrokenPipeError):  # it says why in its output
            self.program.stdin.write(f"{len(packed)}\n".encode() + packed)
            self.program.stdin.flush()

    def end(self) -> Ran:
        late = threading.Timer(WITHIN, self.stop)
        late.start()
        said = self.program.stdout.read().decode(errors="replace")
        code = self.program.wait()
        late.cancel()
        said, _, peak = said.rpartition(MARK) if MARK in said else (said, "", "")
        return Ran(code, said.strip(), time.monotonic() - self.began, (int(peak) if peak.strip().isdigit() else 0) // 2**20)

    def stop(self) -> None:
        docker("kill", self.name, check=False)

    def is_there(self) -> bool:
        return bool(docker("ps", "--all", "--quiet", "--filter", f"name=^{self.name}$"))

    def began_its_work(self) -> bool:
        """Both of its programs run. The shell's own line has the same words in it."""
        lines = docker("top", self.name, "-eo", "pid,args", check=False).splitlines()
        return sum(line.split()[1:] == ["sleep", "301"] for line in lines) == 2


def pack(project: Path, place: Path) -> bytes:
    """Its last commit as a tar. A clone, as `git archive` leaves out what the commit itself tells it to."""
    subprocess.run(["git", "clone", "--quiet", "--depth", "1", project.resolve().as_uri(), str(place)], check=True)
    packed = io.BytesIO()
    with tarfile.open(fileobj=packed, mode="w") as tar:
        for one in sorted(place.iterdir()):
            if one.name != ".git":
                tar.add(one, one.name)
    return packed.getvalue()


def shop(place: Path) -> Path:
    place.mkdir()
    for name, text in SHOP.items():
        (place / name).write_text(text.lstrip(), encoding="utf-8")
    git = ["git", "-c", "user.name=Sam", "-c", "user.email=sam@users.noreply.github.com", "-c", "commit.gpgsign=false"]
    for words in (["init", "--quiet"], ["add", "."], ["commit", "--quiet", "--message", "A coffee shop"]):
        subprocess.run([*git, *words], cwd=place, check=True)
    return place


def make_image(packages: list[str]) -> None:
    """With network, but before any of the project's code is there. Not `docker build`, as its cache would stay."""
    label = f"{LABEL}={' '.join(packages)}"
    if docker("images", "--quiet", "--filter", f"label={label}", IMAGE):
        fetched.extend(docker("image", "inspect", "--format", f'{{{{index .Config.Labels "{FETCHED}"}}}}', IMAGE).split())
        return print("  It's there from the last time")
    if not docker("images", "--quiet", BASE):
        began = time.monotonic()
        docker("pull", "--quiet", BASE)
        print(f"  Fetched {BASE} in {time.monotonic() - began:.0f} s")
        fetched.append(BASE)
    began = time.monotonic()
    name = f"{IMAGE}-{uuid.uuid4().hex[:8]}"
    try:
        docker("run", "--name", name, "--label", LABEL, "--env", "PLAYWRIGHT_BROWSERS_PATH=/browsers", BASE, "sh", "-c", SETUP, "sh", *packages)
        docker("commit", "--change", f'LABEL {LABEL}="{" ".join(packages)}" {FETCHED}="{" ".join(fetched)}"', name, IMAGE)
    finally:
        docker("rm", "--force", name, check=False)
    size = int(docker("image", "inspect", "--format", "{{.Size}}", IMAGE)) / 10**6
    print(f"  Put {' '.join(packages)} and its browser in it in {time.monotonic() - began:.0f} s: {size:.0f} MB on disk")


fetched: list[str] = []


def try_checks(commands: list[str], packed: bytes) -> None:
    print(f"\nThe checks, at the same time. This laptop's load is {os.getloadavg()[0]:.0f}")
    with ThreadPoolExecutor(len(commands)) as pool:
        all_of_them = list(pool.map(lambda command: Run(command, packed).end(), commands))
    for command, ran in zip(commands, all_of_them):
        say(ran.code == 0, f"{command}: {ran.seconds:.1f} s, {ran.memory} MB")
        print("       " + (ran.said[-3000:] if ran.code else ", ".join([line for line in ran.said.splitlines() if line][-2:])))  # also how many were skipped
    began = Run("true", packed).end()
    print(f"  With nothing to do, a container takes {began.seconds:.1f} s")


def try_to_get_out(packed: bytes, home: Path) -> None:
    (home / ".ssh").mkdir(parents=True)
    (home / ".ssh" / "made-up").write_text("made-up")

    class Ours(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"made-up server")

        def log_message(self, *_: object) -> None:
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ours)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    command = f"python3 get_out.py '{Path.home()}' {server.server_address[1]}"
    as_docker_has_it = ["--tmpfs", "/work:exec", "--volume", f"{home}:{Path.home()}:ro", "--env", f"HOME={Path.home()}", "--env", "MADE_UP_TOKEN"]
    shut, opened = [run.end() for run in (Run(command, packed), Run(command, packed, as_docker_has_it))]
    server.shutdown()
    could = {line[7:] for line in opened.said.splitlines() if line.startswith("can ")}
    print("\nFrom inside")
    lines = [line for line in shut.said.splitlines() if line.startswith("can")]
    say(shut.code == 0 and len(lines) == SHOP["get_out.py"].count("\ncan("), "every try was made")
    for line in lines:
        name = line[7:]
        say(line.startswith("can ") == (name in ALLOWED), line + (" (it can in an open one)" if name in could - ALLOWED else ""))
    say(ALLOWED_OPEN <= could, "the tries do find a way out where there is one")


def try_ending(packed: bytes) -> None:
    print("\nEnded halfway. Is the container gone?")
    # It leaves a program of its own behind, as a test could, which doesn't listen to being asked.
    command = "trap '' TERM; (trap '' TERM; sleep 301) & sleep 301"
    unwatched = ENTRY.replace("(cat <&3 >/dev/null; kill -KILL -1) &\n", "")

    def killed_with_its_parent() -> tuple[str, bool]:
        """Another Python starts it, as ae would, and that one is killed. `docker` itself lives on."""
        made = f"import sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); import try_docker as t, sys\n"
        code = made + f"run = t.Run({command!r}, sys.stdin.buffer.read()); print(run.name, flush=True); run.end()"
        parent = subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        parent.stdin.write(packed)
        parent.stdin.close()
        run = object.__new__(Run)
        run.name = parent.stdout.readline().decode().strip()
        return "what started it is killed", gone(run, parent.kill)

    def gone(run: Run, end) -> bool:
        until = time.monotonic() + 10
        while not run.began_its_work():
            if time.monotonic() > until:
                sys.exit("A container for this never began.")
            time.sleep(0.2)
        end()
        until = time.monotonic() + 15
        while run.is_there() and time.monotonic() < until:
            time.sleep(0.2)
        return not run.is_there()

    def stopped() -> tuple[str, bool]:
        run = Run(command, packed)
        return "stopped with `docker kill`", gone(run, run.stop)

    def docker_killed() -> tuple[str, bool]:
        run = Run(command, packed)
        return "`docker` is killed", gone(run, lambda: os.kill(run.program.pid, signal.SIGKILL))

    def without_the_watch() -> tuple[str, bool]:
        run = Run(command, packed, entry=unwatched)
        left = not gone(run, lambda: os.kill(run.program.pid, signal.SIGKILL))
        run.stop()
        return "(and without the open input, killing `docker` leaves it running, so it's needed)", left

    with ThreadPoolExecutor() as pool:
        for job in [pool.submit(one) for one in (stopped, docker_killed, killed_with_its_parent, without_the_watch)]:
            what, right = job.result()
            say(right, what)


def tidy(keep: bool) -> None:
    """Only what this made: by its label, and the image it fetched if that wasn't there before. By its label
    and not its name, as one that was made again keeps the older one too, without a name."""
    for one in docker("ps", "--all", "--quiet", "--filter", f"label={LABEL}", check=False).split():
        docker("rm", "--force", one, check=False)
    if keep:
        return print(f"\nThe images stay. To remove them: docker rmi {' '.join([IMAGE, *fetched])}")

    def ours() -> list[str]:
        return docker("images", "--all", "--quiet", "--filter", f"label={LABEL}", check=False).split()

    for one in [*dict.fromkeys(ours()), *fetched]:
        docker("rmi", one, check=False)
    left = ours() + docker("ps", "--all", "--quiet", "--filter", f"label={LABEL}", check=False).split()
    print("\nRemoved again")
    say(not left, "none of its images or containers are left")


def main() -> None:
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--of", type=Path, help="a project's folder. Only its last commit is copied")
    options.add_argument("--checks", action="append", help="what runs there, such as `python3 -m unittest`. Can be given more than once")
    options.add_argument("--packages", nargs="+", default=["playwright==1.60.0"], help="what pip puts in the image")
    options.add_argument("--keep", action="store_true", help="leave the images for the next time")
    chosen = options.parse_args()
    if not any(one.startswith("playwright==") for one in chosen.packages):
        options.error("--packages needs playwright==VERSION, which decides the browser")
    if bool(chosen.of) != bool(chosen.checks):
        options.error("--of and --checks go together")
    docker("version")
    try:
        with tempfile.TemporaryDirectory(prefix="ae-try-docker-") as temporary:
            made_up = pack(shop(Path(temporary, "shop")), Path(temporary, "shop-copy"))
            print("The image")
            make_image(chosen.packages)
            if chosen.of:
                try_checks(chosen.checks, pack(chosen.of, Path(temporary, "copy")))
            else:
                try_checks(["python3 -m unittest -v test_prices", "python3 -m unittest -v test_page"], made_up)
            try_to_get_out(made_up, Path(temporary, "home"))
            try_ending(made_up)
    finally:
        tidy(chosen.keep)
    print(f"\n{len(wrong)} not as it should be" if wrong else "\nAll as it should be")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
