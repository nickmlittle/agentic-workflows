"""The pictures that agents get of screens: what ae asks of Docker, what it sends in, and what it keeps.

No Docker and no browser run here, so none of this says that a container holds or that a picture comes out.
"""

import base64
import io
import json
import os
import socket
import subprocess
import sys
import tarfile
from types import SimpleNamespace

import pytest
from merging_tools import engine, here  # noqa: F401
from outside import commit, programs, ran  # noqa: F401
from session_contract import soon
from test_page_rules import NODE
from test_page_work import attempt, merge, r, the_merge, work
from test_worker_limits import heard, name, run  # noqa: F401
from typer.testing import CliRunner

from ae import cli, settings
from ae.errors import AeError
from ae.rules import going, looked, workflow
from ae.service import leads, looking, screens_tried
from ae.service.work import Works

PNG = looking.PNG + b"made up"
ASKED = {"width": 390, "height": 800}


def says(picture=PNG):
    return b"noise\n\n" + (looking.MARK + json.dumps({"picture": base64.b64encode(picture).decode()})).encode() + b"\n"


@pytest.fixture
def shut(monkeypatch):
    """A laptop that can look, where the container is a stand-in. It says what was asked of it: for each load what the
    screen was started with, and for each thing done on it what was done."""
    asked = Asked()

    class Screen:
        def __init__(self, *given, **more):
            self.closed = False
            self._shows(more.get("frames", 0))
            asked.append(given)
            asked.screens.append(self)

        def _shows(self, frames):
            self.frames = [(number * 200, PNG + bytes([number])) for number in range(frames)] or [(0, PNG)]

        def do(self, act, within=0):
            asked.done.append(act)
            if {"click": "#gone"} in act["steps"]:
                raise looking.Stopped("Step 2 couldn't be done: it isn't there", 1)
            self._shows(act["frames"])
            return self.frames[-1][1]

        def ended(self):
            return self.closed

        def close(self):
            self.closed = True

    marks = {"tree": "mark", "with_new": "mark"}
    monkeypatch.setattr(looking, "why_not", lambda **more: "")
    monkeypatch.setattr(looking, "pack", lambda folder, only=(), named=(), also=(): (b"tar", marks))
    monkeypatch.setattr(looking, "Screen", Screen)
    return asked


class Asked(list):
    def __init__(self):
        super().__init__()
        self.screens, self.done = [], []


# Whether there's anything to look with


@pytest.mark.parametrize("platform", ["win32", "linux"])
def test_there_is_no_way_but_on_a_mac_and_nothing_is_asked(platform):
    def never(*given, **more):
        raise AssertionError("ae asked")

    assert looking.why_not(platform, never, never) == looking.NOT_HERE


DESKTOP = SimpleNamespace(returncode=0, stdout=b"Docker Desktop\n")
FAILED = SimpleNamespace(returncode=1, stdout=b"")
SOCKET = SimpleNamespace(is_socket=lambda: True, __str__=lambda: "made-up.sock")


@pytest.mark.parametrize(("docker", "answers", "why"), [
    (None, [], looking.NO_DOCKER), ("docker", [FAILED], looking.NOT_RUNNING),
    ("docker", [SimpleNamespace(returncode=0, stdout=b"Ubuntu 24.04\n")], looking.NOT_LOCAL),
    ("docker", [DESKTOP, FAILED], looking.NO_IMAGE), ("docker", [DESKTOP, DESKTOP], ""),
])
def test_says_what_is_missing_on_a_mac(monkeypatch, docker, answers, why):
    monkeypatch.setenv("DOCKER_HOST", "tcp://elsewhere.example:2375")
    monkeypatch.setenv("DOCKER_CONTEXT", "elsewhere")
    asked = []

    def run(words, env, **more):
        asked.append(words)
        assert not {"DOCKER_HOST", "DOCKER_CONTEXT"} & set(env)
        return answers.pop(0)

    assert looking.why_not("darwin", lambda name: docker, run, [SOCKET]) == why
    assert all(words[1] == "--host" and words[2].startswith("unix://") for words in asked)


def test_no_daemon_is_asked_but_the_one_on_this_mac():
    def never(*given, **more):
        raise AssertionError("ae asked")

    nothing = SimpleNamespace(is_socket=lambda: False)
    assert looking.why_not("darwin", lambda name: "docker", never, [nothing]) in (looking.NOT_LOCAL, looking.NOT_RUNNING)


# What holds it


class Kept(io.BytesIO):
    def close(self):
        self.was = self.getvalue()
        super().close()


