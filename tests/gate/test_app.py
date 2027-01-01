"""`ae app`: opening the page, once more, and stopping."""

import os
import signal
import subprocess
import sys
import threading
import time

import pytest

from ae import service
from ae.commands import app
from ae.service.leads import Leads
from patience import until


@pytest.fixture
def shown(monkeypatch):
    shown = []
    monkeypatch.setattr(app.webbrowser, "open", shown.append)
    return shown


def test_an_agent_cannot_open_it(ae, monkeypatch, shown):
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    done = ae("app")
    assert done.exit_code and "Only the owner" in done.output and shown == []


def test_a_second_time_opens_one_more_page_of_the_one_that_runs(home, shown):
    assert not app.open_another()  # nothing runs
    page = service.start(PAGE, Leads, 0, app.webbrowser.open)
    try:
        with app.files.noted(app._address_file(), page.server.name):
            assert app.open_another()
            assert len(shown) == 1 and "#code=" in shown[0]
            assert page.server.key not in app._address_file().read_text()
    finally:
        page.close()
    assert not app.open_another()


@pytest.mark.parametrize("left", ["", "127.0.0.1", "127.0.0.1:x", "127.0.0.1:1", "evil.example:80", "\x00"])
def test_what_a_killed_one_left_behind_is_not_trusted(home, left):
    app._address_file().parent.mkdir(parents=True)
    app._address_file().write_text(left)
    assert not app.open_another()


PAGE = app.Path(service.__file__).with_name("page")


def test_the_page_has_only_files_that_can_be_served(home):
    files = (file.relative_to(PAGE) for file in PAGE.rglob("*") if file.is_file())
    names = {file.as_posix() for file in files if not any(part.startswith(".") for part in file.parts)}
    assert {f"/{name}" for name in names} == set(service.web._files(PAGE))
    html = (PAGE / "new" / "index.html").read_text(encoding="utf-8")
    # The page's policy lets nothing else in.
    assert "<style" not in html and "style=" not in html and "<script>" not in html and "http" not in html
    assert not [file.name for file in PAGE.rglob("*.js") if "innerHTML" in file.read_text(encoding="utf-8")]


@pytest.mark.slow
@pytest.mark.skipif(sys.platform == "win32", reason="Windows can't ask a program to end like this")
@pytest.mark.parametrize("how", ["SIGTERM", "SIGINT", "SIGHUP"])  # the last isn't there on Windows
def test_it_stops_when_it_is_told_to(home, how):
    # What ends leftovers looks at the whole laptop, so also at the owner's own agents. tests/gate/test_leftovers.py tries it.
    code = (
        "import webbrowser\nfrom ae.commands import app\nfrom ae.sessions import program\n"
        "program.end_leftovers = lambda: print('leftovers', flush=True)\n"
        "webbrowser.open = lambda url: print('open', flush=True)\napp.run(18137)\nprint('ended')"
    )
    run = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, env={**os.environ})
    late = threading.Timer(20, run.kill)
    late.start()
    assert run.stdout.readline() == "leftovers\n"  # before an agent of its own can begin
    while "open" not in run.stdout.readline():
        assert run.poll() is None
    begun = time.monotonic()
    run.send_signal(getattr(signal, how))
    said = run.stdout.read()
    late.cancel()
    assert run.wait() == 0 and "ended" in said
    assert time.monotonic() - begun < 10
    assert not app._address_file().exists()


def test_it_stops_at_whatever_moment_it_is_told_to(home, tmp_path):
    # Told once, at the first line that the main thread comes to after the page opened, then in another run at the
    # second, and so on. So also at one where it has a lock, which it can't take again: a handler that needs the
    # same lock never comes back.
    code = """
import signal, sys, types, webbrowser
from ae.commands import app
from ae.sessions import program

def tell(frame, event, _):
    global left
    if event == "line":
        left -= 1
        if not left:
            signal.raise_signal(signal.SIGINT)
    return tell

def opened(url):
    waits = sys._getframe(1)
    assert waits.f_code is app.run.__code__
    waits.f_trace = tell
    sys.settrace(tell)

program.end_leftovers = lambda: None  # as above
webbrowser.open = opened
app.time = types.SimpleNamespace(sleep=lambda _: None)  # so that it's quick
for line in range(1, 16):
    print("line", line, flush=True)
    left = line
    app.run(18138)
    sys.settrace(None)
    assert left <= 0
print("ended")
"""
    said = tmp_path / "said"
    with said.open("w") as out:
        run = subprocess.Popen([sys.executable, "-c", code], stdout=out, stderr=out, env={**os.environ})
    try:
        until(lambda: run.poll() is not None, stood=said.read_text, what="Its end")
    finally:
        run.kill()
        run.wait()
    assert run.returncode == 0 and "ended" in said.read_text(), said.read_text()
    assert not app._address_file().exists()
