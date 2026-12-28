"""How a design is shut in. It's code that an agent wrote, so it's taken to be hostile.

The browser does it, by what's sent with a design: it runs its own scripts, in an origin that's nobody's, and gets no
network, no storage and no way to ae's page. `docs/designs-shut-in.md` says what each rule is for, and what a browser
can't be made to stop. The page adds to that: its own policy lets a frame go to a design's address and nowhere else.
"""

from __future__ import annotations

from pathlib import Path

PLACE = "/design/"  # and a word that nobody can guess, never the page's key
FRAME = "iframe"  # what a browser says it asks for a design for. It says something else for a tab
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
        "webrtc 'block'",  # not every browser knows this one: see `in_a_design.js`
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
    """What's sent: ae's own script, and then the design as it is. A page may have something before its `<!doctype>`
    only if there's one before that."""
    first = Path(__file__).with_name("in_a_design.js").read_bytes()
    return b"<!doctype html><script>" + first + b"</script>" + design.removeprefix(BOM)
