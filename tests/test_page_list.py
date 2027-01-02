"""Now as one list, and a line that opens beside it, as the real page runs it (in Node, with the stand-ins of
`test_page_new`). The words of the examples are the signed-off ones (ticket 338)."""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_new import SETUP
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def question(decision, words, **more):
    return {"kind": "question", "project": "p", "conversation": "c", "question": words, "about": {}, "many": False,
            "options": [{"id": "yes", "label": "Do it", "detail": ""}, {"id": "no", "label": "Leave it", "detail": ""}],
            "pick": ["yes"], "pick_why": "", "asked": "2026-12-31", "decision": decision, "plan": False, "stream": "s",
            "task": None, "ticket": "", "title": "Tide tables", **more}


WAITS = [question("d1", "Round the times?"), question("d2", "Show seven days?"), question("d3", "Keep the harbor?")]

# The service: what's waiting, and what was pressed and can still be taken back. `down` is for an answer that's lost.
STAND = r"""
El.prototype.scrollIntoView = () => {};
let under = null; // what lies where a press is: the button itself, as nothing covers it
document.elementFromPoint = () => under;
const Box = Object.getPrototypeOf(document.getElementById('x'));
Object.defineProperty(Box, 'classList', { get() { const el = this; return {
  add: (c) => { el.className = `${el.className} ${c}`.trim(); }, remove: (c) => { el.className = el.className.split(' ').filter((one) => one !== c).join(' '); },
  toggle: (c, on) => { el.classList.remove(c); if (on) el.classList.add(c); }, contains: (c) => el.className.split(' ').includes(c) }; } });
document.body.classList; // made with the same
location.replace = (hash) => { const from = location.hash; location.hash = hash; heard.hashchange[0]({ oldURL: `http://ae/new/index.html${from}` }); };
const waits = the_waits.slice();
let pressed = [], down = false;
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'tides', folders: [], settings: '' }],
  conversations: [{ id: 'c', rev: 1, project: 'p', made: '1', title: 'Times', seen: 99 }] });
answers.now = () => ({ at: 'then', since: '', planned: [], settled: [], done: [], decided: [], running: 0, stopped: false,
  opens: { s: { chat: 'c', plan: null } }, pressed: pressed.slice(),
  projects: [{ project: 'p', name: 'tides', fixes: null, streams: [{ id: 's', title: 'Tide tables', state: 'under way', phase: 'build', total: 4, done: 1,
    done_since: 0, added: 0, finished: [], flight: [], next: [{ ticket: '9', title: 'Mark high water' }], left: null }] }],
  waits: waits.filter((w) => !pressed.some((one) => one.decision === w.decision)) });
const real = globalThis.fetch;
globalThis.fetch = async (path, given = {}) => {
  const name = path.match(/^\/api\/(\w+)/)?.[1];
  if (name !== 'answer' && name !== 'take_answer_back') return real(path, given);
  if (down) throw new Error('gone');
  const body = JSON.parse(given.body);
  posted.push([name, body]);
  if (name === 'answer') {
    const w = waits.find((one) => one.decision === body.decision);
    pressed.push({ ...w, press: `press-${w.decision}`, choices: body.choices, left: 6 });
  } else pressed = pressed.filter((one) => one.decision !== body.decision);
  return { ok: true, status: 200, json: async () => ({ decision: { state: 'open', pressed: `press-${body.decision}` }, seconds: 6 }) };
};
const main = () => document.getElementById('screens'), beside = () => (document.getElementById('screens').querySelector('.pane') || document.createElement('div'));
const lines = () => main().querySelectorAll('a[data-line]').map((one) => one.getAttribute('data-line'));
const opened = async (id) => { location.replace(`#now/${id}`); await settle(); };
let clock = Date.now(); Date.now = () => clock;
const answer = async (words) => { clock += 600; await passes(600); under = beside().querySelectorAll('button').find((one) => one.textContent === words); under.onclick({ currentTarget: under }); await settle(); };
const undo = async () => { main().querySelectorAll('button').find((one) => one.textContent === 'Undo').onclick(); await settle(); };
const said = (el) => el.textContent;
"""


def screen(scenario, waits=None, phone=False):
    given = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": {}, "at": "#now", "phone": phone, "the_waits": WAITS if waits is None else waits}.items())
    code = f"{BROWSER}{given}{SETUP}{STAND}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def test_now_is_one_line_for_each_waiting_thing_and_none_of_them_is_answered_there():
    seen, buttons = screen("out.push(lines(), main().querySelectorAll('button').map((b) => b.textContent));")
    assert seen == ["d1", "d2", "d3"] and "Do it" not in buttons


