"""The screens on the design system's layouts (tickets 416 and 419): what's opened beside a list and the way back from it, and
that their styles and the other screens' don't reach each other. What each screen does is asked in its own tests."""

import json
import re
import subprocess
from pathlib import Path

import pytest
from test_page_live import page as planned
from test_page_new import page
from test_page_new_health import shows as health
from test_page_new_settings import shows as settings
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
    """ae's own stop at these screens, but for a card that one of them draws as the other screens do (`.ae-look`), and the
    design system's hold only inside them, but for its names for colours and sizes, which are ae's own too."""
    ours = top_rules(NEW / "look.css")
    assert ours[0] == "@scope (:root, .ae-look) to (.ds)" and all(one.startswith("@keyframes") for one in ours[1:])
    for one in top_rules(BUILT / "screens.css"):
        if not one.startswith((":root", "@keyframes ds-", ":where(.ds)", "#side")):
            assert all(re.match(r"\.ds\b|body\.selecting", part.strip()) for part in one.split(",")), one


@needs_node
def test_taking_back_the_one_before_leaves_it_open():
    got = shows("""
        answers.look_over = () => ({});
        const now_ = answers.now; let back = null;
        answers.now = () => { if (back) left = [back, ...left]; back = null; return now_(); };
        const first = left[0];
        await hit('keep:d1'); const sends = globalThis.fetch;
        globalThis.fetch = async (path, given = {}) => { if (path.startsWith('/api/look_over') && JSON.parse(given.body).how === 'again') { back = first; rev += 1; return plain(path, given); } return sends(path, given); };
        await hit('oneBack'); out.push(location.hash, beside().includes('Why One column'));
    """, at="#decided/d1")
    assert got == ["#decided/d1", True]


@needs_node
def test_a_move_that_is_answered_late_leaves_what_was_opened_meanwhile():
    (got,) = planned("""
        const sends = globalThis.fetch; let answer;
        globalThis.fetch = async (path, given = {}) => { if (given.body) await new Promise((then) => { answer = then; }); return sends(path, given); };
        await tap('t:4'); await tap('add:4:b1'); await tap('t:2'); await tap('editw:2'); type('edit:text', 'Half said');
        answer(); await settle();
        out.push([location.hash, byF('edit:text').value]);
    """)
    assert got == ["#plan/p/2", "Half said"]


@needs_node
def test_a_drop_on_a_rows_grip_goes_before_that_row():
    (got,) = planned("""
        const grip = (id) => main().querySelector(`[data-row="${id}"]`).querySelector('.grip');
        const held = {}, dataTransfer = { setData: (kind, words) => { held[kind] = words; }, getData: (kind) => held[kind] };
        grip('3').happen('dragstart', { dataTransfer });
        grip('3').happen('drop', { dataTransfer }); await settle();
        const itself = posted.length;
        grip('1').happen('drop', { dataTransfer }); await settle();
        out.push([grip('3').getAttribute('draggable'), itself, posted.map(([, { tickets, before }]) => [tickets, before])]);
    """)
    assert got == ["true", 0, [[["3"], "1"]]]


@needs_node
def test_a_held_enter_doesnt_send_again_what_didnt_get_through():
    (got,) = page("""
        lost = 1; write('Fix the till');
        const box = () => parts().box, enter = async (repeat) => { box().happen('keydown', { key: 'Enter', repeat }); await settle(); };
        parts().form.requestSubmit = () => parts().form.onsubmit();
        await enter(false); await enter(true);
        out.push(tries().length);
    """)
    assert got == 1


@needs_node
def test_shutting_the_worktrees_takes_back_the_first_yes_and_they_are_asked_once():
    got = health("""
        await tap(main(), 'Clear the 1 ticked'); main().querySelector('.pane .head .back').onclick({}); await settle();
        await goes('#health/p'); await tap(main(), 'Worktrees'); out.push(main().querySelector('.confirm'));
        await goes('#health/q'); treelooks.length = 0;
        // As in a browser: drawn at the press, and told of the new address before ae has answered.
        main().querySelector('[data-f="health:p:trees"]').onclick({});
        await Promise.resolve();
        for (const run of heard.hashchange) run({ oldURL: 'http://ae/new/index.html#health/q' });
        await settle(); out.push(treelooks);
    """, at="#health/p/trees")
    assert got == [None, ["p"]]


# A laptop's width, which the stand-ins don't have, and what the layout calls the size it draws.
WIDE = "Object.defineProperty(El.prototype, 'clientWidth', { get: () => 1280, configurable: true });\n"
SIZE = "document.getElementById('screens').querySelector('[data-f=\"size-name\"]')?.textContent"


