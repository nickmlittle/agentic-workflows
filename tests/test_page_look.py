"""How ae looks: one terminal font and square frames everywhere, in dark and in light, and never the wrong one first.

`mode.js` and the page run in Node, as in `test_page_settings`. What a browser draws first can't be seen here: it was looked at by hand.
"""

import json
import re
import subprocess

import pytest
from designs_tools import played
from test_page_rules import NODE, RULES
from test_page_settings import LAPTOP, PAGE, SHOP

CSS = re.sub(r"/\*.*?\*/", "", RULES.with_name("look.css").read_text(encoding="utf-8"), flags=re.S)
NAMED = [dict(re.findall(r"--([\w-]+): (#[0-9a-f]{6});", block)) for block in re.findall(r":root[^{]*\{([^}]*)\}", CSS)[:2]]
DARK, LIGHT = NAMED[0], {**NAMED[0], **NAMED[1]}
MODE = RULES.with_name("mode.js")
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


def test_no_colour_stands_outside_the_two_lists_of_names():
    rest = re.sub(r":root[^{]*\{[^}]*\}", "", CSS, count=2)
    assert not re.findall(r"#[0-9a-fA-F]{3,8}(?=[\s;,)])(?![^{};]*\{)|\b(?:rgb|hsl|oklch|color)a?\(|\bwhite\b(?!-)", rest)
    assert set(re.findall(r"var\(--([\w-]+)", CSS)) <= set(re.findall(r"--([\w-]+):", CSS))


def test_light_has_a_colour_of_its_own_for_each_name_but_the_mat_around_a_design():
    assert set(DARK) - set(NAMED[1]) == {"mat", "on-mat", "behind"}  # a design keeps its own colours, so what's around it does too


def test_everything_is_in_the_terminals_font_and_square():
    """But the ring that turns, and the dot before each thing in the talk."""
    assert "system-ui" not in CSS and "sans-serif" not in CSS
    assert [line for line in CSS.splitlines() if "border-radius" in line and not line.startswith((".ring {", ".dot {"))] == []


def contrast(one, other):
    def light(colour):
        parts = [int(colour[at:at + 2], 16) / 255 for at in (1, 3, 5)]
        return sum(by * (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4) for by, part in zip((0.2126, 0.7152, 0.0722), parts, strict=True))
    dark, bright = sorted((light(one), light(other)))
    return (bright + 0.05) / (dark + 0.05)


TEXT = [
    *((text, behind) for text in ("bright", "ink", "step", "quiet", "needs-you", "bad") for behind in ("page", "own", "code", "hover")),
    ("ink", "fill"), ("on-needs-you", "needs-you"), ("on-needs-you", "needs-hover"), ("page", "ink"), ("must", "on-must"), ("should", "on-should"), ("must-dim", "page"),
    ("should-dim", "page"), ("on-minus", "minus"), ("minus-no", "minus"), ("on-plus", "plus"), ("plus-no", "plus"), ("on-mat", "mat"),
]


@pytest.mark.parametrize("colours", [DARK, LIGHT], ids=["dark", "light"])
def test_all_text_can_be_read_and_every_frame_that_means_something_seen(colours):
    assert {pair: round(contrast(*map(colours.get, pair)), 1) for pair in TEXT if contrast(*map(colours.get, pair)) < 4.5} == {}
    assert contrast(colours["edge"], colours["page"]) >= 3 and contrast(colours["mat-edge"], colours["page"]) >= 3


def test_the_mode_is_known_before_the_styles_and_before_anything_is_drawn():
    """6. The page never opens in the wrong one first: a plain script, which the browser waits for, above the styles."""
    head = RULES.with_name("index.html").read_text(encoding="utf-8").split("</head>")[0]
    assert head.index('<meta name="color-scheme"') < head.index('<script src="mode.js"></script>') < head.index('<link rel="stylesheet"')
    assert "import " not in MODE.read_text(encoding="utf-8") and "export " not in MODE.read_text(encoding="utf-8")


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


@needs_node
def test_light_dark_and_like_this_computer_are_in_settings_and_count_without_saving():
    """6. Light, dark and like this computer are in Settings, and count at once."""
    first, *after, saved, chosen = played(PAGE + """
        const chosen = () => ['dark', 'light', 'system'].filter((one) => at(`mode${one}`).attrs.checked !== undefined).join(), shows = () => document.documentElement.attrs['data-mode'];
        out.push([chosen(), shows(), view().textContent]);
        await takes('modelight'); out.push([chosen(), shows(), bar().textContent.includes('Nothing changed.'), el('prefs').textContent]);
        await takes('modesystem'); out.push([chosen(), shows(), view().textContent.includes("It's dark now, as this computer is")]);
        out.push(saves()); await takes('modelight'); await tab('AI tools'); await tab('General'); out.push(chosen());
    """, [], given=LAPTOP, its=SHOP)
    assert first[:2] == ["dark", "dark"] and "How ae looks" in first[2] and "like this computer" in first[2] and "Each browser keeps its own." in first[2]
    assert after == [["light", "light", True, "settings"], ["system", "dark", True]]
    assert saved == [] and chosen == "light"
