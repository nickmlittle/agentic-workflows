"""A design is code that an agent wrote, and it may not get out of its frame.

Here is what ae sends with one, whom it sends it to, and what the page takes from it. Whether a browser does as it's told
can't be tried here, as none starts in ae's sandbox: `scripts/try_page.py hostile` shows that in the owner's own, and
docs/designs-shut-in.md says what isn't held, and what was seen there.
"""

import http.client
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import pytest
from designs_tools import a_design
from test_page_approve import SET, run
from test_page_approve import a_design as a_work_with_a_design
from test_page_rules import NODE, NODE_MAY_TAKE

import ae.service
from ae import service
from ae.service import designs, shut_in

SERVICE = Path(ae.service.__file__).parent
PAGE = "<!doctype html><title>One</title><h1>Way A</h1>"
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


@pytest.fixture
def served(home):
    with service.start(SERVICE / "page", service.Runner, port=0) as served:
        yield served


@pytest.fixture
def shown(served, repo, git):
    """A design that the page can show, and its address."""
    (repo / "a.html").write_text(PAGE, encoding="utf-8")
    git("add", ".", cwd=repo)
    git("commit", "-qm", "A design", cwd=repo)
    chat = served.store.make_project("Shop", [str(repo)])["conversation"]["id"]
    kept = designs.take(served.store, chat, name="The list", version=1, folder=repo, commit=git("rev-parse", "HEAD", cwd=repo), designs=[a_design()])
    status, _, body = ask(served, f"/api/design?set={kept['id']}&key=A", X_AE_Key=key_of(served))
    told = json.loads(body)
    assert (status, told["problem"]) == (200, "")
    return told["address"]


def key_of(served):
    return served.url.split("#key=")[1]


def ask(served, path, method="GET", **headers):
    link = http.client.HTTPConnection(urlsplit(served.url).netloc, timeout=10)
    link.request(method, path, headers={name.replace("_", "-"): value for name, value in headers.items()})
    answer = link.getresponse()
    body = answer.read()
    link.close()
    return answer.status, dict(answer.getheaders()), body


FRAMED = {"Sec_Fetch_Dest": "iframe", "Sec_Fetch_Site": "same-origin"}  # as a browser asks when ae's own page shows one


def design_in(body):
    """What ae's own page around a design puts in the frame within."""
    page = body.decode()
    assert page.count("<script") == page.count("</script>") == 2  # ae's own, whatever the design has
    return json.loads(re.search(r'<script type="application/json" id="design">(.*?)</script>', page, re.S)[1])


def rules_of(headers):
    return dict((*one.strip().split(" ", 1), "")[:2] for one in headers["Content-Security-Policy"].split(";"))


def test_a_design_runs_its_own_scripts_and_reaches_nothing(served, shown):
    status, headers, body = ask(served, shown, **FRAMED)
    assert status == 200 and design_in(body).endswith(f"</script>{PAGE}")  # exactly as it is, after ae's own script
    rules = rules_of(headers)
    assert rules.pop("script-src") == rules.pop("style-src") == "'unsafe-inline'"
    assert rules.pop("img-src") == rules.pop("media-src") == "data: blob:"  # what's in its own file
    assert rules.pop("font-src") == "data:"
    assert rules.pop("sandbox") == "allow-scripts"  # an origin that's nobody's, and no windows, downloads, forms or leading the page away
    assert rules.pop("frame-ancestors") == f"http://{urlsplit(served.url).netloc}"
    assert rules.pop("webrtc") == "'block'"
    assert set(rules) == {f"{one}-src" for one in ("default", "connect", "frame", "worker", "object")} | {"base-uri", "form-action"}
    assert set(rules.values()) == {"'none'"}
    assert headers["Referrer-Policy"] == "no-referrer" and headers["Cache-Control"] == "no-store"
    assert headers["X-Content-Type-Options"] == "nosniff" and headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert "camera=()" in headers["Permissions-Policy"] and "clipboard-read=()" in headers["Permissions-Policy"]


