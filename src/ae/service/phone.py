"""The owner's phone, which reaches ae over Tailscale.

A listener of its own, on this computer only, is the one thing that Tailscale Serve is put in front of. The Mac's page has
another port, another key and many more requests, and none of that can be reached from here. A phone is let in by a code
that the Mac shows, which works once. From then on it has a cookie of its own, of which ae keeps only the hash, until
the owner removes it on the Mac. A phone can ask for what's in `GETS` and `POSTS`, and nothing else.

Serve hands each request on under this computer's name on the tailnet, which is the only name taken here. A request
needs that name, a header that no other site can send without the browser asking first, and, to change anything, to
come from ae's own page. One that Tailscale marks as from the internet is refused.

Cookies ignore ports, so another program that the Mac serves under the same name gets the phone's cookie with what it is
asked under the cookie's path. Hence `API`, which is ae's alone. That's against accidents only: a page that asks under
that path on purpose still gets it sent.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import segno

from ae import files, settings
from ae.errors import AeError
from ae.service import designs, shut_in, tailscale, web

PORT = 8437  # on the tailnet and here. It stays the same, as Serve points at it
LISTENS = PORT  # tests give another
CODE_LASTS = 5 * 60  # seconds
TRIES = 10  # wrong ones, and the code is gone
LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # none that looks like another
COOKIE = "__Secure-ae-phone-2"  # a name of its own, so that the one before can be taken off in the same answer
COOKIE_BEFORE = "__Secure-ae-phone"
API = "/api/ae-phone/"  # where the phone asks, and the only place its cookie goes
MOVED = f"{API}updated"  # where a page from before ae was updated is sent on to
KEPT_FOR = 400 * 24 * 60 * 60  # seconds, which is the longest a browser keeps one, and it's renewed at each visit
HERE_WITHIN = 60  # seconds since a phone was last heard from, for it to be here now
GETS = ("state", "now", "changes", "conversation", "work", "files", "picture", "tools", "building", "design", "unseen")
POSTS = ("answer", "take_answer_back", "say", "seen", "retry", "anyway")
PAGES = {"/": "/phone/index.html", "/sw.js": "/phone/sw.js"}  # the latter has to be at the top to look after all
NOT_PAIRED = "This phone isn't paired with ae."
UPDATED = "ae was updated. Close this page and open it again."
ONLY = "Secure; HttpOnly; SameSite=Strict"  # the page can't read it, and no other site's request carries it
# Until ticket 402 the cookie went with all of /api/, which other programs use too. This takes that one off a phone.
FORGET_BEFORE = f"{COOKIE_BEFORE}=; Max-Age=0; Path=/api/; {ONLY}"


def _cookie(token: str) -> str:
    return f"{COOKIE}={token}; Max-Age={KEPT_FOR}; Path={API}; {ONLY}"


class Code:
    """One at a time, and only the last one made. It works once, for a while, and is gone after some wrong tries."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock, self._lock = clock, threading.Lock()
        self._code, self._until, self._wrong = "", 0.0, 0

    def new(self) -> None:
        made = "".join(secrets.choice(LETTERS) for _ in range(8))
        with self._lock:
            self._code, self._until, self._wrong = made, self._clock() + CODE_LASTS, 0

    def shown(self) -> str:
        """As the Mac shows it. Empty if there's none that still works."""
        with self._lock:
            good = self._code and self._clock() < self._until
            return f"{self._code[:4]}-{self._code[4:]}" if good else ""

    def ran_out(self) -> bool:
        """Whether one was made that nobody used, and doesn't work any more."""
        with self._lock:
            return bool(self._code) and self._clock() >= self._until

    def use(self, given: str) -> bool:
        given = re.sub("[^A-Z0-9]", "", given.upper()[:40])
        with self._lock:
            if not self._code or self._clock() >= self._until:
                return False
            if hmac.compare_digest(given.encode(), self._code.encode()):
                self._code = ""
                return True
            self._wrong += 1
            if self._wrong >= TRIES:
                self._code = ""
            return False

    def drop(self) -> None:
        with self._lock:
            self._code = ""


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8", "replace")).hexdigest()


