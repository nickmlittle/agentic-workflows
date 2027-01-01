"""Light or dark, as `mode.js` sets it before anything is drawn. It runs in Node."""

import json
import subprocess

import pytest
from test_page_rules import NODE, RULES

MODE = RULES.with_name("mode.js")
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")

WORLD = """
const hears = {}; let light = LIGHT, kept = KEPT; const root = {}, meta = {};
const at = (what) => ({ setAttribute(name, value) { what[name] = value; } });
globalThis.document = { documentElement: at(root), querySelector: (one) => (one === 'meta[name="color-scheme"]' ? at(meta) : null) };
globalThis.matchMedia = (what) => ({ get matches() { return what === '(prefers-color-scheme: light)' && light; }, addEventListener: (_, run) => { hears.computer = run; } });
globalThis.addEventListener = (name, run) => { hears[name] = run; };
const store = { getItem: (key) => (key === 'ae-mode' ? kept : null), setItem: (key, one) => { if (key === 'ae-mode') kept = one; } };
Object.defineProperty(globalThis, 'localStorage', { get() { if (SHUT) throw new Error('no'); return store; } });
const out = [], now = () => { if (root['data-mode'] !== meta.content) throw new Error('not the same'); return meta.content; };
"""


def mode(scenario="", kept=None, light=False, shut=False):
    code = WORLD.replace("LIGHT", json.dumps(light)).replace("KEPT", json.dumps(kept)).replace("SHUT", json.dumps(shut))
    code += f"await import({MODE.as_uri()!r}); out.push(now());\n{scenario}\nprocess.stdout.write(JSON.stringify(out));"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@needs_node
@pytest.mark.parametrize(("kept", "light", "shown"), [
    (None, True, "dark"), ("dark", True, "dark"), ("light", False, "light"), ("system", False, "dark"), ("system", True, "light"), ("purple", True, "dark"),
])
def test_it_opens_in_what_was_chosen_and_dark_until_then(kept, light, shown):
    assert mode(kept=kept, light=light) == [shown]


@needs_node
def test_a_choice_counts_at_once_and_follows_the_computer_and_the_other_windows():
    assert mode("""
        globalThis.mode.choose('light'); out.push(now(), kept);
        light = true; globalThis.mode.choose('system'); out.push(now(), kept);
        light = false; hears.computer(); out.push(now());
        kept = 'light'; hears.storage({ key: 'other' }); out.push(now()); hears.storage({ key: 'ae-mode' }); out.push(now());
        light = false; hears.computer(); out.push(now());
    """) == ["dark", "light", "light", "light", "system", "dark", "dark", "light", "light"]


@needs_node
def test_a_browser_that_keeps_nothing_still_shows_what_was_chosen():
    assert mode("globalThis.mode.choose('light'); out.push(now());", kept="light", shut=True) == ["dark", "light"]
