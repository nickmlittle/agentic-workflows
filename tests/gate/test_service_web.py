"""The service's server, with each of its safety rules tried by someone who'd break it."""

import http.client
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

import pytest
from simulated_work import AGENTS, AGREED, switched_on

from ae import service, settings, tickets
from ae.errors import AeError
from ae.rules import flows, now
from ae.rules.counting import Counting
from ae.service import designs, live, looking, planning, walk, web
from ae.service.desk import tickets_of

NASTY = "<script>alert(1)</script><img src=x onerror=alert(1)>"


class StandIn(service.Runner):
    """Notes what it's told, and does nothing."""

    def __init__(self, store):
        super().__init__(store)
        self.told, self.fails = [], None

    def _note(self, *what):
        self.told.append(what)
        if self.fails:
            raise self.fails

    def said(self, conversation):
        self._note("said", conversation)

    def flow_moved(self):
        self._note("flow_moved")

    def file_fix(self, flow, text):
        self._note("file_fix", flow, text)

    def answered(self, decision):
        self._note("answered", decision["id"], decision["choices"], decision["words"])

    def stop(self, conversation):
        self._note("stop", conversation)

    def opened(self, conversation):
        self._note("opened", conversation)

    def again(self, conversation):
        self._note("again", conversation)

    def fresh(self, conversation):
        self._note("fresh", conversation)

    def retry(self, decision, part):
        self._note("retry", decision, part)

    def hold(self, task):
        self._note("hold", task)

    def dont_start(self, held):
        self._note("dont_start", held)

    def start_now(self, held):
        self._note("start_now", held)

    def leave_out(self, held, part, out):
        self._note("leave_out", held, part, out)

    def typing(self, held):
        self._note("typing", held)

    def anyway(self, decision):
        self._note("anyway", decision)

    def switch_off(self, project):
        self._note("switch_off", project)

    def carry_on(self, task):
        self._note("carry_on", task)

    def try_now(self, task):
        self._note("try_now", task)

    def review_with(self, task, tool, stage):
        self._note("review_with", task, tool, stage)

    def pause(self, task="", stream="", now=False):
        self._note("pause", task, stream, *(["now"] if now else []))

    def resume(self, task="", stream=""):
        self._note("resume", task, stream)

    def drop(self, task, why=""):
        self._note("drop", task, why)

    def drop_designs(self, set):
        self._note("drop_designs", set)

    def take_up(self, set):
        self._note("take_up", set)

    def pick_up(self, entry):
        self._note("pick_up", entry)

    def use(self, task, role, tool, model="", effort=""):
        self._note("use", task, role, tool, model, effort)

    def tools(self):
        return [{"name": "claude", "label": "Claude Code", "there": True, "install": "", "models": ["auto", "opus", "sonnet"],
                 "efforts": ["auto", "low", "high"]}]

    def files(self, task, stage="", since=""):
        return {"files": [], "stage": stage}

    def doing(self, task):
        return "Running the checks."

    def close(self):
        # Its agents' last words can still be saved.
        self.told.append(("close", self.store.state()["rev"]))


@pytest.fixture
def page(tmp_path):
    page = tmp_path / "page"
    (page / "parts").mkdir(parents=True)
    (page / "new").mkdir()
    (page / "new" / "index.html").write_text("<p>the page</p>", encoding="utf-8")
    (page / "app.js").write_text("1", encoding="utf-8")
    (page / "parts" / "look.css").write_text("p {}", encoding="utf-8")
    (page / ".hidden.js").write_text("secret", encoding="utf-8")
    (page / "notes.md").write_text("secret", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    return page


@pytest.fixture
def served(home, page):
    with service.start(page, StandIn, port=0) as served:
        yield served


@pytest.fixture
def chat(served):
    return served.store.make_project("Garden")["conversation"]["id"]


def ask(url, method="GET", body=None, **headers):
    """A request exactly as given: no library tidies its path."""
    at = urlsplit(url)
    path = url.split(at.netloc, 1)[1].split("#")[0] or "/"
    link = http.client.HTTPConnection(at.hostname, at.port, timeout=10)
    link.putrequest(method, path, skip_host="Host" in headers)
    if body is not None:
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers.setdefault("Content_Type", "application/json")
        headers.setdefault("Content_Length", str(len(body)))
    for name, value in headers.items():
        for one in value if isinstance(value, list) else [value]:
            link.putheader(name.replace("_", "-"), one)
    link.endheaders(body)
    answer = link.getresponse()
    answer.body = answer.read()
    link.close()
    return answer


def here(served):
    return served.url.split("/#")[0]


def key_of(served):
    return served.url.split("#key=")[1]


def api(served, path, body=None, **headers):
    headers.setdefault("X_AE_Key", key_of(served))
    method = headers.pop("method", "GET" if body is None else "POST")
    answer = ask(f"{here(served)}/api/{path}", method, body, **headers)
    return answer.status, json.loads(answer.body)


def raw(served, text):
    """Whatever comes back for these bytes, until the server hangs up."""
    at = urlsplit(served.url)
    with socket.create_connection((at.hostname, at.port), timeout=10) as link:
        link.sendall(text.encode())
        got = b""
        while True:
            more = link.recv(65536)
            if not more:
                return got.decode()
            got += more


def propose(served, chat):
    switched_on(served.store, chat, AGREED)
    return served.store.propose(
        chat, ticket="7", title="The gate", agreed=AGREED, agents=AGENTS)["id"]


def at_its_example(served, project):
    """A back end only feature whose example waits for the owner's press. Its flow."""
    talk = served.store.start_flow(project, "feature", "Orders overnight.", "prove", "exampled", onto_build=False)["id"]
    flow = served.store.flow_of(talk)["id"]
    served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "back", "face_why": "Nobody sees it."},
                                   {"goes_in": "An order.", "comes_out": "A file.", "failure": "It waits."})
    served.store.flow_agree(flow, "exampled, start")
    return flow


def at_its_question(served, project):
    """A feature whose developer asks about what was signed: its flow and that reading."""
    flow = at_its_example(served, project)
    served.store.flow_sign_example(flow, dict.fromkeys(("goes_in", "comes_out", "failure"), "") | {
        "goes_in": "An order.", "comes_out": "A file.", "failure": "It waits."}, "signed it")
    reading = served.store.begin_reading(flow, "claude")["id"]
    served.store.end_reading(reading, "done", report={
        "found": True, "summary": "It costs a day.", "items": [], "sensitive": "no", "changes_screen": "no",
        "question": {"ask": "Keep it?", "choices": ["Keep it", "Drop it"], "pick": "Keep it", "keeps": "Keep it"}})
    served.store.next_reading(flow)
    return flow, reading


def at_its_plan(served, project):
    """A feature whose plan is written and reviewed, where work is on. Its flow."""
    flow = at_its_example(served, project)
    example = {"goes_in": "An order.", "comes_out": "A file.", "failure": "It waits."}
    served.store.flow_sign_example(flow, example, "signed the example")
    read = {"summary": "Fine.", "sensitive": "no", "changes_screen": "no", "outcome_changed": ""}
    ticket = {"title": "Send it", "text": "At night.", "files": ["send.py"], "after": [], "level": "everyday", "spike": False}
    for report in ({**read, "found": False, "items": []}, {**read, "hours": 1, "tickets": [ticket]}, {**read, "findings": []}):
        reading = served.store.begin_reading(flow, "claude")["id"]
        served.store.end_reading(reading, "done", report=report)
        served.store.next_reading(flow)
    chat = served.store.flow_row(flow)["conversation"]
    switched_on(served.store, chat, AGREED)
    return flow


def at_its_check(served, project, built=False):
    """A feature at Your check, with one thing to try. Its flow and that try. With `built`, its tickets were made."""
    flow = at_its_plan(served, project)
    if built:
        (plan,) = [one["plan"] for one in now.answer(served.store.records_of_now())["flows"] if one["plan"]]
        yes = served.store.flow_start(flow, "go", plan["seen"])
        its = next(one for one in served.store.state()["projects"] if one["id"] == project)
        planning.start(served.store, tickets_of(its), yes["id"])
    while served.store.move_flow(flow, lambda run: run)["at"] != "check":
        served.store.move_flow(flow, lambda run: flows.advance(run, {
            "plan_reviewed": True, "start_pressed": True, "all_merged": True}))
    reading = served.store.begin_reading(flow, "claude")["id"]
    served.store.end_reading(reading, "done", report={
        "found": False, "summary": "It works.", "items": ["Send one."], "sensitive": "no", "changes_screen": "no"})
    return flow, reading


def to_sign_off(served, project, monkeypatch):
    """A Quick bug fix that waits for its design to be signed off, and the designs that there are. Its flow and their id."""
    bug = served.store.start_flow(project, "bug", "The map is small.", "prove", "drawn")["id"]
    flow = served.store.flow_of(bug)["id"]
    served.store.flow_skip(flow, "investigate", "go")
    served.store.flow_design(flow, True, "design it")
    made = served.store.ask_for_designs(bug, ticket="", title="The map", agent=AGENTS["builder"], agreed={
        "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main", "lands": "laptop"})
    drawn = served.store.keep_designs(bug, "The map", 1, repo="/gone", sha="0" * 40, designs=[
        {"key": "A", "name": "Way A", "line": "Bigger.", "good": "", "bad": "", "look": [], "file": "a.html"}],
        pick="", says="", task=made["id"])["id"]
    monkeypatch.setattr(designs, "problem", lambda store, id, key: "")  # it has no repo to be read from
    return flow, drawn