def test_one_from_before_is_as_shut_in_and_only_what_ae_lists_can_be_opened(served, repo, git):
    """It's only in the project's git. The page can't name a file or a commit of its own."""
    for path in ("docs/drawings/12-refund/v1.html", "docs/drawings/12-refund/notes.html", "secret/v1.html"):
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(PAGE, encoding="utf-8")
    git("add", ".", cwd=repo)
    git("commit", "-qm", "Drawings", cwd=repo)
    project = served.store.make_project("Shop", [str(repo)])["project"]["id"]

    def asks(what, **given):
        return json.loads(ask(served, f"/api/{what}?{urlencode({'project': project, **given})}", X_AE_Key=key_of(served))[2])

    one, = asks("prototypes")["prototypes"]
    its = asks("prototype", place=one["sets"][0]["designs"][0]["place"])
    status, headers, body = ask(served, its["address"], **FRAMED)
    assert (its["problem"], status) == ("", 200) and design_in(body).endswith(f"</script>{PAGE}")
    assert headers["Content-Security-Policy"] == shut_in.policy(served.url.split("/#")[0])
    assert ask(served, its["address"])[0] == 403  # in a tab of its own
    for place in ("secret/v1.html", "docs/drawings/12-refund/v1.html", "docs/drawings/12-refund/notes.html", one["sets"][0]["designs"][0]["sha"], "HEAD"):
        told = asks("prototype", place=place)
        assert told["address"] == "" and "isn't in the list" in told["problem"]


@pytest.mark.parametrize("what_for", [None, "document", "empty", "script", "embed", "object", "frame", "IFRAME", "iframe, document"])
def test_in_a_tab_or_anywhere_else_there_is_no_design_and_it_is_as_shut_in(served, shown, what_for):
    """In a tab of its own nothing could keep it from leading that tab away, with whatever was typed in it."""
    status, headers, body = ask(served, shown, Sec_Fetch_Site="same-origin", **({"Sec_Fetch_Dest": what_for} if what_for else {}))
    assert (status, body) == (403, shut_in.NOT_HERE)
    assert headers["Content-Security-Policy"] == ask(served, shown, **FRAMED)[1]["Content-Security-Policy"]


@pytest.mark.parametrize("path, headers, status", [
    ("?out", FRAMED, 404), ("?", FRAMED, 404), ("?a=b&c", FRAMED, 404), ("%3Fout", FRAMED, 404), ("/out", FRAMED, 404),
    *(("", {**FRAMED, "Sec_Fetch_Site": site}, 403) for site in ("cross-site", "same-site", "none", "same-origin, cross-site")),
    ("", {"Sec_Fetch_Dest": "iframe"}, 403),
])
def test_where_a_design_leads_itself_is_refused_before_anything_is_looked_up(served, shown, monkeypatch, path, headers, status):
    """A browser stops it before it asks: `frame-src` of the page around it. This is for one that doesn't."""
    monkeypatch.setattr(designs, "read", lambda *_: pytest.fail("it was looked up"))
    got, _, body = ask(served, f"{shown}{path}", **headers)
    assert got == status and b"Way A" not in body


def test_a_design_cannot_end_the_page_around_it():
    for nasty in ("</script><script>out()</script>", "<!--<script>", "\u2028</SCRIPT >\\u003c\"'", "<h1>\r\n caf\u00e9 </h1>"):
        assert design_in(shut_in.page_of(shut_in.BOM + nasty.encode())).endswith(f"</script>{nasty}")


class Heads(HTMLParser):
    """The first `<head>` that's written there, which is the one that a browser goes by."""

    first = None

    def handle_starttag(self, tag, attrs):
        if tag == "head" and self.first is None:
            self.first = attrs