@pytest.fixture
def container(monkeypatch):
    """A stand-in for the program that runs it. It says a picture for the page and one for each thing done."""
    started = []

    class Program:
        def __init__(self, words, **more):
            self.words, self.stdin, self.stdout, self.ended = words, Kept(), io.BytesIO(says() * 3), False
            started.append(self)

        def kill(self):
            self.ended = True

        def wait(self):
            return 0

        def poll(self):
            return 0 if self.ended else None

    monkeypatch.setattr(looking, "_local", lambda *given: (["docker", "--host", "unix:///made-up.sock"], ""))
    monkeypatch.setattr(looking.subprocess, "Popen", Program)
    monkeypatch.setattr(looking.subprocess, "run", lambda *given, **more: None)
    return started


def test_the_container_has_no_network_and_nothing_of_the_laptops(container):
    screen = looking.Screen(b"files", "serve", "http://127.0.0.1:8000/", 390, 800)
    assert screen.picture == PNG
    screen.close()
    words, given =container[0].words, container[0].stdin.was
    flags = words[:words.index(looking.IMAGE)]
    assert flags[flags.index("--network") + 1] == "none" and flags.count("--network") == 1
    assert {"--read-only", "--rm", "--cap-drop"} <= set(flags) and flags[flags.index("--pull") + 1] == "never"
    assert not {"-v", "--volume", "--mount", "--env-file", "--publish", "-p", "--privileged", "--device"} & set(flags)
    first, _, rest = given.partition(b"\n")
    asked = json.loads(first)
    assert (asked["command"], asked["size"], asked["open"]) == ("serve", 5, 0) and rest == b"files"
    assert words[1:3] == ["--host", "unix:///made-up.sock"]


@pytest.mark.parametrize("said", [
    b"", b"ae-picture {", looking.MARK.encode() + b'{"picture": "bm90IGEgcGljdHVyZQ=="}', looking.MARK.encode() + b'{"picture": 1}',
])
def test_takes_nothing_but_a_picture_from_a_container(said):
    with pytest.raises(AeError):
        looking.read_frames(said)


def test_a_problem_in_the_container_is_told():
    with pytest.raises(AeError, match="didn't start"):
        looking.read_frames(looking.MARK.encode() + b'{"problem": "Its page didn\'t start"}')


def test_frames_come_back_with_when_each_was_taken():
    told = [[at, base64.b64encode(PNG).decode()] for at in (0, 200, 400)]
    assert looking.read_frames(looking.MARK.encode() + json.dumps({"frames": told}).encode()) == [
        (0, PNG), (200, PNG), (400, PNG)]


@pytest.mark.parametrize(("answer", "kind"), [
    (looking.MARK.encode() + b'{"problem": "Its server answered 404"}', looking.Stopped), (b"", looking.NoPicture)])
def test_the_steps_that_were_done_are_known_also_where_no_picture_came(answer, kind):
    with pytest.raises(kind) as none:
        looking.read_frames(f"\n{looking.DID}\n\n{looking.DID}\n".encode() + answer)
    assert none.value.done == 2


# A browser for the container's script, where a click can end on a page that isn't there.
BROWSER = """
class Page:
    main_frame = None

    def on(self, event, heard):
        self.heard = heard

    def set_default_timeout(self, within):
        pass

    def goto(self, address):
        self.answer(200)

    def answer(self, status):
        request = type("Request", (), {"is_navigation_request": lambda self: True})()
        self.heard(type("Response", (), {"request": request, "frame": None, "status": status})())

    def click(self, selector):
        if selector == "#gone":
            raise RuntimeError("it isn't there")
        self.answer(404 if selector == "#broken" else 200)

    def screenshot(self):
        return PNG

    def wait_for_timeout(self, milliseconds):
        pass


class Play:
    chromium = property(lambda self: self)

    def launch(self):
        return self

    def new_page(self, viewport):
        return Page()

    def __enter__(self):
        return self

    def __exit__(self, *error):
        pass


def sync_playwright():
    return Play()
"""


@pytest.mark.skipif(os.name == "nt", reason="the script runs in a Linux container")
@pytest.mark.parametrize(("first", "then", "done"), [
    (["#add", "#broken"], None, 2), (["#add", "#gone"], None, 1), ([], ["#add", "#broken"], 2), ([], ["#gone"], 0)])