def at_its_walk(served, project, monkeypatch, name):
    """A walkthrough with a pin that's answered, brought to where the request of that name is pressed. What it names."""
    store = served.store
    talk = store.start_flow(project, "walk", "Cooking.", "prove", "walked")["id"]
    flow = store.flow_of(talk)["id"]
    ended = {"items": [], "found": True, "question": {"ask": "", "choices": [], "pick": ""}, "sensitive": "no",
             "changes_screen": "no"}
    screen = {"name": "A step", "path": "/cook", "clicks": []}
    store.end_reading(store.begin_reading(flow, "claude")["id"], "done", report={**ended, "summary": "One.", "screens": [screen]})
    (shoot,) = store.wanted_shoots()
    store.begin_shoot(shoot["id"])
    store.end_shoot(shoot["id"], "done", "", [{**screen, "picture": "step.png", "why": ""}])
    pin = store.flow_pin(flow, shoot["id"], 0, 500, 500, "tapped")["id"]
    example = {"goes_in": "One.", "comes_out": "Two.", "failure": "Three."}
    option = {"text": "Show it larger", "files": ["cook.py"], "back_end": name != "flow_pick_sign", **example}
    for report in ({"summary": "Small.", "suggestions": []}, {"summary": "Cheap.", "options": [option]}):
        store.end_reading(store.begin_pin_reading(pin, "claude")["id"], "done", report={**ended, **report})
    (pick,) = store.picks_of(flow)
    given = {"{walk}": flow, "{shoot}": shoot["id"], "{pin}": pin, "{pick}": pick["id"]}
    if name in ("flow_tickets", "flow_untickets", "flow_draw", "flow_pick_sign", "flow_pick_sign_example"):
        store.flow_pick(flow, pick["id"], True)
        store.flow_walked(flow, "chosen")
    if name in ("flow_untickets", "flow_draw", "flow_pick_sign", "flow_pick_sign_example"):
        walk.make_tickets(store, flow, "made", drop=lambda task: None)
    if name == "flow_pick_sign":
        store.flow_draw(flow, "drawing")
        called = store.picks_of(flow)[0]["design"]
        made = store.ask_for_designs(talk, ticket="", title=called, agent=AGENTS["builder"], agreed={
            "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main",
            "lands": "laptop"})
        given["{drawn}"] = store.keep_designs(talk, called, 1, repo="/gone", sha="0" * 40, designs=[
            {"key": "A", "name": "Way A", "line": "Bigger.", "good": "", "bad": "", "look": [], "file": "a.html"}],
            pick="", says="", task=made["id"])["id"]
        monkeypatch.setattr(designs, "problem", lambda store, id, key: "")  # it has no repo to be read from
    return given


EVERY_REQUEST = [
    ("GET", "state", None),
    ("GET", "unseen", None),
    ("GET", "phone", None),
    ("POST", "phone_setup", {}),
    ("POST", "phone_pair", {}),
    ("POST", "phone_cancel", {}),
    ("POST", "phone_remove", {"id": "x"}),
    ("GET", "now", None),
    ("POST", "here", {"at": "2020-01-01T00:00:00.000Z"}),
    ("GET", "conversation?id={chat}", None),
    ("GET", "changes?after=0", None),
    ("POST", "project", {"name": "Orchard", "folders": [], "once": "1"}),
    ("POST", "say", {"conversation": "{chat}", "text": "Beans", "once": "1"}),
    ("POST", "answer", {"decision": "{decision}", "words": "yes"}),
    ("POST", "take_answer_back", {"decision": "{decision}", "press": "2020-01-01T00:00:00.000Z"}),
    ("POST", "look_over", {"decided": "{decided}", "how": "kept"}),
    ("POST", "stop",{"conversation": "{chat}"}),
    ("GET", "folders", None),
    ("POST", "take_back", {"entry": "{entry}"}),
    ("POST", "seen", {"conversation": "{chat}", "place": 1}),
    ("POST", "opened", {"conversation": "{chat}"}),
    ("POST", "again", {"conversation": "{chat}"}),
    ("POST", "fresh", {"conversation": "{chat}"}),
    ("POST", "retry", {"decision": "{decision}", "part": "1"}),
    ("GET", "work?id={task}", None),
    ("GET", "tools", None),
    ("GET", "files?task={task}", None),
    ("GET", "building?project={project}", None),
    ("POST", "anyway", {"decision": "{decision}"}),
    ("POST", "switch_off", {"project": "{project}"}),
    ("POST", "close_folder", {"project": "{project}", "folder": "/ours/papers"}),
    ("POST", "hold", {"task": "{task}"}),
    ("POST", "carry_on", {"task": "{task}"}),
    ("POST", "try_now", {"task": "{task}"}),
    ("POST", "review_with", {"task": "{task}", "tool": "claude", "stage": "s2"}),
    ("POST", "pause", {"task": "{task}"}),
    ("POST", "resume", {"stream": "s"}),
    ("POST", "start_ticket", {"project": "{project}", "ticket": "{ticket}", "once": "s1"}),
    ("POST", "cancel_start", {"entry": "{started}"}),
    ("POST", "dont_start", {"held": "h"}),
    ("POST", "start_now", {"held": "h"}),
    ("POST", "leave_out", {"held": "h", "part": 0, "out": True}),
    ("POST", "typing", {"held": "h"}),
    ("POST", "new_chat", {"project": "{project}", "once": "c1", "title": "A thought"}),
    ("POST", "start_chat", {"project": "{project}", "words": "Why twice?", "once": "c2"}),
    ("POST", "start_flow", {"project": "{project}", "kind": "bug", "words": "It loses time.", "mode": "prove", "once": "f1"}),
    ("POST", "flow_skip", {"flow": "{flow}", "block": "fix", "once": "fs"}),
    ("POST", "flow_back", {"flow": "{flow}", "block": "investigate", "once": "fb"}),
    ("POST", "flow_pause", {"flow": "{flow}"}),
    ("POST", "flow_resume", {"flow": "{flow}"}),
    ("POST", "flow_read_again", {"flow": "{flow}", "reading": "r"}),
    ("POST", "flow_retake", {"flow": "{flow}", "shoot": "s"}),
    ("POST", "flow_copy_again", {"flow": "{flow}"}),
    ("POST", "flow_pin", {"flow": "{walk}", "shoot": "{shoot}", "screen": 0, "x": 700, "y": 660, "once": "wp"}),
    ("POST", "flow_pin_say", {"flow": "{walk}", "pin": "{pin}", "text": "Too small.", "once": "ws"}),
    ("POST", "flow_pin_again", {"flow": "{walk}", "pin": "{pin}", "once": "wa"}),
    ("POST", "flow_pick", {"flow": "{walk}", "pick": "{pick}", "picked": True}),
    ("POST", "flow_pick_face", {"flow": "{walk}", "pick": "{pick}", "face": "front"}),
    ("POST", "flow_walked", {"flow": "{walk}", "once": "wc"}),
    ("POST", "flow_tickets", {"flow": "{walk}", "once": "wt", "shown": "As shown."}),
    ("POST", "flow_untickets", {"flow": "{walk}", "once": "wu"}),
    ("POST", "flow_draw", {"flow": "{walk}", "once": "wd"}),
    ("POST", "flow_pick_sign", {"flow": "{walk}", "pick": "{pick}", "set": "{drawn}", "key": "A", "once": "wg"}),
    ("POST", "flow_pick_sign_example", {"flow": "{walk}", "pick": "{pick}", "goes_in": "One.", "comes_out": "Two.", "failure": "Three.", "once": "wx"}),
    ("POST", "flow_file", {"flow": "{flow}", "text": "What the owner saw"}),
    ("POST", "flow_design", {"flow": "{flow}", "first": True, "once": "fd"}),
    ("POST", "flow_sign", {"flow": "{signing}", "set": "{drawn}", "key": "A", "once": "fg"}),
    ("POST", "flow_sign_example", {"flow": "{example}", "goes_in": "An order.", "comes_out": "A file.", "failure": "It waits.", "once": "fx"}),
    ("POST", "flow_choose", {"flow": "{asked}", "reading": "{reading}", "choice": "Keep it", "once": "fz"}),
    ("POST", "flow_start", {"flow": "{planned}", "once": "go", "seen": "{shown}"}),
    ("POST", "flow_tried", {"flow": "{checked}", "reading": "{tried}", "item": "0", "how": "works"}),
    ("POST", "flow_wrong", {"flow": "{checked}", "reading": "{tried}", "once": "wrong"}),
    ("POST", "flow_right", {"flow": "{checked}", "reading": "{tried}", "once": "right"}),
    ("POST", "flow_mode", {"flow": "{flow}", "mode": "merge", "once": "fm"}),
    ("POST", "flow_face", {"flow": "{feature}", "face": "back", "once": "ff"}),
    ("POST", "flow_agree", {"flow": "{feature}", "once": "fa"}),
    ("POST", "put_away", {"conversation": "{chat}", "away": True}),
    ("POST", "drop", {"task": "{task}"}),
    ("POST", "use", {"task": "{task}", "role": "reviewer", "tool": "claude"}),
    ("GET", "design?set={set}&key=A", None),
    ("GET", "prototypes?project={project}", None),
    ("GET", "backlog?project={project}", None),
    ("GET", "live?project={project}", None),
    ("POST", "live_add", {"project": "{project}", "title": "Beans"}),
    ("POST", "live_move", {"project": "{project}", "tickets": ["{jotted}"], "to": "new"}),
    ("POST", "live_edit", {"project": "{project}", "ticket": "{jotted}", "title": "Peas"}),
    ("POST", "live_split", {"project": "{project}", "ticket": "{jotted}", "first": "Pea", "second": "Pod"}),
    ("POST", "live_drop", {"project": "{project}", "ticket": "{jotted}"}),
    ("POST", "live_put_back", {"project": "{project}", "ticket": "{jotted}"}),
    ("POST", "live_rename", {"project": "{project}", "build": "{build}", "name": "Garden"}),
    ("POST", "live_cancel", {"project": "{project}", "build": "{build}", "to": "backlog"}),
    ("POST", "live_undo", {"project": "{project}", "press": "{press}"}),
    ("POST", "live_review", {"project": "{project}", "build": "{build}"}),
    ("POST", "live_answer", {"project": "{project}", "build": "{build}", "words": "By price."}),
    ("POST", "live_start", {"project": "{project}", "build": "{build}", "once": "1"}),
    ("POST", "live_stop", {"project": "{project}", "build": "{build}", "ticket": "{jotted}"}),
    ("POST", "live_finish", {"project": "{project}", "build": "{build}", "to": "backlog"}),
    ("POST", "live_keep", {"project": "{project}", "build": "{build}"}),
    ("POST", "live_outcome", {"project": "{project}", "build": "{build}", "outcome": "Less."}),
    ("POST", "live_put_into", {"project": "{project}", "build": "{build}"}),
    ("POST", "live_redesign", {"project": "{project}", "build": "{build}"}),
    ("POST", "live_tried", {"project": "{project}", "ticket": "{jotted}", "right": True}),
    ("GET", "prototype?project={project}&place=x", None),
    ("POST", "shelve", {"project": "{project}", "id": "kept:{chat}:Beds", "archived": True}),
    ("GET", "health?project={project}", None),
    ("GET", "worktrees?project={project}", None),
    ("POST", "clear", {"project": "{project}", "ids": []}),
    ("POST", "test_limit", {"project": "{project}", "seconds": 60}),
    ("POST", "design_opened", {"set": "{set}", "key": "A", "opened": False, "words": "Oh"}),
    ("POST", "drop_designs", {"set": "{set}"}),
    ("POST", "pick_up", {"entry": "{entry}"}),
    ("GET", "settings", None),
    ("GET", "picture?task={task}&name=1", None),
    ("POST", "screen_open", {"task": "{task}", "side": "built", "sha": "0" * 40}),
    ("POST", "screen_do", {"screen": "none", "act": {"click": "1,1"}}),
    ("POST", "screen_close", {"screen": "none"}),
    ("GET", "project_settings?project={project}", None),
    ("POST", "save_settings", {"mark": "", "changed": {"agents_at_once": "2"}}),
    ("POST", "save_project", {"project": "{project}", "mark": "", "changed": {}, "agreed": []}),
]


