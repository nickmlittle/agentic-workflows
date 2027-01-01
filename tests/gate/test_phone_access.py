"""The owner's phone over Tailscale: who is let in, what they can ask for, and that nothing else is reachable from there.

The tests named `test_example_N` are the sign-off's own (ticket 401). The fourth, about the Mac being asleep, is the
page's: see `tests/test_page_phone.py`. Tailscale is a stand-in, and the real one is never run.
"""

import json
import socket
import threading
import time
from email.message import Message
from http.cookiejar import CookieJar
from urllib.parse import urlsplit
from urllib.request import Request

import pytest
from standin_tailscale import HOST, NAME, serving
from test_service_web import StandIn, api, ask

from ae import service, settings
from ae.errors import AeError
from ae.service import phone, web

ORIGIN = f"https://{HOST}"
PAIRED = "__Secure-ae-phone-2"
BEFORE = "__Secure-ae-phone"  # its name until ticket 402, when it went with all of /api/
API = "/api/ae-phone/"  # where the phone asks, and the only place its cookie goes


@pytest.fixture
def page(tmp_path):
    page = tmp_path / "page"
    for folder in ("new", "phone"):
        (page / folder).mkdir(parents=True)
    (page / "new" / "index.html").write_text("<p>the Mac's page</p>", encoding="utf-8")
    (page / "phone" / "index.html").write_text("<p>the phone's page</p>", encoding="utf-8")
    (page / "phone" / "sw.js").write_text("// kept", encoding="utf-8")
    return page


@pytest.fixture
def served(home, page, stood_in):
    with service.start(page, StandIn, port=0) as served:
        yield served


def mac(served, path, body=None):
    status, said = api(served, path, body)
    assert status == 200, said
    return said


def port_of(server):
    return server.access.listener.server_address[1]


def from_phone(server, path, body=None, token=None, method=None, **headers):
    """As Tailscale Serve hands it on: to this machine, under the Mac's name on the tailnet."""
    method = method or ("GET" if body is None else "POST")
    headers.setdefault("Host", HOST)
    headers.setdefault("X_AE_Key", "phone")
    if method == "POST":
        headers.setdefault("Origin", ORIGIN)
    if token:
        headers.setdefault("Cookie", f"{PAIRED}={token}")
    headers = {name: value for name, value in headers.items() if value is not None}
    answer = ask(f"http://127.0.0.1:{port_of(server)}{path}", method, body, **headers)
    said = answer.body
    if answer.headers.get_content_type() == "application/json":
        said = json.loads(said)
    return answer.status, said, answer


def new_code(served):
    return mac(served, "phone_pair", {})["code"]["code"]


def paired(served, **headers):
    """The phone's token, as its cookie has it."""
    status, said, answer = from_phone(served.server, API + "pair", {"code": new_code(served)}, **headers)
    assert status == 200, said
    return answer.headers["Set-Cookie"].split(";")[0].split("=", 1)[1]


def set_up(served):
    return mac(served, "phone_setup", {})


def waiting(served):
    """A project with one thing that needs the owner. Its chat and that decision."""
    chat = served.store.make_project("Garden")["conversation"]["id"]
    return chat, served.store.ask(chat, "Beans?")["id"]


def held_back(server, path, body, token):
    """A request whose headers ae gets now, and whose body only when this is called. Gives the status then."""
    sent = json.dumps(body).encode()
    sock = socket.create_connection(("127.0.0.1", port_of(server)), timeout=30)
    sock.sendall("".join(f"{line}\r\n" for line in (
        f"POST {path} HTTP/1.1", f"Host: {HOST}", f"Origin: {ORIGIN}", "X-AE-Key: phone", f"Cookie: {PAIRED}={token}",
        "Content-Type: application/json", f"Content-Length: {len(sent)}", "")).encode())
    time.sleep(0.3)  # the headers are looked at, and it waits for the rest

    def rest():
        with sock, sock.makefile("rb") as answer:
            sock.sendall(sent)
            return int(answer.readline().split()[1])

    return rest