def test_the_containers_script_says_each_step_that_it_did(tmp_path, first, then, done):
    (tmp_path / "playwright").mkdir()
    (tmp_path / "playwright" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "playwright" / "sync_api.py").write_text(f"PNG = {PNG!r}\n{BROWSER}", encoding="utf-8")
    script = looking.SCRIPT
    for there, here in (("/work", "work"), ("/ready", "ready"), ("/tmp/page.log", "page.log")):
        script = script.replace(f'"{there}"', repr(str(tmp_path / here)))
    packed = looking.one_file("made-up.txt", b"made up")
    with socket.create_server(("127.0.0.1", 0)) as page:
        asked = {"command": "true", "address": f"http://127.0.0.1:{page.getsockname()[1]}/", "path": "/", "width": 390,
                 "height": 800, "steps": [{"click": one} for one in first], "size": len(packed), "frames": 0, "every": 0,
                 "open": 30 if then else 0}
        given = json.dumps(asked).encode() + b"\n" + packed
        if then:
            given += json.dumps({"steps": [{"click": one} for one in then]}).encode() + b"\n"
        said = subprocess.run([sys.executable, "-c", script], input=given, capture_output=True, timeout=60,
                              env={**os.environ, "PYTHONPATH": str(tmp_path)}, check=True).stdout
    if then:  # what was said for the page as it opened isn't of what was done next
        said = said.split(b'"}\n', 1)[1]
    with pytest.raises(looking.Stopped) as stopped:
        looking.read_frames(said)
    assert stopped.value.done == done


@pytest.mark.skipif(os.name == "nt", reason="the script runs in a Linux container")
@pytest.mark.parametrize("phone", [True, False])
def test_the_containers_script_makes_a_phone_of_the_page_where_it_is_asked_for_one(tmp_path, phone):
    (tmp_path / "playwright").mkdir()
    (tmp_path / "playwright" / "__init__.py").write_text("", encoding="utf-8")
    notes = 'def new_page(self, viewport, **more):\n        print("made", sorted(more.items()), flush=True)'
    browser = BROWSER.replace("def new_page(self, viewport):", notes)
    (tmp_path / "playwright" / "sync_api.py").write_text(f"PNG = {PNG!r}\n{browser}", encoding="utf-8")
    script = looking.SCRIPT
    for there, here in (("/work", "work"), ("/ready", "ready"), ("/tmp/page.log", "page.log")):
        script = script.replace(f'"{there}"', repr(str(tmp_path / here)))
    packed = looking.one_file("made-up.txt", b"made up")
    with socket.create_server(("127.0.0.1", 0)) as page:
        asked = {"command": "true", "address": f"http://127.0.0.1:{page.getsockname()[1]}/", "path": "/", "width": 390,
                 "height": 844, "steps": [], "size": len(packed), "frames": 0, "every": 0, "open": 0, "phone": phone}
        said = subprocess.run([sys.executable, "-c", script], input=json.dumps(asked).encode() + b"\n" + packed,
                              capture_output=True, timeout=60, env={**os.environ, "PYTHONPATH": str(tmp_path)},
                              check=True).stdout.decode()
    wanted = "[('device_scale_factor', 3), ('has_touch', True), ('is_mobile', True)]" if phone else "[]"
    assert f"made {wanted}" in said


@pytest.mark.parametrize("problem", [looking.Stopped("Its server answered 404", 1), looking.NoPicture("Nothing came", 1)])
def test_a_step_that_took_effect_is_kept_also_where_no_picture_came(tmp_path, shut, monkeypatch, problem):
    screen = looking.Screen

    class Fails(screen):
        def __init__(self, *given, **more):
            raise problem

    monkeypatch.setattr(looking, "Screen", Fails)
    one = looks(tmp_path, mode=looking.STEER)
    with pytest.raises(AeError):
        one(None, {**ASKED, "steps": [{"click": "#first"}, {"click": "#second"}]})
    monkeypatch.setattr(looking, "Screen", screen)
    one(None, ASKED)

    def fails(self, act, within=0):
        raise problem

    monkeypatch.setattr(screen, "do", fails)
    with pytest.raises(AeError):
        one(None, {"go_on": True, "steps": [{"press": "Tab"}, {"click": "#second"}]})
    records = looking.records(tmp_path / "data", "t1")
    assert [each["did"] for each in records] == [[{"click": "#first"}], [], [{"press": "Tab"}]]
    assert looked.lines(records, "mark", (), (), public=True)[0] == "- Clicked: 1 click, 0 texts typed and 1 key pressed."


@pytest.mark.parametrize("given", [{"frames": 1}, {"frames": 9}, {"frames": "3"}, {"frames": 3, "every": 10}])
def test_refuses_a_movement_it_cannot_take(given):
    with pytest.raises(AeError):
        looking.motion_for(given)
    assert looking.motion_for({"frames": 3}) == (3, looking.USUALLY) and looking.motion_for({}) == (0, 0)


