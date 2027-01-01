"""Serves the page's files, and its requests as JSON, to this laptop only.

Any site that's open in the browser can reach this address, and so can any program here. So each
request needs the key, comes under this address's own name, and from ae's own page. The owner's phone
comes to another port, which has its own way in and far fewer requests: see `ae.service.phone`. There are four
exceptions. The page's own files: they hold nothing private, and a browser can't send a key for
them. `key` gives the page its key, for a code that works once and for a few seconds. `open` has
ae open one more page in the owner's browser. It tells whoever asks nothing. And a design, which a
frame shows and so has no key either: its address has a word of its own that only the page is told.
What's sent there is shut in as `ae.service.shut_in` says, and the page's own rules never go for it.
"""

from __future__ import annotations

import base64
import errno
import hmac
import json
import os
import re
import secrets
import socket
import sys
import threading
import time
import traceback
from contextlib import suppress
from dataclasses import asdict
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import TCPServer
from typing import Any, Callable, Sequence, Union
from urllib.parse import parse_qsl

from ae import settings
from ae.errors import AeError
from ae.rules import workflow
from ae.service import designs, known, live, looking, preferences, prototypes, reviewed, screens_tried, shut_in, walk
from ae.service.desk import as_row, tickets_of
from ae.service.store import Store, with_pictures

HERE = "127.0.0.1"
WAIT = 20  # seconds, for something to change
BIGGEST = 1_000_000  # bytes in a request
LINGER = 1.0  # seconds, for one that's refused to stop sending
LOOK_AGAIN = 60  # seconds, before opening Now looks at a project's epics once more
# What a merge consists of, as its times are kept
MERGE_PARTS = ("fetch", "setup", "main", "look at main", "push", "pull request", "github", "merge", "tidy")

KINDS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}
POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
    # So that a slip in the page can't make HTML of what an agent wrote.
    "frame-ancestors 'none'; require-trusted-types-for 'script'; "
    # Only ae's own page around a design. What that one lets a design do is in `ae.service.shut_in`.
    "frame-src {address}{place}"
)
HEADERS = {
    "Cache-Control": "no-store",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}

TEXT, TEXTS, NUMBER, SWITCH, NAMED = "text", "a list of texts", "a number", "true or false", "texts by name"

