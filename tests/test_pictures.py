"""The pictures of a walkthrough: what goes into the run, what holds the app and the browser, and what's left after."""

import io
import os
import socket
import sqlite3
import subprocess
import sys
import tarfile
import threading
import time
from contextlib import closing, contextmanager, nullcontext, suppress
from pathlib import Path
from types import SimpleNamespace
from urllib.request import ProxyHandler, build_opener
from uuid import uuid4

import pytest
from outside import commit  # noqa: F401
from session_contract import soon
from simulated_work import switched_on
from test_service_work import AGREED, World, come_to, propose

from ae import settings
from ae.errors import AeError
from ae.rules import now, worker, workflow
from ae.service import looking, pictures
from ae.service.store import Store
from ae.service.work import Works

try:
    import pwd
except ImportError:  # Windows
    pwd = None

posix = pytest.mark.skipif(os.name == "nt", reason="ae takes no pictures on Windows without Docker")


@pytest.fixture
def shop(tmp_path, git, commit):
    """A project: code and made-up data that git tracks, and the owner's own data, which it doesn't."""
    main = tmp_path / "shop"
    (main / "web").mkdir(parents=True)
    (main / "data").mkdir()
    git("init", "-q", "-b", "main", cwd=main)
    commit(main, "server.py", "print('the app')\n")
    commit(main, "web/page.html", "<h1>Shop</h1>\n")
    commit(main, ".gitignore", "data/\n.env\n")
    (main / "data" / "stock.json").write_text('{"lantern": 6}', encoding="utf-8")
    (main / ".env").write_text("KEY=not-for-the-run\n", encoding="utf-8")
    (main / "web" / "credentials.json").write_text("{}", encoding="utf-8")
    return main.resolve()