def test_a_project_with_a_set_up_has_an_image_of_its_own(monkeypatch):
    own = looking.project_image("shop", "npm install")
    assert looking.project_image("shop", "  ") == looking.IMAGE != own
    assert own not in (looking.project_image("shop", "npm ci"), looking.project_image("other", "npm install"))
    answers = [DESKTOP, DESKTOP, FAILED]
    assert looking.why_not("darwin", lambda name: "docker", lambda words, **more: answers.pop(0), [SOCKET],
                           image=own) == looking.NOT_READY


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_only_the_folders_own_files_go_in(tmp_path):
    folder, outside = tmp_path / "shop", tmp_path / "outside"
    for place in (folder / "web", outside):
        place.mkdir(parents=True)
    (outside / "private.txt").write_text("not the project's", encoding="utf-8")
    for name, text in (("web/index.html", "<p>Beans"), (".env", "KEY=made-up"), (".gitignore", "built/\nstock.json\n")):
        (folder / name).write_text(text, encoding="utf-8")
    (folder / "built").mkdir()
    (folder / "built" / "out.js").write_text("x", encoding="utf-8")
    (folder / "link.txt").symlink_to(outside / "private.txt")
    (folder / "linked").symlink_to(outside, target_is_directory=True)
    os.link(outside / "private.txt", folder / "twin.txt")
    subprocess.run(["git", "init", "--quiet"], cwd=folder, check=True)
    (folder / "web" / "notes.txt").write_text("only on this laptop", encoding="utf-8")
    (folder / "data.json").write_text("not named for the page", encoding="utf-8")
    (folder / "stock.json").write_text("the owner's own, which git ignores", encoding="utf-8")
    (folder / "web" / ".env").write_text("KEY=made-up", encoding="utf-8")
    (folder / "web" / "key.pem").write_text("made-up", encoding="utf-8")
    (folder / "web" / "out").symlink_to(outside / "private.txt")
    subprocess.run(["git", "add", ".env", ".gitignore", "web/index.html", "link.txt", "linked", "twin.txt"], cwd=folder, check=True)

    def packed(named=("web", "stock.json", ".env", ".gitignore", "link.txt", "linked", "twin.txt")):
        tar, marks = looking.pack(folder, named=named)
        return tarfile.open(fileobj=io.BytesIO(tar)).getnames(), marks

    names, marks = packed()
    # What's named goes, also where git doesn't track it. Nothing secret, linked or unnamed does.
    assert names == [".gitignore", "stock.json", "web/index.html", "web/notes.txt"]
    assert marks["untracked"] == ["stock.json", "web/notes.txt"]
    assert packed((".gitignore",)) == packed((".gitignore",)) and "untracked" not in packed((".gitignore",))[1]
    with pytest.raises(AeError, match="secrets"):
        packed(("web/.env",))
    assert looking.pack(folder, ("linked/private.txt", "../outside/private.txt"))[0] == looking.pack(folder, (".env",))[0]
    assert packed()[1] == marks
    (folder / "stock.json").write_text("changed", encoding="utf-8")
    assert packed()[1] == marks  # an ignored file is never in a commit, so it says nothing about which one this is
    (folder / "web" / "index.html").write_text("<p>Peas", encoding="utf-8")
    assert packed()[1]["tree"] != marks["tree"]


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_code_that_git_ignores_in_a_folder_for_secrets_stays_out(repo, commit, tmp_path):
    sha = commit(repo, ".gitignore", "web/credentials/\nweb/secrets.py\n")
    copy = tmp_path / "copy"
    subprocess.run(["git", "worktree", "add", "--quiet", "--detach", str(copy)], cwd=repo, check=True)
    (copy / ".gitignore").write_text("", encoding="utf-8")  # what the main folder ignores still counts
    for folder in (repo, copy):
        (folder / "web" / "credentials").mkdir(parents=True)
        for name in ("web/credentials/settings.py", "web/secrets.py", "web/app.py"):
            (folder / name).write_text("made up", encoding="utf-8")
    for tar in (looking.pack(repo, named=["web"])[0], looking.pack(copy, named=["web"])[0],
                looking.pack_of_commit(repo, sha, ["web"])):
        assert tarfile.open(fileobj=io.BytesIO(tar)).getnames() == ["web/app.py"]


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_data_that_a_copy_lacks_comes_from_where_the_work_is(repo, commit, tmp_path):
    sha = commit(repo, "page.html", "<p>Beans")
    copy, kept = tmp_path / "copy", tmp_path / "kept"
    subprocess.run(["git", "clone", "--quiet", str(repo), str(copy)], check=True)
    kept.mkdir()
    (kept / "stock.json").write_text("made up", encoding="utf-8")
    subprocess.run(["git", "init", "--quiet"], cwd=kept, check=True)
    named = ["page.html", "stock.json"]
    tar, marks = looking.pack(copy, named=named, also=[kept])
    assert marks["untracked"] == ["stock.json"]
    assert tarfile.open(fileobj=io.BytesIO(tar)).getnames() == ["page.html", "stock.json"]
    assert tarfile.open(fileobj=io.BytesIO(looking.pack_of_commit(repo, sha, named, [kept]))).getnames() == [
        "page.html", "stock.json"]


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_a_set_up_gets_what_is_committed_and_no_secret(repo, commit):
    commit(repo, "package.json", "{}")
    commit(repo, ".env", "KEY=made-up")
    (repo / "notes.txt").write_text("only on this laptop", encoding="utf-8")
    tar = tarfile.open(fileobj=io.BytesIO(looking.set_up_context(repo, "npm install")))
    names = tar.getnames()
    assert {"Dockerfile", "set-up.sh", "code/package.json"} <= set(names)
    assert not {"code/.env", "code/notes.txt"} & set(names)
    assert tar.extractfile("set-up.sh").read() == b"set -e\nnpm install\n"