# What each request must have, and what it may have. Its name is the method's in `Requests`.
GETS: dict[str, tuple[dict[str, str], dict[str, str]]] = {
    "state": ({}, {}),
    "now": ({}, {}),
    "conversation": ({"id": TEXT}, {"before": NUMBER, "most": NUMBER}),
    "changes": ({"after": NUMBER}, {}),
    "folders": ({}, {}),
    "work": ({"id": TEXT}, {}),
    "files": ({"task": TEXT}, {"stage": TEXT, "since": TEXT}),
    "tools": ({}, {}),
    "building": ({"project": TEXT}, {}),
    "design": ({"set": TEXT, "key": TEXT}, {}),
    "picture": ({"task": TEXT, "name": TEXT}, {}),
    "prototypes": ({"project": TEXT}, {}),
    "prototype": ({"project": TEXT, "place": TEXT}, {}),
    "health": ({"project": TEXT}, {}),
    "backlog": ({"project": TEXT}, {}),
    "live": ({"project": TEXT}, {}),
    "settings": ({}, {}),
    "project_settings": ({"project": TEXT}, {}),
    "worktrees": ({"project": TEXT}, {}),
    "unseen": ({}, {}),
    "phone": ({}, {}),
}
POSTS: dict[str, tuple[dict[str, str], dict[str, str]]] = {
    "project": ({"name": TEXT, "folders": TEXTS, "once": TEXT}, {}),
    "say": ({"conversation": TEXT, "text": TEXT, "once": TEXT}, {"set": TEXT, "key": TEXT}),
    "answer": ({"decision": TEXT}, {"choices": TEXTS, "words": TEXT, "undoable": SWITCH}),
    "take_answer_back": ({"decision": TEXT, "press": TEXT}, {}),
    "look_over": ({"decided": TEXT, "how": TEXT}, {}),
    "stop": ({"conversation": TEXT}, {}),
    "here": ({"at": TEXT}, {}),
    "take_back": ({"entry": TEXT}, {}),
    "seen": ({"conversation": TEXT, "place": NUMBER}, {}),
    "opened": ({"conversation": TEXT}, {}),
    "again": ({"conversation": TEXT}, {}),
    "fresh": ({"conversation": TEXT}, {}),
    "retry": ({"decision": TEXT, "part": TEXT}, {}),
    "anyway": ({"decision": TEXT}, {}),
    "switch_off": ({"project": TEXT}, {}),
    "close_folder": ({"project": TEXT, "folder": TEXT}, {}),
    "hold": ({"task": TEXT}, {}),
    "carry_on": ({"task": TEXT}, {}),
    "try_now": ({"task": TEXT}, {}),
    "review_with": ({"task": TEXT, "tool": TEXT, "stage": TEXT}, {}),
    "pause": ({}, {"task": TEXT, "stream": TEXT, "now": SWITCH}),
    "resume": ({}, {"task": TEXT, "stream": TEXT}),
    "start_ticket": ({"project": TEXT, "ticket": TEXT, "once": TEXT}, {}),
    "cancel_start": ({"entry": TEXT}, {}),
    "dont_start": ({"held": TEXT}, {}),
    "start_now": ({"held": TEXT}, {}),
    "leave_out": ({"held": TEXT, "part": NUMBER, "out": SWITCH}, {}),
    "typing": ({"held": TEXT}, {}),
    "new_chat": ({"project": TEXT, "once": TEXT}, {"title": TEXT, "stream": TEXT}),
    "start_chat": ({"project": TEXT, "words": TEXT, "once": TEXT}, {}),
    "start_flow": ({"project": TEXT, "kind": TEXT, "words": TEXT, "mode": TEXT, "once": TEXT}, {}),
    "flow_skip": ({"flow": TEXT, "block": TEXT, "once": TEXT}, {}),
    "flow_start": ({"flow": TEXT, "once": TEXT, "seen": TEXT}, {}),
    "flow_tried": ({"flow": TEXT, "reading": TEXT, "item": TEXT, "how": TEXT}, {}),
    "flow_wrong": ({"flow": TEXT, "reading": TEXT, "once": TEXT}, {}),
    "flow_right": ({"flow": TEXT, "reading": TEXT, "once": TEXT}, {}),
    "flow_back": ({"flow": TEXT, "block": TEXT, "once": TEXT}, {"undo": SWITCH}),
    "flow_pause": ({"flow": TEXT}, {}),
    "flow_read_again": ({"flow": TEXT, "reading": TEXT}, {}),
    "flow_retake": ({"flow": TEXT, "shoot": TEXT}, {}),
    "flow_copy_again": ({"flow": TEXT}, {}),
    "flow_pin": ({"flow": TEXT, "shoot": TEXT, "screen": NUMBER, "x": NUMBER, "y": NUMBER, "once": TEXT}, {}),
    "flow_pin_say": ({"flow": TEXT, "pin": TEXT, "text": TEXT, "once": TEXT}, {}),
    "flow_pin_again": ({"flow": TEXT, "pin": TEXT, "once": TEXT}, {}),
    "flow_pick": ({"flow": TEXT, "pick": TEXT, "picked": SWITCH}, {}),
    "flow_pick_face": ({"flow": TEXT, "pick": TEXT, "face": TEXT}, {}),
    "flow_walked": ({"flow": TEXT, "once": TEXT}, {}),
    "flow_tickets": ({"flow": TEXT, "once": TEXT, "shown": TEXT}, {}),
    "flow_untickets": ({"flow": TEXT, "once": TEXT}, {}),
    "flow_draw": ({"flow": TEXT, "once": TEXT}, {}),
    "flow_pick_sign": ({"flow": TEXT, "pick": TEXT, "set": TEXT, "key": TEXT, "once": TEXT}, {}),
    "flow_pick_sign_example": ({"flow": TEXT, "pick": TEXT, "goes_in": TEXT, "comes_out": TEXT, "failure": TEXT, "once": TEXT}, {}),
    "flow_choose": ({"flow": TEXT, "reading": TEXT, "choice": TEXT, "once": TEXT}, {}),
    "flow_file": ({"flow": TEXT, "text": TEXT}, {}),
    "flow_design": ({"flow": TEXT, "first": SWITCH, "once": TEXT}, {"seen": TEXTS}),
    "flow_sign": ({"flow": TEXT, "set": TEXT, "key": TEXT, "once": TEXT}, {}),
    "flow_sign_example": ({"flow": TEXT, "goes_in": TEXT, "comes_out": TEXT, "failure": TEXT, "once": TEXT}, {}),
    "flow_mode": ({"flow": TEXT, "mode": TEXT, "once": TEXT}, {}),
    "flow_agree": ({"flow": TEXT, "once": TEXT}, {}),
    "flow_face": ({"flow": TEXT, "face": TEXT, "once": TEXT}, {}),
    "flow_resume": ({"flow": TEXT}, {}),
    "put_away": ({"conversation": TEXT, "away": SWITCH}, {}),
    "drop": ({"task": TEXT}, {"why": TEXT}),
    "use": ({"task": TEXT, "role": TEXT, "tool": TEXT}, {"model": TEXT, "effort": TEXT}),
    "shelve": ({"project": TEXT, "id": TEXT, "archived": SWITCH}, {}),
    "clear": ({"project": TEXT, "ids": TEXTS}, {}),
    "test_limit": ({"project": TEXT, "seconds": NUMBER}, {}),
    "design_opened": ({"set": TEXT, "key": TEXT, "opened": SWITCH}, {"words": TEXT}),
    "drop_designs": ({"set": TEXT}, {}),
    "screen_open": ({"task": TEXT, "side": TEXT, "sha": TEXT}, {"name": TEXT}),
    "screen_do": ({"screen": TEXT, "act": NAMED}, {}),
    "screen_close": ({"screen": TEXT}, {}),
    "pick_up": ({}, {"entry": TEXT, "set": TEXT}),
    "live_add": ({"project": TEXT, "title": TEXT}, {"label": TEXT}),
    "live_move": ({"project": TEXT, "tickets": TEXTS, "to": TEXT}, {"before": TEXT, "top": SWITCH, "after": TEXT}),
    "live_edit": ({"project": TEXT, "ticket": TEXT}, {"title": TEXT, "text": TEXT, "label": TEXT}),
    "live_split": ({"project": TEXT, "ticket": TEXT, "first": TEXT, "second": TEXT}, {}),
    "live_drop": ({"project": TEXT, "ticket": TEXT}, {}),
    "live_put_back": ({"project": TEXT, "ticket": TEXT}, {}),
    "live_rename": ({"project": TEXT, "build": TEXT, "name": TEXT}, {"outcome": TEXT}),
    "live_cancel": ({"project": TEXT, "build": TEXT, "to": TEXT}, {}),
    "live_review": ({"project": TEXT, "build": TEXT}, {}),
    "live_answer": ({"project": TEXT, "build": TEXT, "words": TEXT}, {}),
    "live_start": ({"project": TEXT, "build": TEXT, "once": TEXT}, {}),
    "live_undo": ({"project": TEXT, "press": TEXT}, {}),
    "live_stop": ({"project": TEXT, "build": TEXT, "ticket": TEXT}, {}),
    "live_finish": ({"project": TEXT, "build": TEXT, "to": TEXT}, {}),
    "live_keep": ({"project": TEXT, "build": TEXT}, {}),
    "live_outcome": ({"project": TEXT, "build": TEXT, "outcome": TEXT}, {}),
    "live_put_into": ({"project": TEXT, "build": TEXT}, {}),
    "live_redesign": ({"project": TEXT, "build": TEXT}, {}),
    "live_tried": ({"project": TEXT, "ticket": TEXT, "right": SWITCH}, {}),
    "save_settings": ({"changed": NAMED}, {"mark": TEXT}),
    "save_project": ({"project": TEXT, "changed": NAMED, "agreed": TEXTS}, {"mark": TEXT}),
    "phone_setup": ({}, {}),
    "phone_pair": ({}, {}),
    "phone_cancel": ({}, {}),
    "phone_remove": ({"id": TEXT}, {}),
}
# Without the key.
OPEN, KEY = "/api/open", "/api/key"
NEW = "/new/index.html"  # the front page
OPEN_HEADER = "X-AE-Open"  # another site can't send this without the browser asking us first
CODE_LASTS = 30  # seconds, as a browser can be slow to start
OPENS_AGAIN = 2  # seconds
UNDO_WITHIN = 6  # seconds that an answer can be taken back


class Refused(Exception):
    def __init__(self, status: int, why: str) -> None:
        super().__init__(why)
        self.status = status