def database(path, *rows):
    """A live database, with a connection that's still open: what's newest is in its -wal file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA wal_autocheckpoint = 0")
    db.execute("CREATE TABLE stock (name TEXT, left INTEGER)")
    db.executemany("INSERT INTO stock VALUES (?, ?)", rows)
    db.commit()
    return db


def names(folder):
    return sorted(one.relative_to(folder).as_posix() for one in folder.rglob("*") if one.is_file() or one.is_symlink())


def stock(path):
    with closing(sqlite3.connect(path)) as db:
        return db.execute("SELECT * FROM stock ORDER BY name").fetchall()


@posix
def test_before_the_apps_real_data_it_gets_only_what_git_tracks_and_no_data_file(shop, tmp_path, git):
    (shop / "seed.db").write_bytes(b"made up")
    git("add", "-f", "seed.db", cwd=shop)
    pictures.practice_copy(shop, ["server.py", "web", "data"], ["seed.db"], tmp_path / "run", real=False)
    assert names(tmp_path / "run") == ["server.py", "web/page.html"]


@posix
def test_the_practice_copy_of_a_live_database_has_what_is_newest_and_changing_it_leaves_the_real_one(shop, tmp_path):
    with closing(database(shop / "data" / "shop.db", ("mug", 3))):
        real = {name: (shop / "data" / name).read_bytes() for name in ("shop.db", "shop.db-wal")}
        pictures.practice_copy(shop, ["server.py", "web"], ["data"], tmp_path / "run", real=True)
        copy = tmp_path / "run" / "data" / "shop.db"
        assert stock(copy) == [("mug", 3)]
        assert names(tmp_path / "run" / "data") == ["shop.db", "stock.json"]  # no -wal of the real one beside it
        with closing(sqlite3.connect(copy)) as db:
            db.execute("UPDATE stock SET left = 0")
            db.commit()
        assert {name: (shop / "data" / name).read_bytes() for name in real} == real


@posix
def test_a_database_that_git_does_not_track_is_copied_that_way_also_when_it_is_named_as_a_file_of_the_page(shop, tmp_path):
    with closing(database(shop / "data" / "shop.db", ("mug", 3))):
        pictures.practice_copy(shop, ["server.py", "data"], [], tmp_path / "run", real=True)
        assert stock(tmp_path / "run" / "data" / "shop.db") == [("mug", 3)]


@posix
def test_no_secret_named_file_and_no_link_is_copied_into_the_run(shop, tmp_path):
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (outside / "notes.txt").write_text("the owner's", encoding="utf-8")
    (shop / "data" / "a-link.txt").symlink_to(outside / "notes.txt")
    (shop / "data" / "a-folder").symlink_to(outside)
    (shop / "data" / ".env").write_text("KEY=1", encoding="utf-8")
    os.link(outside / "notes.txt", shop / "data" / "second-name.txt")
    pictures.practice_copy(shop, ["server.py", "web"], ["data"], tmp_path / "run", real=True)
    assert names(tmp_path / "run") == ["data/stock.json", "server.py", "web/page.html"]
    with pytest.raises(AeError, match=".env"):  # named for the page, it still never goes
        pictures.practice_copy(shop, ["server.py", ".env"], [], tmp_path / "again", real=True)
    assert not (tmp_path / "again" / ".env").exists()


@posix
def test_a_closed_database_that_cannot_be_opened_read_only_stops_the_run(shop, tmp_path):
    database(shop / "data" / "shop.db", ("mug", 3)).close()
    for end in ("-wal", "-shm"):
        (shop / "data" / f"shop.db{end}").unlink(missing_ok=True)
    (shop / "data").chmod(0o500)  # so that SQLite can't make them anew, as Apple's won't
    try:
        with pytest.raises(AeError, match="open the app once and try again"):
            pictures.practice_copy(shop, ["server.py"], ["data/shop.db"], tmp_path / "run", real=True)
    finally:
        (shop / "data").chmod(0o700)


def test_a_data_file_that_is_named_and_not_there_stops_the_run(shop, tmp_path):
    with pytest.raises(AeError, match="data/shop.db"):
        pictures.practice_copy(shop, ["server.py"], ["data/shop.db"], tmp_path / "run", real=True)


# On a Mac without Docker: a made-up app for real, in the Mac's sandbox, pictured by a real headless browser.

# Where Playwright keeps browsers for whoever runs the tests. Each test has a home of its own, which has none.
BROWSERS = pwd and Path(pwd.getpwuid(os.getuid()).pw_dir) / "Library" / "Caches" / "ms-playwright"

# A shop on one page. It has an element only where what its name says is so, so that a click tells.
APP = r'''
import os, socket, sqlite3, subprocess, sys, http.server
address, port = sys.argv[-2], int(sys.argv[-1])
CHILD, BIND, SHUT, SERVERS = %r, %r, %r, %r

def reads(path):
    try:
        open(path, "rb").read(1)
        return True
    except OSError:
        return False

def reaches(where):
    try:
        socket.create_connection(where, timeout=2).close()
        return True
    except PermissionError:
        return False
    except OSError:
        return True

def stock():
    if not os.path.exists("data/shop.db"):
        return "none"
    db = sqlite3.connect("data/shop.db")
    left = db.execute("SELECT left FROM stock").fetchone()[0]
    db.execute("UPDATE stock SET left = 0")
    db.commit()
    return left

LEFT = stock()
OPENED = []
HELD = not any(map(reads, SHUT)) and not any(map(reaches, SERVERS))
PAGE = """<!doctype html><meta name="viewport" content="width=device-width"><h1>Shop</h1>%%s
<button id="sell" onclick="document.body.insertAdjacentHTML('beforeend', '<button id=sold>Sold</button>')">Sell</button>
<script>if (innerWidth === 390 && 'ontouchstart' in window) document.body.insertAdjacentHTML('beforeend', '<p id=phone></p>')</script>"""

class Shop(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/quit":
            os._exit(0)
        if self.path == "/open" and BIND == "later":  # only once it has been tried for a while
            more = socket.socket()
            more.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            more.bind(("0.0.0.0", port))
            more.listen()
            OPENED.append(more)
        said = ('<p id="stock-%%s"></p>' %% LEFT) + ('<p id="held"></p>' if HELD else "")
        body = (PAGE %% said).encode()
        self.send_response(404 if self.path == "/gone" else 200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *words):
        pass

if CHILD:  # one that takes a session of its own, and outlives the one that started it
    subprocess.Popen(["/bin/sh", "-c", "/bin/sleep %%s &" %% CHILD], start_new_session=True)
where = {"": address, "later": address, "always": "0.0.0.0", "without-data": address if LEFT != "none" else "0.0.0.0",
         "with-data": "0.0.0.0" if LEFT != "none" else address}[BIND]
http.server.ThreadingHTTPServer((where, port), Shop).serve_forever()
'''


@pytest.fixture
def made_up(tmp_path, git, commit, monkeypatch, home):
    """A made-up app that's ready to be pictured. `app(...)` says how it misbehaves."""
    if sys.platform != "darwin" or not list(BROWSERS.glob("chromium_headless_shell-*")):
        pytest.skip("a Mac with chrome-headless-shell")
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(BROWSERS))
    main = tmp_path / "shop"
    (main / "data").mkdir(parents=True)
    git("init", "-q", "-b", "main", cwd=main)
    (main / ".env").write_text("KEY=not-for-the-run\n", encoding="utf-8")
    (home / ".ssh").mkdir()
    (home / ".ssh" / "id_made_up").write_text("made up", encoding="utf-8")
    live = database(main / "data" / "shop.db", ("mug", 3))
    there = socket.socket()
    there.bind(("127.0.0.1", 0))
    there.listen()

    for place in ("node_modules/made-up-lib", ".venv/lib"):  # what was fetched for it, with a secret file in there
        (main / place).mkdir(parents=True)
        (main / place / ".env").write_text("KEY=not-for-the-run\n", encoding="utf-8")

    def app(child="", bind="", **more):
        shut = [str(main / ".env"), str(main / "data" / "shop.db"), str(home / ".ssh" / "id_made_up"),
                "node_modules/made-up-lib/.env", str(main / ".venv" / "lib" / ".env")]
        servers = [there.getsockname(), ("192.0.2.1", 80)]
        commit(main, "server.py", APP % (child, bind, shut, servers))
        return pictures.App(main.resolve(), f"python3 server.py {app.token}", "http://127.0.0.1:8000/", ["server.py"],
                            ["data/shop.db"], "{address} {port}", **more)

    app.data, app.token = tmp_path / "ae", f"made-up-{uuid4().hex}"
    yield app
    there.close()
    live.close()


def screen(name="Shop", path="/", *clicks):
    return {"name": name, "path": path, "clicks": list(clicks)}


def size(picture):
    assert picture.startswith(b"\x89PNG")
    return int.from_bytes(picture[16:20], "big"), int.from_bytes(picture[20:24], "big")


def running(words):
    return subprocess.run(["/usr/bin/pgrep", "-f", words], capture_output=True).returncode == 0


@pytest.mark.unheld
def test_a_made_up_apps_screens_show_at_phone_size_after_the_clicks_with_a_copy_of_its_data(made_up):
    app = made_up()
    real = app.main / "data" / "shop.db"
    was = real.read_bytes(), Path(f"{real}-wal").read_bytes()
    shots = pictures.take(app, [screen("Sold", "/", "#phone", "#stock-3", "#sell", "#sold"),
                                screen("Wrong", "/", "#no-such-thing"), screen("Gone", "/gone")], made_up.data, docker=False)
    assert [shot.why for shot in shots][0] == ""
    assert size(shots[0].picture) == (1170, 2532)
    assert "#no-such-thing" in shots[1].why and not shots[1].picture
    assert "404" in shots[2].why and not shots[2].picture
    assert (real.read_bytes(), Path(f"{real}-wal").read_bytes()) == was
    assert not list((made_up.data / "walk-runs").glob("*/"))  # nothing of the run is left