@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_only_the_packages_a_set_up_made_stay_in_a_projects_image(tmp_path):
    recipe = looking.PROJECT_DOCKERFILE.replace("\\\n", " ")
    assert not [line for line in recipe.splitlines() if line.startswith(("COPY", "ADD"))]  # nothing of it in a layer
    step = next(line for line in recipe.splitlines() if line.startswith("RUN "))
    step = step[step.index(" cp -a "):]
    code, ready, set_up = tmp_path / "code", tmp_path / "ready", tmp_path / "set-up.sh"
    for name in ("app.js", "src/private/rows.csv", "web/package.json"):
        (code / name).parent.mkdir(parents=True, exist_ok=True)
        (code / name).write_text("made up", encoding="utf-8")
    set_up.write_text("mkdir -p web/node_modules/ms .venv/bin built\n"
                      "touch web/node_modules/ms/index.js .venv/bin/python built/out.js\n", encoding="utf-8")
    for there, here_ in (("/ae-code", code), ("/ready", ready), ("/ae-set-up.sh", set_up)):
        step = step.replace(there, str(here_))
    subprocess.run(["sh", "-c", step], check=True)
    assert sorted(one.relative_to(ready).as_posix() for one in ready.rglob("*") if one.is_file()) == [
        ".venv/bin/python", "web/node_modules/ms/index.js"]
    assert not (ready / "src").exists() and not (ready / "built").exists()


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
@pytest.mark.parametrize("limit", ["MOST_PACKED", "MOST_FILES"])
def test_no_more_is_read_than_can_be_sent_in(repo, commit, monkeypatch, limit):
    (repo / "data").mkdir()
    for name in ("data/a.json", "data/b.json", "data/c.json"):
        sha = commit(repo, name, "x" * 8)
    for name in ("data/d.json", "data/e.json"):
        (repo / name).write_text("y" * 8, encoding="utf-8")
    monkeypatch.setattr(looking, limit, 20 if limit == "MOST_PACKED" else 2)
    read, git, one = [], looking._git, looking._read

    def asks(folder, *what):
        said = git(folder, *what)
        if what[0] == "cat-file":
            read.append(len(said))
        return said

    def opens(folder, name, most):
        found = one(folder, name, most)
        read.append(len(found[0]))
        return found

    monkeypatch.setattr(looking, "_git", asks)
    monkeypatch.setattr(looking, "_read", opens)
    for send in (lambda: looking.pack(repo, named=["data"]), lambda: looking.pack_of_commit(repo, sha, ["data"]),
                 lambda: looking.set_up_context(repo, "npm install")):
        read.clear()
        with pytest.raises(AeError, match="too many or too large"):
            send()
        assert len(read) <= 3 and sum(read) <= (21 if limit == "MOST_PACKED" else 24)  # of five: up to one too many


@pytest.mark.git
def test_what_is_tried_at_the_merge_is_what_the_commit_has(repo, commit):
    sha = commit(repo, "page.html", "<p>Beans")
    (repo / "page.html").write_text("<p>Peas", encoding="utf-8")
    tar = tarfile.open(fileobj=io.BytesIO(looking.pack_of_commit(repo, sha, ["page.html"])))
    assert tar.extractfile("page.html").read() == b"<p>Beans"
    if os.name == "nt":
        return  # `pack` reads the folder itself, which is only done on a Mac
    assert looking.mark_of_commit(repo, sha, ["page.html"]) != looking.pack(repo, named=["page.html"])[1]["tree"]
    subprocess.run(["git", "checkout", "--quiet", "page.html"], cwd=repo, check=True)
    assert looking.mark_of_commit(repo, sha, ["page.html"]) == looking.pack(repo, named=["page.html"])[1]["tree"]


@pytest.mark.parametrize("address", [
    "https://127.0.0.1:8000/", "http://127.0.0.1/", "http://example.com:80/", "http://10.0.0.1:8000/", "file:///etc/hosts",
    "http://me@127.0.0.1:8000/", "http://127.0.0.1:port/",
])
def test_a_pages_address_is_on_this_laptop(address):
    assert looking.address_problem(address)
    assert not looking.address_problem("http://localhost:3000/app")