class Codes:
    """Each works once, for a few seconds, and only the last one made."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock, self._lock = clock, threading.Lock()
        self._code, self._until = "", 0.0

    def new(self) -> str:
        with self._lock:
            self._code, self._until = secrets.token_urlsafe(32), self._clock() + CODE_LASTS
            return self._code

    def use(self, code: str) -> bool:
        with self._lock:
            good = bool(self._code) and hmac.compare_digest(code.encode(), self._code.encode())
            in_time = self._clock() < self._until
            if good:  # a wrong guess doesn't use it up, or anyone could keep the owner out
                self._code = ""
            return good and in_time


Shown = Union[tuple[str, str], prototypes.Place]  # one that ae keeps, by its set and key, or one from before


class Addresses:
    """Where each design is shown, until ae stops. Nobody can guess one, and it says nothing about ae's key."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._words: dict[Shown, str] = {}
        self._designs: dict[str, Shown] = {}

    def of(self, design: Shown) -> str:
        with self._lock:
            word = self._words.setdefault(design, secrets.token_urlsafe(32))
            self._designs[word] = design
            return f"{shut_in.PLACE}{word}"

    def design(self, path: str) -> Shown | None:
        with self._lock:
            return self._designs.get(path[len(shut_in.PLACE):])


def _taken(task: str) -> int:
    """How many pictures ae took of a piece of work."""
    return sum(bool(each.get("picture")) for each in looking.records(settings.data_dir(), task))


