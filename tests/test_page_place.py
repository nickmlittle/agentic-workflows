"""An update never moves your place: the real page in a real browser, with updates coming in (ticket 409).

ae is run as `scripts/try_page.py` runs it, with made-up projects and agents. It needs Chrome and Node 22 or newer, and is
left out where either isn't there. `CHROME` says where Chrome is, if not in the usual place."""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from test_page_rules import NODE

REPO = Path(__file__).resolve().parents[1]
CHROMES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium")
CHROME = os.environ.get("CHROME") or next((one for one in CHROMES if Path(one).exists()), None)
NEW_ENOUGH = bool(NODE) and int(subprocess.run([NODE, "-p", "process.versions.node.split('.')[0]"], capture_output=True,
                                              text=True, timeout=60).stdout or 0) >= 22

pytestmark = pytest.mark.skipif(not CHROME or not NEW_ENOUGH or os.name == "nt", reason="needs Chrome and Node 22")


def free() -> int:
    with socket.socket() as one:
        one.bind(("127.0.0.1", 0))
        return one.getsockname()[1]


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


def an_address(door: int, trial: subprocess.Popen, log: Path) -> str:
    """A one-time address of the page, once ae is there."""
    ends = time.monotonic() + 90
    while time.monotonic() < ends and trial.poll() is None:
        try:
            urllib.request.build_opener(Stay).open(f"http://127.0.0.1:{door}/", timeout=5)
        except urllib.error.HTTPError as answer:
            return answer.headers["Location"]
        except OSError:
            time.sleep(0.2)
    raise AssertionError(f"ae didn't come up:\n{log.read_text('utf-8', 'replace')}")


def browsed(tmp_path: Path, state: str) -> dict:
    port, door, log = free(), free(), tmp_path / "ae.log"
    with log.open("w") as out:
        trial = subprocess.Popen([sys.executable, str(REPO / "scripts" / "try_page.py"), state, "--still", "--no-browser",
                                  "--folder", str(tmp_path / "trial"), "--port", str(port), "--door", str(door)],
                                 stdout=out, stderr=subprocess.STDOUT)
    try:
        done = subprocess.run([NODE, str(REPO / "tests" / "page_place.mjs"), CHROME, an_address(door, trial, log),
                               str(tmp_path / "chrome")], capture_output=True, text=True, encoding="utf-8", timeout=240)
        assert done.returncode == 0 and done.stdout, done.stderr
        return json.loads(done.stdout)
    finally:
        trial.terminate()
        trial.wait(30)
        shutil.rmtree(tmp_path / "chrome", ignore_errors=True)


@pytest.mark.parametrize("state, panes", [
    # An opened question, the plan pane, the talk, Health and settings, on a busy day.
    ("busy", {"read", "planned", "side", "scroll"}),
    # A builder's chat, with its counts and what they open.
    ("found", {"talk", "writeup", "scroll"}),
])
def test_an_update_leaves_everyone_where_they_were(tmp_path, state, panes):
    saw = browsed(tmp_path, state)
    assert saw["threw"] == []
    assert saw["lost"] == []
    assert saw["news"], "nothing was told as news while it was scrolled"
    if state == "busy":
        assert saw["fits"] == {"commands": True, "answers 1280": True, "answers 390": True, "framed": True, "small": [],
                               "dot": True, "header 390": True, "header 1280": True, "bold": True}
        assert saw["added"] == ["#chats", True, "project:name"]
        assert saw["arriving"] == {"grew": True, "selected": True}
        assert saw["work"] == {"long": True, "top": 0, "title": True, "later": 0}
        assert saw["said"] == {"close": [], "plain": [], "underlined": [], "cut": [], "loud": []}
    assert saw["phone"] == "CDCD", "the phone didn't send what was typed"
    assert saw["drawn"] == {"row": True, "code": True, "above": True, "moved": True}
    assert panes <= set(saw["kept"]), "a pane that was meant to be looked at never had anything to scroll"
    assert set(saw["typed"]) == {"kept"}
    assert set(saw["panels"]) <= {"open"} and (state != "found" or saw["panels"])
    assert set(saw["moved"]) <= {"on"}
    assert set(saw["refused"]) <= {"back"} and (state != "busy" or saw["refused"])
