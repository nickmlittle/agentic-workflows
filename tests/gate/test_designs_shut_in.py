"""A design is code that an agent wrote, and it may not get out of its frame.

Here is what ae sends with one, whom it sends it to, and what the page takes from it. Whether a browser does as it's told
can't be tried here, as none starts in ae's sandbox: `scripts/try_page.py hostile` shows that in the owner's own, and
docs/designs-shut-in.md says what no browser can be made to stop.
"""

import http.client
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from designs_tools import a_design, a_set, played
from test_page_rules import NODE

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


def rules_of(headers):
    return dict((*one.strip().split(" ", 1), "")[:2] for one in headers["Content-Security-Policy"].split(";"))


def test_a_design_runs_its_own_scripts_and_reaches_nothing(served, shown):
    status, headers, body = ask(served, shown, Sec_Fetch_Dest="iframe")
    assert status == 200 and body.endswith(PAGE.encode())  # exactly as it is, after ae's own script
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


@pytest.mark.parametrize("what_for", [None, "document", "empty", "script", "embed", "object", "frame", "IFRAME", "iframe, document"])
def test_in_a_tab_or_anywhere_else_there_is_no_design_and_it_is_as_shut_in(served, shown, what_for):
    """In a tab of its own nothing could keep it from leading that tab away, with whatever was typed in it."""
    status, headers, body = ask(served, shown, **({"Sec_Fetch_Dest": what_for} if what_for else {}))
    assert (status, body) == (403, shut_in.NOT_HERE)
    assert headers["Content-Security-Policy"] == ask(served, shown, Sec_Fetch_Dest="iframe")[1]["Content-Security-Policy"]


def test_only_its_own_address_shows_it(served, shown):
    word = shown.removeprefix(shut_in.PLACE)
    assert len(word) >= 40  # nobody guesses that
    for path in ("/design/", "/design/x", shown[:-1], f"{shown}/", f"/design/../{word}", "/design/index.html"):
        assert ask(served, path, Sec_Fetch_Dest="iframe")[0] == 404, path
    assert ask(served, shown, Sec_Fetch_Dest="iframe", Host="ae.example.com")[0] in (400, 403, 421)
    assert ask(served, shown, "POST", Sec_Fetch_Dest="iframe")[0] != 200


def test_ae_s_key_is_in_nothing_that_a_design_gets(served, shown):
    key = key_of(served)
    _, headers, body = ask(served, f"{shown}?a=b", Sec_Fetch_Dest="iframe")
    assert key not in f"{shown}{headers}" and key.encode() not in body and shown.removeprefix(shut_in.PLACE) not in key


def test_a_design_that_has_no_key_gets_nothing_from_ae(served, shown):
    """As its requests would come, if a browser let them: from an origin that's nobody's."""
    for headers in ({}, {"Origin": "null"}, {"Origin": "null", "Referer": f"http://{urlsplit(served.url).netloc}{shown}"}):
        for path in ("/api/state", "/api/changes?after=0"):
            status, _, body = ask(served, path, **headers)
            assert status in (400, 403) and b"Shop" not in body
        assert ask(served, "/api/key", "POST", **{**headers, "Content-Type": "application/json"})[0] != 200


def test_the_page_itself_loads_no_design_in_any_other_way():
    """A frame that has `srcdoc` or `allow-same-origin` would be part of ae's page. And it's sent nothing, ever."""
    code = "\n".join(file.read_text(encoding="utf-8") for file in (SERVICE / "page").glob("*.js"))
    code = re.sub(r"^\s*//.*$|\s// .*$", "", code, flags=re.M)
    assert code.count("'iframe'") == 1 and "sandbox: 'allow-scripts', " in code
    assert not re.search(r"srcdoc|allow-same|allow-top|allow-popups|allow-forms|allow-downloads|allow-modals", code)
    assert re.findall(r"\S*postMessage\(", code) == ["pages.postMessage("]  # the key, among ae's own pages


# What the page takes from a design


@needs_node
def test_the_page_takes_two_words_and_only_from_the_frame_they_are_about():
    got = played("""
        await click('A. Way A', log); room = true; await click('Phone', el('tools')); await click('Side by side');
        const [a, b, c] = frames(), look = () => out.push([over().length, failures().length]);
        for (const one of [a, b, c]) one.onload();
        for (const data of [null, 'opened', 7, [], {}, { ae: 'key' }, { ae: ['failed'] }, { ae: 'FAILED' }, { ae: { toString: () => 'failed' } }, { opened: true }, { set: 's1', key: 'B', opened: false }]) await says_(b, data);
        look();
        await says_({ contentWindow: {} }, { ae: 'failed' });                                  // from another window
        await says_({ contentWindow: null }, { ae: 'failed' });
        await says_(b, { ae: 'failed' }, { origin: 'http://127.0.0.1:1' });                    // not from an origin that's nobody's
        look();
        await says_(c, { ae: 'failed', words: 'A is broken <b>x</b>\\u202e\\n\\n' + 'y'.repeat(9999), key: 'A', set: 's2', opened: true });
        await says_(a, { ae: 'opened', words: 'and B too' });
        look(); out.push(failures()[0], frames().length, stage().querySelectorAll('b').some((one) => one.textContent === 'x'), sent.length, el('about').textContent.includes('and B too'));
    """, [a_set()])
    assert got[0] == got[1] == [0, 0]
    assert got[2] == [1, 1]
    words = got[3].pop("words")
    assert got[3] == {"set": "s1", "key": "C", "opened": False}  # the one it came from, whatever it says
    assert words.startswith("A is broken <b>x</b> yyy") and len(words) == 300
    assert got[4:] == [2, False, 0, False]


@needs_node
def test_every_frame_is_shut_in_and_gets_its_address_and_nothing_else():
    talk, tried, sent, key = played("""
        const all = (where) => frames(where).map((one) => one.attrs);
        out.push(all(log)); await click('A. Way A', log); await word(frames()[0], 'opened'); out.push(all(), sent, 'the-key');
    """, [a_set()])
    for one in (*talk, *tried):
        assert one["sandbox"] == "allow-scripts" and one["referrerpolicy"] == "no-referrer"
        assert re.fullmatch(r"/design/s1-[ABC]-word", one["src"])
        assert set(one) <= {"sandbox", "referrerpolicy", "title", "src", "inert", "tabindex", "aria-hidden", "loading"}
    assert sent == []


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
    script = shut_in.page_of(b"").decode().removeprefix("<!doctype html><script>").removesuffix("</script>")
    assert "</script" not in script
    code = f"{WINDOW}\n(0, eval)({json.dumps(script)});\nconst out = [];\n{scenario}\nconsole.log(JSON.stringify(out));"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True, encoding="utf-8", timeout=30)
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
    assert in_a_design(f"{scenario} out.push(...posted);") == [[told, "http://127.0.0.1:9"]]  # to ae's page and no other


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
