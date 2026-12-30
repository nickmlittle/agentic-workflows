"""The pictures that agents get of screens: what ae asks of Docker, what it sends in, and what it keeps.

No Docker and no browser run here, so none of this says that a container holds or that a picture comes out.
"""

import base64
import io
import json
import os
import subprocess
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
from ae.rules import workflow
from ae.service import looking
from ae.service.work import Works

PNG = looking.PNG + b"made up"
ASKED = {"width": 390, "height": 800}


def says(picture=PNG):
    return b"noise\n\n" + (looking.MARK + json.dumps({"picture": base64.b64encode(picture).decode()})).encode() + b"\n"


@pytest.fixture
def shut(monkeypatch):
    """A laptop that can look, where the container is a stand-in. It says what was asked of it."""
    asked = []
    monkeypatch.setattr(looking, "why_not", lambda: "")
    monkeypatch.setattr(looking, "pack", lambda folder, only=(): (b"tar", "mark"))
    monkeypatch.setattr(looking, "take", lambda *given: asked.append(given) or PNG)
    return asked


# Whether there's anything to look with


@pytest.mark.parametrize("platform", ["win32", "linux"])
def test_there_is_no_way_but_on_a_mac_and_nothing_is_asked(platform):
    def never(*given, **more):
        raise AssertionError("ae asked")

    assert looking.why_not(platform, never, never) == looking.NOT_HERE


@pytest.mark.parametrize(("docker", "codes", "why"), [
    (None, [], looking.NO_DOCKER), ("docker", [1], looking.NOT_RUNNING), ("docker", [0, 1], looking.NO_IMAGE), ("docker", [0, 0], ""),
])
def test_says_what_is_missing_on_a_mac(docker, codes, why):
    def run(words, **more):
        return SimpleNamespace(returncode=codes.pop(0))

    assert looking.why_not("darwin", lambda name: docker, run) == why


# What holds it


def test_the_container_has_no_network_and_nothing_of_the_laptops(monkeypatch):
    started = []

    class Program:
        def __init__(self, words, stdin, **more):
            started.append((words, stdin.read()))
            self.stdout = io.BytesIO(says())

        def kill(self):
            pass

        def wait(self):
            return 0

    monkeypatch.setattr(looking.shutil, "which", lambda name: "docker")
    monkeypatch.setattr(looking.subprocess, "Popen", Program)
    monkeypatch.setattr(looking.subprocess, "run", lambda *given, **more: None)
    assert looking.take(b"files", "serve", "http://127.0.0.1:8000/", 390, 800) == PNG
    words, given = started[0]
    flags = words[:words.index(looking.IMAGE)]
    assert flags[flags.index("--network") + 1] == "none" and flags.count("--network") == 1
    assert {"--read-only", "--rm", "--cap-drop"} <= set(flags) and flags[flags.index("--pull") + 1] == "never"
    assert not {"-v", "--volume", "--mount", "--env-file", "--publish", "-p", "--privileged", "--device"} & set(flags)
    first, _, rest = given.partition(b"\n")
    assert json.loads(first)["command"] == "serve" and rest == b"files"


@pytest.mark.parametrize("said", [
    b"", b"ae-picture {", looking.MARK.encode() + b'{"picture": "bm90IGEgcGljdHVyZQ=="}', looking.MARK.encode() + b'{"picture": 1}',
])
def test_takes_nothing_but_a_picture_from_a_container(said):
    with pytest.raises(AeError):
        looking.read_answer(said)


def test_a_problem_in_the_container_is_told():
    with pytest.raises(AeError, match="didn't start"):
        looking.read_answer(looking.MARK.encode() + b'{"problem": "Its page didn\'t start"}')


@pytest.mark.git
@pytest.mark.skipif(os.name == "nt", reason="pictures are only taken on a Mac")
def test_only_the_folders_own_files_go_in(tmp_path):
    folder, outside = tmp_path / "shop", tmp_path / "outside"
    for place in (folder / "web", outside):
        place.mkdir(parents=True)
    (outside / "private.txt").write_text("not the project's", encoding="utf-8")
    for name, text in (("web/index.html", "<p>Beans"), (".env", "KEY=made-up"), (".gitignore", "built/\n")):
        (folder / name).write_text(text, encoding="utf-8")
    (folder / "built").mkdir()
    (folder / "built" / "out.js").write_text("x", encoding="utf-8")
    (folder / "link.txt").symlink_to(outside / "private.txt")
    (folder / "linked").symlink_to(outside, target_is_directory=True)
    os.link(outside / "private.txt", folder / "twin.txt")
    subprocess.run(["git", "init", "--quiet"], cwd=folder, check=True)
    packed, mark = looking.pack(folder)
    assert tarfile.open(fileobj=io.BytesIO(packed)).getnames() == [".gitignore", "web/index.html"]
    assert looking.pack(folder, ("linked/private.txt", "../outside/private.txt"))[0] == looking.pack(folder, (".env",))[0]
    assert looking.pack(folder)[1] == mark
    (folder / "web" / "index.html").write_text("<p>Peas", encoding="utf-8")
    assert looking.pack(folder)[1] != mark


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
             "command": "serve", "address": "http://127.0.0.1:8000/", **more}
    return looking.Looks(**given)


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
    monkeypatch.setattr(looking, "why_not", lambda: looking.NO_DOCKER)
    with pytest.raises(AeError) as refused:
        looks(tmp_path)(tmp_path, ASKED)
    assert str(refused.value) == looking.NO_DOCKER and "Don't try another way" in refused.value.next_step
    assert not shut and looking.records(tmp_path / "data", "t1")[0]["why"] == looking.NO_DOCKER


