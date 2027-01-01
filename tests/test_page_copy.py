"""The Copy button on blocks in the lead's messages.

The real page runs in Node, with stand-ins for the document, the service, the clipboard and the clock. So this shows
what's drawn and what happens on a press, and not how it looks: for that, open it with `scripts/try_page.py`.
"""

import json
import subprocess

import pytest
from test_page_rules import NODE, NODE_MAY_TAKE, RULES, entry, js

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

PROMPT = """\
Plan the garden.

  1. **Measure** the beds
     - in metres, `not` feet

# Then
```sh
\tmake beds   # two spaces after this:\x20\x20
```


- End with a list, and <b>no HTML</b>"""


# How a message is taken apart


def blocks(text, live=False):
    return [(one["block"], one["closed"]) for one in js("r.prose(t, live)", t=text, live=live) if "block" in one]


def test_a_command_and_a_prompt_are_each_one_block_exactly_as_written():
    text = f"**Run this:**\n```sh\nnpm test -- --watch\n```\nThen paste this.\n\n````text\n{PROMPT}\n````\n\n- one\n- two"
    assert js("r.prose(t)", t=text) == [
        {"words": [{"bold": "Run this:"}]},
        {"block": "npm test -- --watch", "closed": True},
        {"words": [{"text": "Then paste this."}]},
        {"block": PROMPT, "closed": True},
        {"list": [[{"text": "one"}], [{"text": "two"}]]},
    ]


@pytest.mark.parametrize("text, found", [
    ("```\n\n  a\n\n\n```", "\n  a\n\n"),  # blank lines at both ends are the text's own
    ("~~~\n```\na\n```\n~~~", "```\na\n```"),
    ("```\n~~~\na\n```", "~~~\na"),
    ("````\n```\na\n````", "```\na"),
    ("```\na\n`````", "a"),  # a longer fence closes it too
    ("```\na\n``` b\n```", "a\n``` b"),  # words after a fence: it isn't the end
    ("```\n        ```\n```", "        ```"),  # nor is one that's far in
    ("1. Do this:\n   ```sh\n   if a\n     b\n\n  c\n   ```\n2. More", "   if a\n     b\n\n  c"),  # in a list
    ("- ```\n  a\n    b\n  ```", "  a\n    b"),
    ("  ```\n  a\n    b\n  ```", "  a\n    b"),  # an indented fence takes nothing from the text
    ("```\r\na\r\n\r\n  b\r\n```\r\n", "a\r\n\r\n  b"),  # the line break before the end isn't the text's own
    ("```\r\na\r\n\r\n```", "a\r\n"),
    ("```\n```", ""),
])
def test_where_a_block_begins_and_ends(text, found):
    assert blocks(text) == [(found, True)]


@pytest.mark.parametrize("text", ["Use ```a``` here", "``\na\n``", "```a``` is short", "See `npm test`"])
def test_code_within_a_sentence_is_no_block(text):
    assert blocks(text) == []


def test_a_block_that_is_not_closed_yet():
    assert blocks("```sh\nnpm te") == [("npm te", False)]
    assert blocks("```sh\nnpm te", live=True) == [("npm te", False)]
    assert blocks("````\n```\na\n```\n", live=True) == [("```\na\n```\n", False)]


def test_a_fence_that_can_still_grow_closes_nothing():
    """It may become the beginning of a block within."""
    assert blocks("```\na\n```", live=True) == blocks("```\na\n``", live=True) == [("a", False)]
    assert blocks("```\na\n```\n", live=True) == blocks("```\na\n```") == [("a", True)]
    assert blocks("```\na\n```sh", live=True) == [("a\n```sh", False)]


@pytest.mark.parametrize("line, shows", [
    ("```", False), ("````", False), ("```` ", False), ("   ```", False),
    ("``` ", True), ("```\r", True), ("```sh", True), ("    ````", True), ("~~~", True),
])
def test_a_last_line_is_left_out_only_while_it_can_become_the_end(line, shows):
    assert blocks(f"````\na\n{line}", live=True) == [(f"a\n{line}" if shows else "a", False)]


def test_every_way_of_coming_in_gives_the_same_blocks_once_closed():
    text = f"Hi\n\n````text\n{PROMPT}\n````\nand\n```\nls\n```\n"
    whole = [PROMPT, "ls"]
    for end, found in enumerate(js("[...t].map((_, i) => r.prose(t.slice(0, i + 1), true))", t=text)):
        closed = [one["block"] for one in found if one.get("closed")]
        assert closed == whole[:len(closed)], text[:end + 1]
    assert closed == whole


# The page itself

from stand_in import BROWSER


def page(scenario, setup="", **given):
    """What `out` has after the page was opened and `scenario` was played. `setup` runs before it's opened."""
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in given.items())
    code = f"{BROWSER}{names}{setup}const out = [];\nawait import({RULES.with_name('mode.js').as_uri()!r}); await import({RULES.with_name('page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def said(text, live=False, place=1):
    return entry(place, by="lead", text=text, state="going" if live else "done")


TWO = f"Run `this`:\n```sh\nnpm test\n```\nAnd paste:\n````\n{PROMPT}\n````"
COULDNT = "Couldn't copy. Select the text to copy it yourself."


# Every line in the log is 20 pixels high, and the window shows ten of them
LAYOUT = r"""
const scroll = document.getElementById('scroll'), high = (el) => (el.hidden ? 0 : el.childNodes ? el.childNodes.reduce((sum, one) => sum + high(one), 0) : el.textContent.split('\n').length * 20);
const above = (el) => { let sum = 0; for (; el !== log; el = el.parent) for (const one of el.parent.childNodes) { if (one === el) break; sum += high(one); } return sum; };
const whole = () => high(log);
let top = 0;
Object.defineProperties(scroll, {
  clientHeight: { value: 200 }, scrollHeight: { get: whole },
  scrollTop: { get: () => top, set: (to) => { top = Math.max(0, Math.min(to, whole() - 200)); } },
});
El.prototype.getBoundingClientRect = function () { if (this === scroll) return { top: 50, bottom: 250 }; if (!log.contains(this)) return { top: 0, bottom: 0 }; const at = 50 + above(this) - top; return { top: at, bottom: at + 20 }; };
const inView = (el) => { const at = el.getBoundingClientRect(); return at.top >= 50 && at.bottom <= 250; };
const atEnd = () => top === whole() - 200;
const look = () => out.push([copies()[0].textContent, document.activeElement === copies()[0], inView(copies()[0]), atEnd()]);
const lines = (n) => '\n```\n' + 'more\n'.repeat(n);
scroll.scrollTop = 9999;
"""
LONG = "```\n" + "before\n" * 30 + "```\n"