class Requests:
    """What the page can ask for."""

    def __init__(self, store: Store, runner: Any) -> None:
        self.store, self.runner, self.addresses = store, runner, Addresses()
        self._prototypes = prototypes.Prototypes(store)
        self._screens = screens_tried.Screens(store)
        self._preferences = preferences.Preferences(store, lambda: runner.tools())
        self._live = live.of(store)
        self._clears, self._making, self._looking_over = None, threading.Lock(), threading.Lock()
        self._backlogs: dict[str, dict] = {}  # project -> the last list of its tickets that was read
        self._looked: dict[str, float] = {}  # project -> when its epics were last looked at
        self._looks: list[threading.Thread] = []
        self._stopping = threading.Event()
        self.access: Any = None  # the owner's phone: see `ae.service.phone`

    def state(self) -> dict:
        problems = []
        try:
            self.store.know(known.names())
        except AeError as error:
            problems.append(str(error))
        state = self.store.state()
        state["projects"], problem = known.with_folders(state["projects"])
        state = with_pictures(state, _taken)
        return {**state, "problem": " ".join(filter(None, [*problems, problem]))}

    def now(self) -> dict:
        """All that Now shows. The page asks again when `changes` says something moved."""
        from ae.service import now  # as `checks` below

        answer = now.answer(self.store, self.runner.silent())
        at = datetime.fromisoformat(answer["at"].replace("Z", "+00:00"))
        for one in answer["pressed"]:  # how long it can still be taken back, by ae's own clock
            ago = at - datetime.fromisoformat(one["press"].replace("Z", "+00:00"))
            one["left"] = max(0.0, UNDO_WITHIN - ago.total_seconds())
        answer["starts"], answer["worked"] = self.store.starts(), self.store.worked_on()
        answer["running"] = self.runner.running()  # not on record, so the page asks again while all work is held
        self._look_at_the_epics()
        return answer

    def here(self, at: str) -> dict:
        return {"at": self.store.was_here(at)}

    def _look_at_the_epics(self) -> None:
        """In the background, as GitHub can be slow. What changed comes with `changes`, and a failed look is made up for
        by a later one."""
        from ae.service import streams

        def look(project: dict) -> None:
            try:
                streams.look(self.store, project["id"], tickets_of(project), self._stopping.is_set)
                self._live.close_finished(project["id"])
                self._tell_new(project["id"])
            except Exception:
                if not self.store.closed:
                    traceback.print_exc()

        with self._making:
            self._looks = [one for one in self._looks if one.is_alive()]
            for project in self.store.state()["projects"]:
                due = self._looked.get(project["id"])
                if due is None or time.monotonic() >= due + LOOK_AGAIN:
                    self._looked[project["id"]] = time.monotonic()
                    self._looks.append(threading.Thread(target=look, args=(project,), daemon=True))
                    self._looks[-1].start()

    def stop_looking(self) -> None:
        """ae is ending: a look that's going asks no more, so that nobody behind it waits long."""
        self._stopping.set()
        self._screens.close_all()

    def screen_open(self, task: str, side: str, sha: str, name: str = "") -> dict:
        """A screen of work to try, which runs in a shut container and never in the page."""
        return self._screens.open(task, side, sha, name)

    def screen_do(self, screen: str, act: dict) -> dict:
        return self._screens.do(screen, act)

    def screen_close(self, screen: str) -> dict:
        self._screens.close(screen)
        return {}

    def wait_for_looks(self) -> None:
        for one in list(self._looks):
            one.join()

    def conversation(self, id: str, before: int | None = None, most: int = 100) -> dict:
        return self.store.conversation(id, before, most)

    def changes(self, after: int) -> dict:
        changes = with_pictures(self.store.changes(after, WAIT), _taken)
        return {**changes, "projects": known.with_folders(changes["projects"])[0]}

    def backlog(self, project: str) -> dict:
        """All its tickets. If they can't be read, the last list that was, with when that was."""
        found = next((one for one in self.store.state()["projects"] if one["id"] == project), None)
        if found is None:
            raise AeError("There's no such project.")
        try:
            kept = tickets_of(found).every_ticket()
        except AeError as error:
            last = self._backlogs.get(project, {"project": project, "at": "", "tickets": None})
            return {**last, "problem": f"{error} {error.next_step}".strip()}
        answer = self._backlogs[project] = {
            "project": project, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "problem": "",
            "tickets": [{**as_row(one.ticket), "comments": [each.text for each in one.ticket.comments],
                         "blocked_by": list(one.ticket.blocked_by), "made": one.made, "closed": one.closed} for one in kept]}
        return answer

    # Plan and backlog: see `ae.service.live`.

    def live(self, project: str) -> dict:
        view = self._live.view(project)
        self._tell_new(project)
        return view

    def _tell_new(self, project: str) -> None:
        for chat in self._live.to_tell(project):
            self._tell(self.runner.said, chat)

    def _told_lead(self, view: dict) -> dict:
        """What was just written for a lead on Plan and backlog is passed on to it, and what was agreed to is made."""
        for decision in view.pop("decisions", ()):
            self._answered(decision)
        if chat := view.pop("tell", ""):
            self._tell(self.runner.said, chat)
        return view

    def live_review(self, project: str, build: str) -> dict:
        view = self._live.review(project, build)
        self._tell(self.runner.again, view["tell"])  # also after it couldn't be reached
        return self._told_lead(view)

    def live_answer(self, project: str, build: str, words: str) -> dict:
        return self._told_lead(self._live.answer(project, build, words))

    def live_start(self, project: str, build: str, once: str) -> dict:
        view = self._live.start(project, build, once)
        self._answered(view.pop("decision"))  # which makes the stream
        return view

    def live_add(self, project: str, title: str, label: str = "") -> dict:
        return self._live.add(project, title, label)

    def live_move(self, project: str, tickets: list[str], to: str, before: str = "", top: bool = False, after: str = "") -> dict:
        return self._told_lead(self._live.move(project, tickets, to, before, top, after, self.runner.drop))

    def live_edit(self, project: str, ticket: str, title: str | None = None, text: str | None = None,
                  label: str | None = None) -> dict:
        return self._told_lead(self._live.edit(project, ticket, title, text, label))

    def live_split(self, project: str, ticket: str, first: str, second: str) -> dict:
        return self._told_lead(self._live.split(project, ticket, first, second))

    def live_drop(self, project: str, ticket: str) -> dict:
        return self._told_lead(self._live.drop(project, ticket, self.runner.drop))

    def live_put_back(self, project: str, ticket: str) -> dict:
        return self._live.put_back(project, ticket)

    def live_rename(self, project: str, build: str, name: str, outcome: str = "") -> dict:
        return self._live.rename(project, build, name, outcome)

    def live_cancel(self, project: str, build: str, to: str) -> dict:
        return self._live.cancel(project, build, to)

    def live_undo(self, project: str, press: str) -> dict:
        return self._told_lead(self._live.undo(project, press))

    def live_stop(self, project: str, build: str, ticket: str) -> dict:
        return self._told_lead(self._live.stop(project, build, ticket, self.runner.drop))

    def live_finish(self, project: str, build: str, to: str) -> dict:
        return self._told_lead(self._live.finish(project, build, to, self.runner.drop))

    def live_keep(self, project: str, build: str) -> dict:
        return self._told_lead(self._live.keep(project, build))

    def live_outcome(self, project: str, build: str, outcome: str) -> dict:
        return self._told_lead(self._live.outcome(project, build, outcome))

    def live_put_into(self, project: str, build: str) -> dict:
        return self._told_lead(self._live.put_into(project, build, self.runner.drop))

    def live_redesign(self, project: str, build: str) -> dict:
        return self._told_lead(self._live.redesign(project, build))

    def live_tried(self, project: str, ticket: str, right: bool) -> dict:
        return self._live.tried(project, ticket, right)

    def project(self, name: str, folders: list[str], once: str) -> dict:
        # As people write them. From `~` on, it's this laptop's own user.
        folders = [os.path.expanduser(folder) for folder in folders]
        made = self.store.make_project(name, folders, once, known.in_terminal(folders))
        return {**made, "project": known.with_folders([made["project"]])[0][0]}

    def say(self, conversation: str, text: str, once: str, set: str = "", key: str = "") -> dict:
        """With the design that's on the screen as they write it, if one is."""
        entry = self.store.say(conversation, text, once, {"set": set, "key": key} if set else None)
        self._tell(self.runner.said, conversation)
        return {"entry": entry}

    def answer(self, decision: str, choices: list[str] | None = None, words: str = "", undoable: bool = False) -> dict:
        """With `undoable`, it can be taken back for some seconds, and nothing acts on it before those are over."""
        if undoable:
            pressed = self.store.hold_answer(decision, choices, words)
            if pressed["state"] == "open":
                timer = threading.Timer(UNDO_WITHIN, self._settle, (decision, pressed["pressed"]))
                timer.daemon = True
                timer.start()
                return {"decision": pressed, "seconds": UNDO_WITHIN}
            return {"decision": pressed, "seconds": 0}
        answered = self.store.answer(decision, choices, words)
        self._answered(answered)
        return {"decision": answered}

    def _settle(self, decision: str, pressed: str | None = None) -> None:
        if self._stopping.is_set():  # it's saved, and settled when ae starts again
            return
        try:
            answered = self.store.settle_answer(decision, pressed)
            if answered:
                self._answered(answered)
        except Exception:
            traceback.print_exc()

    def settle_pressed(self) -> None:
        """What was pressed just before ae was ended is the answer now."""
        for one in self.store.pressed_answers():
            self._settle(one["id"])

    def take_answer_back(self, decision: str, press: str) -> dict:
        return {"decision": self.store.take_answer_back(decision, press)}

    def look_over(self, decided: str, how: str) -> dict:
        if how not in ("kept", "undone", "again"):
            raise AeError("It's kept or undone, or looked at again.")
        from ae.service import planning

        with self._looking_over:  # one at a time, so nothing is kept while it's being undone
            if how == "kept":
                looked = self.store.keep(decided)
            elif how == "again":
                looked = self.store.look_again(decided)
            else:
                project = self.store.project(self.store.decided(decided)["project"])
                looked = planning.undo(self.store, tickets_of(project), decided)
        if how == "undone" and looked["how"] == "undone":
            self._tell(self.runner.said, looked["conversation"])
        return {"decided": looked}

    def stop(self, conversation: str) -> dict:
        self.store.conversation(conversation, most=1)  # refuses one that isn't there
        self.runner.stop(conversation)
        return {}

    def folders(self) -> dict:
        return {"folders": known.not_yet(self.store.state()["projects"])}

    def take_back(self, entry: str) -> dict:
        return {"entry": self.runner.take_back(entry)}

    def unseen(self) -> dict:
        """The chats in which the lead said something that the owner hasn't had on a screen."""
        return {"conversations": self.store.unseen()}

    # The owner's phone. Only the Mac's page leads to these: a phone can't let in or remove a phone.

    def phone(self) -> dict:
        return self.access.state()

    def phone_setup(self) -> dict:
        return self.access.setup()

    def phone_pair(self) -> dict:
        return self.access.pair()

    def phone_cancel(self) -> dict:
        return self.access.cancel()

    def phone_remove(self, id: str) -> dict:
        return self.access.remove(id)

    def seen(self, conversation: str, place: int) -> dict:
        self.store.see(conversation, place)
        return {}

    def opened(self, conversation: str) -> dict:
        self.store.conversation(conversation, most=1)
        self._tell(self.runner.opened, conversation)
        return {}

    def again(self, conversation: str) -> dict:
        self.store.conversation(conversation, most=1)
        self.runner.again(conversation)
        return {}

    def fresh(self, conversation: str) -> dict:
        self.store.conversation(conversation, most=1)
        self.runner.fresh(conversation)
        return {}

    def retry(self, decision: str, part: str) -> dict:
        self.store.decision(decision)
        self.runner.retry(decision, part)
        return {}

    # Whether work can be built in a project. A yes to it is an answer like any other.

    def building(self, project: str) -> dict:
        return self.runner.building(project)

    def anyway(self, decision: str) -> dict:
        self.store.decision(decision)
        self.runner.anyway(decision)
        return {}

    def switch_off(self, project: str) -> dict:
        self.runner.switch_off(project)
        return {}

    def close_folder(self, project: str, folder: str) -> dict:
        """The lead can't read there without a question any more. It opened with a yes to one."""
        self.store.close_folder(project, folder)
        return {}

    # Designs to try. The page can't add one, or change one: see `ae.service.designs.take`.

    def design(self, set: str, key: str) -> dict:
        """Where to show it, or why it can't be shown."""
        self.store.designs(set)
        problem = designs.problem(self.store, set, key)
        return {"problem": problem, "address": "" if problem else self.addresses.of((set, key))}

    def picture(self, task: str, name: str) -> dict:
        """A picture that ae took for an agent, as an address the page can show without asking again."""
        content = looking.kept(settings.data_dir(), task, name)
        return {"url": f"data:image/png;base64,{base64.b64encode(content).decode()}" if content else ""}

    def design_opened(self, set: str, key: str, opened: bool, words: str = "") -> dict:
        """What the page saw of a design, with the design's own words, which can be anything."""
        lead = self.store.design_opened(set, key, opened, words)
        self._tell(self.runner.tried_design, set)
        if lead:
            self._tell(self.runner.unopened, lead)
        return {}

    def drop_designs(self, set: str) -> dict:
        self.store.designs(set)
        self.runner.drop_designs(set)
        return {}

    def pick_up(self, entry: str = "", set: str = "") -> dict:
        """What a note in the talk says was dropped, or the idea behind these designs."""
        if set:
            self.store.designs(set)
            self.runner.take_up(set)
        else:
            self.store.conversation_of(entry)
            self.runner.pick_up(entry)
        return {}

    def page_of(self, design: Shown) -> bytes:
        return prototypes.read(design) if isinstance(design, prototypes.Place) else designs.read(self.store, *design)

    # All prototypes of a project. One from before is only named by what's in that list: see `ae.service.prototypes`.

    def prototypes(self, project: str) -> dict:
        return self._prototypes.of(project)

    def prototype(self, project: str, place: str) -> dict:
        """Where to show one from before, or why it can't be shown."""
        try:
            found = self._prototypes.place(project, place)
            problem = prototypes.problem(found)
        except AeError as error:
            return {"problem": str(error), "address": ""}
        return {"problem": problem, "address": "" if problem else self.addresses.of(found)}

    def shelve(self, project: str, id: str, archived: bool) -> dict:
        self._prototypes.move(project, id, archived, lambda set: self.runner.take_up(set))
        return {}

    # How long a project's tests take, and what the time of its work goes to.

    def health(self, project: str) -> dict:
        from ae.service import health  # it needs what's in this package, and that needs this

        return health.of(self.store, project)

    def test_limit(self, project: str, seconds: int) -> dict:
        """How long the owner wants its tests to take at most. 0 is no limit."""
        from ae.service import health

        health.set_limit(self.store, project, seconds)
        return {}

    # The owner's settings. Nothing but these four leads to `ae.service.preferences`, so no agent can change them.

    def settings(self) -> dict:
        return self._preferences.laptop()

    def project_settings(self, project: str) -> dict:
        return self._preferences.project(project)

    def save_settings(self, changed: dict[str, str], mark: str = "") -> dict:
        return self._preferences.save_laptop(changed, mark)

    def save_project(self, project: str, changed: dict[str, str], agreed: list[str], mark: str = "") -> dict:
        return self._preferences.save_project(project, changed, agreed, mark)

    # The project's worktrees. The page names one by what the last look gave it: see `ae.service.clearing`.

    def worktrees(self, project: str) -> dict:
        return self._clearing().of(project)

    def clear(self, project: str, ids: list[str]) -> dict:
        """The owner's press on what they ticked. Nothing else in ae clears one from here."""
        return self._clearing().clear(project, ids)

    def _clearing(self) -> Any:
        from ae.service.clearing import Clearing  # it needs what's in this package, and that needs this

        with self._making:
            self._clears = self._clears or Clearing(self.store, self.runner)
            return self._clears

    # One piece of work. Its approval, its merge and its workers' questions are decisions: see `answer`.

    def work(self, id: str) -> dict:
        """All that's on record of it, and what comes next. `changes` says when to ask for it again."""
        work, doing = self.store.work(id), self.runner.doing(id)
        now = workflow.next_step(work)
        return {
            "work": asdict(work), "worker_conversations": self.store.talks(id),
            "next": {"do": now.do, "stage": now.stage, "why": now.why}, "waits": workflow.why_it_waits(work),
            "review": workflow.review_now(work),
            "doing": doing, **self._checks(work.task),
            "landing": self._landing(work),
            "last_times": self.store.last_times(id),
            # The newest that ae took of the page as it's being built, which the new page shows on a phone.
            "pictures": [one for one in looking.records(settings.data_dir(), id) if one.get("picture")][-1:],
        }

    def _landing(self, work: workflow.Work) -> dict | None:
        """How far its merge is, from the first look at main, and what it was once it's merged. None before that."""
        task, stage = work.task, work.stage or (work.stages[-1] if work.stages else None)
        ends = task["state"] == workflow.DONE
        if not stage or not task["base"] or not ends and (task["state"] != workflow.GOING or stage["plan"]["role"] != workflow.AE):
            return None
        github = self.runner.on_github(task["id"])
        before = max((one["ended"] for one in work.stages if one["id"] != stage["id"] and one["ended"]), default="")
        return {"parts": [one for one in self.store.took(task["id"], MERGE_PARTS) if one["began"] >= before],
                "github": {"passed": github[0], "all": github[1]} if github else None}

    def _checks(self, task: dict) -> dict:
        """How far the agreed checks are, if they run now, and what they took the last time they passed.
        What they said is the project's own text."""
        from ae.service import checks  # it needs what's in this package, and that needs this

        command = task["agreed"]["checks"]
        now = checks.running(Path(task["worktree"])) if command and task["worktree"] else None
        last = self.store.last_pass(task["project"], workflow.CHECKS, command) if command else None
        said = str(last["data"].get("said") or "") if last else ""
        runs = now and now.command == command
        far = now.counting.far(last["data"].get("tests") or () if last else (), said) if runs else None
        return {
            "checking": {"seconds": now.seconds, "said": now.said, "count": asdict(far) if far else None} if runs else None,
            "last_checks": {"seconds": last["data"]["seconds"], "said": said[-checks.SHOWN:]}
            if last and "seconds" in last["data"] else None,
        }

    def files(self, task: str, stage: str = "", since: str = "") -> dict:
        """What changed at that stage, after that commit, or in all of the work. It's what an agent wrote: show it as text."""
        return self.runner.files(task, stage, since)

    def tools(self) -> dict:
        """The AI tools an agent can have."""
        return {"tools": self.runner.tools()}

    def hold(self, task: str) -> dict:
        self.runner.hold(task)
        return {}

    def carry_on(self, task: str) -> dict:
        self.runner.carry_on(task)
        return {}

    def try_now(self, task: str) -> dict:
        self.runner.try_now(task)
        return {}

    def review_with(self, task: str, tool: str, stage: str) -> dict:
        self.runner.review_with(task, tool, stage)
        return {}

    def pause(self, task: str = "", stream: str = "", now: bool = False) -> dict:
        self.runner.pause(task, stream, now)
        return {}

    def resume(self, task: str = "", stream: str = "") -> dict:
        self.runner.resume(task, stream)
        return {}

    def dont_start(self, held: str) -> dict:
        self.runner.dont_start(held)
        return {}

    def start_now(self, held: str) -> dict:
        self.runner.start_now(held)
        return {}

    def leave_out(self, held: str, part: int, out: bool) -> dict:
        self.runner.leave_out(held, part, out)
        return {}

    def typing(self, held: str) -> dict:
        self.runner.typing(held)
        return {}

    def start_ticket(self, project: str, ticket: str, once: str) -> dict:
        from ae.service import starting

        made = starting.ask(self.store, project, ticket, once)
        self._tell(self.runner.said, made["conversation"])
        return {"entry": made}

    def cancel_start(self, entry: str) -> dict:
        had = False
        try:
            self.runner.take_back(entry)
        except AeError:
            had = True
        self.store.cancel_start(entry, had)
        return {}

    def new_chat(self, project: str, once: str, title: str = "", stream: str | None = None) -> dict:
        return self.store.new_chat(project, stream=stream, title=title, once=once)

    def start_chat(self, project: str, words: str, once: str) -> dict:
        made = self.store.start_chat(project, words, once)
        self._tell(self.runner.said, made["id"])
        return made

    def start_flow(self, project: str, kind: str, words: str, mode: str, once: str) -> dict:
        made = self.store.start_flow(project, kind, words, mode, once)
        self._tell(self.runner.said, made["id"])
        return made

    # The owner's presses on a flow. No tool of a lead or a worker leads to these.

    def flow_skip(self, flow: str, block: str, once: str) -> dict:
        return self._moved(self.store.flow_skip(flow, block, once))

    def flow_start(self, flow: str, once: str, seen: str) -> dict:
        reviewed.before_start(self.store, flow)
        decision = self.store.flow_start(flow, once, seen)
        self._answered(decision)  # which makes the tickets
        return self._moved(self.store.flow_of(decision["conversation"]))

    def flow_tried(self, flow: str, reading: str, item: str, how: str) -> dict:
        return self.store.flow_tried(flow, reading, item, how)

    def flow_wrong(self, flow: str, reading: str, once: str) -> dict:
        reviewed.wrong(self.store, flow, reading, once)
        return self._moved(self.store.flow_of(self.store.flow_row(flow)["conversation"]))

    def flow_right(self, flow: str, reading: str, once: str) -> dict:
        return self._moved(self.store.flow_right(flow, reading, once))

    def flow_back(self, flow: str, block: str, once: str, undo: bool = False) -> dict:
        return self._moved(self.store.flow_back(flow, block, once, undo))

    def flow_read_again(self, flow: str, reading: str) -> dict:
        return self._moved(self.store.flow_read_again(flow, reading))

    def flow_copy_again(self, flow: str) -> dict:
        return self._moved(self.store.flow_copy_again(flow))

    def flow_retake(self, flow: str, shoot: str) -> dict:
        return self._moved(self.store.flow_retake(flow, shoot))

    def flow_pin(self, flow: str, shoot: str, screen: int, x: int, y: int, once: str) -> dict:
        return self._moved(self.store.flow_pin(flow, shoot, screen, x, y, once))

    def flow_pin_say(self, flow: str, pin: str, text: str, once: str) -> dict:
        return self._moved(self.store.flow_pin_say(flow, pin, text, once))

    def flow_pin_again(self, flow: str, pin: str, once: str) -> dict:
        return self._moved(self.store.flow_pin_again(flow, pin, once))

    def flow_pick(self, flow: str, pick: str, picked: bool) -> dict:
        return self.store.flow_pick(flow, pick, picked)

    def flow_pick_face(self, flow: str, pick: str, face: str) -> dict:
        return self.store.flow_pick_face(flow, pick, face)

    def flow_walked(self, flow: str, once: str) -> dict:
        return self._moved(self.store.flow_walked(flow, once))

    def flow_tickets(self, flow: str, once: str, shown: str) -> dict:
        walk.make_tickets(self.store, flow, once, self.runner.drop, shown)
        return self._moved(self.store.flow_row(flow))

    def flow_untickets(self, flow: str, once: str) -> dict:
        walk.undo_tickets(self.store, flow, once, self.runner.drop)
        return self._moved(self.store.flow_row(flow))

    def flow_draw(self, flow: str, once: str) -> dict:
        return self._moved(self.store.flow_draw(flow, once))

    def flow_pick_sign(self, flow: str, pick: str, set: str, key: str, once: str) -> dict:
        if problem := designs.problem(self.store, set, key):
            raise AeError(f"That design can't be shown, so it can't be signed off. {problem}")
        return self._moved(self.store.flow_pick_sign(flow, pick, set, key, once))

    def flow_pick_sign_example(self, flow: str, pick: str, goes_in: str, comes_out: str, failure: str, once: str) -> dict:
        return self._moved(self.store.flow_pick_sign_example(
            flow, pick, {"goes_in": goes_in, "comes_out": comes_out, "failure": failure}, once))

    def flow_choose(self, flow: str, reading: str, choice: str, once: str) -> dict:
        made = self.store.flow_choose(flow, reading, choice, once)
        self._tell(self.runner.said, made["conversation"])  # one that changes something is said in the talk too
        return self._moved(made)

    def flow_file(self, flow: str, text: str) -> dict:
        self.runner.file_fix(flow, text)
        return self.store.flow_row(flow)

    def flow_design(self, flow: str, first: bool, once: str, seen: list[str] | None = None) -> dict:
        return self._moved(self.store.flow_design(flow, first, once, seen or ()))

    def flow_sign(self, flow: str, set: str, key: str, once: str) -> dict:
        if problem := designs.problem(self.store, set, key):
            raise AeError(f"That design can't be shown, so it can't be signed off. {problem}")
        return self._moved(self.store.flow_sign(flow, set, key, once))

    def flow_sign_example(self, flow: str, goes_in: str, comes_out: str, failure: str, once: str) -> dict:
        return self._moved(self.store.flow_sign_example(
            flow, {"goes_in": goes_in, "comes_out": comes_out, "failure": failure}, once))

    def flow_mode(self, flow: str, mode: str, once: str) -> dict:
        return self._moved(self.store.flow_mode(flow, mode, once))

    def flow_agree(self, flow: str, once: str) -> dict:
        return self._moved(self.store.flow_agree(flow, once))

    def flow_face(self, flow: str, face: str, once: str) -> dict:
        return self._moved(self.store.flow_face(flow, face, once))

    def flow_pause(self, flow: str) -> dict:
        return self._moved(self.store.flow_pause(flow))

    def flow_resume(self, flow: str) -> dict:
        return self._moved(self.store.flow_resume(flow))

    def _moved(self, flow: dict) -> dict:
        """What waits for a flow looks again. It's saved by now, so the page mustn't hear that this failed."""
        try:
            self.runner.flow_moved()
        except Exception:
            traceback.print_exc()
        return flow

    def put_away(self, conversation: str, away: bool) -> dict:
        return self.store.put_away(conversation, away)

    def drop(self, task: str, why: str = "") -> dict:
        self.runner.drop(task, why)
        return {}

    def use(self, task: str, role: str, tool: str, model: str = "", effort: str = "") -> dict:
        self.runner.use(task, role, tool, model, effort)
        return {}

    def _answered(self, decision: dict) -> None:
        self._tell(self.runner.answered, decision)
        if chat := (decision.get("outcome") or {}).get("feature"):  # its lead begins on what it was started with
            self._tell(self.runner.said, chat)

    def _tell(self, runner: Callable[[Any], None], what: Any) -> None:
        """It's saved by now, so the page mustn't hear that it failed."""
        try:
            runner(what)
        except Exception:
            traceback.print_exc()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60  # for a request that never ends
    server: Server

    def do_GET(self) -> None:
        self._answer(self._get)

    def do_POST(self) -> None:
        self._answer(self._post)

    def _get(self) -> None:
        if self.headers.get("Content-Length", "0") != "0" or "Transfer-Encoding" in self.headers:
            raise Refused(400, "That request has more than it should.")
        path, _, query = self.path.partition("?")
        if path.startswith(shut_in.PLACE):
            return self._design(self.path)  # with all that's behind it: a design's address has nothing there
        if path in ("/", "/index.html"):
            # The screens are the front page, and an old link or bookmark goes on to them. The browser keeps what's after #.
            return self._send(302, KINDS[".html"], b"", {**self.server.headers, "Location": NEW})
        if not path.startswith("/api/"):
            kind, body = self._file(path)
            return self._send(200, kind, body)
        self._must_have_key()
        name, takes = self._request(path, GETS)
        self._reply(name, _fitting(_query(query, {**takes[0], **takes[1]}), *takes))

    def _post(self) -> None:
        if self.path == OPEN:
            return self._open()
        if self.path == KEY:
            return self._give_key()
        self._must_have_key()
        name, takes = self._request(self.path, POSTS)
        self._reply(name, _fitting(self._body(), *takes))

    def _design(self, path: str) -> None:
        """Only in a frame. In a tab of its own nothing could keep it from leading that tab to another address, so
        there it isn't sent at all. A browser that doesn't say what it's for, or that ae's own page asks, doesn't get it
        either. All of that comes before anything is looked up."""
        found = self.server.requests.addresses.design(path)
        if not found:
            raise Refused(404, "There's nothing here.")
        framed = self.headers.get_all("Sec-Fetch-Dest") == [shut_in.FRAME] and self.headers.get_all("Sec-Fetch-Site") == [shut_in.OURS]
        body = shut_in.page_of(self.server.requests.page_of(found)) if framed else shut_in.NOT_HERE
        self._send(200 if framed else 403, KINDS[".html"], body, shut_in.headers(self.server.address))

    def _open(self) -> None:
        """One more page. Whoever asks learns nothing: the code goes to the owner's browser alone."""
        if self.headers.get_all(OPEN_HEADER) != ["1"] or self.headers.get_all("Origin"):
            raise Refused(403, "Only `ae app` may ask that.")
        if self._body() != {}:
            raise Refused(400, "That has something this doesn't take.")
        self.server.show_page()
        self._send_json(200, {})

    def _give_key(self) -> None:
        self._must_be_our_page()
        given = _fitting(self._body(), {"code": TEXT}, {})
        if not self.server.codes.use(given["code"]):
            raise Refused(403, "That address works once, and only for a moment. Run `ae app` again.")
        self._send_json(200, {"key": self.server.key})

    def _reply(self, name: str, given: dict[str, Any]) -> None:
        self._send_json(200, getattr(self.server.requests, name)(**given))

    def _answer(self, reply: Callable[[], None]) -> None:
        if not self.server.closed:
            self._try(reply)
        if self.server.closed:  # perhaps while it waited for a change
            self.close_connection = True

    def _try(self, reply: Callable[[], None]) -> None:
        # The browser may go while it waits, which is no fault.
        with suppress(ConnectionError, TimeoutError):
            try:
                # Another name for this laptop would give some other site this address.
                if self.headers.get_all("Host") != [self.server.name]:
                    raise Refused(403, "Open ae at the address it gave.")
                reply()
            except Refused as refused:
                # What's left of the request mustn't be taken for the next one.
                self.close_connection = True
                self._send_json(refused.status, {"error": str(refused)})
            except AeError as error:
                self._send_json(400, {"error": f"{error} {error.next_step}".strip()})
            except (ConnectionError, TimeoutError):
                raise
            except Exception:
                traceback.print_exc()
                self.close_connection = True
                self._send_json(500, {"error": "Something went wrong in ae. Its log says what."})

    def _must_have_key(self) -> None:
        given = self.headers.get_all("X-AE-Key") or []
        ours = self.server.key.encode()
        if len(given) != 1 or not hmac.compare_digest(given[0].encode("utf-8", "replace"), ours):
            raise Refused(403, "This page is from an earlier start of ae. Open it again.")
        self._must_be_our_page()

    def _must_be_our_page(self) -> None:
        if self.headers.get_all("Origin") not in (None, [self.server.address]):
            raise Refused(403, "Only ae's own page may ask that.")

    def _request(self, path: str, requests: dict) -> tuple[str, tuple]:
        name = path[len("/api/") :] if path.startswith("/api/") else ""
        if name not in requests:
            raise Refused(404, "There's nothing here.")
        return name, requests[name]

    def _body(self) -> Any:
        length = self.headers.get_all("Content-Length") or []
        if "Transfer-Encoding" in self.headers or len(length) != 1:
            raise Refused(400, "ae can't tell how long that is.")
        if not re.fullmatch(r"[0-9]{1,9}", length[0]) or int(length[0]) > BIGGEST:
            raise Refused(400, "That's too much to send at once.")
        # Another site can send any other kind without the browser asking first.
        if (self.headers.get("Content-Type") or "").split(";")[0].strip() != "application/json":
            raise Refused(400, "That should be JSON.")
        try:
            return json.loads(self.rfile.read(int(length[0])))
        except (ValueError, RecursionError):
            raise Refused(400, "That should be JSON.") from None

    def _file(self, path: str) -> tuple[str, bytes]:
        """One of the page's own files. Only a name that's exactly one of them will do."""
        file = _files(self.server.page).get(path)
        if file is None:
            raise Refused(404, "There's nothing here.")
        return KINDS[file.suffix], file.read_bytes()

    def _send_json(self, status: int, body: dict) -> None:
        # Never as HTML, as agents wrote some of it.
        self._send(status, "application/json", json.dumps(body, ensure_ascii=False).encode())

    def _send(self, status: int, kind: str, body: bytes, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        for name, value in (headers or self.server.headers).items():
            self.send_header(name, value)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        """For what Python itself refuses. Its own answer is HTML, with what was sent in it."""
        self.close_connection = True
        with suppress(ConnectionError, TimeoutError):
            self._send_json(int(code), {"error": "That isn't a request ae takes."})

    def version_string(self) -> str:
        return "ae"

    def log_message(self, *args: Any) -> None:
        pass  # what's asked can have the key in it by mistake


class Listener(ThreadingHTTPServer):
    """A server on this computer only, which ends also while it's used."""

    daemon_threads = True
    # So that a second one is told the port is taken, rather than sharing it.
    allow_reuse_address = sys.platform != "win32"

    def __init__(self, ports: Sequence[int], handler: type[BaseHTTPRequestHandler]) -> None:
        """On the first of `ports` that's free."""
        self.closed = False
        self._connected: set[socket.socket] = set()
        self._thread = threading.Thread(target=self.serve_forever, args=(0.05,), daemon=True)
        for each in ports:
            try:
                super().__init__((HERE, each), handler)
                break
            except OSError as error:
                # Windows says "not allowed" for a port that another program keeps to itself.
                if error.errno not in (errno.EADDRINUSE, errno.EACCES):
                    raise
        else:
            raise AeError(
                f"Ports {ports[0]} to {ports[-1]} are all in use.", "Close what uses them and try again."
            )

    def server_bind(self) -> None:
        if sys.platform == "win32":  # or another program could take the port over
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        TCPServer.server_bind(self)  # not HTTPServer's, which looks the name up and can take long

    def start(self) -> None:
        self._thread.start()

    def close(self) -> None:
        """It ends also for a page that's connected or waits for a change.

        A page that's connected is told so. Its thread ends when the page hangs up: on Windows
        nothing else wakes it. Until then it answers nothing. One that waits for a change ends
        with the store.
        """
        self.closed = True
        if self._thread.ident:
            self.shutdown()
            self._thread.join()
        self.server_close()
        for link in list(self._connected):
            with suppress(OSError):
                link.shutdown(socket.SHUT_WR)

    def process_request(self, request: Any, client_address: Any) -> None:
        self._connected.add(request)
        super().process_request(request, client_address)

    def shutdown_request(self, request: Any) -> None:
        """Hang up, but not on someone who's still sending: they'd lose the answer too."""
        with suppress(OSError):
            request.shutdown(socket.SHUT_WR)
            end = time.monotonic() + LINGER
            while not self.closed and (left := end - time.monotonic()) > 0:
                request.settimeout(left)
                if not request.recv(65536):
                    break
        self._connected.discard(request)
        self.close_request(request)

    def handle_error(self, request: Any, client_address: Any) -> None:
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            traceback.print_exc()


class Server(Listener):
    """The Mac's own page."""

    def __init__(
        self, page: Path, store: Store, runner: Any, port: int, show: Callable[[], Any] = lambda: None
    ) -> None:
        from ae.service import phone  # it builds on what's here

        self.codes, self._show, self._shown = Codes(), show, float("-inf")
        self._showing = threading.Lock()
        self.page = page
        self.requests = Requests(store, runner)
        self.requests.access = phone.Access(self.requests, page)
        self.access = self.requests.access
        self.key = secrets.token_urlsafe(32)
        if NEW not in _files(page):
            raise AeError(f"There's no page in {page}.", "Install ae again.")
        super().__init__(range(port, port + 40) if port else (0,), Handler)
        self.name = f"{HERE}:{self.server_address[1]}"
        self.address = f"http://{self.name}"
        policy = POLICY.format(address=self.address, place=shut_in.PLACE)
        self.headers = {**HEADERS, "Content-Security-Policy": policy}

    def start(self) -> None:
        self.requests.settle_pressed()
        self.access.start()
        super().start()

    def show_page(self) -> None:
        """Not many at once, whoever keeps asking."""
        with self._showing:
            if time.monotonic() - self._shown < OPENS_AGAIN:
                return
            self._shown = time.monotonic()
        self._show()

    def close(self) -> None:
        self.closed = True
        self.requests.stop_looking()
        self.access.close()
        super().close()


def _files(page: Path) -> dict[str, Path]:
    """The page's files by the path each is asked for. No link, and nothing hidden."""
    found = {}
    for folder, folders, names in os.walk(page):
        folders[:] = [name for name in folders if not name.startswith(".")]
        for name in names:
            file = Path(folder, name)
            if file.suffix in KINDS and not name.startswith(".") and not file.is_symlink():
                found[f"/{file.relative_to(page).as_posix()}"] = file
    return found


def _query(query: str, takes: dict[str, str]) -> dict[str, Any]:
    given = parse_qsl(query, keep_blank_values=True)
    if len(dict(given)) < len(given):
        raise Refused(400, "That says the same thing twice.")
    return {
        name: int(value) if takes.get(name) == NUMBER and re.fullmatch("[0-9]{1,15}", value) else value
        for name, value in given
    }


def _fitting(given: Any, must: dict[str, str], may: dict[str, str]) -> dict[str, Any]:
    if not isinstance(given, dict):
        raise Refused(400, "That should be JSON in { }.")
    for name in must:
        if name not in given:
            raise Refused(400, f"{name} is missing.")
    fitting = {}
    for name, value in given.items():
        wanted = must.get(name) or may.get(name)
        if wanted is None:
            raise Refused(400, "That has something this doesn't take.")
        if value is None and name in may:
            continue
        if not _fits(value, wanted) or (value == "" and name in must):
            raise Refused(400, f"{name} should be {wanted}.")
        fitting[name] = value
    return fitting


def _fits(value: Any, wanted: str) -> bool:
    if wanted in (NUMBER, SWITCH):
        return type(value) is (int if wanted == NUMBER else bool)
    if wanted == NAMED:
        return isinstance(value, dict) and all(_fits(one, TEXT) for pair in value.items() for one in pair)
    if wanted == TEXTS:
        return isinstance(value, list) and all(_fits(one, TEXT) for one in value)
    if not isinstance(value, str):
        return False
    try:
        value.encode()
    except UnicodeEncodeError:  # half a character
        return False
    return True