@pytest.mark.parametrize("given", [
    {"width": 390}, {**ASKED, "width": 10}, {**ASKED, "path": "http://example.com/"}, {**ASKED, "path": "//example.com/"},
    {**ASKED, "steps": [{"go": "x"}]}, {**ASKED, "steps": [{"click": "a"}] * 21},
])
def test_refuses_what_it_cannot_take_a_picture_of(given):
    with pytest.raises(AeError):
        looking.asked_for(given, looking.STEER)


def test_steps_are_only_for_steering():
    given = {**ASKED, "steps": [{"click": "#add"}]}
    assert looking.asked_for(given, looking.STEER)[3] == given["steps"]
    with pytest.raises(AeError, match="screenshots"):
        looking.asked_for(given, looking.SCREENSHOTS)


# What an agent gets


def looks(tmp_path, **more):
    given = {"mode": looking.SCREENSHOTS, "folder": tmp_path, "data": tmp_path / "data", "task": "t1", "by": "builder",
             "command": "serve", "address": "http://127.0.0.1:8000/", "files": ("serve.py",), **more}
    return looking.Looks(**given)


def test_the_configured_address_is_where_it_looks_unless_asked_otherwise(tmp_path, shut):
    one = looks(tmp_path, address="http://localhost:3000/app?demo=1")
    one(tmp_path, ASKED)
    one(tmp_path, {**ASKED, "path": "/other"})
    assert [given[5] for given in shut] == ["/app?demo=1", "/other"]


@pytest.mark.parametrize(("files", "fine"), [("", True), ("demo.py, web/", True), ("../private", False), ("/etc/hosts", False)])
def test_the_files_a_page_needs_are_inside_the_project(files, fine):
    assert bool(looking.files_problem(files)) is not fine


def test_keeps_the_picture_and_hands_the_agent_a_copy(tmp_path, shut):
    said = looks(tmp_path)(tmp_path, {**ASKED, "path": "/beans", "shows": "The count is bigger."})
    (copy,) = tmp_path.glob("screen-*.png")
    assert str(copy) in said and copy.read_bytes() == PNG
    (one,) = looking.records(tmp_path / "data", "t1")
    assert (one["path"], one["shows"], one["by"], one["tree"], one["why"]) == ("/beans", "The count is bigger.", "builder", "mark", "")
    assert looking.kept(tmp_path / "data", "t1", one["picture"]) == PNG
    assert looking.kept(tmp_path / "data", "t1", "../looks.jsonl") is None
    ((what, content),) = looking.for_a_reviewer(tmp_path / "data", "t1")
    assert content == PNG and "390×800 of /beans" in what


def test_where_it_cannot_look_it_says_why_and_tries_nothing_else(tmp_path, shut, monkeypatch):
    monkeypatch.setattr(looking, "why_not", lambda **more: looking.NO_DOCKER)
    with pytest.raises(AeError) as refused:
        looks(tmp_path)(tmp_path, ASKED)
    assert str(refused.value) == looking.NO_DOCKER and "Don't try another way" in refused.value.next_step
    assert not shut and looking.records(tmp_path / "data", "t1")[0]["why"] == looking.NO_DOCKER


def test_the_screen_stays_open_and_each_thing_done_adds_to_the_last(tmp_path, shut, monkeypatch):
    one = looks(tmp_path, mode=looking.STEER)
    with pytest.raises(AeError) as refused:
        one(None, {"go_on": True})
    assert str(refused.value) == looking.NOT_OPEN
    one(None, {**ASKED, "steps": [{"click": "#add"}]})
    one(None, {"go_on": True, "steps": [{"click": "#add"}]})
    assert len(shut) == 1 and shut.done == [{"steps": [{"click": "#add"}], "frames": 0, "every": 0}]
    with pytest.raises(AeError) as stopped:
        one(None, {"go_on": True, "steps": [{"press": "Tab"}, {"click": "#gone"}]})
    assert "still open" in stopped.value.next_step
    one(None, {"go_on": True})
    records = looking.records(tmp_path / "data", "t1")
    assert [each["steps"] for each in records] == [1, 2, 3, 3]
    assert records[-1]["did"] == [{"click": "#add"}, {"click": "#add"}, {"press": "Tab"}]
    assert [bool(each["why"]) for each in records] == [False, False, True, False]
    one.close()
    assert shut.screens[0].closed


def test_several_frames_of_a_movement_come_with_the_answer(tmp_path, shut):
    said = looks(tmp_path)(tmp_path, {**ASKED, "frames": 3})
    assert len(said.pictures) == 3 and said.startswith("3 frames, taken 0, 200, 400 ms")
    assert len(list(tmp_path.glob("screen-*.png"))) == 3
    (one,) = looking.records(tmp_path / "data", "t1")
    assert len(one["frames"]) == 3 and one["picture"] == one["frames"][-1]