def test_example_1_you_pair_your_phone_with_the_code_and_it_shows_what_needs_you(served):
    chat, decision = waiting(served)
    set_up(served)
    shown = mac(served, "phone_pair", {})["code"]
    assert len(shown["code"]) == 9 and shown["code"][4] == "-"
    assert shown["url"] == f"{ORIGIN}/#code={shown['code']}" and len(shown["qr"]) > 20

    status, said, answer = from_phone(served.server, API + "pair", {"code": shown["code"]},
                                      User_Agent="Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X)")
    assert status == 200, said
    cookie = answer.headers["Set-Cookie"]
    for part in ("; Secure", "; HttpOnly", "; SameSite=Strict", "; Path=/api/ae-phone/", "; Max-Age="):
        assert part in cookie, cookie
    token = cookie.split(";")[0].split("=", 1)[1]

    status, now, _ = from_phone(served.server, API + "now", token=token)
    assert status == 200 and [one["decision"] for one in now["waits"]] == [decision]
    status, said, _ = from_phone(served.server, f"{API}conversation?id={chat}", token=token)
    assert status == 200 and "entries" in said
    assert [one["name"] for one in mac(served, "phone")["phones"]] == ["iPhone"]


def test_example_2_you_approve_a_merge_from_the_phone_and_the_mac_shows_it_approved(world, page, stood_in, monkeypatch,
                                                                                   asks_first):
    world.at("merge")
    monkeypatch.setattr(web, "UNDO_WITHIN", 0.05)  # the phone's answers can be taken back, as the page's can

    class Goes(StandIn):
        def answered(self, decision):
            world.works.answered(decision)

    server = web.Server(page, world.store, Goes(world.store), 0)
    try:
        server.start()
        server.access.setup()
        status, said, answer = from_phone(server, API + "pair", {"code": server.access.pair()["code"]["code"]})
        assert status == 200, said
        token = answer.headers["Set-Cookie"].split(";")[0].split("=", 1)[1]
        asked = world.question("merge")
        status, said, _ = from_phone(server, API + "answer", {"decision": asked["id"], "choices": ["yes"], "undoable": True},
                                     token=token)
        assert status == 200 and said["seconds"]
        end = time.monotonic() + 30
        while any(one["id"] == asked["id"] for one in world.open_questions()) and time.monotonic() < end:
            time.sleep(0.02)
        on_the_mac = next(one for one in world.store.state()["decisions"] + world.store.changes(0)["decisions"]
                          if one["id"] == asked["id"])
        assert (on_the_mac["state"], on_the_mac["choices"]) == ("answered", ["yes"])
        world.goes_on()
        world.is_merged_once(world.work.stages[-1]["sha"])
    finally:
        server.close()


def test_example_3_you_remove_the_phone_on_the_mac_and_it_cant_see_or_do_anything(served):
    chat, decision = waiting(served)
    set_up(served)
    token = paired(served)
    rev = from_phone(served.server, API + "state", token=token)[1]["rev"]
    heard = []
    wait = threading.Thread(target=lambda: heard.append(from_phone(served.server, f"{API}changes?after={rev}", token=token)))
    wait.start()  # it's waiting for a change when the phone is removed
    time.sleep(0.2)
    (one,) = mac(served, "phone")["phones"]
    assert mac(served, "phone_remove", {"id": one["id"]})["phones"] == []
    served.store.say(chat, "Something private, said after the phone was removed.", "after")
    wait.join(30)
    assert heard[0][0] == 401 and "private" not in json.dumps(heard[0][1])

    for name in phone.GETS:
        assert from_phone(served.server, f"{API}{name}?id={chat}", token=token)[0] == 401, name
    for name in phone.POSTS:
        assert from_phone(served.server, f"{API}{name}", {}, token=token)[0] == 401, name
    status = from_phone(served.server, API + "say", {"conversation": chat, "text": "Do it.", "once": "x"}, token=token)[0]
    assert status == 401 and "Do it." not in json.dumps(served.store.conversation(chat))
    assert from_phone(served.server, API + "answer", {"decision": decision, "choices": ["yes"]}, token=token)[0] == 401
    assert served.store.decision(decision)["state"] == "open"