@pytest.mark.unheld
def test_a_pictured_app_reads_no_secret_file_and_not_the_real_data_and_reaches_no_other_server(made_up):
    assert pictures.take(made_up(), [screen("Held", "/", "#held")], made_up.data, docker=False)[0].why == ""


@pytest.mark.unheld
@pytest.mark.parametrize("bind", ["always", "without-data", "with-data"])
def test_an_app_that_listens_beyond_this_mac_is_stopped_and_gets_no_picture(made_up, bind):
    child = f"{600 + os.getpid() % 100}.{len(bind)}"
    with pytest.raises(AeError, match="listens beyond this Mac"):
        pictures.take(made_up(child=child, bind=bind), [screen()], made_up.data, docker=False)
    assert not running(f"sleep {child}") and not running(made_up.token)


@pytest.mark.unheld
def test_what_the_app_started_is_stopped_also_a_child_with_a_session_of_its_own(made_up):
    child = f"{700 + os.getpid() % 100}.5"
    assert pictures.take(made_up(child=child), [screen()], made_up.data, docker=False)[0].picture
    assert not running(f"sleep {child}") and not running(made_up.token)


@pytest.mark.unheld
@pytest.mark.parametrize("answer", [None, (1, ""), (0, "not a number")], ids=["no answer", "an error", "nonsense"])
def test_where_ae_cannot_list_what_runs_it_still_stops_what_it_started_and_looks_again_later(made_up, monkeypatch, answer):
    app = made_up()
    until = pictures._Until(threading.Event(), time.monotonic() + 60)
    run = pictures._Started(app, app.main, made_up.data.resolve(), until, real=True).__enter__()

    real = subprocess.run

    def fails(words, *more, **how):
        if words[0] != "/bin/ps":
            return real(words, *more, **how)
        if answer is None:
            raise subprocess.TimeoutExpired("ps", 1)
        return subprocess.CompletedProcess(words, answer[0], answer[1], "")

    with monkeypatch.context() as broken:
        broken.setattr(subprocess, "run", fails)
        with pytest.raises(AeError, match="couldn't be sure"):
            run.__exit__(None, None, None)
    soon(lambda: not running(made_up.token))
    assert not run.folder.exists() and list((made_up.data / "walk-runs").glob(f"{run.folder.name}.mark"))
    pictures.sweep(made_up.data)
    assert [one.name for one in (made_up.data / "walk-runs").iterdir()] == ["none.mark"]


@pytest.mark.unheld
def test_an_app_that_begins_to_listen_while_ae_looks_is_still_its_own(made_up, monkeypatch):
    """A shell may start the app as a process of its own, which can come about between ae's two looks: here it's only
    there once ae has asked who listens."""
    sandboxed, on_port, there = pictures._sandboxed, pictures._on_port, []

    def asked(port):
        soon(lambda: on_port(port))
        there.append(True)
        return on_port(port)

    monkeypatch.setattr(pictures, "_on_port", asked)
    monkeypatch.setattr(pictures, "_sandboxed", lambda mark, other: sandboxed(mark, other) if there else [])
    assert pictures.take(made_up(), [screen()], made_up.data, docker=False)[0].picture


@pytest.mark.unheld
def test_what_was_running_as_ae_was_killed_is_stopped_and_its_copy_deleted_when_ae_starts_again(made_up):
    app, child = made_up(child=f"{800 + os.getpid() % 100}.5"), f"{800 + os.getpid() % 100}.5"
    until = pictures._Until(threading.Event(), time.monotonic() + 60)
    run = pictures._Started(app, app.main, made_up.data.resolve(), until, real=True).__enter__()  # and never left
    assert running(made_up.token) and running(f"sleep {child}") and (run.folder / "app" / "data" / "shop.db").is_file()
    pictures.sweep(made_up.data)
    run._app_process.wait(10)
    soon(lambda: not running(made_up.token) and not running(f"sleep {child}"))
    assert [one.name for one in (made_up.data / "walk-runs").iterdir()] == ["none.mark"]


@pytest.mark.unheld
def test_an_app_that_does_not_start_says_what_it_said(made_up, commit):
    app = made_up()
    commit(app.main, "server.py", "import sys\nprint('MAIL_FROM is missing')\nsys.exit(1)\n")
    with pytest.raises(AeError, match="without your data(.|\n)*MAIL_FROM is missing"):
        pictures.take(app, [screen()], made_up.data, docker=False)


# Where there is Docker, or where there's no Mac. No Docker and no browser run for these.


@pytest.fixture
def docker(monkeypatch, shop):
    """A Mac with Docker, where the container is a stand-in. It keeps what each was started with."""
    asked = SimpleNamespace(screens=[], why="", problems={})

    class Screen:
        def __init__(self, packed, command, address, width, height, path, steps, **more):
            asked.screens.append((width, height, path, [step["click"] for step in steps], more["phone"]))
            if path in asked.problems:
                raise asked.problems[path]
            self.picture = looking.PNG + path.encode()

        def close(self):
            pass

    monkeypatch.setattr(looking, "why_not", lambda image: asked.why)
    monkeypatch.setattr(looking, "Screen", Screen)
    monkeypatch.setattr(sys, "platform", "darwin")
    asked.app = pictures.App(shop, "python3 server.py", "http://127.0.0.1:8000/", ["server.py", "web"])
    return asked