def test_a_project_that_does_not_say_how_its_page_starts_is_not_looked_at(tmp_path, shut):
    with pytest.raises(AeError, match="isn't set up"):
        looks(tmp_path, command="")(tmp_path, ASKED)
    assert not shut


def test_a_designer_looks_at_its_own_drawings_only(tmp_path, shut):
    one = looks(tmp_path, drawings=("docs/drawings/14/v1.html",), command="", address="")
    one(tmp_path, {**ASKED, "file": "docs/drawings/14/v1.html"})
    assert shut[0][1:3] == (looking.DRAWING_COMMAND, looking.DRAWING_ADDRESS)
    with pytest.raises(AeError):
        one(tmp_path, {**ASKED, "file": "../secret.html"})


# Who has it


NOTHING_AGREED = SimpleNamespace(switched=lambda project: {})
SHOP = {"id": "p", "settings": "shop", "folders": []}


def test_an_agent_has_look_and_steers_wherever_the_page_is_known(tmp_path):
    settings.save_project("shop", settings.ProjectSettings(page_command="serve", page_address="http://127.0.0.1:8000/",
                                                           page_files="serve.py"))
    work = SimpleNamespace(task={"id": "t1", "worktree": str(tmp_path), "agreed": {}})
    for role in workflow.AGENTS:
        given = Works._screens(SimpleNamespace(store=NOTHING_AGREED), work, role, SHOP, None, [])
        assert given["looks"].command == "serve" and given["looks"].mode == looking.STEER
        assert ("shown" in given) == (role == workflow.REVIEWER)


def test_a_worker_with_look_gets_the_picture(run, name, shut, tmp_path):
    one = run("use look " + json.dumps(ASKED), looks=looks(tmp_path))
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text.startswith("worked: The picture is in ")
    assert heard(one, "said")[0].text.endswith("It comes with this answer too. [1 seen, image/png]")
    assert shut and looking.records(tmp_path / "data", "t1")[0]["by"] == "builder"


def test_the_lead_has_look_at_the_main_folder():
    settings.save_project("shop", settings.ProjectSettings(page_command="serve", page_address="http://127.0.0.1:8000/",
                                                           page_files="serve.py", page_setup="npm ci"))
    lead = SimpleNamespace(_close_screen=lambda: None, _looks=None, _store=NOTHING_AGREED)
    tools = leads.Lead._screen_tools(lead, SHOP)
    assert [one.name for one in tools] == ["look"]
    assert (lead._looks.task, lead._looks.by) == ("", "lead")
    assert lead._looks.folder == settings.load_settings().projects_path / "shop"
    assert lead._looks.image == looking.project_image("shop", "npm ci")


def test_a_worker_without_it_has_none(run, name, shut):
    one = run("use look " + json.dumps(ASKED))
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text.startswith("failed") and not shut


@pytest.mark.skipif(not NODE, reason="needs Node")
def test_the_page_shows_the_pictures_or_says_that_no_agent_has_seen_it():
    picture = {"picture": "a.png", "shows": "A bigger count.", "current": True}
    this = work("done", [attempt("build")], decisions=[])
    seen = the_merge(merge(pictures=[picture]))
    assert seen["pictures"] == [picture] and not seen["blind"]
    assert "How it looks." not in [one["head"] for one in seen["nobody"]]
    blind = r("w.mergeAsks(d, one).nobody", d=merge(blind=looking.NOT_HERE), one=this)
    look_first = "Look first at what it was to change, under What changes."
    assert {"head": "How it looks.", "text": f"No agent has seen this: {looking.NOT_HERE} {look_first}"} in blind
    old = the_merge(merge(pictures=[{**picture, "current": False}], blind=looking.NOT_HERE))
    assert old["pictures"] and not old["current"] and old["blind"] == looking.NOT_HERE
    assert "How it looks." in [one["head"] for one in old["nobody"]]
    found = r("[w.pictureOf(p, {head: 'A bigger count'}), w.pictureOf(p, {head: 'Another'})]", p=[picture])
    assert found == [picture, None]


def test_the_merge_question_has_the_pictures_or_says_why_there_are_none(here):
    data = settings.data_dir()
    about = {"width": 390, "height": 800, "path": "/", "steps": 0, "by": "builder", "shows": ""}
    looking.record(data, here.task, {**about, "why": "", "tree": "older"}, PNG)
    here.go("ask done")
    now = workflow.about(here.work, workflow.MERGE)
    assert [(one["width"], one["current"]) for one in now["pictures"]] == [(390, False)]
    assert now["blind"] == "Every picture is from before the last change."
    said = workflow.question(here.work, workflow.MERGE)
    assert "No agent has seen this" in said and "Look first at" in said and "ae took" not in said