def test_example_3_what_was_begun_before_the_phone_was_removed_does_nothing(served):
    """A request can be sent in two halves, and the second one long after the phone is gone from the Mac's list."""
    chat, decision = waiting(served)
    set_up(served)
    token = paired(served)
    say = held_back(served.server, API + "say", {"conversation": chat, "text": "Sent after it was removed.",
                                                "once": "late"}, token)
    yes = held_back(served.server, API + "answer", {"decision": decision, "words": "Yes, plant them."}, token)
    (one,) = mac(served, "phone")["phones"]
    mac(served, "phone_remove", {"id": one["id"]})
    assert (say(), yes()) == (401, 401)
    assert "after it was removed" not in json.dumps(served.store.conversation(chat)["entries"])
    assert served.store.decision(decision)["state"] == "open"


def test_example_5_a_phone_on_your_tailscale_network_that_isnt_paired_is_refused(served):
    chat, decision = waiting(served)
    set_up(served)
    paired(served)  # another phone is, which lets nobody else in
    for token in (None, "", "A" * 43):
        for name in phone.GETS:
            status, said, _ = from_phone(served.server, f"{API}{name}?id={chat}", token=token)
            assert status == 401 and set(said) == {"error"}, name
        status = from_phone(served.server, API + "answer", {"decision": decision, "choices": ["yes"]}, token=token)[0]
        assert status == 401
    assert served.store.decision(decision)["state"] == "open"
    # The page's own files hold nothing private.
    assert from_phone(served.server, "/")[1] == b"<p>the phone's page</p>"


def test_only_what_was_signed_off_can_be_asked_for_from_a_phone(served):
    """Whatever else the Mac's page can do isn't there at all: new work, settings, the backlog, and letting in more phones."""
    waiting(served)
    set_up(served)
    token = paired(served)
    assert set(phone.GETS) <= set(web.GETS) and set(phone.POSTS) <= set(web.POSTS)
    assert set(phone.POSTS) == {"answer", "take_answer_back", "say", "seen", "retry", "anyway"}
    for name in (*(set(web.GETS) - set(phone.GETS)), "open", "key"):
        assert from_phone(served.server, f"{API}{name}", token=token)[0] == 404, name
    for name in (*(set(web.POSTS) - set(phone.POSTS)), "open", "key"):
        assert from_phone(served.server, f"{API}{name}", {}, token=token)[0] == 404, name
    assert from_phone(served.server, API + "settings", token=token, method="PUT")[0] == 501
    for path in ("/..%2f..%2fphones.json", "/phones.json", "/phone/../new/index.html"):
        assert from_phone(served.server, path, token=token)[0] == 404, path


def test_the_phones_way_in_and_the_macs_are_apart(served):
    chat, _ = waiting(served)
    set_up(served)
    token = paired(served)
    mac_key = served.url.split("#key=")[1]
    # The Mac's key is nothing on the phone's port, and the phone's cookie nothing on the Mac's.
    assert from_phone(served.server, API + "state", X_AE_Key=mac_key)[0] == 403
    assert api(served, "state", X_AE_Key="phone", Cookie=f"{PAIRED}={token}")[0] == 403
    # The Mac's port takes no request under the tailnet's name, so Serve can't be put in front of it.
    assert api(served, "state", Host=HOST)[0] == 403


def test_a_request_that_isnt_the_phones_own_page_is_refused(served):
    chat, decision = waiting(served)
    set_up(served)
    token = paired(served)
    say = {"conversation": chat, "text": "From elsewhere.", "once": "1"}
    for headers in (
        {"Host": "127.0.0.1:8437"}, {"Host": f"{NAME}"}, {"Host": "evil.example:8437"},
        {"Origin": f"https://{NAME}"}, {"Origin": f"https://{NAME}:9000"}, {"Origin": "null"}, {"Origin": None},
        {"X_AE_Key": None}, {"X_AE_Key": ""},
        {"Tailscale_Funnel_Request": "?1"},  # someone on the internet, which ae never asks Tailscale for
    ):
        assert from_phone(served.server, API + "say", say, token=token, **headers)[0] == 403, headers
    assert "From elsewhere." not in json.dumps(served.store.conversation(chat))
    for headers in ({"Host": "127.0.0.1:8437"}, {"Origin": "https://evil.example"}, {"X_AE_Key": None},
                    {"Tailscale_Funnel_Request": "?1"}):
        assert from_phone(served.server, API + "state", token=token, **headers)[0] == 403, headers
    assert from_phone(served.server, "/", Tailscale_Funnel_Request="?1")[0] == 403