# Answering one removes its line at once, nothing else jumps, and Undo brings it back.
def test_answering_one_removes_its_line_at_once_nothing_else_jumps_and_undo_brings_it_back():
    before, after, at, receipt, back, again, sent = screen("""
        await opened('d1'); out.push(lines()); await answer('Do it');
        out.push(lines(), location.hash, said(main().querySelector('p.receipt')));
        await undo(); out.push(lines(), location.hash, posted.map(([name, body]) => [name, body.decision]).filter(([n]) => n !== 'here'));
    """)
    assert before == ["d1", "d2", "d3"] and after == ["d2", "d3"]  # it goes, and the others keep their order
    assert at == "#now/d2"  # the next one opens
    assert receipt.startswith("Do it") and "Round the times?" in receipt and receipt.endswith("Undo")
    assert back == ["d1", "d2", "d3"] and again == "#now/d1"
    assert sent == [["answer", "d1"], ["take_answer_back", "d1"]]


def test_answering_the_last_one_closes_the_panel():
    at, panel = screen("await opened('d3'); await answer('Do it'); await opened('d1'); await answer('Do it'); await answer('Do it'); "
                       "out.push(location.hash, said(beside()));")
    assert at == "#now" and panel == ""


# If an answer doesn't get through, the line stays and says so.
def test_an_answer_that_doesnt_get_through_leaves_the_line_and_says_so():
    seen, at, panel, line, others, after = screen("""
        const row = (id) => said(main().querySelectorAll('a[data-line]').find((one) => one.getAttribute('data-line') === id));
        await opened('d1'); down = true; await answer('Do it'); out.push(lines(), location.hash, said(beside()), row('d1'), row('d2'));
        down = false; await answer('Do it'); await undo(); out.push(row('d1'));
    """)
    assert seen == ["d1", "d2", "d3"] and at == "#now/d1" and "ae isn't running." in panel
    # The line says so itself, until an answer of it gets through.
    assert "Your answer didn't get through" in line and "get through" not in others and "get through" not in after


# "Talk about it" opens that chat at that question.
def test_the_opened_line_has_the_question_and_its_buttons_and_talk_about_it_goes_to_that_question():
    panel, talk = screen("await opened('d2'); out.push(said(beside()), beside().querySelectorAll('a').map((a) => a.getAttribute('href')));")
    assert "Show seven days?" in panel and "Do it" in panel and "Leave it" in panel
    assert "#chat/c//d2" in talk


def test_up_down_go_between_lines_and_esc_goes_back_to_the_line():
    first, second, shut, on = screen("""
        const key = async (k) => { for (const run of heard.keydown) run({ key: k, target: document.body, preventDefault() {} }); await settle(); };
        await opened('d1'); await key('ArrowDown'); out.push(location.hash); await key('j'); await key('k'); out.push(location.hash);
        await key('Escape'); out.push(location.hash, document.activeElement.getAttribute('data-line'));
    """)
    assert (first, second) == ("#now/d2", "#now/d2") and (shut, on) == ("#now", "d2")


def test_on_a_phone_the_panel_has_the_way_back_and_the_receipt():
    back, receipt = screen("""
        await opened('d1'); out.push(beside().querySelectorAll('button').map((a) => a.getAttribute('aria-label')));
        await answer('Do it'); out.push(said(beside().querySelector('p.receipt')));
    """, phone=True)
    assert "Back" in back and "Undo" in receipt


def test_the_list_on_the_left_is_quiet_on_now():
    dots, count = screen("const side = document.getElementById('side'); out.push(side.querySelectorAll('span.dot').length, said(side.querySelector('a.gonow')));")
    assert dots == 0 and count == "Now3"


def test_talk_about_it_keeps_the_keyboard_on_the_question_when_the_chat_is_drawn_again():
    first, again = screen("""
        const on = () => document.activeElement.getAttribute('data-ask');
        location.hash = '#chat/c//d2'; heard.hashchange[0]({ oldURL: 'http://ae/new/index.html#now' });
        await settle(); receipt?.(); await settle(); out.push(on());
        await says(); out.push(on());
    """)
    assert first == again == "d2"


def test_the_opened_panel_marks_its_question_once_so_a_redraw_doesnt_look_like_a_move():
    # Two marked boxes made every redraw look like the card had moved, and a press was then dropped.
    marked = screen("await opened('d1'); out.push(beside().all().filter((el) => el.getAttribute('data-ask')).length);")
    assert marked == [1]


def test_the_one_small_fix_being_built_is_linked_from_its_row():
    found = screen("""
        const real_ = answers.now;
        answers.now = () => { const a = real_(); a.projects[0].fixes = { next: [], done_since: 0, flight: [{ task: 'f1', ticket: '1',
          title: 'A typo', step: 1, of: 6, name: 'Build', state: 'working', why: '', chat: null, paused: false }] }; return a; };
        await says();
        main().querySelectorAll('button').find((b) => b.getAttribute('data-f') === 'next:fixes:p').onclick(); await settle();
        out.push(main().querySelectorAll('a').map((a) => a.getAttribute('data-f')));
    """)
    assert "t:f1" in found[0]


# A stream still in planning, with one piece of its work being built.
PLANNING = """
    const had = answers.now;
    answers.now = () => { const a = had(), s = a.projects[0].streams[0]; a.over = []; Object.assign(s, { state: 'planned', phase: 'plan', next: [{ ticket: '10', title: 'Mark low water' }], flight: [{ task: 'f1',
      ticket: '9', title: 'Mark high water', step: 1, of: 6, name: 'Build', state: 'working', why: '', chat: null, paused: false }] }); return a; };
    hears.then({ ...none(), rev: ++rev, streams: [{ id: 's', rev, project: 'p', title: 'Tide tables', state: 'planned', place: 1 }],
      conversations: [{ id: 'c', rev, project: 'p', stream: 's', made: '1', title: 'Times', seen: 99 }] });
    await settle();
"""