def running_build(served, project, given, request, monkeypatch):
    """The build is started and its stream made. For "keep" another ticket that takes long waits to be agreed, and for
    "tried" the ticket is merged."""
    plan = live.of(served.store)
    monkeypatch.setattr(served.store, "switched", lambda _: {"/garden": {}})

    def look(build, numbers, minutes):
        chat = plan.review(project, build)["tell"]
        needed = {"without": "Less."} if request in ("live_outcome", "live_put_into") else {}
        plan.reviewed(project, chat, build, "ready",
                      {"tickets": [{"ticket": one, "minutes": minutes, **needed} for one in numbers]})

    look(given["{build}"], [given["{jotted}"]], 5)
    decision = plan.start(project, given["{build}"], "s")["decision"]
    tracker = tickets_of(next(one for one in served.store.state()["projects"] if one["id"] == project))
    planning.start(served.store, tracker, decision["id"])
    if request == "live_keep":
        more = plan.add(project, "Leeks")["backlog"][-1]["id"]
        plan.move(project, [more], given["{build}"])
        look(given["{build}"], [more], 600)
    if request == "live_tried":
        with served.store._change():
            served.store._add("task", project=project, conversation=decision["conversation"], ticket=given["{jotted}"],
                              title="Kale", agreed={}, workflow=[], version=1, state="done", made="2030-01-01T00:00:00",
                              held="", why="")
    if request in ("live_outcome", "live_put_into"):  # what the outcome names was taken out
        more = plan.add(project, "Leeks")["backlog"][-1]["id"]
        plan.move(project, [more], given["{build}"])
        look(given["{build}"], [more], 5)
        plan.move(project, [given["{jotted}"]], "backlog")
    served.runner.told.clear()


def build_of_a_design(served, project):
    """A build of a feature whose design was signed off."""
    chat = served.store.start_flow(project, "feature", "A bigger map.", "prove", "map")["id"]
    flow = served.store.flow_of(chat)["id"]
    served.store.flow_step_by_lead(chat, "Interview", "The map is bigger.", False,
                                   interview={"agreed": ["Bigger"], "still_open": [], "face": "front", "face_why": "Seen."})
    served.store.flow_agree(flow, "agree")
    task = served.store.ask_for_designs(chat, ticket="", title="The map", agent=AGENTS["builder"], agreed={
        "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "garden", "into": "main",
        "lands": "laptop"})
    drawn = served.store.keep_designs(chat, "The map", 1, repo="/gone", sha="0" * 40, designs=[
        {"key": "A", "name": "Way A", "line": "x", "good": "", "bad": "", "look": [], "file": "a.html"}],
        pick="", says="", task=task["id"])["id"]
    served.store.flow_sign(flow, drawn, "A", "sign the map")
    served.store.flow_skip(flow, "buildable", "looked")
    served.runner.told.clear()
    return next(one["id"] for one in live.of(served.store).view(project)["builds"] if one["redraw"])


@pytest.fixture(params=EVERY_REQUEST, ids=[f"{one[0]} {one[1].split('?')[0]}" for one in EVERY_REQUEST])
def request_of(request, served, chat, monkeypatch):
    """Each request there is, as (path, body, headers) that would work."""
    decision, entry = served.store.ask(chat, "Beans?")["id"], served.store.say(chat, "Hm", "0")["id"]
    project = served.store.project_of(chat)["id"]
    given = {"{project}": project, "{chat}": chat, "{decision}": decision, "{entry}": entry, "{task}": propose(served, chat)}
    given["{decided}"] = served.store.record_decided(chat, "Kale", "It keeps.", "Take it out.")["id"]
    given["{set}"] =served.store.keep_designs(
        chat, "Beds", 1, repo="/gone", sha="0" * 40, designs=[{"key": "A", "file": "a.html"}], pick="", says="")["id"]
    bug = served.store.start_flow(project, "bug", "The map is grey.", "prove", "made")["id"]
    given["{flow}"] = served.store.flow_of(bug)["id"]
    served.store.flow_skip(given["{flow}"], "investigate", "first")  # so that there's a step to go back to
    if request.param[1] == "phone_pair":
        api(served, "phone_setup", {})
    if request.param[1] == "flow_sign_example":
        given["{example}"] = at_its_example(served, project)
    if request.param[1] in ("start_ticket", "cancel_start"):  # one that nothing is proposed for yet
        found = next(one for one in served.store.state()["projects"] if one["id"] == project)
        given["{ticket}"] = tickets_of(found).new(tickets.Draft("The latch sticks")).id
    if request.param[1] == "cancel_start":
        given["{started}"] = served.store.ask_start(project, given["{ticket}"], "The latch sticks", "st")["id"]
    if request.param[1] == "flow_choose":
        given["{asked}"], given["{reading}"] = at_its_question(served, project)
    if request.param[1] == "flow_start":
        given["{planned}"] = at_its_plan(served, project)
        (plan,) = [one["plan"] for one in now.answer(served.store.records_of_now())["flows"] if one["plan"]]
        given["{shown}"] = plan["seen"]
    if request.param[1] in ("flow_tried", "flow_wrong", "flow_right"):
        given["{checked}"], given["{tried}"] = at_its_check(served, project, built=request.param[1] == "flow_wrong")
    if request.param[1] == "flow_wrong":
        served.store.flow_tried(given["{checked}"], given["{tried}"], "0", "not")
    if request.param[1] in ("flow_face", "flow_agree"):
        talk = served.store.start_flow(project, "feature", "Gift cards.", "prove", "shaped", onto_build=False)["id"]
        served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "front", "face_why": "A page."})
        given["{feature}"] = served.store.flow_of(talk)["id"]
    if request.param[1] == "flow_sign":
        given["{signing}"], given["{drawn}"] = to_sign_off(served, project, monkeypatch)
    if request.param[1].startswith(("flow_pi", "flow_walked", "flow_tickets", "flow_untickets", "flow_draw")):
        given |= at_its_walk(served, project, monkeypatch, request.param[1])
    if request.param[1].startswith("live_"):  # each needs a ticket that's on the list
        added = api(served, "live_add", {"project": project, "title": "Kale"})[1]
        given["{jotted}"], given["{press}"] = added["backlog"][-1]["id"], added["undo"]["press"]
        if request.param[1] in ("live_rename", "live_cancel", "live_review", "live_answer", "live_start", "live_stop",
                                "live_finish", "live_keep", "live_tried", "live_outcome", "live_put_into"):
            moved = api(served, "live_move", {"project": project, "tickets": [given["{jotted}"]], "to": "new"})[1]
            given["{build}"] = moved["builds"][0]["id"]
        if request.param[1] in ("live_answer", "live_start"):  # the lead has looked at it
            looked = api(served, "live_review", {"project": project, "build": given["{build}"]})[1]
            talk = looked["builds"][0]
            chat = served.store.live(project)["review"][talk["id"]]["conversation"]
            verdict = ({"verdict": "question", "question": "Which?"} if request.param[1] == "live_answer" else
                       {"verdict": "ready", "tickets": [{"ticket": given["{jotted}"], "minutes": 5}]})
            live.of(served.store).reviewed(project, chat, talk["id"], verdict["verdict"], verdict)
            served.runner.told.clear()  # what was said to set this up
        if request.param[1] == "live_start":
            monkeypatch.setattr(served.store, "switched", lambda _: {"/garden": {}})
        if request.param[1] == "live_redesign":
            given["{build}"] = build_of_a_design(served, project)
        if request.param[1] in ("live_stop", "live_finish", "live_keep", "live_tried", "live_outcome", "live_put_into"):
            running_build(served, project, given, request.param[1], monkeypatch)
        if request.param[1] == "live_put_back":
            api(served, "live_drop", {"project": project, "ticket": given["{jotted}"]})
    text = json.dumps(request.param)
    for name, id in given.items():
        text = text.replace(name, id)
    method, path, body = json.loads(text)
    return method, path, body


def test_every_request_is_in_the_list_above():
    there = {("GET", name) for name in web.GETS} | {("POST", name) for name in web.POSTS}
    assert {(method, path.split("?")[0]) for method, path, _ in EVERY_REQUEST} == there


# What a page needs.