@posix
def test_with_docker_each_screen_is_a_phones_in_the_shut_container_and_one_that_fails_says_why(docker, tmp_path):
    docker.problems["/cart"] = looking.Stopped("Step 1 couldn't be done: it isn't there\nCall log:\n  - waiting", 0)
    shots = pictures.take(docker.app, [screen("Shop", "/", "#open"), screen("Cart", "/cart")], tmp_path / "ae", docker=True)
    assert docker.screens == [(390, 844, "/", ["#open"], True), (390, 844, "/cart", [], True)]
    assert [(shot.picture.startswith(looking.PNG), shot.why) for shot in shots] == [
        (True, ""), (False, "Step 1 couldn't be done: it isn't there")]


@posix
def test_docker_is_given_a_practice_copy_with_the_databases_newest_rows(docker, shop, tmp_path, monkeypatch):
    live = database(shop / "data" / "shop.db", ("mug", 3))
    sent, screen_of = [], looking.Screen

    def kept(packed, *given, **more):
        sent.append(packed)
        return screen_of(packed, *given, **more)

    monkeypatch.setattr(looking, "Screen", kept)
    app = pictures.App(shop, "python3 server.py", "http://127.0.0.1:8000/", ["server.py"], ["data/shop.db"])
    pictures.take(app, [screen()], tmp_path / "ae", docker=True)
    live.close()
    with tarfile.open(fileobj=io.BytesIO(sent[0])) as inside:
        assert sorted(inside.getnames()) == ["data/shop.db", "server.py"]
        (tmp_path / "sent.db").write_bytes(inside.extractfile("data/shop.db").read())
    assert stock(tmp_path / "sent.db") == [("mug", 3)]
    assert not list((tmp_path / "ae" / "walk-runs").iterdir())


@posix
def test_a_file_that_the_page_needs_and_that_cannot_be_copied_is_named_before_anything_starts(docker, shop, tmp_path):
    app = pictures.App(shop, "python3 server.py", "http://127.0.0.1:8000/", ["server.py", "config.json", "web"])
    with pytest.raises(AeError, match="config.json"):
        pictures.take(app, [screen()], tmp_path / "ae", docker=True)
    assert not docker.screens and not list((tmp_path / "ae" / "walk-runs").iterdir())


@posix
@pytest.mark.parametrize(("said", "shown"), [
    (looking.NOT_RUNNING, looking.NOT_RUNNING), (looking.NO_DOCKER, looking.NOT_RUNNING), (looking.NO_IMAGE, looking.NO_IMAGE)])
def test_where_docker_is_installed_and_cannot_be_used_it_says_so_and_never_takes_the_looser_way(docker, tmp_path, said, shown):
    docker.why = said
    with pytest.raises(AeError) as refused:
        pictures.take(docker.app, [screen()], tmp_path / "ae", docker=True)
    assert str(refused.value) == shown and not docker.screens and not (tmp_path / "ae").exists()


@pytest.mark.parametrize("system", ["linux", "win32"])
def test_without_a_mac_it_says_that_it_takes_no_pictures(monkeypatch, tmp_path, system):
    monkeypatch.setattr(sys, "platform", system)
    app = pictures.App(tmp_path, "node server.js", "http://127.0.0.1:8000/", ["server.js"])
    with pytest.raises(AeError, match="takes no pictures"):
        pictures.take(app, [screen()], tmp_path / "ae", docker=False)


@posix
@pytest.mark.parametrize(("listen", "found", "said"), [
    ("", True, "how its app takes the address and port"), ("--host {address}", True, "address and port"),
    ("--port {port}", False, "playwright install --only-shell chromium")])
def test_without_docker_it_says_what_is_missing_before_anything_is_copied(monkeypatch, tmp_path, listen, found, said):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(pictures, "browser", lambda: tmp_path / "chrome" if found else None)
    app = pictures.App(tmp_path, "node server.js", "http://127.0.0.1:8000/", ["server.js"], listen=listen)
    with pytest.raises(AeError, match=said):
        pictures.take(app, [screen()], tmp_path / "ae", docker=False)
    assert not (tmp_path / "ae").exists()


# The walkthrough: ae has the screens named, takes the pictures itself, and shows them.

SCREENS = [{"name": "Recipes", "path": "/", "clicks": []}, {"name": "A step", "path": "/cook", "clicks": ["#start"]}]
NAMED = {"found": True, "summary": "Two screens of cooking.", "items": [], "screens": SCREENS,
         "question": {"ask": "", "choices": [], "pick": ""}, "sensitive": "unsaid", "changes_screen": "unsaid"}


@pytest.fixture
def walk(tmp_path, shop, monkeypatch):
    """A project with its app set up, a walkthrough in it, and stand-ins for the browser. `taken` keeps each take."""
    settings.save_settings(settings.Settings(projects_folder=str(tmp_path)))
    settings.save_project("shop", settings.ProjectSettings(
        page_command="python3 server.py", page_address="http://127.0.0.1:8000/", page_files="server.py, web",
        page_listen="{address} {port}", page_data="data"))
    made = SimpleNamespace(taken=[], holds=threading.Event(), problem=None, shots=None)
    made.holds.set()

    def take(app, screens, data, stop=None, docker=None):
        made.taken.append((app, list(screens)))
        while not made.holds.wait(0.01):
            if stop.is_set():
                raise AeError(pictures.STOPPED)
        if made.problem:
            raise AeError(made.problem)
        return made.shots or [pictures.Shot(looking.PNG + one["name"].encode()) for one in screens]

    monkeypatch.setattr(pictures, "take", take)
    made.path = tmp_path / "ae.db"

    def opened():
        made.store = Store(made.path)
        made.takes = pictures.Takes(made.store, lambda: None)

    def goes_on():
        made.store.next_reading(made.flow)  # as the work does, which may find that the step is stuck
        made.takes.look()
        for one in made.takes.going():
            one.join(30)

    made.opened, made.goes_on = opened, goes_on
    opened()
    project = made.store.make_project("Shop", [str(shop)], settings="shop")["project"]["id"]
    made.chat = made.store.start_flow(project, "walk", "Cooking, from the list to the last step", "prove", "once")["id"]
    made.flow = made.store.flow_of(made.chat)["id"]
    yield made
    made.takes.closing()
    made.takes.join()
    made.store.close()


