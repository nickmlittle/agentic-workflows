"""The screens on the design system's layouts (ticket 416): what's opened beside a list and the way back from it, and
that their styles and the other screens' don't reach each other. What each screen does is asked in its own tests."""

import json
import re
import subprocess
from pathlib import Path

import pytest
from test_page_new import page
from test_page_rules import NODE, NODE_MAY_TAKE

UI = Path(__file__).resolve().parents[1] / "ui"
NEW = UI.parent / "src" / "ae" / "service" / "page" / "new"
BUILT = NEW / "built"

needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


def decided(id, what, **more):
    return {"id": id, "project": "p", "what": what, "why": f"Why {what}", "changed": "", "back": "Drop the ticket",
            "undo": True, "undoing": False, "chat": "", "stream": "", "ticket": "", **more}


# ae with two things decided without the owner, which it drops as they're looked over, and a clock to move on, as a
# second press only counts a moment after the first.
BEFORE = f"""
let left = {json.dumps([decided("d1", "One column"), decided("d2", "No banner")])};
const was = answers.now;
answers.now = () => ({{ ...was(), decided: left }});
answers.look_over = () => ({{}});
const plain = globalThis.fetch;
globalThis.fetch = async (path, given = {{}}) => {{
  if (path.startsWith('/api/look_over')) {{ const body = JSON.parse(given.body); left = left.filter((one) => one.id !== body.decided); rev += 1; }}
  return plain(path, given);
}};
const real = Date.now; let ahead = 0; Date.now = () => real() + ahead;
"""
# Presses by name, on whichever of these screens is up.
HELPERS = """
const screens = () => document.getElementById('screens');
const by = (f) => screens().querySelector(`[data-f="${f}"]`);
const hit = async (f) => { ahead += 5000; by(f).onclick({ preventDefault() {} }); await settle(); };
const shut = async () => { screens().querySelector('.pane .head .back').onclick({}); await settle(); };
const esc = async () => { for (const run of heard.keydown) run({ key: 'Escape', defaultPrevented: false }); await settle(); };
const beside = () => screens().querySelector('.pane')?.textContent || '';
"""


def shows(scenario, at, phone=False):
    return page(HELPERS + scenario, at=at, phone=phone, before=BEFORE)


@needs_node
@pytest.mark.parametrize("phone", [False, True])
def test_a_row_opens_beside_the_list_and_back_returns_to_it(phone):
    got = shows("""
        out.push(beside());
        await hit('decided:d2'); out.push(location.hash, beside().includes('Why No banner'), Boolean(by('decided:d1')));
        await shut(); out.push(location.hash, beside());
        await hit('decided:d1'); await esc(); out.push(location.hash);
    """, at="#decided", phone=phone)
    assert got == ["", "#decided/d2", True, True, "#decided", "", "#decided"]


@needs_node
def test_keeping_and_undoing_go_on_to_the_next_one():
    got = shows("""
        await hit('keep:d1'); out.push(location.hash, posted.filter(([name]) => name === 'look_over').map(([, body]) => body));
        await hit('undo:d2'); out.push(location.hash, posted.at(-1)[1], screens().textContent.includes('1 kept, 1 undone.'));
    """, at="#decided/d1")
    assert got == ["#decided/d2", [{"decided": "d1", "how": "kept"}], "#decided", {"decided": "d2", "how": "undone"}, True]


@needs_node
def test_with_ae_down_it_says_so_and_shows_things_as_they_last_were():
    got = shows("""
        await stops();
        const words = screens().textContent;
        out.push(words.includes("ae isn't running."), words.includes('One column'), 'disabled' in by('keep:d1').attrs);
    """, at="#decided/d1")
    assert got == [True, True, True]


@needs_node
@pytest.mark.skipif(not (UI / "node_modules").is_dir(), reason="needs `npm ci` in ui/")
def test_what_is_committed_is_what_the_source_builds(tmp_path):
    done = subprocess.run([NODE, "build.mjs", "--out", str(tmp_path)], cwd=UI, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0, done.stderr
    for name in ("screens.js", "screens.css"):
        assert (tmp_path / name).read_text("utf-8") == (BUILT / name).read_text("utf-8"), f"Run `npm run build` in ui/: {name}"


def test_what_is_built_loads_nothing_from_outside():
    """The two addresses are SVG's and MathML's names, and where React says an error is explained. None is asked for."""
    for file in BUILT.iterdir():
        found = re.findall(r"https?://[^\s\"'`)]+", file.read_text("utf-8"))
        assert all(one.startswith(("http://www.w3.org/", "https://react.dev/errors/")) for one in found), (file.name, found)


def top_rules(file):
    """What each rule at the top of a stylesheet starts with, the ones inside `@media` counted as at the top."""
    css = re.sub(r"/\*.*?\*/", "", file.read_text("utf-8"), flags=re.S)
    found, open_, start = [], [], 0
    for mark in re.finditer(r"[{};]", css):
        words = " ".join(css[start:mark.start()].split())
        start = mark.end()
        if mark[0] == "{":
            if all(one.startswith("@media") for one in open_):
                found.append(words)
            open_.append(words)
        elif mark[0] == "}":
            open_.pop()
    return [one for one in found if not one.startswith("@media")]


def test_the_two_sets_of_styles_dont_reach_each_other():
    """ae's own stop at these screens, and the design system's hold only inside them, but for its names for colours
    and sizes, which are ae's own too."""
    ours = top_rules(NEW / "look.css")
    assert ours[0] == "@scope (:root) to (.ds)" and all(one.startswith("@keyframes") for one in ours[1:])
    for one in top_rules(BUILT / "screens.css"):
        if not one.startswith((":root", "@keyframes ds-", ":where(.ds)", "#side")):
            assert all(re.match(r"\.ds\b|body\.selecting", part.strip()) for part in one.split(",")), one
