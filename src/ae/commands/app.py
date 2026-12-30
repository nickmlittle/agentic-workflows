"""`ae app`: your projects and their leads, on a page in the browser."""

from __future__ import annotations

import signal
import time
import webbrowser
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Callable, Optional

import typer

from ae import files, owner, settings

if TYPE_CHECKING:
    from ae.service import Service

# The service and the sessions are only loaded once it's sure that they're needed: every command of
# ae, such as the ones that agents' hooks run, loads this file.
ANSWERS_WITHIN = 5  # seconds
HERE = "127.0.0.1"


def app(
    times: Annotated[Optional[Path], typer.Option(
        "--times", metavar="FILE",
        help="Only write how long everything took to this file, as a table (CSV). Also while ae runs.")] = None,
    old: Annotated[bool, typer.Option(
        "--clear-old",
        help="Only delete the old lead chats of your projects and the streams without a plan, after a copy of all. "
             "Not while ae runs.")] = False,
) -> None:
    """Talk to your projects' leads in the browser. It runs until you press Ctrl-C.

    If it's running already, this opens one more page.
    """
    owner.must_be_here("Only the owner can open ae's page.", "Run `ae app` in a terminal of your own.")
    if old:
        return clear_old()
    if times is not None:
        return take_out_times(times)
    if open_another():
        print("ae is running already, so this opened its page once more.")
        return
    run()


def run(port: int | None = None) -> None:
    from ae import service
    from ae.sessions import program

    asked: list[bool] = []
    # The handler only notes it, and takes no lock, so no `Event` either: it may have interrupted this thread
    # just as it had that lock, and would wait for it for ever.
    before = {one: signal.signal(one, lambda *_: asked.append(True)) for one in _signals()}
    try:
        program.end_leftovers()
        with starts(port or service.PORT, webbrowser.open) as running:
            with files.noted(_address_file(), running.server.name):
                print("ae is running. Your browser opens its page.")
                print("Keep this window open, and press Ctrl-C here to stop. `ae app` opens the page again.")
                webbrowser.open(running.one_time_url())
                while not asked:
                    time.sleep(0.5)  # a signal doesn't cut it short, so this is how long stopping may wait
                print("Stopping. What was said is saved.")
    finally:
        for one, handler in before.items():
            signal.signal(one, handler)


def starts(port: int, open_page: Callable[[str], Any], runs: bool = True) -> Service:
    """The service with everyone who works for the owner. Without `runs`, all of it is made and nothing begins:
    `scripts/starts.py` tries a new ae that way."""
    from ae import service
    from ae.service.work import Team

    page = Path(service.__file__).with_name("page")
    return service.start(page, lambda store: Team(store, runs=runs), port, open_page)


def take_out_times(file: Path) -> None:
    from ae.service import times

    file = file.expanduser()
    count = times.take_out(settings.data_dir() / "service" / "ae.db", file)
    rows = f"{count:,} row{'' if count == 1 else 's'}"
    print(f"Wrote {file.absolute()}, with {rows}: what took time, when it began and ended, and how.")


def clear_old() -> None:
    from ae import service

    done = service.clear_old()
    if done is None or not done["copy"]:
        print("There's nothing to delete.")
    else:
        print(f"A copy of all of it, as it was before, is in {done['copy']}")
        for name, those in (("old lead chat", done["chats"]), ("stream without a plan", done["streams"])):
            for one in those:
                title = f" “{one['title']}”" if "title" in one else ""
                print(f"Deleted the {name}{title} of {one['project']}.")
    for one in (done or {}).get("kept", []):
        print(f"Kept the old lead chat of {one['project']}, as {one['why']}.")


def open_another() -> bool:
    """Whether ae is running, and was asked for one more page. It has no key, and gets none."""
    try:
        name = files.read(_address_file()).strip()
    except (OSError, UnicodeDecodeError):
        return False
    import http.client
    import json

    from ae.service import web

    host, _, port = name.partition(":")
    if host != HERE or not port.isdigit():
        return False
    link = http.client.HTTPConnection(host, int(port), timeout=ANSWERS_WITHIN)
    try:
        link.request("POST", web.OPEN, "{}", {"Content-Type": "application/json", web.OPEN_HEADER: "1"})
        answer = link.getresponse()
        return answer.status == 200 and json.loads(answer.read()) == {}
    except (OSError, http.client.HTTPException, ValueError):
        return False  # it was killed, and something else may be there now
    finally:
        link.close()


def _address_file() -> Path:
    return settings.data_dir() / "service" / "address"


def _signals() -> list[int]:
    names = ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK")  # the last is Windows closing the window
    return [getattr(signal, name) for name in names if hasattr(signal, name)]