def test_pairing_needs_the_phones_own_page_too(served):
    set_up(served)
    code = new_code(served)
    for headers in ({"Origin": "https://evil.example"}, {"X_AE_Key": None}, {"Host": "evil.example:8437"}):
        assert from_phone(served.server, API + "pair", {"code": code}, **headers)[0] == 403, headers
    assert from_phone(served.server, API + "pair", {"code": code})[0] == 200  # none of them used it up


def tries(served, code):
    return from_phone(served.server, API + "pair", {"code": code})[0]


def test_a_code_works_once_and_as_people_type_it(served):
    set_up(served)
    code = new_code(served)
    assert tries(served, "AAAA-AAAA") == 400 and tries(served, "") == 400
    assert tries(served, code.replace("-", "").lower() + " ") == 200
    assert tries(served, code) == 400
    assert len(mac(served, "phone")["phones"]) == 1 and mac(served, "phone")["code"] is None


def test_a_code_lasts_5_minutes(served, monkeypatch):
    clock = [1000.0]
    served.server.access.code = phone.Code(lambda: clock[0])
    set_up(served)
    code = new_code(served)
    clock[0] += 5 * 60
    assert tries(served, code) == 400
    assert mac(served, "phone")["ran_out"] is True and mac(served, "phone")["code"] is None
    code = new_code(served)
    clock[0] += 5 * 60 - 1
    assert mac(served, "phone")["ran_out"] is False and tries(served, code) == 200


def test_a_code_is_gone_after_10_wrong_tries(served):
    set_up(served)
    code = new_code(served)
    for _ in range(10):
        assert tries(served, "AAAA-AAAA") == 400
    assert tries(served, code) == 400
    assert tries(served, new_code(served)) == 200


def test_a_cancelled_code_and_an_older_one_dont_work(served):
    set_up(served)
    first, second = new_code(served), new_code(served)
    assert tries(served, first) == 400
    mac(served, "phone_cancel", {})
    assert tries(served, second) == 400


def test_ae_keeps_no_token_only_its_hash(served):
    set_up(served)
    token = paired(served)
    kept = (settings.data_dir() / "service" / "phones.json").read_text(encoding="utf-8")
    assert token not in kept and len(token) >= 40


def test_a_phone_stays_paired_when_ae_starts_again(home, page, stood_in):
    with service.start(page, StandIn, port=0) as served:
        set_up(served)
        token = paired(served)
    with service.start(page, StandIn, port=0) as served:
        status = from_phone(served.server, API + "state", token=token)[0]
        assert status == 200


def test_nothing_listens_for_a_phone_until_its_set_up_and_then_only_on_this_machine(served, stood_in):
    assert served.server.access.listener is None and mac(served, "phone")["ready"] is False
    set_up(served)
    assert served.server.access.listener.server_address[0] == "127.0.0.1"
    port = port_of(served.server)
    served.close()
    with pytest.raises(OSError):
        socket.create_connection(("127.0.0.1", port), timeout=5).close()


def test_setting_up_asks_tailscale_for_serve_on_an_address_of_its_own_and_never_for_funnel(served, stood_in):
    before = mac(served, "phone")
    assert before["ready"] is False and before["command"] == "tailscale serve --bg --https=8437 http://127.0.0.1:8437"
    after = set_up(served)
    assert after["ready"] is True and after["address"] == HOST and after["problem"] == ""
    assert ["serve", "--bg", "--https=8437", "http://127.0.0.1:8437"] in stood_in.commands
    assert not any("funnel" in word for command in stood_in.commands for word in command)
    stood_in.config = {}  # switched off by hand
    assert mac(served, "phone")["ready"] is False


@pytest.mark.parametrize("config, why", [
    (serving("http://127.0.0.1:3000"), "Something else"),
    (serving("http://127.0.0.1:8437", funnel=True), "Funnel"),
    ({"Foreground": {"s": serving("http://127.0.0.1:3000")}}, "Something else"),
])
def test_ae_never_takes_over_what_else_is_served_nor_serves_to_the_internet(served, stood_in, config, why):
    stood_in.config = config
    status, said = api(served, "phone_setup", {})
    assert status == 400 and why in said["error"], said
    assert not any(command[:2] == ["serve", "--bg"] for command in stood_in.commands)
    assert mac(served, "phone")["ready"] is False