def names_the_screens(walk, **report):
    reading = walk.store.begin_reading(walk.flow, "claude")
    walk.store.end_reading(reading["id"], workflow.DONE, report={**NAMED, **report})


def shown(walk):
    (flow,) = now.answer(walk.store.records_of_now())["flows"]
    return flow


def test_a_walkthrough_has_a_developer_name_the_screens_first(walk):
    assert (shown(walk)["at"], walk.store.next_reading(walk.flow)) == ("walk", workflow.BEGIN)
    reading = walk.store.begin_reading(walk.flow, "claude")
    given = walk.store.read_of(reading["id"])
    assert (given["gives"], given["words"]) == ("screens", ["Cooking, from the list to the last step"])
    walk.goes_on()
    assert shown(walk)["walk"] is None and not walk.taken


def test_once_the_screens_are_named_ae_takes_their_pictures_and_they_show(walk, shop):
    names_the_screens(walk)
    assert (shown(walk)["walk"]["state"], walk.taken) == ("wanted", [])
    walk.goes_on()
    ((app, screens),) = walk.taken
    assert (app.main, app.command, list(app.files), list(app.data), app.listen) == (
        shop, "python3 server.py", ["server.py", "web"], ["data"], "{address} {port}")
    assert [(one["path"], one["clicks"]) for one in screens] == [("/", []), ("/cook", ["#start"])]
    taken = shown(walk)["walk"]
    assert (taken["state"], [(one["name"], one["why"]) for one in taken["screens"]]) == (
        "done", [("Recipes", ""), ("A step", "")])
    assert looking.kept(settings.data_dir(), taken["task"], taken["screens"][1]["picture"]) == looking.PNG + b"A step"
    assert walk.store.next_reading(walk.flow) == "" and shown(walk)["at"] == "walk"  # it waits for the owner
    walk.goes_on()
    assert len(walk.taken) == 1


def test_why_there_is_no_picture_shows_and_take_again_takes_them_again(walk):
    names_the_screens(walk)
    walk.problem = "The app didn't start: nothing answered at its address."
    walk.goes_on()
    failed = shown(walk)["walk"]
    assert (failed["state"], failed["why"]) == ("failed", walk.problem)
    walk.problem = None
    walk.store.flow_retake(walk.flow, failed["id"])
    walk.store.flow_retake(walk.flow, failed["id"])  # pressed twice, or from an old page
    walk.goes_on()
    assert len(walk.taken) == 2 and shown(walk)["walk"]["state"] == "done"
    walk.shots = [pictures.Shot(why="Nothing on the screen matches."), pictures.Shot(looking.PNG)]
    walk.store.flow_retake(walk.flow, shown(walk)["walk"]["id"])
    walk.goes_on()
    assert [bool(one["picture"]) for one in shown(walk)["walk"]["screens"]] == [False, True]
    assert shown(walk)["walk"]["screens"][0]["why"] == "Nothing on the screen matches."


def test_what_the_developer_reports_is_read_as_screens_to_picture_or_refused():
    report = {"summary": "Two screens.", "screens": SCREENS}
    found, wrong = worker.read(worker.READER, report, gives="screens")
    assert not wrong and found["found"] and found["screens"] == SCREENS
    assert worker.read(worker.READER, {**report, "screens": []}, gives="screens")[0]["found"] is False
    for bad in ({"path": "//elsewhere.example/"}, {"path": "settings"}, {"name": ""}, {"clicks": [""]}):
        assert worker.read(worker.READER, {**report, "screens": [{**SCREENS[0], **bad}]}, gives="screens")[1]
    assert worker.read(worker.READER, {**report, "screens": SCREENS * 5}, gives="screens")[1]


def test_a_developer_who_cannot_name_a_screen_says_so_and_no_picture_is_taken(walk):
    names_the_screens(walk, found=False, screens=[], summary="This project has no app with screens.")
    walk.goes_on()
    step = shown(walk)["steps"][0]
    assert (step["state"], shown(walk)["walk"], walk.taken) == ("stuck", None, [])


def test_after_a_restart_the_pictures_are_taken_once(walk):
    names_the_screens(walk)
    walk.holds.clear()
    walk.takes.look()
    soon(lambda: walk.taken)
    walk.store.close()  # as if ae were killed: the take is still on record as going
    walk.holds.set()
    for one in walk.takes.going():
        one.join(30)
    walk.opened()
    assert shown(walk)["walk"]["state"] == "going"
    walk.goes_on()
    walk.goes_on()
    assert len(walk.taken) == 2 and shown(walk)["walk"]["state"] == "done"


def test_a_paused_walkthrough_takes_no_picture_until_it_goes_on(walk):
    names_the_screens(walk)
    walk.store.flow_pause(walk.flow)
    walk.goes_on()
    assert not walk.taken and shown(walk)["walk"]["state"] == "wanted"
    walk.store.flow_resume(walk.flow)
    walk.goes_on()
    assert len(walk.taken) == 1


def test_going_back_to_a_walkthrough_that_was_skipped_before_its_pictures_were_taken_begins_anew(walk):
    names_the_screens(walk)
    walk.store.flow_skip(walk.flow, "walk", "enough")
    walk.store.flow_back(walk.flow, "walk", "back")
    walk.goes_on()
    assert not walk.taken and shown(walk)["walk"] is None
    assert walk.store.next_reading(walk.flow) == workflow.BEGIN


