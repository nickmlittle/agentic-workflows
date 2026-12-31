"""The pictures of a walkthrough: what goes into the run, what holds the app and the browser, and what's left after."""

import os
import socket
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from outside import commit  # noqa: F401

from ae.errors import AeError
from ae.service import looking, pictures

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
    pictures.practice_copy(shop, ["server.py", "web", ".env"], ["data"], tmp_path / "run", real=True)
    assert names(tmp_path / "run") == ["data/stock.json", "server.py", "web/page.html"]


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
HELD = not any(map(reads, SHUT)) and not any(map(reaches, SERVERS))
PAGE = """<!doctype html><meta name="viewport" content="width=device-width"><h1>Shop</h1>%%s
<button id="sell" onclick="document.body.insertAdjacentHTML('beforeend', '<button id=sold>Sold</button>')">Sell</button>
<script>if (innerWidth === 390 && 'ontouchstart' in window) document.body.insertAdjacentHTML('beforeend', '<p id=phone></p>')</script>"""

class Shop(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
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
where = {"": address, "always": "0.0.0.0", "without-data": address if LEFT != "none" else "0.0.0.0",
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

    def app(child="", bind="", **more):
        shut = [str(main / ".env"), str(main / "data" / "shop.db"), str(home / ".ssh" / "id_made_up")]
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
def test_an_app_that_does_not_start_says_what_it_said(made_up, commit):
    app = made_up()
    commit(app.main, "server.py", "import sys\nprint('MAIL_FROM is missing')\nsys.exit(1)\n")
    with pytest.raises(AeError, match="MAIL_FROM is missing"):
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
    docker.problems["/cart"] = looking.Stopped("Step 1 couldn't be done: it isn't there", 0)
    shots = pictures.take(docker.app, [screen("Shop", "/", "#open"), screen("Cart", "/cart")], tmp_path / "ae", docker=True)
    assert docker.screens == [(390, 844, "/", ["#open"], True), (390, 844, "/cart", [], True)]
    assert [(shot.picture.startswith(looking.PNG), shot.why) for shot in shots] == [
        (True, ""), (False, "Step 1 couldn't be done: it isn't there")]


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