@pytest.mark.parametrize("change, why", [
    ({"running": False}, "isn't running"),
    ({"certificates": False}, "HTTPS certificates are switched off"),
    ({"refuses": "Serve is not enabled on your tailnet."}, "Serve is not enabled"),
])
def test_setting_up_says_why_it_couldnt(served, stood_in, change, why):
    vars(stood_in).update(change)
    status, said = api(served, "phone_setup", {})
    assert status == 400 and why in said["error"], said
    assert mac(served, "phone")["ready"] is False


def test_a_port_that_another_program_has_is_said_and_ae_still_runs(home, page, stood_in, monkeypatch):
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        monkeypatch.setattr(phone, "LISTENS", other.getsockname()[1])
        with service.start(page, StandIn, port=0) as served:
            status, said = api(served, "phone_setup", {})
            assert status == 400 and "in use" in said["error"], said
            assert not any(command[:2] == ["serve", "--bg"] for command in stood_in.commands)
            assert api(served, "state")[0] == 200


def test_a_design_opens_on_the_phone_until_its_removed(served):
    """A design's frame has no cookie to go by, so its address has a word of its own: see `ae.service.web`."""
    set_up(served)
    token = paired(served)
    address = served.server.access.addresses.of(("some", "set"))
    assert served.server.access.addresses.design(address) == ("some", "set")
    assert served.server.requests.addresses.design(address) is None  # the Mac's port has words of its own
    (one,) = mac(served, "phone")["phones"]
    mac(served, "phone_remove", {"id": one["id"]})
    assert served.server.access.addresses.design(address) is None


# Ticket 402: other apps under the same name get the phone's cookie for the paths they use, as cookies ignore ports. So
# it goes with ae's own requests only, and a phone paired before loses the one it had for all of /api/.

OTHERS = [f"https://{NAME}{path}" for path in ("/", "/api/", "/api/things", "/api/state", "/api/ae", "/api/ae-phone-2/x")]
OTHERS += [f"https://{NAME}:9000/api/things"]


class Browser:
    """The phone's cookies, kept and sent by the rules of a browser."""

    def __init__(self, server):
        self.server, self.jar = server, CookieJar()

    def keeps(self, set_cookies, url):
        class Answer:
            def info(self):
                headers = Message()
                for one in set_cookies:
                    headers["Set-Cookie"] = one
                return headers

        self.jar.extract_cookies(Answer(), Request(url))

    def paired_before(self, token):
        """The cookie as ae set it until now."""
        self.keeps([f"{BEFORE}={token}; Max-Age=34560000; Path=/api/; Secure; HttpOnly; SameSite=Strict"],
                   f"{ORIGIN}/api/state")

    def sends(self, url):
        request = Request(url)
        self.jar.add_cookie_header(request)
        return request.get_header("Cookie")

    def asks(self, path, body=None, **headers):
        """As a page's `fetch`, which goes where it's sent on to."""
        url = f"{ORIGIN}{path}"
        status, said, answer = from_phone(self.server, path, body, Cookie=self.sends(url), **headers)
        cookies = answer.headers.get_all("Set-Cookie") or []
        names = [one.split("=")[0] for one in cookies]
        assert len(names) == len(set(names)), cookies  # a server shouldn't set one name twice in an answer
        self.keeps(cookies, url)
        if status == 307:
            return self.asks(answer.headers["Location"], body, **headers)
        return status, said

    def kept(self):
        return sorted((one.path, one.value) for one in self.jar)


def only_ae_gets_it(browser):
    assert not [url for url in OTHERS if browser.sends(url)]


def removed(served):
    (one,) = mac(served, "phone")["phones"]
    mac(served, "phone_remove", {"id": one["id"]})


def test_the_phones_cookie_goes_with_aes_own_requests_and_no_others(served):
    set_up(served)
    browser = Browser(served.server)
    assert browser.asks(API + "pair", {"code": new_code(served)})[0] == 200
    ((path, token),) = browser.kept()
    assert path == API and browser.sends(f"{ORIGIN}{API}changes?after=1") == f"{PAIRED}={token}"
    only_ae_gets_it(browser)
    assert browser.asks(API + "state")[0] == 200 and browser.kept() == [(API, token)]
    only_ae_gets_it(browser)