def test_a_project_that_does_not_say_how_its_page_starts_is_not_looked_at(tmp_path, shut):
    with pytest.raises(AeError, match="made-up data"):
        looks(tmp_path, command="")(tmp_path, ASKED)
    assert not shut


def test_a_designer_looks_at_its_own_drawings_only(tmp_path, shut):
    one = looks(tmp_path, drawings=("docs/drawings/14/v1.html",), command="", address="")
    one(tmp_path, {**ASKED, "file": "docs/drawings/14/v1.html"})
    assert shut[0][1:3] == (looking.DRAWING_COMMAND, looking.DRAWING_ADDRESS)
    with pytest.raises(AeError):
        one(tmp_path, {**ASKED, "file": "../secret.html"})


# Who has it


@pytest.mark.parametrize("mode", ["none", "screenshots"])
def test_an_agent_has_look_only_once_the_owner_chose(tmp_path, mode):
    settings.save_settings(settings.Settings(look_at_screens=mode))
    settings.save_project("shop", settings.ProjectSettings(page_command="serve", page_address="http://127.0.0.1:8000/"))
    work = SimpleNamespace(task={"id": "t1", "worktree": str(tmp_path)})
    for role in workflow.AGENTS:
        given = Works._screens(None, work, role, {"settings": "shop"}, None, [])
        if mode == "none":
            assert given == {}
        else:
            assert given["looks"].command == "serve" and ("shown" in given) == (role == workflow.REVIEWER)


def test_a_worker_with_look_gets_the_picture(run, name, shut, tmp_path):
    one = run("use look " + json.dumps(ASKED), looks=looks(tmp_path))
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text.startswith("worked: The picture is in ")
    assert shut and looking.records(tmp_path / "data", "t1")[0]["by"] == "builder"


def test_a_worker_without_it_has_none(run, name, shut):
    one = run("use look " + json.dumps(ASKED))
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text.startswith("failed") and not shut


@pytest.mark.skipif(not NODE, reason="needs Node")
def test_the_page_shows_the_pictures_or_says_that_no_agent_has_seen_it():
    picture = {"picture": "a.png", "shows": "A bigger count."}
    this = work("done", [attempt("build")], decisions=[])
    seen = the_merge(merge(pictures=[picture]))
    assert seen["pictures"] == [picture] and not seen["blind"]
    assert "How it looks." not in [one["head"] for one in seen["nobody"]]
    blind = r("w.mergeAsks(d, one).nobody", d=merge(blind=looking.NOT_HERE), one=this)
    assert {"head": "How it looks.", "text": f"No agent has seen this: {looking.NOT_HERE}"} in blind
    found = r("[w.pictureOf(p, {head: 'A bigger count'}), w.pictureOf(p, {head: 'Another'})]", p=[picture])
    assert found == [picture, None]


def test_the_merge_question_has_the_pictures_or_says_why_there_are_none(here):
    data = settings.data_dir()
    about = {"width": 390, "height": 800, "path": "/", "steps": 0, "by": "builder", "shows": ""}
    looking.record(data, here.task, {**about, "why": "", "tree": "older"}, PNG)
    here.go("ask done")
    now = workflow.about(here.work, workflow.MERGE)
    assert [(one["width"], one["current"]) for one in now["pictures"]] == [(390, False)] and "blind" not in now
    assert "ae took 1 picture of its screens" in workflow.question(here.work, workflow.MERGE)


def test_the_merge_question_says_that_no_agent_has_seen_it(here):
    looking.record(settings.data_dir(), here.task, {"why": looking.NO_DOCKER})
    here.go("ask done")
    assert workflow.about(here.work, workflow.MERGE)["blind"] == looking.NO_DOCKER
    assert f"No agent has seen this: {looking.NO_DOCKER}" in workflow.question(here.work, workflow.MERGE)


def test_only_the_owner_makes_the_image(monkeypatch):
    monkeypatch.setattr(looking, "set_up", lambda: pytest.fail("it was made"))
    done = CliRunner().invoke(cli.app, ["screens", "set-up"])
    assert done.exit_code == 1 and "owner" in done.output