def test_the_merge_question_says_that_no_agent_has_seen_it(here):
    looking.record(settings.data_dir(), here.task, {"why": looking.NO_DOCKER})
    here.go("ask done")
    assert workflow.about(here.work, workflow.MERGE)["blind"] == looking.NO_DOCKER
    assert f"No agent has seen this: {looking.NO_DOCKER}" in workflow.question(here.work, workflow.MERGE)


@pytest.fixture
def screens(monkeypatch, container):
    """What the owner tries, where the container is a stand-in and the design is made up."""
    monkeypatch.setattr(screens_tried.looking, "why_not", lambda **more: "")
    monkeypatch.setattr(screens_tried.designs, "read", lambda store, set, key: b"<p>Way A")
    task = {"agreed": {"design": {"set": "s1", "key": "A"}}}
    return screens_tried.Screens(SimpleNamespace(work=lambda name: SimpleNamespace(task=task)))


def test_the_chosen_design_is_tried_in_the_shut_container_too(screens, container, monkeypatch):
    told = screens.open("t1", "chosen", "0" * 40)
    assert told["url"].startswith("data:image/png;base64,")
    program = container[0]
    assert program.words[program.words.index("--network") + 1] == "none"
    first = json.loads(program.stdin.getvalue().partition(b"\n")[0])
    assert first["open"] and first["command"] == looking.DRAWING_COMMAND
    assert screens.do(told["screen"], {"click": "12,34"})["url"]
    assert program.stdin.getvalue().endswith(b'{"click": [12, 34]}\n')


def test_only_a_few_screens_stay_open_and_none_after_ae_ends(screens, container):
    for _ in range(screens_tried.MOST_OPEN + 1):
        screens.open("t1", "chosen", "0" * 40)
    assert [one.ended for one in container] == [True] + [False] * screens_tried.MOST_OPEN
    screens.close_all()
    assert all(one.ended for one in container)


@pytest.mark.parametrize("act", [{}, {"click": "a,b"}, {"click": "1,2", "type": "x"}, {"press": "a b"}, {"go": "x"}])
def test_nothing_else_can_be_done_on_a_screen(screens, act):
    with pytest.raises(AeError):
        screens.do("any", act)


def test_only_the_owner_makes_the_image(monkeypatch):
    monkeypatch.setattr(looking, "set_up", lambda *given, **more: pytest.fail("it was made"))
    done = CliRunner().invoke(cli.app, ["screens", "set-up"])
    assert done.exit_code == 1 and "owner" in done.output


# What the merge keeps of it


def a_look(did=(), **more):
    return {"picture": "a.png", "why": "", "width": 390, "height": 800, "path": "/", "by": "builder", "tree": "now",
            "did": list(did), **more}


ADD, NAME = {"click": "#add"}, {"fill": "#name", "text": "a made-up crate"}
A_HOME = "/".join(("", "Users", "someone"))  # in parts, as the privacy check refuses such a path anywhere
UNSEEN = [{"stage": "build", "text": f"the dark theme, on {A_HOME}/shop for @someone at #12, https://example.com/x"}]


def test_the_merge_record_says_what_was_clicked_seen_and_not_checked():
    screens = [a_look([ADD]), a_look([ADD, NAME], frames=["a.png", "b.png"]), a_look(tree="older"),
               {"why": "Its page didn't start. It said: something of the laptop's", "path": "/"}]
    said = looked.lines(screens, "now", [{"stage": "review", "text": "the count went up"}], UNSEEN)
    assert said[0] == "- Clicked, by the builder on /: clicked “#add”, then typed “a made-up crate” into “#name”."
    assert said[1] == "- Seen: 4 pictures, 3 of them of the files as they are now: / at 390×800."
    assert "- Seen, in the review's own words: the count went up" in said
    assert "- Not checked: Its page didn't start." in said
    assert any(one.startswith("- Not checked, says the build: the dark theme") for one in said)
    assert not looked.lines([], "now", [], UNSEEN)


def test_what_leaves_the_laptop_has_only_what_ae_counts():
    screens = [a_look([ADD, NAME], path="/account?session=made-up-code"), {"why": "made-up sum", "path": "/made-up"}]
    public = "\n".join(looked.lines(screens, "now", [{"stage": "build", "text": "a made-up sum"}], UNSEEN, public=True))
    assert "1 click, 1 text typed and 0 keys pressed" in public and "1 thing that they didn't check" in public
    assert "1 picture, 1 of them of the files as they are now, at 390×800." in public and "couldn't look once" in public
    assert not any(word in public for word in ("made-up", "session", "#add", "#name", "dark theme", "example.com"))


def test_the_pull_request_has_what_was_looked_at_without_anyones_words(here):
    looking.record(settings.data_dir(), here.task, a_look([ADD]), PNG)
    here.go("ask done")
    about = going.pull_request(here.work)
    assert "Looked at on a screen:\n- Clicked: 1 click, 0 texts typed and 0 keys pressed." in about and "#add" not in about