@pytest.mark.parametrize("before, tag, attrs", [
    ("<!doctype html>\n<html lang=en>\n", '<head id="top" data-list="a > b" hidden>', [("id", "top"), ("data-list", "a > b"), ("hidden", None)]),
    ("<!-- <head id=no> --><!DOCTYPE html><!--><HTML data-a='<head>'>", "<HEAD\n class=x\n>", [("class", "x")]),
    ("", "<head data-a = 'it''s'>", None),
    ("<!doctype html>", "<head>", []),
])
def test_a_design_keeps_what_its_head_tag_says(before, tag, attrs):
    """ae's script begins the head, and a browser passes over a second one. So the design's own comes first."""
    page = shut_in.inside(f"{before}{tag}<title>One</title>")
    assert page.startswith(f"<!doctype html>{tag}<meta ") and page.endswith(f"</script>{before}{tag}<title>One</title>")
    if attrs is not None:
        heads = Heads()
        heads.feed(page)
        assert heads.first == attrs


@pytest.mark.parametrize("design", [
    "<h1>Hi</h1><head id=late>", "Hi<head id=late>", "<header id=no>", "<title>a</title><head id=late>", '<head id="never ended>', "<!-- <head id=no>", "",
    "<!--" * 20_000, "<!-->" * 20_000 + "<x>", "<head" + ' a="b"' * 200_000, "<head" + " =" * 200_000, "<html " * 20_000, "\n" * 200_000,
])
def test_without_a_head_tag_that_counts_none_is_made_up_and_a_hostile_one_takes_no_time(design):
    assert shut_in.inside(design).startswith("<!doctype html><meta ")


def test_only_its_own_address_shows_it(served, shown):
    word = shown.removeprefix(shut_in.PLACE)
    assert len(word) >= 40  # nobody guesses that
    for path in ("/design/", "/design/x", shown[:-1], f"{shown}/", f"/design/../{word}", "/design/index.html"):
        assert ask(served, path, **FRAMED)[0] == 404, path
    assert ask(served, shown, Host="ae.example.com", **FRAMED)[0] in (400, 403, 421)
    assert ask(served, shown, "POST", **FRAMED)[0] != 200


def test_ae_s_key_is_in_nothing_that_a_design_gets(served, shown):
    key = key_of(served)
    status, headers, body = ask(served, shown, **FRAMED)
    assert status == 200 and key not in f"{shown}{headers}" and key.encode() not in body and shown.removeprefix(shut_in.PLACE) not in key


def test_a_design_that_has_no_key_gets_nothing_from_ae(served, shown):
    """As its requests would come, if a browser let them: from an origin that's nobody's."""
    for headers in ({}, {"Origin": "null"}, {"Origin": "null", "Referer": f"http://{urlsplit(served.url).netloc}{shown}"}):
        for path in ("/api/state", "/api/changes?after=0"):
            status, _, body = ask(served, path, **headers)
            assert status in (400, 403) and b"Shop" not in body
        assert ask(served, "/api/key", "POST", **{**headers, "Content-Type": "application/json"})[0] != 200


def test_the_page_itself_loads_no_design_in_any_other_way():
    """A frame that has `srcdoc` or `allow-same-origin` would be part of ae's page. And it's sent nothing, ever."""
    code = "\n".join(file.read_text(encoding="utf-8") for file in (SERVICE / "page").rglob("*.js"))
    code = re.sub(r"^\s*//.*$|\s// .*$", "", code, flags=re.M)
    assert code.count("'iframe'") == 1 and "sandbox: 'allow-scripts', " in code
    assert not re.search(r"srcdoc|allow-same|allow-top|allow-popups|allow-forms|allow-downloads|allow-modals", code)
    assert re.findall(r"\S*postMessage\(", code) == ["pages.postMessage("]  # the key, among ae's own pages


# What the page takes from a design

# The work with a design is opened, and the design is tried. Its frame has a window, and what's sent to that is noted.
TRIED = """
const sent_to_it = [], before = framed();
await opening('work'); const not_yet = framed(); await tap('work:try');
const frame = framed(); frame.contentWindow = { postMessage: (...what) => sent_to_it.push(what) };
const tells = async (data, more = {}) => { for (const run of heard.message) run({ source: frame.contentWindow, origin: 'null', data, ...more }); await settle(); };
const view = () => document.getElementById('tryview'), dead = () => view().querySelectorAll('.shutdown').filter((one) => !one.hidden).length;
"""