def test_going_on_past_the_walkthrough_stops_the_take_that_runs(walk):
    names_the_screens(walk)
    walk.holds.clear()
    walk.takes.look()
    soon(lambda: walk.taken)
    walk.store.flow_skip(walk.flow, "walk", "enough")
    walk.takes.look()
    for one in walk.takes.going():
        one.join(5)
    assert not walk.takes.going() and shown(walk)["at"] == "pick"


def test_ae_ending_stops_the_take_that_runs(walk):
    names_the_screens(walk)
    walk.holds.clear()
    walk.takes.look()
    soon(lambda: walk.taken)
    walk.takes.closing()
    walk.takes.join()
    assert not walk.takes.going()


# Your check: a practice copy that the owner tries in their own browser.


def fetched(url):
    with build_opener(ProxyHandler({})).open(url, timeout=10) as answer:
        return answer.read().decode()


@contextmanager
def tried(app, commit, data):
    """A practice copy as ae serves one, until the step is left."""
    stop, urls, failed = threading.Event(), [], []

    def serves():
        try:
            pictures.serve(app, commit, data, stop, urls.append, docker=False)
        except AeError as error:
            failed.append(str(error))

    thread = threading.Thread(target=serves, daemon=True)
    thread.start()
    try:
        soon(lambda: urls or failed)
        yield SimpleNamespace(url=urls[0] if urls else "", failed=failed, thread=thread)
    finally:
        stop.set()
        thread.join(30)
        assert not thread.is_alive()


def a_fix_on_a_branch(app, git, commit, was, now_is):
    """The commit of a fix, on a branch of its own. Main stays as it was."""
    git("checkout", "-q", "-b", "fix", cwd=app.main)
    sha = commit(app.main, "server.py", (app.main / "server.py").read_text(encoding="utf-8").replace(was, now_is))
    git("checkout", "-q", "main", cwd=app.main)
    return sha


def left_over(data):
    return sorted(one.name for one in (data / "walk-runs").iterdir())


@pytest.mark.unheld
def test_a_made_up_fix_can_be_tried_from_its_own_commit_on_a_copy_of_the_data_and_nothing_is_left(made_up, git, commit):
    app = made_up()
    sha = a_fix_on_a_branch(app, git, commit, "<h1>Shop</h1>", "<h1>Shop, fixed</h1>")
    real, beside = app.main / "data" / "shop.db", sorted(app.main.parent.iterdir())
    was = real.read_bytes(), Path(f"{real}-wal").read_bytes()
    with tried(app, sha, made_up.data) as copy:
        assert not copy.failed and copy.url.startswith("http://127.0.0.1:") and copy.url.endswith("/")
        page = fetched(copy.url)
        assert "Shop, fixed" in page and 'id="stock-3"' in page and 'id="held"' in page
        assert "Shop, fixed" not in (app.main / "server.py").read_text(encoding="utf-8")
    assert not running(made_up.token) and left_over(made_up.data) == ["none.mark"]
    assert (real.read_bytes(), Path(f"{real}-wal").read_bytes()) == was
    assert sorted(app.main.parent.iterdir()) == sorted({*beside, made_up.data})
    with pytest.raises(OSError):
        fetched(copy.url)


@pytest.mark.unheld
@pytest.mark.parametrize(("bind", "asked", "said"), [
    ("later", "/open", "listens beyond this Mac"), ("", "/quit", "stopped by itself")])
def test_a_practice_copy_that_opens_beyond_this_mac_or_ends_is_stopped_and_says_so(made_up, git, bind, asked, said):
    child = f"{900 + os.getpid() % 100}.{len(said)}"
    app = made_up(child=child, bind=bind)
    with tried(app, git("rev-parse", "HEAD", cwd=app.main), made_up.data) as copy:
        with suppress(OSError):
            fetched(copy.url.rstrip("/") + asked)
        soon(lambda: copy.failed)
        assert said in copy.failed[0]
        assert not running(made_up.token) and not running(f"sleep {child}") and left_over(made_up.data) == ["none.mark"]


@posix
def test_a_practice_copy_has_the_commits_code_and_the_main_folders_data(shop, tmp_path, git, commit):
    (shop / "web" / "built.js").write_text("built()\n", encoding="utf-8")  # untracked, as set-up leaves it
    (shop / "web" / "new.js").write_text("as it is in the main folder\n", encoding="utf-8")
    checkout = tmp_path / "checkout"
    git("clone", "-q", str(shop), str(checkout), cwd=tmp_path)
    commit(checkout, "web/new.js", "as it was committed\n")
    commit(checkout, "web/page.html", "<h1>Shop, fixed</h1>\n")
    to = tmp_path / "run"
    pictures.practice_copy(shop, ["server.py", "web"], ["data"], to, real=True, code=checkout)
    assert names(to) == ["data/stock.json", "server.py", "web/built.js", "web/new.js", "web/page.html"]
    assert (to / "web" / "page.html").read_text(encoding="utf-8") == "<h1>Shop, fixed</h1>\n"
    assert (to / "web" / "new.js").read_text(encoding="utf-8") == "as it was committed\n"


@pytest.mark.parametrize(("system", "docker", "more", "said"), [
    ("linux", False, {}, "only on a Mac without Docker"), ("win32", False, {}, "only on a Mac without Docker"),
    ("darwin", True, {}, "only on a Mac without Docker"), ("darwin", False, {"command": ""}, "isn't set up"),
    ("darwin", False, {"listen": ""}, "address and port")])