def _moment() -> datetime:
    return datetime.now(timezone.utc)


def _written(at: datetime) -> str:
    return at.strftime("%Y-%m-%dT%H:%M:%SZ")


class Phones:
    """The paired phones, and the name that Tailscale was set up under. Kept in a file of ae's own."""

    def __init__(self, file: Path) -> None:
        self._file, self._lock = file, threading.Lock()
        try:
            kept = json.loads(files.read(file))
        except (OSError, ValueError):
            kept = {}  # there's none, or it can't be read, and then every phone is paired anew
        self.name = str(kept.get("name") or "")
        self._phones: list[dict[str, str]] = list(kept.get("phones") or [])

    def _save(self) -> None:
        self._file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        files.write(self._file, json.dumps({"name": self.name, "phones": self._phones}, indent=1))

    def set_up(self, name: str) -> None:
        with self._lock:
            self.name = name
            self._save()

    def add(self, called: str) -> str:
        token = secrets.token_urlsafe(32)
        with self._lock:
            now = _written(_moment())
            self._phones.append({"id": secrets.token_hex(8), "name": called, "hash": _hash(token), "paired": now,
                                 "seen": now})
            self._save()
        return token

    def find(self, token: str) -> bool:
        """Whether a paired phone has this token. That's noted, as it's heard from."""
        given = _hash(token)
        with self._lock:
            found = next((one for one in self._phones if hmac.compare_digest(one["hash"], given)), None)
            if not token or found is None:
                return False
            before, found["seen"] = found["seen"], _written(_moment())
            if before[:-4] != found["seen"][:-4]:  # kept once a minute, not at every request
                self._save()
            return True

    def remove(self, id: str) -> None:
        with self._lock:
            self._phones = [one for one in self._phones if one["id"] != id]
            self._save()

    def listed(self) -> list[dict[str, Any]]:
        with self._lock:
            found = [{name: one[name] for name in ("id", "name", "paired", "seen")} for one in self._phones]
        for one in found:
            seen = datetime.strptime(one["seen"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            one["here"] = (_moment() - seen).total_seconds() < HERE_WITHIN
        return found


def _called(agent: str) -> str:
    """What the Mac's list calls it."""
    return next((name for sign, name in (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android phone"))
                 if sign in agent), "Phone")


def _squares(text: str) -> list[str]:
    """The QR code of `text`, a row of 0s and 1s for each of its rows."""
    return ["".join("1" if one else "0" for one in row) for row in segno.make(text, error="m", micro=False).matrix]


class Access:
    """All of the owner's phone: what the Mac's page does with it, and the listener that the phone comes to."""

    def __init__(self, requests: web.Requests, page: Path) -> None:
        self.requests, self.page = requests, page
        self.phones = Phones(settings.data_dir() / "service" / "phones.json")
        self.code = Code()
        self.addresses = web.Addresses()  # of the designs a phone is shown, apart from the Mac's
        self.listener: PhoneServer | None = None
        self._lock = threading.Lock()  # one change of what listens at a time
        self._problem = ""

    def at(self, name: str) -> tuple[str, str]:
        """The name that a request must have, and the address of the phone's page, with this name on the tailnet."""
        host = f"{name}:{PORT}"
        return host, f"https://{host}"

    def start(self) -> None:
        """When ae starts. A port that's taken doesn't keep ae from running."""
        if self.phones.name:
            try:
                self._listen(self.phones.name)
            except AeError as error:
                self._problem = f"{error} {error.next_step}".strip()

    def close(self) -> None:
        with self._lock:
            if self.listener:
                self.listener.close()
                self.listener = None

    def _listen(self, name: str) -> None:
        with self._lock:
            if self.listener:
                self.listener.under(*self.at(name))
                return
            try:
                listener = PhoneServer(self, LISTENS, *self.at(name))
            except AeError:
                raise AeError(f"Port {LISTENS} on this Mac is in use by another program.",
                              "Close it, then try again.") from None
            listener.start()
            self.listener, self._problem = listener, ""

    # What the Mac's page does.

    def state(self) -> dict[str, Any]:
        ready, problem, address = False, self._problem, ""
        if self.phones.name:
            address = self.at(self.phones.name)[0]
            try:
                ready = tailscale.served(address, PORT) and self.listener is not None
            except AeError as error:
                problem = f"{error} {error.next_step}".strip()
        code = self.code.shown() if ready else ""
        url = f"{self.at(self.phones.name)[1]}/#code={code}" if code else ""
        return {"ready": ready, "address": address, "command": " ".join(["tailscale", *tailscale.command(PORT)]),
                "problem": problem, "phones": self.phones.listed(), "ran_out": ready and self.code.ran_out(),
                "code": {"code": code, "url": url, "qr": _squares(url)} if code else None}

    def setup(self) -> dict[str, Any]:
        """The owner's press. It only adds ae's own address to what Tailscale serves."""
        name = tailscale.name()
        host = f"{name}:{PORT}"
        there = tailscale.served(host, PORT)
        self._listen(name)
        try:
            if not there:
                tailscale.serve(PORT)
            if not tailscale.served(host, PORT):
                raise AeError("Tailscale took it, but isn't serving ae.", "Try again.")
        except AeError:
            if not self.phones.name:
                self.close()
            raise
        self.phones.set_up(name)
        return self.state()

    def pair(self) -> dict[str, Any]:
        if not self.state()["ready"]:
            raise AeError("Your phone can't reach ae yet.", "Set up Tailscale first.")
        self.code.new()
        return self.state()

    def cancel(self) -> dict[str, Any]:
        self.code.drop()
        return self.state()

    def remove(self, id: str) -> dict[str, Any]:
        self.phones.remove(id)
        self.addresses = web.Addresses()  # or it could still open the designs it was shown
        return self.state()

    # What the phone's listener asks, besides `requests`.

    def let_in(self, code: str, agent: str) -> str:
        """A new phone's token, for the code that the Mac shows."""
        if not self.code.use(code):
            raise AeError("That code doesn't work. It's wrong, used already or more than 5 minutes old.",
                          "Press Pair a phone on the Mac for a new one.")
        return self.phones.add(_called(agent))

    def design(self, set: str, key: str) -> dict[str, str]:
        store = self.requests.store
        store.designs(set)
        problem = designs.problem(store, set, key)
        return {"problem": problem, "address": "" if problem else self.addresses.of((set, key))}

    def page_of(self, design: tuple[str, str]) -> bytes:
        return designs.read(self.requests.store, *design)


class Handler(web.Handler):
    server: PhoneServer
    cookies: list[str]  # what goes back with this answer

    def handle_one_request(self) -> None:
        self.cookies = []  # a connection serves several requests
        super().handle_one_request()

    def end_headers(self) -> None:
        for cookie in self.cookies:
            self.send_header("Set-Cookie", cookie)
        super().end_headers()

    def _get(self) -> None:
        self._must_be_from_the_tailnet()
        if self.headers.get("Content-Length", "0") != "0" or "Transfer-Encoding" in self.headers:
            raise web.Refused(400, "That request has more than it should.")
        path, _, query = self.path.partition("?")
        if path.startswith(shut_in.PLACE):
            return self._design(self.path)
        if not path.startswith("/api/"):
            kind, body = self._file(PAGES.get(path, path))
            return self._send(200, kind, body)
        if not path.startswith(API):
            return self._send_on()
        token = self._must_be_paired(("phone", (None, [self.server.address])))
        name, takes = self._request(path, {name: web.GETS[name] for name in GETS})
        self._serve(name, web._fitting(web._query(query, {**takes[0], **takes[1]}), *takes), token)

    def _post(self) -> None:
        self._must_be_from_the_tailnet()
        if not self.path.startswith(API):
            return self._send_on()
        ours = ("phone", ([self.server.address],))
        if self.path == f"{API}pair":
            self._must_be_the_phones_page(ours)
            given = web._fitting(self._body(), {}, {"code": web.TEXT})
            token = self.server.access.let_in(given.get("code", ""), self.headers.get("User-Agent") or "")
            return self._send_kept({}, token)
        token = self._must_be_paired(ours)
        name, takes = self._request(self.path, {name: web.POSTS[name] for name in POSTS})
        self._serve(name, web._fitting(self._body(), *takes), token)

    def _request(self, path: str, requests: dict) -> tuple[str, tuple]:
        name = path[len(API):]
        if name not in requests:
            raise web.Refused(404, "That can only be done on your Mac.")
        return name, requests[name]

    def _must_be_from_the_tailnet(self) -> None:
        if "Tailscale-Funnel-Request" in self.headers:
            raise web.Refused(403, "ae isn't there for the internet.")

    def _must_be_the_phones_page(self, ours: tuple) -> None:
        key, origins = ours
        if self.headers.get_all("X-AE-Key") != [key] or self.headers.get_all("Origin") not in origins:
            raise web.Refused(403, "Only ae's own page may ask that.")

    def _paired_token(self) -> str:
        """The token of a paired phone, from the cookies. Empty if none of them has one."""
        given = [part.strip().partition("=") for header in self.headers.get_all("Cookie") or []
                 for part in header.split(";")]
        # Also another program on this name can set a cookie, so any one of them that's good will do.
        tokens = [value for name, _, value in given if name in (COOKIE, COOKIE_BEFORE)][:5]
        return next((token for token in tokens if self.server.access.phones.find(token)), "")

    def _not_paired(self) -> web.Refused:
        self.cookies = [FORGET_BEFORE]  # also a phone that was removed loses the old one
        return web.Refused(401, NOT_PAIRED)

    def _must_be_paired(self, ours: tuple) -> str:
        self._must_be_the_phones_page(ours)
        token = self._paired_token()
        if not token:
            raise self._not_paired()
        if self.path.partition("?")[0] == MOVED:  # a paired phone, which gets the new cookie before the old one goes
            self.cookies = [_cookie(token), FORGET_BEFORE]
            raise web.Refused(404, UPDATED)
        return token

    def _send_on(self) -> None:
        """Asked outside `API`, as by a page that was open when ae was updated. Nothing is done here. It's sent to under
        `API`, where either cookie comes, so that a removed phone is told that it is, and the page forgets what it has."""
        self.close_connection = True  # a body that wasn't read mustn't be taken for the next request
        to = f"{API}pair" if self.path == "/api/pair" else MOVED
        self._send(307, "application/json", b"{}", {**self.server.headers, "Location": to})

    def _serve(self, name: str, given: dict[str, Any], token: str) -> None:
        access = self.server.access

        def still_paired() -> None:
            if not access.phones.find(token):
                raise self._not_paired()

        still_paired()  # the rest of the request may come long after its headers did
        answer = getattr(access if name == "design" else access.requests, name)(**given)
        still_paired()  # removed while it waited for a change
        if name == "state":
            return self._send_kept(answer, token)
        self._send_json(200, answer)

    def _send_kept(self, answer: dict, token: str) -> None:
        """With the cookie, made to last from now on."""
        self.cookies = [_cookie(token), FORGET_BEFORE]
        self._send_json(200, answer)


class PhoneServer(web.Listener):
    def __init__(self, access: Access, port: int, name: str, address: str) -> None:
        self.access, self.page = access, access.page
        self.requests = access  # what `web.Handler` goes by for a design
        self.under(name, address)
        super().__init__((port,), Handler)

    def under(self, name: str, address: str) -> None:
        self.name, self.address = name, address
        policy = web.POLICY.format(address=address, place=shut_in.PLACE)
        self.headers = {**web.HEADERS, "Content-Security-Policy": f"{policy}; worker-src 'self'"}