def test_a_phone_paired_before_stays_signed_in_and_loses_the_old_cookie_when_it_opens_ae(served):
    set_up(served)
    token = paired(served)
    browser = Browser(served.server)
    browser.paired_before(token)
    assert browser.sends(f"https://{NAME}/api/things")  # as it was
    assert browser.asks(API + "state")[0] == 200  # the first thing the page asks
    assert browser.kept() == [(API, token)]
    only_ae_gets_it(browser)
    assert browser.asks(API + "now")[0] == 200


@pytest.mark.parametrize("why", ["removed", "unknown"])
def test_a_phone_that_isnt_signed_in_any_more_loses_the_old_cookie_when_it_opens_ae(served, why):
    set_up(served)
    token = paired(served) if why == "removed" else "A" * 43
    if why == "removed":
        removed(served)
    browser = Browser(served.server)
    browser.paired_before(token)
    assert browser.asks(API + "state")[0] == 401
    assert browser.kept() == []


def test_pairing_anew_drops_the_old_cookie_too(served):
    set_up(served)
    browser = Browser(served.server)
    browser.paired_before("A" * 43)
    assert browser.asks(API + "pair", {"code": new_code(served)})[0] == 200
    assert [path for path, _ in browser.kept()] == [API]
    assert browser.asks(API + "state")[0] == 200


def old_page_asks(chat, decision):
    """What a page that was open before the update still asks."""
    return (("/api/state", None), ("/api/changes?after=0", None),
            ("/api/say", {"conversation": chat, "text": "From before.", "once": "1"}),
            ("/api/answer", {"decision": decision, "choices": ["yes"]}))


def nothing_was_done(served, chat, decision):
    assert "From before." not in json.dumps(served.store.conversation(chat))
    assert served.store.decision(decision)["state"] == "open"


def test_a_page_left_open_over_the_update_does_nothing_and_is_told_to_open_ae_again(served):
    """It still asks under /api/, where the old cookie comes. That's where a paired phone gets the new one."""
    chat, decision = waiting(served)
    set_up(served)
    token = paired(served)
    for path, body in old_page_asks(chat, decision):
        browser = Browser(served.server)
        browser.paired_before(token)
        status, said = browser.asks(path, body)
        assert status == 404 and "Close this page" in said["error"] and set(said) == {"error"}, path
        assert browser.kept() == [(API, token)], path
        # A second such page, once the cookie has moved: it isn't told that the phone was removed.
        status, said = browser.asks(path, body)
        assert status == 404 and "Close this page" in said["error"], path
        assert browser.kept() == [(API, token)], path
    nothing_was_done(served, chat, decision)


def test_a_page_left_open_on_a_removed_phone_is_told_so_and_clears_what_it_shows(served):
    """A 401 is what makes that page forget what it has loaded and what was typed in it."""
    chat, decision = waiting(served)
    set_up(served)
    token = paired(served)
    removed(served)
    for path, body in old_page_asks(chat, decision):
        browser = Browser(served.server)
        browser.paired_before(token)
        status, said = browser.asks(path, body)
        assert status == 401 and set(said) == {"error"}, path
        assert browser.kept() == [], path
    nothing_was_done(served, chat, decision)


def test_a_pairing_screen_left_open_over_the_update_still_pairs(served):
    set_up(served)
    browser = Browser(served.server)
    assert browser.asks("/api/pair", {"code": new_code(served)})[0] == 200
    assert [path for path, _ in browser.kept()] == [API]


def test_only_aes_own_page_can_make_a_phone_drop_or_move_its_cookie(served):
    """A link from elsewhere carries no cookie, and the answer to it mustn't sign the phone out."""
    set_up(served)
    token = paired(served)
    for headers in ({"X_AE_Key": None}, {"Tailscale_Funnel_Request": "?1"}, {"Host": "evil.example:8437"}):
        for path in (API + "state", "/api" + "/state"):
            browser = Browser(served.server)
            browser.paired_before(token)
            assert browser.asks(path, **headers)[0] == 403, (path, headers)
            assert browser.kept() == [("/api/", token)], (path, headers)