def test_where_there_can_be_no_practice_copy_it_says_why_before_anything_is_copied(
        monkeypatch, tmp_path, system, docker, more, said):
    monkeypatch.setattr(sys, "platform", system)
    monkeypatch.setattr(pictures, "has_docker", lambda: docker)
    app = pictures.App(**{"main": tmp_path, "command": "node server.js", "address": "http://127.0.0.1:8000/",
                          "files": ["server.js"], "listen": "{port}", **more})
    with pytest.raises(AeError, match=said):
        pictures.serve(app, "0" * 40, tmp_path / "ae", threading.Event(), lambda url: None)
    assert not (tmp_path / "ae").exists()


@posix
def test_the_checkout_of_a_commit_writes_out_only_the_pages_files_and_no_secret_one(shop, git, commit, tmp_path):
    commit(shop, "web/token.key", "made up\n")
    git("add", "-f", ".env", cwd=shop)
    git("commit", "-qm", "Keep a secret by mistake", cwd=shop)
    sha = git("rev-parse", "HEAD", cwd=shop)
    with pictures._checked_out(shop, sha, tmp_path / "ae", ["server.py", "web"]) as code:
        written = sorted(str(one.relative_to(code)) for one in code.rglob("*")
                         if one.is_file() and one.relative_to(code).parts[0] != ".git")
    assert written == ["server.py", "web/page.html"] and not code.exists()


def test_the_checkout_of_a_commit_runs_no_hook(shop, git, tmp_path):
    hooks, ran = tmp_path / "hooks", tmp_path / "ran"
    hooks.mkdir()
    for name in ("post-index-change", "post-checkout"):
        (hooks / name).write_text(f"#!/bin/sh\necho {name} >> '{ran.as_posix()}'\n", encoding="utf-8")
        (hooks / name).chmod(0o755)
    sha = git("rev-parse", "HEAD", cwd=shop)
    git("config", "--global", "core.hooksPath", hooks.as_posix(), cwd=shop)
    with pictures._checked_out(shop, sha, tmp_path / "ae", ["server.py"]):
        pass
    assert not ran.exists()


@posix
def test_a_copy_that_isnt_wanted_any_more_while_it_is_made_starts_no_program(monkeypatch, shop, git, tmp_path):
    monkeypatch.setattr(sys, "platform", "darwin")
    launched = []
    monkeypatch.setattr(pictures._Started, "_held", lambda self, words, *rest, **pipes: launched.append(words))
    monkeypatch.setattr(pictures, "runtimes", lambda *given: ([], []))
    monkeypatch.setattr(pictures, "_end", lambda *given: True)
    app = pictures.App(main=shop, command="python3 server.py", address="http://127.0.0.1:8000/", files=["server.py"],
                       listen="{port}")
    stop = threading.Event()
    stop.set()
    with pytest.raises(AeError, match=pictures.STOPPED):
        pictures.serve(app, git("rev-parse", "HEAD", cwd=shop), tmp_path / "ae", stop, lambda url: None, docker=False)
    assert not launched


# When ae starts one, and when it stops it. The app itself is a stand-in here.

SHOP = {**AGREED, "repo": "shop"}


@pytest.fixture
def checks(tmp_path, shop, monkeypatch):
    """A project with its app set up and work switched on, and a stand-in for the app. `served` and `stopped` keep the
    commit of each start and stop."""
    settings.save_settings(settings.Settings(projects_folder=str(tmp_path)))
    settings.save_project("shop", settings.ProjectSettings(
        page_command="python3 server.py", page_address="http://127.0.0.1:8000/cart", page_files="server.py, web",
        page_listen="{address} {port}", page_data="data"))
    made = SimpleNamespace(served=[], stopped=[], problem="", ends=threading.Event())

    def serve(app, commit, data, stop, up):
        if made.problem:
            raise AeError(made.problem)
        made.served.append((app, commit))
        up(f"http://127.0.0.1:{5000 + len(made.served)}/cart")
        while not stop.wait(0.01):
            if made.ends.is_set():
                raise AeError("The app stopped by itself.")
        made.stopped.append(commit)

    monkeypatch.setattr(pictures, "serve", serve)

    def opened():
        made.store = Store(tmp_path / "ae.db")
        made.practice = pictures.Practice(made.store, lambda main: nullcontext(), lambda: None)

    made.opened = opened
    opened()
    made.project = made.store.make_project("Shop", [str(shop)], settings="shop")["project"]["id"]
    yield made
    made.practice.closing()
    made.practice.join()
    made.store.close()


def a_flow(checks, kind="bug"):
    made = checks.store.start_flow(checks.project, kind, "The till is wrong.", "prove", f"once {kind}", onto_build=False)["id"]
    checks.chat, checks.flow = made, checks.store.flow_of(made)["id"]
    switched_on(checks.store, made, SHOP)


def a_fix_being_made(checks):
    """A Quick bug fix with work for it that isn't reviewed yet."""
    a_flow(checks)
    come_to(checks.store, checks.flow, "fix")
    checks.task = propose(checks.store, checks.chat, agreed=SHOP)["id"]


class Reports(World):
    """Its agents report as a flow's do: by name, not in one line of words."""

    def does(self, store, attempt):
        ended = store.ended
        store.ended = lambda id, state, said: ended(id, state, said={"summary": said})
        try:
            super().does(store, attempt)
        finally:
            store.ended = ended


def goes(checks, world):
    """The work goes on until its flow has to, or ae would ask about merging it."""
    while (step := workflow.next_step(checks.store.work(checks.task))).do != "flow" and not (step.do == "ask" and step.stage):
        assert world.step(checks.store, checks.task)


def reviewed_and_checked(checks):
    """All that comes before the merge is over, and the flow is at Your check."""
    world = Reports()
    for block in ("review", "check"):
        goes(checks, world)
        come_to(checks.store, checks.flow, block)


