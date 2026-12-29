"""The new Now screen: what it says of ae's answer (run with Node where that's installed), and that its files hold to
the page's content policy."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import ae.service

PAGE = Path(ae.service.__file__).with_name("page")
NEW = PAGE / "new"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


def js(expression, **given):
    """The value of some JavaScript that uses the new page's rules as `r` and what's given by name."""
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in given.items())
    code = f"import * as r from {json.dumps((NEW / 'now-rules.js').as_uri())};\n{names}" \
           f"process.stdout.write(JSON.stringify({expression}) ?? 'null');"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def flight(task="t1", state="working", step=2, of=6, why="", paused=False):
    return {"task": task, "ticket": "12", "title": "Add a tide table", "step": step, "of": of, "name": "Build",
            "state": state, "why": why, "chat": "c1", "paused": paused}


def stream(id="s1", state="under way", total=14, done=8, done_since=2, flights=(), next=(), left=18000, phase="Build"):
    return {"id": id, "title": "Harbour", "state": state, "phase": phase, "total": total, "done": done,
            "done_since": done_since, "flight": list(flights), "next": list(next), "left": left, "chats": ["c9"]}


def now(streams=(), fixes=None, waits=(), done=()):
    projects = [{"project": "p1", "name": "tides", "streams": list(streams), "fixes": fixes}]
    return {"since": "", "projects": projects, "waits": list(waits), "done": list(done), "decided": []}


def wait(kind="question", options=("a", "b"), many=False, about=None, question="Round the times?"):
    return {"kind": kind, "project": "p1", "conversation": "c1", "question": question, "about": about or {},
            "options": [{"id": one, "label": one.upper(), "detail": ""} for one in options], "pick": [], "pick_why": "",
            "many": many, "decision": "d1", "stream": "s1", "task": None, "ticket": "", "title": "Harbour", "plan": False}


@needs_node
def test_the_heading_says_what_waits():
    assert js("r.heading(a)", a=now([stream()], waits=[wait(), wait()])) == "2 wait for you"
    assert js("r.heading(a)", a=now([stream()], waits=[wait()])) == "1 waits for you"
    assert js("r.heading(a)", a=now([stream()])) == "Nothing waits for you"
    assert js("r.heading(a)", a=now([stream(done=14, left=None)])) == "All of it is done"
    assert js("r.heading(a)", a={**now(), "projects": []}) == "Nothing waits for you"
    fixes = {"flight": [], "next": [{"task": "t", "ticket": "1", "title": "x"}], "done_since": 0}
    assert js("r.heading(a)", a=now([stream(done=14)], fixes=fixes)) == "Nothing waits for you"


@needs_node
def test_a_streams_line():
    assert js("r.line(s)", s=stream()) == ["Build", "8 of 14", "5 h left"]
    assert js("r.line(s)", s=stream(left=1500)) == ["Build", "8 of 14", "25 min left"]
    assert js("r.line(s)", s=stream(left=None)) == ["Build", "8 of 14"]
    assert js("r.line(s)", s=stream(state="paused")) == ["Paused", "8 of 14"]
    assert js("r.strips(s)", s=stream(total=4, done=3, done_since=2)) == ["done", "since", "since", "open"]


@needs_node
def test_what_a_flight_says():
    at = js("r.flight(f)", f=flight())
    assert (at["says"], at["kind"], at["along"]) == ("Build", "", 25)
    at = js("r.flight(f)", f=flight(state="stuck", why="The checks fail."))
    assert (at["says"], at["kind"]) == ("The checks fail.", "stuck")
    assert js("r.flight(f)", f=flight(state="queued", why="Starts when a builder is free"))["says"] == "Starts when a builder is free"
    at = js("r.flight(f)", f=flight(state="stopped", why="You stopped it."))
    assert (at["kind"], at["says"]) == ("stopped", "You stopped it.")
    assert js("r.flight(f)", f=flight(why="Finishing Build, then it pauses.", paused=True))["says"].startswith("Finishing")
    assert js("r.flight(f)", f=flight(state="waits", why="Merge it?"))["says"] == "Waits for you"


@needs_node
def test_what_now_can_answer_itself():
    # Only where all that a yes covers is in what /api/now says.
    ok = lambda one: js("r.answersHere(w)", w=one)
    assert ok(wait())
    assert ok(wait("permission", ("yes", "no")))
    assert ok(wait("trust", ("yes", "no"), about={"folders": ["/tmp/a"]}))
    assert ok(wait("held", ("again", "drop")))
    assert ok(wait("skip", ("yes", "no")))
    assert ok(wait("folder", ("keep", "delete"), about={"files": ["a.txt"]}))
    assert not ok(wait("folder", ("keep", "delete"), about={"files": [str(n) for n in range(9)]}))
    for kind in ("work", "merge", "plan", "tickets", "switch", "something new"):
        assert not ok(wait(kind, ("yes", "no"))), kind
    assert not ok(wait(many=True))
    assert not ok(wait(options=()))
    assert not ok(wait(options=("keep", "other")))  # it would replace something: why is in today's page
    assert not ok(wait(about={"designs": "s"}))
    # What a permission also covers, and only today's page shows: what's written, a folder opened, secrets, other folders.
    for about in ({"what": "edit", "detail": "+x"}, {"what": "read", "opens": "/tmp/b"}, {"what": "run", "may_show": "/tmp/b"},
                  {"what": "run", "plainly": {"does": [], "outside": ["/tmp/b"]}}):
        assert not ok(wait("permission", ("yes", "no"), about=about)), about
    assert ok(wait("permission", ("yes", "no"), about={"what": "run", "plainly": {"does": [], "outside": []}}))


@needs_node
def test_the_files_that_a_yes_would_delete_go_by_their_names():
    about = {"files": [{"name": "a.txt", "size": 3}, {"name": "b/c.log", "size": 4}]}
    assert js("r.fileNames(a)", a=about) == ["a.txt", "b/c.log"]


@needs_node
def test_a_link_to_work_opens_that_piece_of_work():
    # Today's page opens only a lead's talk by its own id. A worker's goes by its piece of work.
    worker = {**wait("permission"), "conversation": "w1", "task": "t 1"}
    lead = {**wait(), "conversation": "c1", "task": "t1"}
    assert js("r.work('t 1')") == "../index.html#work/t%201"
    assert js("r.lookAt(w)", w=worker) == "../index.html#work/t%201"
    assert js("r.lookAt(w)", w=wait()) == "../index.html#c1"
    assert js("r.talkAbout(w, false)", w=worker) == "../index.html#work/t%201"
    assert js("r.talkAbout(w, true)", w=lead) == "../index.html#c1"


@needs_node
def test_both_stop_controls_show_when_one_thing_was_continued_again():
    fixes = {"flight": [], "next": [{"task": "t3", "ticket": "3", "title": "x"}], "done_since": 0}
    pressed = [{"stream": "s1"}, {"stream": "s2"}, {"task": "t3"}]
    all_stopped = now([stream("s1", state="paused"), stream("s2", state="paused")], fixes=fixes)
    assert js("r.stillToStop(a, s)", a=all_stopped, s=pressed) == []
    one_again = now([stream("s1"), stream("s2", state="paused")], fixes=fixes)
    assert js("r.stillToStop(a, s)", a=one_again, s=pressed) == [{"stream": "s1"}]
    assert js("r.toContinue(a, s)", a=one_again, s=pressed) == [{"stream": "s2"}, {"task": "t3"}]


@needs_node
def test_stop_all_pauses_what_is_listed_and_continue_undoes_only_that():
    fixes = {"flight": [flight("t1"), flight("t2", state="paused", paused=True)],
             "next": [{"task": "t3", "ticket": "3", "title": "x"}], "done_since": 0}
    answer = now([stream("s1"), stream("s2", state="paused")], fixes=fixes)
    assert js("r.toStop(a)", a=answer) == [{"stream": "s1"}, {"task": "t1"}, {"task": "t3"}]
    stopped = [{"stream": "s1"}, {"stream": "gone"}, {"task": "t1"}]
    answer = now([stream("s1", state="paused")], fixes={"flight": [flight("t1", paused=True)], "next": [], "done_since": 0})
    assert js("r.toContinue(a, s)", a=answer, s=stopped) == [{"stream": "s1"}, {"task": "t1"}]
    assert js("r.toContinue(a, s)", a=now([stream("s1")]), s=stopped) == []


@needs_node
def test_done_since_by_stream():
    done = [{"task": "a", "project": "p1", "stream": "s1", "ticket": "1", "title": "One", "ended": "2"},
            {"task": "b", "project": "p1", "stream": "", "ticket": "2", "title": "Two", "ended": "1"}]
    assert js("r.doneBy(a)", a=now([stream()], done=done)) == [
        {"name": "Harbour", "titles": ["One"]}, {"name": "tides, small fixes", "titles": ["Two"]}]


@needs_node
def test_addresses_in_todays_page():
    assert js("r.talk('c 1')") == "../index.html#c%201"


def test_the_files_hold_to_the_content_policy():
    """No script or style written into the page, no HTML from text, and nothing from outside the laptop."""
    html = (NEW / "index.html").read_text("utf-8")
    assert not re.search(r"<script(?![^>]*\bsrc=)|<style|\sstyle=|\son[a-z]+=", html)
    for one in (*NEW.glob("*.js"), *NEW.glob("*.css"), NEW / "index.html"):
        text = one.read_text("utf-8")
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|setAttribute\('style'", text), one.name
        if one.name != "inter.css":
            assert not re.search(r"https?://(?!www\.w3\.org/2000/svg)", text), one.name  # SVG's name, which loads nothing


def test_it_is_served_by_ae():
    from ae.service.web import KINDS, _files

    served = _files(PAGE)
    for name in ("index.html", "page.js", "now-rules.js", "stop.js", "look.css", "tokens.css", "inter.css"):
        assert f"/new/{name}" in served, name
    assert ".js" in KINDS