def test_work_in_a_stream_still_in_planning_shows_in_the_list_and_on_now():
    links, buttons, now_, tail = screen(PLANNING + """
        main().querySelectorAll('button').find((b) => b.getAttribute('data-f') === 'in:s').onclick(); await settle();
        out.push(main().querySelectorAll('a').map((a) => a.getAttribute('data-f')), main().querySelectorAll('button').map((b) => b.textContent), said(main()));
        location.hash = '#chat/c'; heard.hashchange[0]({ oldURL: 'http://ae/new/index.html#now' });
        await settle(); receipt?.(); await settle(); out.push(said(document.getElementById('side').querySelector('[data-f="s:s"]')));
    """, waits=[])
    assert tail == "Tide tables1/4"  # not "planning"
    assert "1 not started" in now_ and "lined up" not in now_  # nothing starts by itself before the plan is agreed
    assert "t:f1" in links and "Pause" not in buttons  # only a stream under way can be paused


def test_the_chat_of_a_stream_still_in_planning_says_how_its_work_goes():
    text = screen(PLANNING + """
        location.hash = '#chat/c'; heard.hashchange[0]({ oldURL: 'http://ae/new/index.html#now' });
        await settle(); receipt?.(); await settle(); out.push(said(document.getElementById('plan')));
    """, waits=[])[0]
    assert "Plan, 1 of 4" in text and "Mark high water" in text
    assert "1 not started" in text and "lined up" not in text


def test_on_a_phone_the_keyboard_cant_reach_what_the_panel_covers():
    """The list under it is hidden by the design system's layout. The one on the left and the bar at the foot are held."""
    for phone, covered in ((True, True), (False, False)):
        seen = screen("""
            const held = () => ['side', 'tabs'].map((id) => Boolean(document.getElementById(id).inert));
            await opened('d1'); out.push(held()); await opened(''); location.replace('#now'); await settle(); out.push(held());
        """, phone=phone)
        assert seen == [[covered] * 2, [False] * 2]


@pytest.mark.parametrize("tidied, where", [("yes", "#chat/c"), ("An agent is still in it.", "#work/t")])
def test_a_finished_piece_with_no_chat_of_a_builder_goes_where_there_is_something_to_see(tidied, where):
    href, = screen(f"""
        const was = answers.now; answers.now = () => {{ const it = was(); const [stream] = it.projects[0].streams;
          Object.assign(stream, {{ finished: [{{ task: 't', ticket: '5', title: 'A till' }}], done: 1 }});
          it.done = [{{ task: 't', ticket: '5', title: 'A till', conversation: 'c', chat: null, ended: '2', project: 'p', stream: 's' }}]; return it; }};
        rev++; hears.then({{ ...none(), rev, tasks: [{{ id: 't', project: 'p', title: 'A till', state: 'done', tidied: {json.dumps(tidied)} }}] }}); await settle();
        await main().querySelector('button[data-f="in:s"]').onclick(); await settle();
        out.push(main().querySelector('a[data-f="was:5"]').getAttribute('href'));
    """)
    assert href == where


def test_the_heading_leads_to_the_first_that_waits():
    """It's a link, so that it can be opened and read like any other (ticket 420)."""
    before, after = screen("const jump = () => main().querySelector('.jump').getAttribute('href'); out.push(jump());"
                           "await opened('d1'); await answer('Do it'); out.push(jump());")
    assert (before, after) == ("#now/d1", "#now/d2")


def test_how_long_an_agent_has_been_at_it_is_kept_apart_from_what_it_does():
    """So that it isn't cut off with it, and changes without it (ticket 420)."""
    times, says = screen("""
        const real_ = answers.now;
        answers.now = () => { const a = real_(); a.projects[0].streams[0].flight = [{ task: 'f1', ticket: '1', title: 'Round them', state: 'working',
          step: 1, of: 3, name: 'Build', why: '', paused: false, who: 'Developer', stands: 'running', worked: 120 }]; return a; };
        await says();
        const rows = main().querySelectorAll('.timed');
        out.push(rows.map((one) => one.querySelector('.num')?.textContent), rows.map((one) => one.querySelector('.why').textContent));
    """)
    assert times == ["2 min"] and "2 min" not in says[0] and "Build" in says[0]


def test_one_thats_opened_again_shows_again_that_its_answers_arent_ready():
    """They aren't taken for half a second, so they say so (ticket 420)."""
    first, later, again = screen("""
        const held = () => Boolean(beside().querySelector('.settling'));
        await opened('d1'); out.push(held()); clock += 600; await passes(600); out.push(held());
        await opened(''); location.replace('#now'); await settle(); await opened('d1'); out.push(held());
    """)
    assert (first, later, again) == (True, False, True)