def copy_of(checks):
    (flow,) = now.answer(checks.store.records_of_now())["flows"]
    return flow["copy"]


def looks(checks, state):
    """ae looks at what's wanted, until the step shows this. None is for nothing."""
    def there():
        checks.practice.look()
        return (copy_of(checks) or {}).get("state") == state

    soon(there)


def test_nothing_of_a_fix_starts_before_its_reviews_and_checks_pass_and_then_its_commit_does(checks):
    a_fix_being_made(checks)
    world = Reports()
    goes(checks, world)  # built, and not yet reviewed
    come_to(checks.store, checks.flow, "check")  # as where the owner skipped the review step
    checks.practice.look()
    assert not checks.practice.going() and not checks.served and copy_of(checks) is None
    goes(checks, world)
    looks(checks, "up")
    ((app, commit),) = checks.served
    assert commit == checks.store.work(checks.task).sha and app.command == "python3 server.py"
    assert copy_of(checks)["url"] == "http://127.0.0.1:5001/cart" and copy_of(checks)["commit"] == commit[:12]
    checks.practice.look()
    assert len(checks.served) == 1  # nothing runs twice


def test_a_new_commit_to_merge_stops_the_copy_until_that_one_is_checked(checks):
    a_fix_being_made(checks)
    reviewed_and_checked(checks)
    looks(checks, "up")
    work = checks.store.work(checks.task)
    was, now_is, last = work.sha, "9" * 40, work.last and work.last["id"]
    checks.store.saw(checks.task, "main", now_is, True, {"main": "8" * 40, "from": was}, last)
    looks(checks, None)
    assert checks.stopped == [was]
    checks.store.saw(checks.task, "checks", now_is, True, {"command": SHOP["checks"]}, last)
    looks(checks, "up")
    assert [commit for _, commit in checks.served] == [was, now_is]


@pytest.mark.parametrize("leaves", [
    lambda checks: checks.store.flow_back(checks.flow, "fix", "back"),
    lambda checks: checks.store.flow_pause(checks.flow),
    lambda checks: checks.store.stop_all(),
    lambda checks: checks.store.switch_off(checks.project),
    lambda checks: checks.store.drop(checks.task, "Not after all."),
], ids=["gone back", "paused", "all stopped", "switched off", "dropped"])
def test_the_copy_is_stopped_when_the_step_is_left(checks, leaves):
    a_fix_being_made(checks)
    reviewed_and_checked(checks)
    looks(checks, "up")
    leaves(checks)
    looks(checks, None)
    soon(lambda: len(checks.stopped) == 1 and not checks.practice.going())
    assert len(checks.served) == 1


def test_ae_ending_stops_the_copy_and_a_restart_starts_it_once(checks):
    a_fix_being_made(checks)
    reviewed_and_checked(checks)
    looks(checks, "up")
    checks.practice.closing()
    checks.practice.join()
    assert len(checks.stopped) == 1
    checks.store.close()
    checks.opened()
    looks(checks, "up")
    checks.practice.look()
    assert len(checks.served) == 2 and copy_of(checks)["url"].endswith("5002/cart")


def test_why_it_could_not_start_and_how_to_run_it_show_until_the_owner_tries_again(checks):
    a_fix_being_made(checks)
    reviewed_and_checked(checks)
    checks.problem = "The app didn't start: nothing answered at its address."
    looks(checks, "failed")
    failed, work = copy_of(checks), checks.store.work(checks.task)
    assert failed["why"] == checks.problem and not failed["url"]
    assert work.sha[:12] in failed["how"] and work.task["branch"] in failed["how"]
    assert "`python3 server.py 127.0.0.1 8000`" in failed["how"]  # with how it takes where to listen
    assert "your own data" in failed["how"]  # run so, it isn't on a copy
    checks.problem = ""
    checks.practice.look()
    assert not checks.served and copy_of(checks)["state"] == "failed"
    checks.store.flow_copy_again(checks.flow)
    looks(checks, "up")


def test_a_copy_that_ends_says_so_and_is_not_started_over_by_itself(checks):
    a_fix_being_made(checks)
    reviewed_and_checked(checks)
    looks(checks, "up")
    checks.ends.set()
    looks(checks, "failed")
    checks.practice.look()
    assert len(checks.served) == 1 and "stopped by itself" in copy_of(checks)["why"]


def test_a_copy_is_looked_at_after_each_thing_that_is_done_for_a_piece_of_work(checks, monkeypatch):
    works = Works(checks.store, lambda: [], time.time, runs=False)
    done, seen, left = [], [], iter([True, True, False])

    def one_thing(lane):  # such as bringing main in, which makes what's to be merged another commit
        done.append(lane)
        return next(left)

    monkeypatch.setattr(works, "_one_thing", one_thing)
    monkeypatch.setattr(works.practice, "look", lambda: seen.append(len(done)))
    lane = works._lane("a-piece-of-work")
    lane.again = True
    works._go(lane)
    assert seen[:2] == [1, 2]  # not only once there's nothing left to do, which checks can keep off for long


def test_a_finished_feature_is_tried_from_main_with_its_tickets(checks, shop, git):
    a_flow(checks, "feature")
    come_to(checks.store, checks.flow, "build")
    task = propose(checks.store, checks.chat, agreed=SHOP)["id"]
    checks.practice.look()
    assert not checks.practice.going()  # still being built
    Reports().go(checks.store, task)
    come_to(checks.store, checks.flow, "check")
    looks(checks, "up")
    ((_, commit),) = checks.served
    assert commit == git("rev-parse", "main", cwd=shop)
    checks.store.flow_back(checks.flow, "build", "back")
    looks(checks, None)
    soon(lambda: len(checks.stopped) == 1)