@needs_node
def test_the_page_takes_two_words_and_only_from_the_frame_they_are_about():
    quiet, words, told, after = run(TRIED + """
        frame.onload();
        for (const data of [null, 'opened', 7, [], {}, { ae: 'key' }, { ae: ['failed'] }, { ae: 'FAILED' }, { ae: { toString: () => 'failed' } }, { opened: true }, { set: 's1', key: 'B', opened: false }]) await tells(data);
        await tells({ ae: 'failed' }, { source: {} });                                  // from another window
        await tells({ ae: 'failed' }, { source: null });
        await tells({ ae: 'failed' }, { origin: 'http://127.0.0.1:1' });                // not from an origin that's nobody's
        out.push([dead(), sent('design_opened')]);
        await tells({ ae: 'failed', words: 'A is broken <b>x</b>\\u202e\\n\\n' + 'y'.repeat(9999), key: 'B', set: 's2', opened: true });
        await tells({ ae: 'opened', words: 'and then it did' });
        const [one] = sent('design_opened'); out.push(one.words, sent('design_opened').map(({ set, key, opened }) => [set, key, opened]),
            [dead(), view().querySelectorAll('b').length, view().textContent.includes('and then it did'), framed()]);
    """, [a_work_with_a_design()], sets=[SET])
    assert quiet == [0, []]
    assert words.startswith("A is broken <b>x</b> yyy") and len(words) == 300
    assert told == [["s1", "A", False]]  # the one it came from, whatever it says
    assert after == [1, 0, False, None]


@needs_node
def test_every_frame_is_shut_in_and_gets_its_address_and_nothing_else():
    """At once and in every browser. Whether that one stops WebRTC isn't asked: docs/designs-shut-in.md says so.
    There's none before the owner asks to try one, so no design can take what's typed elsewhere."""
    first, attrs, got = run(TRIED + """
        frame.onload(); await tells({ ae: 'opened' });
        out.push([before, not_yet], frame.attrs, sent_to_it);
    """, [a_work_with_a_design()], sets=[SET])
    assert first == [None, None] and got == []
    assert attrs["sandbox"] == "allow-scripts" and attrs["referrerpolicy"] == "no-referrer"
    assert re.fullmatch(r"/design/A-word", attrs["src"])
    assert set(attrs) <= {"sandbox", "referrerpolicy", "title", "src"}


# ae's own page around a design

AROUND = r"""
const told = [], heard = {}, put = [], later = [];
globalThis.setTimeout = (run) => { later.push(run); };
globalThis.window = { parent: { postMessage: (...what) => told.push(what) }, location: { origin: 'http://127.0.0.1:9' }, addEventListener: (name, run) => { heard[name] = run; } };
const inner = { attrs: {}, contentWindow: {}, setAttribute(name, value) { this.attrs[name] = value; }, addEventListener(name, run) { this[name] = run; }, set srcdoc(text) { put.push(text); }, remove() { this.gone = true; } };
globalThis.document = { getElementById: () => ({ textContent: '"<h1>Hi"' }), createElement: () => inner, body: { append() {} } };
"""


def around(scenario):
    script = shut_in.page_of(b"").decode().rsplit("<script>", 1)[1].removesuffix("</script>")
    code = f"{AROUND}\n(0, eval)({json.dumps(script)});\nconst out = [];\n{scenario}\nconsole.log(JSON.stringify(out));"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True, encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@needs_node
def test_the_page_around_it_passes_on_two_words_once_and_says_when_it_left():
    ours = "http://127.0.0.1:9"
    attrs, put, told, gone = around("""
        for (const data of [null, 'opened', { ae: 'left' }, { ae: 'stopped' }, { ae: 'key' }, { ae: ['opened'] }]) heard.message({ source: inner.contentWindow, data });
        for (const source of [null, {}, window.parent]) heard.message({ source, data: { ae: 'failed' } });
        inner.load();
        for (const ae of ['opened', 'failed']) heard.message({ source: inner.contentWindow, data: { ae, words: 'x'.repeat(999), more: 1 } });
        inner.load(); const gone = inner.gone; for (const run of later) run(); out.push(inner.attrs, put, told, gone);
    """)
    assert attrs["sandbox"] == "allow-scripts" and put == ["<h1>Hi"] and gone
    assert told == [[{"ae": "opened", "words": "x" * 300}, ours], [{"ae": "left", "words": ""}, ours]]