@needs_node
@pytest.mark.parametrize("kept_for", ["ticket", "decided", "health", "writeup", "settings"])
def test_each_screen_remembers_its_own_panel_width(kept_for):
    """A width kept for one screen is that screen's alone, and the others open at Half."""
    set_ = f"{WIDE}kept['design-size:{kept_for}'] = 'full';\n"
    (plan,) = planned(f"{set_}await tap('t:2'); out.push({SIZE});")
    (listed,) = shows(f"{set_}await hit('decided:d1'); out.push({SIZE});", at="#decided")
    (well,) = health(f"{set_}await goes('#health/p'); await goes('#health/p/tests'); out.push({SIZE});")
    (new,) = page(f"{set_}location.hash = '#chats'; location.hash = '#new'; heard.hashchange[0]({{ oldURL: 'http://ae/new/index.html#chats' }}); await settle(); out.push({SIZE});")
    (its,) = settings(f"{set_}await hit('sec:general'); out.push({SIZE});", at="#settings")
    full = {"ticket": 0, "decided": 1, "health": 2, "writeup": 3, "settings": 4}[kept_for]
    assert [plan, listed, well, new, its] == ["Full" if one == full else "Half" for one in range(5)]


@needs_node
@pytest.mark.parametrize("opened", ["decided", "health", "settings"])
def test_a_double_press_on_the_panels_edge_gives_half(opened):
    # A change of size tells the window that its parts moved, and glides there unless less motion is asked for. The
    # stand-ins can do neither, so the first is heard by nobody and less motion is what's asked.
    set_ = (f"{WIDE}globalThis.dispatchEvent = () => true;\nkept['design-size:{opened}'] = 'full';\n"
            "globalThis.matchMedia = (asked) => ({ matches: asked.includes('reduced-motion'), addEventListener() {} });\n")
    twice = f"document.getElementById('screens').querySelector('[data-f=\"grab\"]').happen('dblclick'); await settle(); out.push({SIZE});"
    if opened == "decided":
        got = shows(f"{set_}await hit('decided:d1'); {twice}", at="#decided")
    elif opened == "health":
        got = health(f"{set_}await goes('#health/p'); await goes('#health/p/tests'); {twice}")
    else:
        got = settings(f"{set_}await hit('sec:general'); {twice}", at="#settings")
    assert got == ["Half"]


@needs_node
@pytest.mark.parametrize("width, said", [("full", True), ("half", False)])
def test_what_new_says_is_wrong_is_seen_also_where_the_flows_take_the_talks_place(width, said):
    got = page(f"""{WIDE}kept['design-size:writeup'] = '{width}';
        location.hash = '#chats'; location.hash = '#new'; heard.hashchange[0]({{ oldURL: 'http://ae/new/index.html#chats' }}); await settle();
        write(''); await submit();
        const under = start().querySelector('.below');
        out.push(Boolean(under.querySelector('.trouble')), under.textContent.includes("There's nothing in it yet."));
    """)
    assert got == [said, said]


@needs_node
@pytest.mark.parametrize("came_from, back_to", [("#chats", "#chats"), ("#decided", "#decided"), ("", "#now")])
def test_new_on_a_phone_has_a_way_back_to_where_it_was_opened_from(came_from, back_to):
    move = "" if not came_from else f"""
        location.hash = '#new'; heard.hashchange[0]({{ oldURL: 'http://ae/new/index.html{came_from}' }}); await settle();"""
    got = page(f"""{move}
        start().querySelector('.chat .head .back').onclick({{}}); await settle();
        out.push(location.hash);
    """, at=came_from or "#new", phone=True)
    assert got == [back_to]


@needs_node
@pytest.mark.parametrize("at, bar", [("#new", False), ("#settings", False), ("#chat/talk", False), ("#now", True), ("#plan/p", True)])
def test_a_chat_new_and_settings_have_the_whole_phone_without_the_bar(at, bar):
    assert shows("out.push(Boolean(document.querySelector('nav.tabbar')), Boolean(document.querySelector('a.fab')));", at=at, phone=True) == [bar, bar]


def test_chats_on_a_phone_are_on_the_design_systems_list_and_on_a_laptop_they_are_the_sidebar():
    look = """
        const side = document.querySelector('nav.side');
        out.push([screens().querySelector('a[data-f="settings"]')?.parentNode.getAttribute('class'), Boolean(screens().querySelector('a[data-f="settings"]')), !side]);
    """
    assert shows(look, at="#chats", phone=True) == [['line-item', True, True]]
    assert shows(look, at="#chats") == [[None, False, False]]


def test_the_temporary_holder_of_the_old_code_is_gone():
    """The work screens were the last to draw with it (ticket 422). Only agents' words, which may still be arriving, are
    left to `redraw.js`."""
    assert not (UI / "screens" / "old.jsx").exists()
    assert [one.name for one in sorted((UI / "screens").rglob("*.jsx")) if "redraw(" in one.read_text("utf-8")] == ["words.jsx"]
