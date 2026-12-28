"""How a design is shut in. It's code that an agent wrote, so it's taken to be hostile.

The browser does it, by what's sent with a design: it runs its own scripts, in an origin that's nobody's, and gets no
network by these rules, no storage and no way to ae's page. `docs/designs-shut-in.md` says what each rule is for, and what
isn't held: WebRTC, in most browsers. There are two frames: ae's page shows a page of ae's own, and that one shows the
design. The one in the middle keeps the design from leading itself anywhere.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

PLACE = "/design/"  # and a word that nobody can guess, never the page's key
FRAME = "iframe"  # what a browser says it asks for a design for. It says something else for a tab
OURS = "same-origin"  # who it says asks for it. For a design, which has no origin, it says something else
NOT_HERE = b"<!doctype html><title>ae</title><p>A design only opens in ae's own page."
BOM = b"\xef\xbb\xbf"
KEEPS_OUT = (  # none of these asks for anything that a design can have anyway
    "attribution-reporting", "bluetooth", "browsing-topics", "camera", "clipboard-read", "clipboard-write",
    "display-capture", "focus-without-user-activation", "fullscreen", "geolocation", "hid", "idle-detection",
    "join-ad-interest-group", "local-fonts", "microphone", "midi", "payment", "publickey-credentials-create",
    "publickey-credentials-get", "run-ad-auction", "screen-wake-lock", "serial", "shared-storage", "storage-access",
    "usb", "web-share",
)


def policy(address: str) -> str:
    """For ae at this address. Never `allow-same-origin`: the design would be ae's page then."""
    return "; ".join((
        "default-src 'none'", "script-src 'unsafe-inline'", "style-src 'unsafe-inline'", "img-src data: blob:",
        "media-src data: blob:", "font-src data:", "connect-src 'none'", "frame-src 'none'", "worker-src 'none'",
        "object-src 'none'", "base-uri 'none'", "form-action 'none'", f"frame-ancestors {address}",
        "sandbox allow-scripts",  # so it's as shut in without the page's frame around it
        "webrtc 'block'",  # few browsers know this one, and in the others a design can get round the rest by it
    ))


def headers(address: str) -> dict[str, str]:
    return {
        "Cache-Control": "no-store",
        "Content-Security-Policy": policy(address),
        "Cross-Origin-Resource-Policy": "same-origin",
        "Permissions-Policy": ", ".join(f"{one}=()" for one in KEEPS_OUT),
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-DNS-Prefetch-Control": "off",
    }


def page_of(design: bytes) -> bytes:
    """What's sent: a page of ae's own, which has the design as text and shows it in a frame within. So the rules for
    where a design can lead its frame are this page's, and these let it go nowhere."""
    text = json.dumps(inside(design.removeprefix(BOM).decode("utf-8")), ensure_ascii=False).replace("<", "\\u003c")
    return "".join((
        '<!doctype html><html lang="en"><title>ae</title>',
        "<style>html, body, iframe { display: block; width: 100%; height: 100%; margin: 0; border: 0; overflow: hidden; }</style>",
        '<body><script type="application/json" id="design">', text, "</script><script>", _own("around_a_design.js"), "</script>",
    )).encode("utf-8")


def inside(design: str) -> str:
    """The design's own frame: ae's script, and then all of the design as it is. A page may have something before its
    `<!doctype>` only if there's one before that. ae's script begins the head, and a browser passes over a second
    `<head>` with all that's in the tag. So the design's own tag goes first."""
    no_names = '<meta http-equiv="x-dns-prefetch-control" content="off">'
    return f"<!doctype html>{_head_of(design)}{no_names}<script>{_own('in_a_design.js')}</script>{design}"


# What's in a tag after its name. A `>` in quotes doesn't end it. There's one way to read each, so a hostile one can't
# keep ae busy, and none is read for longer than this.
_REST = r"""(?=[\s/>])(?:[^>=]|=\s*(?:"[^"]*"|'[^']*'|(?=[^"'\s]))){0,20000}>"""
_BEFORE_HEAD = re.compile(rf"\s+|<!--(?:-?>|.*?--!?>)|<!(?!--)[^>]*>|<\?[^>]*>|<html{_REST}", re.I | re.S | re.A)
_HEAD = re.compile(rf"<head{_REST}", re.I | re.S | re.A)


def _head_of(design: str) -> str:
    """Its `<head>` tag as it's written, or nothing if it has none. After anything else the browser has begun a head by
    itself, and one that comes later doesn't count. Nothing that holds a design depends on this."""
    at = 0
    while found := _BEFORE_HEAD.match(design, at):
        at = found.end()
    found = _HEAD.match(design, at)
    return found[0] if found else ""


def _own(script: str) -> str:
    return Path(__file__).with_name(script).read_text(encoding="utf-8")