def test_a_fix_thats_started_is_told_to_the_lead_and_now_says_where_its_flow_is(served, chat):
    project = served.store.project_of(chat)["id"]
    body = {"project": project, "kind": "bug", "words": "The map is grey.", "mode": "merge", "once": "f1"}
    status, made = api(served, "start_flow", body)
    assert status == 200 and served.runner.told[-1] == ("said", made["id"])
    [flow] = api(served, "now")[1]["flows"]
    assert {name: flow[name] for name in ("conversation", "project", "kind", "mode", "at", "face")} == {
        "conversation": made["id"], "project": project, "kind": "bug", "mode": "merge", "at": "investigate", "face": ""}
    assert [(one["block"], one["title"], one["state"]) for one in flow["steps"]] == [
        ("investigate", "Investigate", "now"), ("fix", "Fix", "todo"), ("review", "Review", "todo"),
        ("check", "Your check", "todo")]
    assert flow["steps"][0]["note"] == "A developer makes it happen and finds why."
    status, refused = api(served, "start_flow", {**body, "kind": "repo", "once": "f2"})
    assert status == 400 and len(api(served, "now")[1]["flows"]) == 1


def test_the_owners_presses_move_a_flow_and_now_says_what_can_be_done_with_it(served, chat):
    project = served.store.project_of(chat)["id"]
    api(served, "start_flow", {"project": project, "kind": "bug", "words": "Grey.", "mode": "prove", "once": "f1"})

    def flow():
        [its] = api(served, "now")[1]["flows"]
        return its

    at, id = flow(), flow()["flow"]
    assert (at["paused"], at["skippable"], at["undo"]) == (False, True, "")
    assert [one["signs"] for one in at["steps"]] == [False] * 4 and at["steps"][0]["changed"]
    assert api(served, "flow_skip", {"flow": id, "block": "investigate", "once": "s1"})[0] == 200
    assert (flow()["at"], flow()["steps"][0]["state"]) == ("fix", "skipped")
    assert api(served, "flow_back", {"flow": id, "block": "investigate", "once": "b1"})[0] == 200
    assert (flow()["at"], flow()["undo"]) == ("investigate", "investigate")
    assert api(served, "flow_back", {"flow": id, "block": "investigate", "once": "u1", "undo": True})[0] == 200
    assert flow()["at"] == "fix"
    assert api(served, "flow_pause", {"flow": id})[0] == 200 and flow()["paused"] is True
    assert api(served, "flow_resume", {"flow": id})[0] == 200 and flow()["paused"] is False
    api(served, "flow_skip", {"flow": id, "block": "fix", "once": "s2"})
    api(served, "flow_skip", {"flow": id, "block": "review", "once": "s3"})
    assert (flow()["at"], flow()["skippable"]) == ("check", False)
    status, refused = api(served, "flow_skip", {"flow": id, "block": "check", "once": "s4"})
    assert status == 400 and refused["error"] and flow()["at"] == "check"


def test_a_design_is_signed_off_by_the_owners_press_and_one_that_cant_be_shown_is_not(served, chat, monkeypatch):
    flow, drawn = to_sign_off(served, served.store.project_of(chat)["id"], monkeypatch)

    def shown():
        return next(one for one in api(served, "now")[1]["flows"] if one["flow"] == flow)["design"]

    assert shown() == {"wanted": True, "found": [], "seen": [drawn], "making": True, "signed": None,
                       "set": {"id": drawn, "name": "The map", "version": 1,
                               "keys": [{"key": "A", "name": "Way A", "line": "Bigger."}]}}
    body = {"flow": flow, "set": drawn, "key": "A", "once": "s1"}
    monkeypatch.setattr(designs, "problem", lambda store, id, key: "Its file isn't there.")
    status, refused = api(served, "flow_sign", body)
    assert status == 400 and "isn't there" in refused["error"] and shown()["signed"] is None
    monkeypatch.setattr(designs, "problem", lambda store, id, key: "")
    assert api(served, "flow_sign", body)[0] == 200
    assert shown()["signed"] == {"name": "The map", "version": 1, "key": "A"}
    assert api(served, "flow_design", {"flow": flow, "first": False, "once": "r1"})[0] == 400  # what's signed is what's built


def test_a_step_thats_signed_off_is_offered_no_skip_and_the_post_is_refused(served, chat, monkeypatch):
    project = served.store.project_of(chat)["id"]
    api(served, "start_flow", {"project": project, "kind": "feature", "words": "Gift cards.", "mode": "prove", "once": "f1"})
    [at] = api(served, "now")[1]["flows"]
    served.store.flow_step_by_lead(at["conversation"], "Interview", "", False, {"face": "front", "face_why": "A page."})
    api(served, "flow_skip", {"flow": at["flow"], "block": "interview", "once": "s1"})
    [at] = api(served, "now")[1]["flows"]
    assert (at["at"], at["skippable"]) == ("design", False)
    assert [one["signs"] for one in at["steps"]][:2] == [False, True]
    status, _ = api(served, "flow_skip", {"flow": at["flow"], "block": "design", "once": "s2"})
    assert status == 400 and api(served, "now")[1]["flows"] == [at]


def test_the_front_page_and_an_old_link_to_the_page_before_lead_to_the_screens(served, page):
    for old in ("/", "/index.html"):
        moved = ask(f"{here(served)}{old}")
        assert (moved.status, moved.getheader("Location")) == (302, "/new/index.html"), old
        assert moved.getheader("Content-Security-Policy")  # with all the other headers
    assert ask(f"{here(served)}/new/index.html").body == b"<p>the page</p>"


def test_a_new_chat_can_be_a_streams(served, chat):
    project = served.store.project_of(chat)["id"]
    quick = api(served, "new_chat", {"project": project, "once": "q"})[1]
    assert not quick["stream"]
    stream = served.store._add("stream", project=project, title="Beds", epic="1", outcome="", status="open", state="planned",
                               phases=["plan"], phase="plan", place=1, comes_after=[], made="2026-01-01T00:00:00")["id"]
    beside = api(served, "new_chat", {"project": project, "once": "s", "stream": stream})[1]
    assert beside.get("stream") == stream, beside


def test_the_page_and_its_files(served):
    page = ask(f"{here(served)}/new/index.html")
    assert (page.status, page.body) == (200, b"<p>the page</p>")
    assert page.getheader("Content-Type") == "text/html; charset=utf-8"
    assert ask(here(served) + "/app.js?v=2").getheader("Content-Type").startswith("text/javascript")
    assert ask(here(served) + "/parts/look.css").body == b"p {}"


def test_a_project_with_no_repository_is_made_talked_in_and_opened_again(home, page):
    with service.start(page, StandIn, port=0) as served:
        status, made = api(served, "project", {"name": "Garden", "folders": [], "once": "1"})
        chat = made["conversation"]["id"]
        assert (status, made["project"]["folders"]) == (200, [])
        assert api(served, "say", {"conversation": chat, "text": "Beans?", "once": "2"})[0] == 200
        assert served.runner.told == [("said", chat)]
    with service.start(page, StandIn, port=0) as served:
        state = api(served, "state")[1]
        assert [one["name"] for one in state["projects"]] == ["Garden"]
        found = api(served, f"conversation?id={chat}")[1]
        assert [one["text"] for one in found["entries"]] == ["Beans?"]
        assert found["more"] is False


