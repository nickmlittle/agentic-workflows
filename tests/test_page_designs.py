"""Designs in the talk, and the place to try them.

The real page runs in Node, with stand-ins for the document and for the frames. So this shows what's drawn, what's
opened and what happens on a press. It doesn't show how it looks, nor what a browser lets a design do: for that, open it
with `scripts/try_page.py designs`, and `hostile`.
"""

import json
import re
import subprocess
import sys

import pytest
from test_page_rules import NODE, RULES

from ae.service.store import Store
from ae.service.web import Requests

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


# What `scripts/try_page.py` begins with


@pytest.fixture
def shown(home, monkeypatch, tmp_path, git):
    """The designs of one of its states, and what's sent for each."""
    monkeypatch.syspath_prepend(str(RULES.parents[4] / "scripts"))
    path = sys.path[:]
    import try_page

    from ae.service import designs

    sys.path[:] = path
    folder = tmp_path / "recipe-box"
    folder.mkdir()
    git("init", "-qb", "main", cwd=folder)
    store = Store(tmp_path / "ae.db")
    talk = store.make_project("recipe-box", [str(folder)])["conversation"]["id"]

    def of(state):
        kept = try_page.show_designs(store, talk, folder, state)
        return try_page, store, [(one, {each["key"]: designs.read(store, one["id"], each["key"]).decode() for each in one["designs"]
                                        if not (state == "unopened" and each["key"] == "C")}) for one in kept]  # that one isn't there

    yield of
    store.close()


@pytest.mark.git
@pytest.mark.parametrize("state", ["design", "designs", "versions", "unopened", "hostile"])
def test_each_state_to_try_has_designs_that_can_be_shown(shown, state):
    try_page, store, kept = shown(state)
    assert state in try_page.STATES and set(try_page.SETS) <= set(try_page.STATES)
    for one, pages in kept:
        assert not any(Requests(store, None).design(one["id"], key)["problem"] for key in pages)
        for text in pages.values():
            for script in re.findall(r"<script>(.*?)</script>", text, re.DOTALL):
                done = subprocess.run([NODE, "--check", "-"], input=script, capture_output=True, text=True, encoding="utf-8")
                assert done.returncode == 0, done.stderr
    if state == "unopened":
        assert "isn't in commit" in Requests(store, None).design(kept[0][0]["id"], "C")["problem"]
    if state == "versions":
        assert "By aisle, version 2" in kept[1][1]["A"] and "version 2" not in kept[0][1]["A"]
        assert "only in the folder" not in json.dumps([pages for _, pages in kept])