@needs_node
@pytest.mark.parametrize("order", ["stop('frame-src'); inner.load();", "inner.load(); stop('frame-src');"])
def test_it_says_that_a_design_was_stopped_only_if_the_browser_does(order):
    stop = "const stop = (effectiveDirective) => heard.securitypolicyviolation({ effectiveDirective });"
    end = "for (const run of later) run(); out.push(told.map(([one]) => one.ae), Boolean(inner.gone));"
    assert around(f"{stop} inner.load(); {order} {end}") == [["stopped"], True]
    assert around(f"{stop} inner.load(); stop('img-src'); {end}") == [[], False]


# What ae puts before a design

WINDOW = r"""
const heard = {}, posted = [], timers = [], watched = [];
const page = { postMessage: (...what) => posted.push(what) };
let body = { innerText: '', querySelector: () => null, querySelectorAll: () => [] }, removed = 0;
Object.assign(globalThis, {
  document: { currentScript: { remove() { removed++; } }, get body() { return body; } }, location: { origin: 'http://127.0.0.1:9' }, innerWidth: 400,
  addEventListener: (name, run) => { heard[name] = run; }, setTimeout: (run) => { timers.push(run); }, RTCPeerConnection: class {}, webkitRTCPeerConnection: class {},
  History: class { back() { return 'back'; } forward() { return 'forward'; } go() { return 'go'; } }, Element: class { attachShadow() { return { its: 'root' }; } },
  MutationObserver: class { constructor(run) { this.run = run; } observe(where) { watched.push({ where, run: this.run }); } },
});
globalThis.window = globalThis; globalThis.parent = page;
"""


def in_a_design(scenario):
    script = shut_in.inside("").split("<script>", 1)[1].removesuffix("</script>")
    assert "</script" not in script
    code = f"{WINDOW}\n(0, eval)({json.dumps(script)});\nconst out = [];\n{scenario}\nconsole.log(JSON.stringify(out));"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True, encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@needs_node
@pytest.mark.parametrize("scenario, told", [
    ("body.innerText = 'Hi'; heard.load(); timers[0](); heard.error({ message: 'Uncaught Late' });", {"ae": "opened", "words": ""}),
    ("heard.load(); timers[0]();", {"ae": "failed", "words": "Its page is empty."}),
    ("heard.error({ message: 'ResizeObserver loop limit exceeded' }); heard.error({ message: 'Uncaught TypeError: no' }); heard.load(); timers[0]();",
     {"ae": "failed", "words": "TypeError: no"}),
])
def test_a_design_says_once_whether_it_opened(scenario, told):
    assert in_a_design(f"{scenario} out.push(...posted);") == [[told, "*"]]  # to ae's page around it, which has no origin to name


@needs_node
def test_a_link_to_a_place_in_the_design_does_not_lead_it_away():
    got = in_a_design("""
        const press = (href, more) => { let stopped = false; heard.click({ composedPath: () => [{ localName: 'b' }, { localName: 'a', getAttribute: () => href }], preventDefault() { stopped = true; }, ...more }); out.push([stopped, location.hash ?? null]); };
        press('/away'); press(null); press('#mine', { defaultPrevented: true }); press('#there');
    """)
    assert got == [[False, None], [False, None], [False, None], [True, "#there"]]


@needs_node
def test_what_a_policy_does_not_stop_everywhere_is_taken_away():
    got = in_a_design("""
        out.push([typeof RTCPeerConnection, typeof webkitRTCPeerConnection, new History().back() ?? null, new History().go(-1) ?? null, removed]);
        let gone = 0; new Element().attachShadow({});
        for (const { where } of watched) where.querySelectorAll = () => [{ remove() { gone++; } }];
        for (const { run } of watched) run();
        out.push(watched.length, gone);
    """)
    assert got == [["undefined", "undefined", None, None, 1], 2, 2]