def test_folders_say_whether_they_are_a_repository_and_are_there(served, repo, tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    folders = [str(repo), str(plain)]
    made = api(served, "project", {"name": "Two", "folders": folders, "once": "1"})[1]["project"]
    assert made["folders"] == [
        {"path": str(repo), "repository": True, "there": True},
        {"path": str(plain), "repository": False, "there": True},
    ]
    plain.rmdir()
    kept = api(served, "state")[1]["projects"][0]
    assert kept["folders"][1] == {"path": str(plain), "repository": False, "there": False}


def test_projects_ae_knows_are_there_and_their_settings_stay_as_they_are(served, repo):
    settings.save_project("shop", settings.ProjectSettings(check_command="make"))
    settings.save_project("gone", settings.ProjectSettings())
    settings.project_notes_path("shop").write_text("notes", encoding="utf-8")
    folder = settings.project_path("shop").parent
    before = {file.name: file.read_bytes() for file in folder.iterdir()}
    for _ in range(2):
        state = api(served, "state")[1]
        assert {one["name"]: one["folders"][0] for one in state["projects"]} == {
            "shop": {"path": str(repo), "repository": True, "there": True},
            "gone": {"path": str(repo.with_name("gone")), "repository": False, "there": False},
        }
        assert state["problem"] == ""
    assert {file.name: file.read_bytes() for file in folder.iterdir()} == before


def test_settings_that_cannot_be_read_do_not_keep_the_rest_away(served, chat):
    settings.save_project("shop", settings.ProjectSettings())
    settings.settings_path().write_text("{ no", encoding="utf-8")
    state = api(served, "state")[1]
    assert [one["name"] for one in state["projects"]] == ["Garden", "shop"]
    assert "config.json" in state["problem"]


def test_an_answer_reaches_the_decision_it_names_and_the_runner(served, chat):
    options = [{"id": "a", "label": "Now"}, {"id": "b", "label": "Later"}]
    one, other = (served.store.ask(chat, "When?", options=options) for _ in range(2))
    body = {"decision": one["id"], "choices": ["b"], "words": " after the frost "}
    status, got = api(served, "answer", body)
    assert (status, got["decision"]["words"]) == (200, " after the frost ")
    assert served.runner.told == [("answered", one["id"], ["b"], " after the frost ")]
    assert [open["id"] for open in api(served, "state")[1]["decisions"]] == [other["id"]]


def test_an_answer_that_can_be_taken_back_reaches_the_runner_only_afterwards(served, chat, monkeypatch):
    made = served.store.ask(chat, "Beans?")
    body = {"decision": made["id"], "words": "yes", "undoable": True}
    status, got = api(served, "answer", body)
    assert (status, got["seconds"], got["decision"]["state"]) == (200, web.UNDO_WITHIN, "open")
    first = got["decision"]["pressed"]
    [listed] = api(served, "now")[1]["pressed"]
    assert listed["press"] == first and 0 < listed["left"] <= web.UNDO_WITHIN
    assert api(served, "take_answer_back", {"decision": made["id"], "press": first})[0] == 200
    assert served.runner.told == []

    time.sleep(0.01)  # a press goes by its time
    again = api(served, "answer", body)[1]["decision"]["pressed"]
    # A page that still shows the first press takes nothing from the second.
    assert api(served, "take_answer_back", {"decision": made["id"], "press": first})[0] == 400
    assert [one["press"] for one in api(served, "now")[1]["pressed"]] == [again]
    assert api(served, "take_answer_back", {"decision": made["id"], "press": again})[0] == 200

    monkeypatch.setattr(web, "UNDO_WITHIN", 0.05)
    third = api(served, "answer", body)[1]["decision"]["pressed"]
    end = time.monotonic() + 10
    while not served.runner.told and time.monotonic() < end:
        time.sleep(0.01)
    assert served.runner.told == [("answered", made["id"], None, "yes")]
    assert api(served, "take_answer_back", {"decision": made["id"], "press": third})[0] == 400
    now = api(served, "now")[1]
    assert now["pressed"] == [] and [(one["press"], one["state"]) for one in now["settled"]] == [(third, "answered")]


def test_what_was_pressed_just_before_ae_ended_is_the_answer_when_it_starts_again(home, page):
    with service.start(page, StandIn, port=0) as served:
        chat = served.store.make_project("Garden")["conversation"]["id"]
        made = served.store.ask(chat, "Beans?")
        api(served, "answer", {"decision": made["id"], "words": "yes", "undoable": True})
    with service.start(page, StandIn, port=0) as served:
        assert served.runner.told == [("answered", made["id"], None, "yes")]


def test_undoing_drops_the_ticket_that_ae_added_and_tells_the_lead(served, chat):
    tracker = tickets_of(served.store.project_of(chat))
    added = tracker.new(tickets.Draft("Kale")).id
    one, other = (served.store.record_decided(chat, what, "It keeps.", "Take it out.") for what in ("Leeks", "Beans"))
    its = served.store.record_decided(chat, "Kale", "It keeps.", "Take it out.", ticket=added)
    assert api(served, "look_over", {"decided": one["id"], "how": "kept"})[0] == 200
    assert api(served, "look_over", {"decided": other["id"], "how": "undone"})[0] == 400  # nothing ae can do itself
    assert api(served, "look_over", {"decided": other["id"], "how": "gone"})[0] == 400
    assert api(served, "look_over", {"decided": one["id"], "how": "again"})[1]["decided"]["how"] is None  # back to it
    assert served.runner.told == []
    assert api(served, "look_over", {"decided": its["id"], "how": "undone"})[0] == 200
    assert served.runner.told == [("said", chat)] and tracker.show(added).status == "dropped"
    assert api(served, "look_over", {"decided": its["id"], "how": "again"})[1]["decided"]["how"] == "undone"  # it stays so
    assert served.runner.told == [("said", chat)]


def test_saying_yes_in_the_conversation_answers_nothing(served, chat):
    made = served.store.ask(chat, "Shall I delete the beds?")
    api(served, "say", {"conversation": chat, "text": "yes", "once": "1"})
    assert api(served, "state")[1]["decisions"] == [made]
    assert api(served, "answer", {"words": "yes"})[0] == 400  # it has to name one


def test_stopping_is_passed_on(served, chat):
    assert api(served, "stop", {"conversation": chat}) == (200, {})
    assert served.runner.told == [("stop", chat)]
    assert api(served, "stop", {"conversation": "nowhere"})[0] == 400
    assert len(served.runner.told) == 1


def test_with_no_agents_there_is_nothing_to_stop(home, page):
    with service.start(page, port=0) as served:
        chat = served.store.make_project("Garden")["conversation"]["id"]
        assert api(served, "say", {"conversation": chat, "text": "Hi", "once": "1"})[0] == 200
        assert api(served, "stop", {"conversation": chat})[0] == 400


def test_what_was_said_is_saved_even_if_the_runner_fails(served, chat, capfd):
    served.runner.fails = RuntimeError("no agent")
    status, got = api(served, "say", {"conversation": chat, "text": "Beans", "once": "1"})
    assert (status, got["entry"]["state"]) == (200, "waiting")
    assert "no agent" in capfd.readouterr().err


def test_an_id_that_looks_like_a_number_is_still_an_id(served):
    assert api(served, "conversation?id=12345") == (400, {"error": "There's no such conversation."})


@pytest.mark.timing
def test_changes_come_as_they_happen(served, chat):
    rev = api(served, "state")[1]["rev"]
    got = []
    waiting = threading.Thread(target=lambda: got.append(api(served, f"changes?after={rev}")))
    waiting.start()
    time.sleep(0.05)  # so that it's most likely waiting already
    began = time.monotonic()
    served.store.say(chat, "Beans", "1")
    waiting.join()
    assert time.monotonic() - began < 5
    ((status, changes),) = got
    assert (status, [one["text"] for one in changes["entries"]]) == (200, ["Beans"])


def test_a_page_that_reconnects_gets_what_it_missed_once(served, chat):
    rev = api(served, "state")[1]["rev"]
    for number in range(5):
        served.store.say(chat, str(number), str(number))
    first = api(served, f"changes?after={rev}")[1]
    assert [one["text"] for one in first["entries"]] == list("01234")
    served.store.say(chat, "5", "5")
    second = api(served, f"changes?after={first['rev']}")[1]
    assert [one["text"] for one in second["entries"]] == ["5"]
    assert api(served, f"changes?after={second['rev'] + 1}")[0] == 400


# Only this laptop, and only the page.


def test_it_listens_on_this_laptop_only(served):
    assert served.server.server_address[0] == "127.0.0.1"
    assert here(served).startswith("http://127.0.0.1:")


def test_each_request_works_with_the_key(served, request_of):
    method, path, body = request_of
    assert api(served, path, body, method=method)[0] == 200


def test_no_request_works_without_the_key(served, request_of, chat):
    method, path, body = request_of
    before = served.store.state(), served.store.conversation(chat)
    key = key_of(served)
    and_key = "&" if "?" in path else "?"
    tries = [
        (path, {"X_AE_Key": []}),
        (path, {"X_AE_Key": ""}),
        (path, {"X_AE_Key": key[:-1]}),
        (path, {"X_AE_Key": key + "x"}),
        (path, {"X_AE_Key": "é"}),
        (path, {"X_AE_Key": [key, "x"]}),
        (path, {"X_AE_Key": [], "Cookie": f"key={key}"}),
        (path, {"X_AE_Key": [], "Authorization": f"Bearer {key}"}),
        (f"{path}{and_key}key={key}", {"X_AE_Key": []}),
        (f"{path}{and_key}X-AE-Key={key}", {"X_AE_Key": []}),
    ]
    for where, headers in tries:
        status, answer = api(served, where, body, method=method, **headers)
        assert (status, list(answer)) == (403, ["error"]), (where, headers)
    assert (served.store.state(), served.store.conversation(chat)) == before
    assert served.runner.told == []


def test_no_request_works_under_another_name(served, request_of, chat):
    """As when another site's name is pointed at this laptop."""
    method, path, body = request_of
    before = served.store.state(), served.store.conversation(chat)
    port = urlsplit(served.url).port
    for host in ("evil.example", f"evil.example:{port}", f"localhost:{port}", "127.0.0.1", "",
                 f"127.0.0.1:{port + 1}", f"127.0.0.1.evil.example:{port}", [],
                 [f"127.0.0.1:{port}", "evil.example"]):
        assert api(served, path, body, method=method, Host=host)[0] == 403, host
    assert ask(served.url, Host=f"evil.example:{port}").status == 403  # nor the page itself
    assert (served.store.state(), served.store.conversation(chat)) == before
    assert served.runner.told == []


def test_no_request_works_from_another_site(served, request_of):
    method, path, body = request_of
    port = urlsplit(served.url).port
    for origin in ("https://evil.example", "null", f"http://localhost:{port}",
                   f"http://127.0.0.1:{port + 1}", f"https://127.0.0.1:{port}"):
        assert api(served, path, body, method=method, Origin=origin)[0] == 403, origin
    assert served.runner.told == []
    assert api(served, path, body, method=method, Origin=here(served))[0] == 200


def test_another_site_is_never_told_it_may(served):
    answer = ask(f"{here(served)}/api/say", "OPTIONS", Origin="https://evil.example",
                 Access_Control_Request_Method="POST", Access_Control_Request_Headers="x-ae-key")
    assert answer.status >= 400
    for found in (answer, ask(served.url), ask(f"{here(served)}/api/state")):
        assert not [name for name, _ in found.getheaders() if name.lower().startswith("access-control")]


def test_a_form_or_plain_text_is_not_a_request(served, chat):
    """These are what another site can send without asking the browser first."""
    body = json.dumps({"conversation": chat, "text": "Beans", "once": "1"}).encode()
    for kind in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data", ""):
        assert api(served, "say", body, Content_Type=kind)[0] == 400
    assert served.runner.told == []


def test_asking_changes_nothing_and_changing_is_not_done_by_asking(served, chat):
    assert api(served, "say", method="GET")[0] == 404
    assert api(served, "state", {}, method="POST")[0] == 404
    for method in ("PUT", "DELETE", "PATCH", "HEAD", "TRACE"):
        at = urlsplit(served.url)
        link = http.client.HTTPConnection(at.hostname, at.port, timeout=10)
        link.request(method, "/api/state", headers={"X-AE-Key": key_of(served)})
        assert link.getresponse().status == 501
        link.close()


# The key.


def test_each_start_has_its_own_key(home, page):
    keys = set()
    for _ in range(3):
        with service.start(page, StandIn, port=0) as served:
            keys.add(key_of(served))
    assert len(keys) == 3
    assert min(map(len, keys)) >= 40


def test_the_key_is_in_no_log_no_file_and_no_agents_environment(served, chat, home, capfd):
    key = key_of(served)
    api(served, "state")
    api(served, f"state?key={key}")
    api(served, f"{key}")
    api(served, "say", {"conversation": chat, "text": "Beans", key: "1"})
    ask(f"{here(served)}/{key}")
    raw(served, f"NONSENSE {key}\r\nX-AE-Key: {key}\r\n\r\n")
    raw(served, f"GET /api/state HTTP/9.9\r\nX-AE-Key: {key}\r\n\r\n")
    served.runner.fails = RuntimeError("no agent")
    api(served, "say", {"conversation": chat, "text": "Beans", "once": "1"})  # says so in the log
    served.store.changes = None  # so that this one breaks
    assert api(served, "changes?after=0")[0] == 500
    out, err = capfd.readouterr()
    assert "no agent" in err and "TypeError" in err
    assert key not in out + err
    assert key not in repr(vars(served.runner)) + repr(served) + repr(served.server)
    assert key not in str(dict(os.environ))
    child = subprocess.run([sys.executable, "-c", "import os, sys; print(os.environ, sys.argv)"],
                           capture_output=True, encoding="utf-8", check=True)
    assert key not in child.stdout
    files = [file for file in home.rglob("*") if file.is_file() and file.name != "lock"]
    assert files
    assert not [file for file in files if key.encode() in file.read_bytes()]


def test_no_answer_has_the_key_in_it(served):
    key = key_of(served)
    for answer in (ask(served.url), ask(f"{here(served)}/api/state", X_AE_Key=key),
                   ask(f"{here(served)}/api/nothing", X_AE_Key=key),
                   ask(f"{here(served)}/{key}")):
        assert key not in str(answer.getheaders()) + answer.body.decode()


# Agents' words are data.


def test_what_an_agent_wrote_is_never_a_page(served, chat):
    session = served.store.begin_session(chat, "standin")["id"]
    for event in (
        {"kind": "said", "id": "m1", "text": NASTY},
        {"kind": "doing", "id": "t1", "what": NASTY, "about": NASTY},
        {"kind": "did", "id": "t1", "worked": True, "output": NASTY},
        {"kind": "asks", "id": "q1", "about": "choice", "what": "", "text": "",
         "questions": [{"question": NASTY, "options": [{"label": NASTY}]}]},
    ):
        served.store.record(session, event)
    for path in ("state", f"conversation?id={chat}", "changes?after=0"):
        answer = ask(f"{here(served)}/api/{path}", X_AE_Key=key_of(served))
        assert answer.getheader("Content-Type") == "application/json"
        assert answer.getheader("X-Content-Type-Options") == "nosniff"
        assert NASTY in str(json.loads(answer.body))  # unchanged, for the page to show as text


def test_nothing_sent_comes_back_as_html(served):
    for path in (f"/{NASTY}", f"/api/{NASTY}", f"/api/conversation?id={NASTY}"):
        answer = ask(here(served) + path.replace(" ", "%20"), X_AE_Key=key_of(served))
        assert answer.getheader("Content-Type") == "application/json"
    for text in (f"{NASTY.replace(' ', '')} / HTTP/1.1\r\n\r\n", f"GET / {NASTY}\r\n\r\n"):
        got = raw(served, text)
        assert "text/html" not in got and "<script" not in got


def test_a_page_may_run_only_its_own_files_and_reach_only_ae(served):
    answer = ask(served.url)
    rules = dict(
        rule.strip().split(" ", 1) for rule in answer.getheader("Content-Security-Policy").split(";"))
    assert rules.pop("default-src") == "'none'"
    assert rules.pop("img-src") == "'self' data:"
    assert {rules.pop(f"{one}-src") for one in ("script", "style", "font", "connect")} == {"'self'"}
    assert rules.pop("require-trusted-types-for") == "'script'"  # text can't be made HTML by mistake
    assert rules.pop("frame-src") == f"{here(served)}/design/"  # a design to try, and nothing else of ae's
    assert set(rules) == {"base-uri", "form-action", "frame-ancestors"}
    assert set(rules.values()) == {"'none'"}
    assert answer.getheader("Cache-Control") == "no-store"
    assert answer.getheader("Referrer-Policy") == "no-referrer"
    assert not re.search("python", answer.getheader("Server") or "", re.IGNORECASE)


# The page's folder, and nothing else.


@pytest.mark.parametrize("path", [
    "/../secret.txt", "/%2e%2e/secret.txt", "/..%2fsecret.txt", "/parts/../../secret.txt",
    "/parts/../app.js", "/./app.js", "/..\\secret.txt", "/%2e%2e%5csecret.txt",
    "/parts\\look.css", "/.hidden.js", "/notes.md", "/parts", "/parts/", "/app.js/", "/app.js%00",
    "/app.js%20", "/app.js.", "/app.js::$DATA", "/APP.JS", "/C:/Windows/win.ini", "/con.js",
    "/nothing.js", "/%ff.js", "app.js", "http://127.0.0.1/app.js",
])
def test_only_the_pages_own_files(served, path):
    answer = raw(served, f"GET {path} HTTP/1.1\r\nHost: {urlsplit(served.url).netloc}\r\n"
                         "Connection: close\r\n\r\n")
    assert answer.startswith("HTTP/1.1 404 "), answer
    assert "secret" not in answer


def test_no_link_leads_out_of_the_page(served, page, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "in.js").write_text("secret", encoding="utf-8")
    try:
        (page / "link.js").symlink_to(outside / "in.js")
        (page / "folder").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Windows makes links only for some")
    for path in ("/link.js", "/folder/in.js"):
        assert ask(here(served) + path).status == 404


# Requests that aren't right.


# Numbered, as a test's name can't be as long as one of these.
@pytest.mark.parametrize("body", ids=map(str, range(15)), argvalues=[
    b"", b"{", b"[]", b'"say"', b"null", b"\xff\xfe", b"[" * 100_000,
    b'{"conversation": "C", "text": "Beans"}',
    b'{"conversation": "C", "text": "Beans", "once": ""}',
    b'{"conversation": "C", "text": "Beans", "once": "1", "by": "lead"}',
    b'{"conversation": "C", "text": 5, "once": "1"}',
    b'{"conversation": "C", "text": null, "once": "1"}',
    b'{"conversation": ["C"], "text": "Beans", "once": "1"}',
    b'{"conversation": "C", "text": "half \\ud800", "once": "1"}',
    b'{"conversation": "nowhere", "text": "Beans", "once": "1"}',
])
def test_a_body_that_is_not_right_is_refused(served, chat, body, capfd):
    status, answer = api(served, "say", body.replace(b'"C"', json.dumps(chat).encode()))
    assert (status, list(answer)) == (400, ["error"])
    assert served.store.conversation(chat)["entries"] == []
    assert capfd.readouterr().err == ""


@pytest.mark.parametrize("path, body", [
    ("project", {"name": "Garden", "folders": "/", "once": "1"}),
    ("project", {"name": "Garden", "folders": [5], "once": "1"}),
    ("project", {"name": "Garden", "folders": ["beds"], "once": "1"}),
    ("answer", {"decision": "D", "choices": "a"}),
    ("answer", {"decision": "D", "choices": [["a"]]}),
    ("answer", {"decision": "D", "choices": ["\ud800"]}),
    ("answer", {"decision": "D"}),
    ("conversation", None),
    ("conversation?id=nowhere", None),
    ("conversation?id=C&id=C", None),
    ("conversation?id=C&before=-1", None),
    ("conversation?id=C&most=many", None),
    ("conversation?id=C&more=1", None),
    ("changes", None),
    ("changes?after=x", None),
    ("changes?after=99999999999999999999", None),
])
def test_other_requests_that_are_not_right(served, chat, path, body, capfd):
    decision = served.store.ask(chat, "When?", options=[{"id": "a", "label": "Now"}])
    before = served.store.state()
    if body and "decision" in body:
        body["decision"] = decision["id"]
    assert api(served, path.replace("=C", f"={chat}"), body)[0] == 400
    assert served.store.state() == before
    assert capfd.readouterr().err == ""


def test_a_huge_or_unmeasured_body_is_refused_unread(served):
    for length in ("99999999", "-1", "many", "", ["5", "6"]):
        assert api(served, "say", b"", Content_Length=length)[0] == 400
    assert api(served, "say", b"0\r\n\r\n", Content_Length=[], Transfer_Encoding="chunked")[0] == 400


@pytest.mark.timing
def test_a_refusal_is_heard_by_one_who_is_still_sending(served):
    """Hanging up on what isn't read yet can take the answer away with it."""
    at = urlsplit(served.url)
    with socket.create_connection((at.hostname, at.port), timeout=10) as link:
        link.sendall(f"POST /api/say HTTP/1.1\r\nHost: {at.netloc}\r\n"
                     "Content-Length: 500000\r\n\r\n".encode())
        for _ in range(5):
            link.sendall(b"x" * 100_000)
            time.sleep(0.01)
        assert link.recv(65536).startswith(b"HTTP/1.1 403 ")


@pytest.mark.timing
def test_one_who_never_stops_sending_is_hung_up_on(served, monkeypatch):
    monkeypatch.setattr(web, "LINGER", 0.05)
    at = urlsplit(served.url)
    with socket.create_connection((at.hostname, at.port), timeout=10) as link:
        link.sendall(b"NONSENSE\r\n\r\n")
        with pytest.raises(OSError):
            for _ in range(500):
                link.sendall(b"x")
                time.sleep(0.01)


def test_what_follows_a_refused_request_is_not_taken_for_another(served, chat):
    """A body with a whole request in it, which has the key."""
    host = urlsplit(served.url).netloc
    say = json.dumps({"conversation": chat, "text": "Beans", "once": "1"})
    inside = (f"POST /api/say HTTP/1.1\r\nHost: {host}\r\nX-AE-Key: {key_of(served)}\r\n"
              f"Content-Type: application/json\r\nContent-Length: {len(say)}\r\n\r\n{say}")
    for outside in (
        f"POST /api/say HTTP/1.1\r\nHost: {host}\r\nContent-Length: {len(inside)}\r\n\r\n",
        f"GET / HTTP/1.1\r\nHost: {host}\r\nContent-Length: {len(inside)}\r\n\r\n",
        f"GET / HTTP/1.1\r\nHost: {host}\r\nTransfer-Encoding: chunked\r\n\r\n",
        f"PUT / HTTP/1.1\r\nHost: {host}\r\nContent-Length: {len(inside)}\r\n\r\n",
    ):
        assert raw(served, outside + inside).count("HTTP/1.1 ") == 1
    assert served.store.conversation(chat)["entries"] == []


# One at a time, and closing.


@pytest.mark.timing
def test_one_service_for_each_data_folder(served, home, page, monkeypatch):
    with pytest.raises(AeError, match="already"):
        service.start(page, StandIn, port=0)
    assert api(served, "state")[0] == 200  # the first isn't disturbed
    monkeypatch.setenv("AE_DATA_DIR", str(home / "another"))
    with service.start(page, StandIn, port=0) as other:
        assert api(other, "state")[0] == 200


ANOTHER = """
import subprocess, sys
from pathlib import Path
from ae import service
served = service.start(Path(sys.argv[1]), port=0)
child = subprocess.Popen([sys.executable, "-c", "input()"], stdin=subprocess.PIPE)
print(child.pid, flush=True)
input()
"""


@pytest.mark.timing
def test_one_that_was_killed_is_not_in_the_way(home, page):
    """Nor is a program it had started, which outlives it here."""
    from ae import process

    other = subprocess.Popen([sys.executable, "-c", ANOTHER, str(page)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, encoding="utf-8")
    with other:
        assert process.is_running(int(other.stdout.readline()))
        with pytest.raises(AeError, match="already"):
            service.start(page, port=0)
        other.kill()
        other.wait()
        with service.start(page, port=0) as served:
            assert api(served, "state")[0] == 200


def test_a_port_that_is_taken_is_passed_over(served, home, page, monkeypatch):
    taken = urlsplit(served.url).port
    monkeypatch.setenv("AE_DATA_DIR", str(home / "another"))
    with service.start(page, port=taken) as other:
        assert urlsplit(other.url).port > taken
        assert api(served, "state", X_AE_Key=key_of(other))[0] == 403


@pytest.mark.timing
def test_a_connected_page_hears_at_once_that_ae_has_closed(home, page):
    with service.start(page, StandIn, port=0) as served:
        at = urlsplit(served.url)
        link = http.client.HTTPConnection(at.hostname, at.port, timeout=5)
        link.request("GET", "/")
        link.getresponse().read()
    assert link.sock.recv(1) == b""
    link.close()


def test_nothing_is_taken_in_while_the_runner_closes(home, page):
    """It can take a while, and a page that's connected can still send."""

    class Slow(StandIn):
        def close(self):
            body = json.dumps({"conversation": chat, "text": "Too late", "once": "1"})
            with pytest.raises((http.client.HTTPException, OSError)):
                link.request("POST", "/api/say", body, headers)
                link.getresponse()
            link.close()
            time.sleep(0.05)
            self.said_late = self.store.waiting(chat)

    with service.start(page, Slow, port=0) as served:
        chat = served.store.make_project("Garden")["conversation"]["id"]
        at = urlsplit(served.url)
        headers = {"X-AE-Key": key_of(served), "Content-Type": "application/json"}
        link = http.client.HTTPConnection(at.hostname, at.port, timeout=5)
        link.request("GET", "/api/state", headers=headers)
        link.getresponse().read()
    assert served.runner.said_late == []
    assert served.runner.told == []


def test_the_runner_hears_that_ae_is_closing(home, page):
    with service.start(page, StandIn, port=0) as served:
        assert served.runner.told == []
    assert [one[0] for one in served.runner.told] == ["close"]


def test_the_runner_is_closed_too_if_the_start_fails(home, page):
    made = []

    def make(store):
        made.append(StandIn(store))
        return made[-1]

    with pytest.raises(AeError, match="page"):
        service.start(page / "nowhere", make, port=0)
    assert [one[0] for one in made[0].told] == ["close"]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows folders are the user's already")
def test_nobody_else_on_the_laptop_can_read_it(served):
    assert (settings.data_dir() / "service").stat().st_mode & 0o077 == 0


def test_a_start_that_fails_leaves_nothing_behind(home, page, monkeypatch):
    def fail(store):
        raise AeError("no agents")

    with pytest.raises(AeError, match="no agents"):
        service.start(page, fail, port=0)
    with pytest.raises(AeError, match="page"):
        service.start(page / "nowhere", port=0)
    with service.start(page, port=0) as served:
        assert api(served, "state")[0] == 200


def test_closing_ends_it_for_a_page_that_is_connected_or_waiting(home, page):
    served = service.start(page, StandIn, port=0)
    at, headers = urlsplit(served.url), {"X-AE-Key": key_of(served)}
    idle, waits = (http.client.HTTPConnection(at.hostname, at.port, timeout=10) for _ in range(2))
    idle.request("GET", "/api/state", headers=headers)
    rev = json.loads(idle.getresponse().read())["rev"]
    waits.request("GET", f"/api/changes?after={rev}", headers=headers)
    time.sleep(0.05)  # so that it's most likely waiting
    began = time.monotonic()
    served.close()
    served.close()
    assert time.monotonic() - began < 3
    with pytest.raises((http.client.HTTPException, OSError)):
        idle.request("GET", "/api/state", headers=headers)
        idle.getresponse()
    with pytest.raises(OSError):
        ask(served.url)
    idle.close()
    waits.close()


# Opening the page, without the key.


def key_for(served, code, **headers):
    answer = ask(f"{here(served)}/api/key", "POST", {"code": code}, **headers)
    return answer.status, json.loads(answer.body)


def code_of(url):
    return url.split("#code=")[1]


@pytest.fixture
def shown(served):
    """The addresses that were opened in the owner's browser."""
    shown = []
    served.open_page = shown.append
    return shown


def ask_to_open(served, body=None, **headers):
    headers = {"X_AE_Open": "1", **headers}
    return ask(f"{here(served)}/api/open", "POST", {} if body is None else body, **headers)


def test_a_code_gives_the_page_its_key_once(served):
    url = served.one_time_url()
    assert key_of(served) not in url
    assert key_for(served, code_of(url), Origin=here(served)) == (200, {"key": key_of(served)})
    assert key_for(served, code_of(url))[0] == 403


def test_a_late_code_is_refused(served, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(served.server.codes, "_clock", lambda: now[0])
    code = code_of(served.one_time_url())
    now[0] += web.CODE_LASTS
    assert key_for(served, code)[0] == 403
    now[0] -= 1
    assert key_for(served, code)[0] == 403  # the late use was its one use


def test_a_guess_is_refused_and_does_not_keep_the_owner_out(served):
    for guess in ("", "x", "é", "x" * 43):
        assert key_for(served, guess)[0] in (400, 403)  # also before there is one
    code = code_of(served.one_time_url())
    for guess in ("x", code[:-1], code + "x", code.swapcase()):
        status, answer = key_for(served, guess)
        assert (status, list(answer)) == (403, ["error"])
    assert key_for(served, code)[0] == 200


def test_only_the_last_code_works(served):
    first, second = code_of(served.one_time_url()), code_of(served.one_time_url())
    assert key_for(served, first)[0] == 403
    assert key_for(served, second)[0] == 200


def test_a_code_is_not_a_key_and_does_not_work_elsewhere(served):
    code = code_of(served.one_time_url())
    assert api(served, "state", X_AE_Key=code)[0] == 403
    assert key_for(served, code, Origin="https://evil.example")[0] == 403
    assert key_for(served, code, Host="evil.example")[0] == 403
    assert ask(f"{here(served)}/api/key?code={code}").status == 403
    assert key_for(served, code)[0] == 200


def test_asking_for_the_page_opens_it_and_tells_nothing(served, shown):
    answer = ask_to_open(served)
    assert (answer.status, answer.body) == (200, b"{}")
    (url,) = shown
    everything = answer.body.decode() + str(answer.getheaders())
    assert code_of(url) not in everything and key_of(served) not in everything and "code" not in everything
    assert key_for(served, code_of(url))[0] == 200


def test_the_page_is_not_opened_again_and_again(served, shown):
    for _ in range(5):
        assert ask_to_open(served).status == 200
    assert len(shown) == 1


@pytest.mark.parametrize("wrong", [
    {"X_AE_Open": []}, {"X_AE_Open": "2"}, {"Origin": "https://evil.example"}, {"Host": "evil.example"},
    {"Content_Type": "text/plain"}, {"body": {"url": "https://evil.example"}},
])
def test_another_site_cannot_have_the_page_opened(served, shown, wrong):
    assert ask_to_open(served, wrong.pop("body", None), **wrong).status in (400, 403)
    assert ask(f"{here(served)}/api/open", X_AE_Open="1").status in (403, 404)
    assert shown == []


def test_folders_to_choose_from_are_those_no_project_has(served, repo):
    assert api(served, "folders")[1] == {"folders": [{"name": repo.name, "path": str(repo)}]}
    api(served, "project", {"name": "Shop", "folders": [str(repo)], "once": "1"})
    assert api(served, "folders")[1] == {"folders": []}


def test_what_the_page_asks_of_a_lead_is_passed_on(served, chat):
    for name in ("opened", "again", "fresh"):
        assert api(served, name, {"conversation": chat}) == (200, {})
        assert api(served, name, {"conversation": "nowhere"})[0] == 400
    one = served.store.ask(chat, "Beans?")["id"]
    assert api(served, "retry", {"decision": one, "part": "2"})[0] == 200
    assert served.runner.told == [("opened", chat), ("again", chat), ("fresh", chat), ("retry", one, "2")]


def test_what_was_seen_is_kept(served, chat):
    api(served, "say", {"conversation": chat, "text": "Beans", "once": "1"})
    assert api(served, "seen", {"conversation": chat, "place": 1})[0] == 200
    assert api(served, "state")[1]["conversations"][0]["seen"] == 1


# A piece of work.


def test_all_of_a_piece_of_work_is_told_with_what_comes_next(served, chat):
    task = propose(served, chat)
    status, told = api(served, f"work?id={task}")
    assert status == 200 and told["work"]["task"]["title"] == "The gate"
    assert set(told["work"]) == {"task", "stages", "attempts", "evidence", "findings", "decisions", "switch", "idea_dropped", "idea", "drawn", "no_words", "unread", "broken"}
    assert told["next"] == {"do": "ask", "stage": None, "why": ""} and told["waits"] == ""
    assert (told["doing"], told["worker_conversations"]) == ("Running the checks.", [])
    assert told["pictures"] == []
    assert api(served, "work?id=nothing")[0] == 400

    # The newest picture ae took of the page, and no try that has none.
    for path, picture in (("/", b"first"), ("/pay", b"second"), ("/gone", b"")):
        looking.record(settings.data_dir(), task, {"width": 390, "height": 800, "path": path}, picture)
    assert [one["path"] for one in api(served, f"work?id={task}")[1]["pictures"]] == ["/pay"]


def test_how_far_the_tests_are_is_told_with_what_they_took_the_last_time(served, chat, monkeypatch, tmp_path):
    from ae.service import checks

    task = propose(served, chat)
    told = api(served, f"work?id={task}")[1]
    assert (told["checking"], told["last_checks"]) == (None, None)

    row = {**served.store.work(task).task, "worktree": str(tmp_path)}
    monkeypatch.setattr(checks, "running", lambda folder: checks.Now("make check", 42.0, "[3/9]") if folder == tmp_path else None)
    monkeypatch.setattr(served.store, "last_pass", lambda project, kind, command: (
        {"data": {"seconds": 170.2, "said": "x" * 9_000 + "\n612 passed"}} if (project, kind, command) == (row["project"], "checks", "make check") else None))
    told = web.Requests(served.store, served.runner)._checks(row)
    assert told["checking"] == {"seconds": 42.0, "said": "[3/9]", "count": None}
    assert told["last_checks"]["seconds"] == 170.2 and told["last_checks"]["said"].endswith("612 passed")
    assert len(told["last_checks"]["said"]) == checks.SHOWN

    # How many have run is counted from the lines as they came, as their end alone doesn't say it.
    counting = Counting()
    counting.hear("[300/616]")
    monkeypatch.setattr(checks, "running", lambda folder: checks.Now("make check", 42.0, "", counting))
    assert web.Requests(served.store, served.runner)._checks(row)["checking"]["count"] == {"n": 300, "all": 616, "about": False}

    # What gets the worktree ready runs in there too, and isn't the tests.
    monkeypatch.setattr(checks, "running", lambda folder: checks.Now("make ready", 1.0, ""))
    assert web.Requests(served.store, served.runner)._checks(row)["checking"] is None


def test_what_the_owner_wants_with_it_reaches_the_runner(served, chat):
    api(served, "hold", {"task": "t"})
    api(served, "carry_on", {"task": "t"})
    api(served, "drop", {"task": "t", "why": "No need."})
    api(served, "use", {"task": "t", "role": "reviewer", "tool": "claude", "model": "small"})
    assert served.runner.told[-4:] == [("hold", "t"), ("carry_on", "t"), ("drop", "t", "No need."),
                                       ("use", "t", "reviewer", "claude", "small", "")]
    api(served, "pause", {"task": "t"})
    api(served, "resume", {"stream": "s"})
    assert served.runner.told[-2:] == [("pause", "t", ""), ("resume", "", "s")]
    api(served, "pause", {"now": True})  # all work, at once
    assert served.runner.told[-1] == ("pause", "", "", "now")
    assert api(served, "tools")[1]["tools"][0]["name"] == "claude"


def test_try_again_reads_a_stuck_step_anew_and_wakes_whoever_reads(served, chat):
    project = served.store.project_of(chat)["id"]
    made = served.store.start_flow(project, "bug", "The map is grey.", "prove", "made")["id"]
    flow = served.store.flow_of(made)["id"]
    assert api(served, "flow_read_again", {"flow": flow, "reading": "none"})[0] == 200  # nothing to do
    served.store.begin_reading(flow, "claude")
    reading, = served.store.readings(flow, served.store.flow_of(made)["steps"][0])
    served.store.end_reading(reading["id"], "failed", "signed out", "Sign in first.")
    assert served.store.next_reading(flow) == ""
    assert served.store.flow_of(made)["steps"][0]["state"] == "stuck"
    served.runner.told.clear()
    assert api(served, "flow_read_again", {"flow": flow, "reading": reading["id"]})[0] == 200
    assert served.runner.told == [("flow_moved",)] and served.store.flow_of(made)["steps"][0]["state"] == "now"


def test_a_press_on_a_flow_wakes_those_whose_work_waits_for_it(served, chat):
    project = served.store.project_of(chat)["id"]
    made = served.store.start_flow(project, "bug", "The map is grey.", "prove", "made")["id"]
    flow = served.store.flow_of(made)["id"]
    presses = [("flow_skip", {"block": "investigate", "once": "a"}), ("flow_back", {"block": "investigate", "once": "b"}),
               ("flow_pause", {}), ("flow_resume", {})]
    for press, more in presses:
        served.runner.told.clear()
        assert api(served, press, {"flow": flow, **more})[0] == 200
        assert served.runner.told == [("flow_moved",)], press


# A new feature's interview.


def interview(served, chat):
    """A New feature flow that was started from Shape, and how to read what `now` says of it."""
    project = served.store.project_of(chat)["id"]
    status, made = api(served, "start_flow", {
        "project": project, "kind": "feature", "words": "Gift cards.", "mode": "prove", "once": "f1"})
    assert status == 200

    def shown():
        [its] = api(served, "now")[1]["flows"]
        return its

    return made["id"], shown


def test_shape_starts_a_new_feature_at_the_interview_with_nothing_written_or_marked(served, chat):
    _, shown = interview(served, chat)
    at = shown()
    assert (at["kind"], at["at"], at["face"], at["face_why"], at["agreed"], at["still_open"]) == (
        "feature", "interview", "", "", [], None)
    assert at["skippable"] is False  # not without a mark


def test_the_interview_is_left_only_by_start_the_design_and_only_with_a_mark_and_reason(served, chat):
    talk, shown = interview(served, chat)
    flow = shown()["flow"]
    status, refused = api(served, "flow_agree", {"flow": flow, "once": "a1"})
    assert status == 400 and "front end or back end" in refused["error"] and shown()["at"] == "interview"
    assert api(served, "flow_skip", {"flow": flow, "block": "interview", "once": "s0"})[0] == 400
    served.store.flow_step_by_lead(talk, "Interview", "People can buy a gift card.", False, {
        "agreed": ["Sent by email"], "still_open": ["What happens to the rest"],
        "face": "front", "face_why": "You'll see a gift card page."})
    at = shown()
    assert (at["face"], at["face_why"], at["agreed"], at["still_open"], at["at"]) == (
        "front", "You'll see a gift card page.", ["Sent by email"], ["What happens to the rest"], "interview")
    assert api(served, "flow_agree", {"flow": flow, "once": "a2"})[0] == 200  # one thing open, and they go on anyway
    assert shown()["at"] == "design"
    assert api(served, "flow_agree", {"flow": flow, "once": "a2"})[0] == 200 and shown()["at"] == "design"
    assert "You started the design" in [one["text"] for one in served.store.conversation(talk)["entries"]]


def signs_the_example(served, talk, flow):
    """The lead writes it, and the owner presses."""
    example = dict.fromkeys(flows.EXAMPLE_PARTS, "So.")
    served.store.flow_step_by_lead(talk, "Example", "", False, example=example)
    served.store.flow_sign_example(flow, example, "signed")


def test_the_owner_changes_the_mark_and_after_the_interview_that_goes_back_to_design(served, chat):
    talk, shown = interview(served, chat)
    flow = shown()["flow"]
    served.store.flow_step_by_lead(talk, "Interview", "Orders go out.", False, {
        "agreed": [], "still_open": [], "face": "front", "face_why": "A button."})
    assert api(served, "flow_face", {"flow": flow, "face": "back", "once": "c1"})[0] == 200
    assert (shown()["face"], shown()["face_why"], shown()["at"]) == ("back", "You changed it.", "interview")
    assert shown()["steps"][1]["title"] == "Example"
    with pytest.raises(AeError, match="The owner changed"):  # the lead doesn't change it back
        served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "front", "face_why": "A button."})
    api(served, "flow_agree", {"flow": flow, "once": "a"})
    signs_the_example(served, talk, flow)
    assert shown()["at"] == "buildable"
    assert api(served, "flow_face", {"flow": flow, "face": "front", "once": "c2"})[0] == 200
    assert (shown()["at"], shown()["face"], [one["state"] for one in shown()["steps"]][:3]) == (
        "design", "front", ["done", "now", "todo"])
    assert api(served, "flow_face", {"flow": flow, "face": "sideways", "once": "c3"})[0] == 400


def test_the_interviews_lists_and_mark_are_taken_at_no_other_step(served, chat):
    project = served.store.project_of(chat)["id"]
    talk = served.store.start_flow(project, "bug", "The map is grey.", "prove", "made")["id"]
    with pytest.raises(AeError, match="interview"):
        served.store.flow_step_by_lead(talk, "Investigate", "", False, {"face": "front", "face_why": "A button."})


def test_the_lead_says_why_for_the_mark_that_the_owner_chose(served, chat):
    talk, shown = interview(served, chat)
    served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "front", "face_why": "A button."})
    api(served, "flow_face", {"flow": shown()["flow"], "face": "back", "once": "c1"})
    served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "back", "face_why": "Only a nightly file."})
    assert (shown()["face"], shown()["face_why"]) == ("back", "Only a nightly file.")


def test_there_is_no_undo_of_going_back_once_the_mark_has_changed_since(served, chat):
    talk, shown = interview(served, chat)
    flow = shown()["flow"]
    served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "back", "face_why": "No screen."})
    api(served, "flow_agree", {"flow": flow, "once": "a"})
    signs_the_example(served, talk, flow)
    api(served, "flow_back", {"flow": flow, "block": "interview", "once": "b"})
    assert shown()["undo"] == "interview"
    served.store.flow_step_by_lead(talk, "Interview", "", False, {"face": "front", "face_why": "A button."})
    assert shown()["undo"] == ""  # or a design that isn't signed for this mark would count as done
    assert api(served, "flow_back", {"flow": flow, "block": "interview", "once": "u", "undo": True})[0] == 400
