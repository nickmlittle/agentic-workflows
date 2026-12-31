"""How a piece of work stands on the new screens, what can be done with it, and what Now says of it (ticket 359). The
words and buttons are those of `docs/drawings/355-todays-rest/v2.html`. Run with Node where that's installed."""

import json
import subprocess

import pytest
from test_page_now import NEW, PAGE, js as now_js, needs_node, flight, now, stream, wait

RULES = NEW / "standing-rules.js"
pytestmark = needs_node


def work(state="going", held="", paused=None, turn=None, switch=True, going=True, approved=True, worktree="/w/shop-41", stages=("build",)):
    return {
        "task": {"id": "t1", "title": "Gift notes", "state": state, "held": held, "paused": paused, "turn": turn,
                 "worktree": worktree},
        "switch": {"id": "s"} if switch else None, "checking": None, "review": None,
        "stages": [{"id": name, "name": name, "plan": {"role": "builder", "tool": "claude"}} for name in stages],
        "attempts": [{"state": "going" if going else "finished", "stage": stages[0], "role": "builder", "tool": "claude"}] if going is not None else [],
        "decisions": [{"kind": "work", "choices": ["yes"], "about": {}}] if approved else [],
    }


def held(quiet="", kind="held", options=("again", "drop")):
    return {**wait(kind, options), "task": "t1", **({"quiet": quiet} if quiet else {})}


def standing(one, waits=()):
    return now_js("r.standing(one, waits)", rules=RULES, one=one, waits=list(waits))


def told(one, waits=()):
    found = standing(one, waits)
    return found and (found["state"], found["bold"], found["buttons"])


def test_a_stopped_piece_of_work_can_be_carried_on():
    assert told(work(held="You stopped it.", going=False), [held("stopped")]) == ("stopped", "You stopped it.", ["carry", "end"])
    assert standing(work(held="You stopped it.", going=False))["words"] == "Its files are kept."
    assert standing(work("proposed", held="You stopped it.", going=None, worktree=""))["words"] == "No builder had started."


def test_a_merge_that_was_said_no_to_can_be_asked_again_or_ended():
    assert told(work(going=False), [held("refused")]) == ("refused", "You said no, so nothing was merged.", ["again", "end"])


def test_at_a_usage_limit_it_can_be_stopped_or_ended():
    assert told(work(going=False), [held("limit")]) == ("limit", "", ["stop", "end"])


def test_paused_work_can_continue_and_work_that_waits_its_turn_or_gets_ready_can_be_stopped_or_ended():
    assert told(work(paused="x", going=False)) == ("paused", "Paused, as you asked.", ["continue", "stop", "end"])
    turn = {"for": "place", "words": "It waits for a place."}
    assert told(work("proposed", turn=turn, going=None)) == ("turn", "Waits its turn.", ["stop", "end"])
    assert told(work("proposed", going=None, worktree="")) == ("ready", "", ["stop", "end"])


def test_work_that_is_at_work_pauses_after_its_step_and_has_no_line_of_its_own():
    assert told(work(paused="x")) == ("pausing", "", [])
    assert told(work()) == ("running", "", [])


def test_a_question_that_waits_has_its_own_card_and_no_line():
    assert standing(work(going=False), [held(kind="merge", options=("yes", "no"))]) is None


def test_work_that_is_switched_off_or_over_says_so():
    assert told(work(switch=False, going=False))[::2] == ("off", ["settings", "end"])
    assert told(work("dropped", going=False)) == ("ended", "You ended this work.", [])
    assert standing(work("dropped", going=False))["words"] == "Nothing was merged. Its files are kept in /w/shop-41, on its own branch."
    assert told(work("done", going=False)) == ("merged", "", [])


def test_work_that_was_only_proposed_and_never_approved_has_no_line():
    assert standing(work("proposed", going=None, approved=False)) is None


def rows(flights=(), waits=()):
    found = now_js("r.rows(given)", given=now(fixes={"flight": list(flights), "next": [], "done_since": 0}, waits=waits))
    return [(row["name"], row["says"], row.get("stands")) for group in found for row in group["rows"]]


def one(stands, **more):
    return {**flight(state="stuck" if stands in ("refused", "limit") else "working"), "title": "Gift notes", "stands": stands, **more}


def test_now_says_in_plain_words_how_each_piece_of_work_stands():
    said = {stands: rows([one(stands)])[0][1] for stands in ("running", "paused", "pausing", "stopped", "refused", "off", "turn", "ready")}
    assert said == {
        "running": "Gift notes: Build, at work", "paused": "Gift notes: Paused by you, in Build",
        "pausing": "Gift notes: Build, pauses after this step", "stopped": "Gift notes: Stopped by you",
        "refused": "Gift notes: You said no to the merge", "off": "Gift notes: Work is switched off",
        "turn": "Gift notes: Waits its turn", "ready": "Gift notes: Getting its copy ready",
    }


def test_a_builders_usage_limit_says_until_when():
    said = now_js("r.flight(f).says", f=one("limit", tool="claude", until=0))
    assert said == "Claude's limit, waits in Build"
    assert now_js("r.flight(f).says", f=one("limit", tool="claude", until=52200)).startswith("Claude's limit, waits in Build until ")


def test_a_question_that_only_waits_is_not_counted_and_its_work_keeps_its_row():
    stopped = {**held("stopped"), "decision": "d9"}
    assert now_js("r.answerable(given)", given=now(waits=[stopped])) == []
    assert rows([one("stopped")], waits=[stopped]) == [("Small fixes", "Gift notes: Stopped by you", "stopped")]


def test_work_with_no_builder_chat_opens_on_the_new_screens():
    assert now_js('r.piece("t1")') == "#work/t1"
    assert now_js('r.route("#work/t1")', rules=NEW / "chat-rules.js") == {"view": "work", "id": "t1"}


# The whole page draws them, with the stand-ins of `test_page_new`.

DRAWS = r"""
const running = {task: 't1', ticket: '7', title: 'Gift notes', step: 1, of: 6, name: 'Build', state: 'working', why: '', chat: null, paused: false, stands: 'running'};
const said = () => document.getElementById('main').textContent;
answers.now = () => ({ at: 'then', waits: [], planned: [], pressed: [], settled: [], done: [], decided: [], opens: {}, running: 1, stopped: false,
  projects: [{ project: 'p', name: 'p', streams: [], fixes: { flight: [running, { ...running, task: 't2', title: 'Refunds', state: 'stopped', stands: 'stopped' }], next: [], done_since: 0 } }] });
"""


def test_now_draws_a_row_for_work_at_work_and_for_stopped_work():
    from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
    from test_page_new import NEW as SCREENS

    code = (f"{BROWSER}const stored = {{}}, at = '#now', phone = false;\n{SETUP}{DRAWS}"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle();\n"
            "process.stdout.write(JSON.stringify(said())); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    shown = json.loads(done.stdout)
    assert "Gift notes" in shown and "Build, at work" in shown and "Stopped by you" in shown


def whole(scenario, at, before=""):
    """The new page as it runs, at an address, then what `scenario` puts in `out`. `before` says how things are."""
    from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
    from test_page_new import NEW as SCREENS

    code = (f"{BROWSER}const stored = {{}}, at = {json.dumps(at)}, phone = false;\n{SETUP}{WORK}{before}const out = [];\n"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle();\n{scenario}\n"
            "process.stdout.write(JSON.stringify(out)); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


# One piece of work, as ae tells it, with no builder's chat unless a test gives it one.
WORK = r"""
let task = { id: 't1', rev: 1, project: 'p', title: 'Stock count as a file', ticket: '7', state: 'active', held: '', paused: false,
  worktree: '/w/shop-41', base: 'abc', turn: null, agreed: { what: 'A stock count file.', level: 'everyday' } };
let chats = [], attempts = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }],
  tasks: [task], attempts, conversations: chats });
answers.work = () => ({ work: { task, stages: [{ id: 's1', name: 'build', state: 'going', plan: { role: 'builder', tool: 'claude', shows: [] } }],
  attempts, evidence: [], findings: [], decisions: [{ kind: 'work', choices: ['yes'], about: {} }], next: { do: 'owner' }, switch: {} }, worker_conversations: [] });
answers.chat = answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false, of: {} });
const screen = () => document.getElementById('chat');
const button = (words) => screen().querySelectorAll('button').find((one) => one.textContent === words);
const click = async (words) => { button(words).onclick({ currentTarget: button(words) }); await settle(); };
const asked = () => posted.filter(([name]) => !['here', 'opened'].includes(name));
"""


def test_a_stopped_piece_of_work_can_be_carried_on():
    assert told(work(held="You stopped it.", going=False), [held("stopped")]) == ("stopped", "You stopped it.", ["carry", "end"])
    assert standing(work(held="You stopped it.", going=False))["words"] == "Its files are kept."
    assert standing(work("proposed", held="You stopped it.", going=None, worktree=""))["words"] == "No builder had started."


def test_a_merge_that_was_said_no_to_can_be_asked_again_or_ended():
    assert told(work(going=False), [held("refused")]) == ("refused", "You said no, so nothing was merged.", ["again", "end"])


def test_at_a_usage_limit_it_can_be_stopped_or_ended():
    assert told(work(going=False), [held("limit")]) == ("limit", "", ["stop", "end"])


def test_paused_work_can_continue_and_work_that_waits_its_turn_or_gets_ready_can_be_stopped_or_ended():
    assert told(work(paused="x", going=False)) == ("paused", "Paused, as you asked.", ["continue", "stop", "end"])
    turn = {"for": "place", "words": "It waits for a place."}
    assert told(work("proposed", turn=turn, going=None)) == ("turn", "Waits its turn.", ["stop", "end"])
    assert told(work("proposed", going=None, worktree="")) == ("ready", "", ["stop", "end"])


def test_work_that_is_at_work_pauses_after_its_step_and_has_no_line_of_its_own():
    assert told(work(paused="x")) == ("pausing", "", [])
    assert told(work()) == ("running", "", [])


def test_a_question_that_waits_has_its_own_card_and_no_line():
    assert standing(work(going=False), [held(kind="merge", options=("yes", "no"))]) is None


def test_work_that_is_switched_off_or_over_says_so():
    assert told(work(switch=False, going=False))[::2] == ("off", ["settings", "end"])
    assert told(work("dropped", going=False)) == ("ended", "You ended this work.", [])
    assert standing(work("dropped", going=False))["words"] == "Nothing was merged. Its files are kept in /w/shop-41, on its own branch."
    assert told(work("done", going=False)) == ("merged", "", [])


def test_work_that_was_only_proposed_and_never_approved_has_no_line():
    assert standing(work("proposed", going=None, approved=False)) is None


def rows(flights=(), waits=()):
    found = now_js("r.rows(given)", given=now(fixes={"flight": list(flights), "next": [], "done_since": 0}, waits=waits))
    return [(row["name"], row["says"], row.get("stands")) for group in found for row in group["rows"]]


def one(stands, **more):
    return {**flight(state="stuck" if stands in ("refused", "limit") else "working"), "title": "Gift notes", "stands": stands, **more}


def test_now_says_in_plain_words_how_each_piece_of_work_stands():
    said = {stands: rows([one(stands)])[0][1] for stands in ("running", "paused", "pausing", "stopped", "refused", "off", "turn", "ready")}
    assert said == {
        "running": "Gift notes: Build, at work", "paused": "Gift notes: Paused by you, in Build",
        "pausing": "Gift notes: Build, pauses after this step", "stopped": "Gift notes: Stopped by you",
        "refused": "Gift notes: You said no to the merge", "off": "Gift notes: Work is switched off",
        "turn": "Gift notes: Waits its turn", "ready": "Gift notes: Getting its copy ready",
    }


def test_a_builders_usage_limit_says_until_when():
    said = now_js("r.flight(f).says", f=one("limit", tool="claude", until=0))
    assert said == "Claude's limit, waits in Build"
    assert now_js("r.flight(f).says", f=one("limit", tool="claude", until=52200)).startswith("Claude's limit, waits in Build until ")


def test_a_question_that_only_waits_is_not_counted_and_its_work_keeps_its_row():
    stopped = {**held("stopped"), "decision": "d9"}
    assert now_js("r.answerable(given)", given=now(waits=[stopped])) == []
    assert rows([one("stopped")], waits=[stopped]) == [("Small fixes", "Gift notes: Stopped by you", "stopped")]


def test_work_with_no_builder_chat_opens_on_the_new_screens():
    assert now_js('r.piece("t1")') == "#work/t1"
    assert now_js('r.route("#work/t1")', rules=NEW / "chat-rules.js") == {"view": "work", "id": "t1"}


# The whole page draws them, with the stand-ins of `test_page_new`.

DRAWS = r"""
const running = {task: 't1', ticket: '7', title: 'Gift notes', step: 1, of: 6, name: 'Build', state: 'working', why: '', chat: null, paused: false, stands: 'running'};
const said = () => document.getElementById('main').textContent;
answers.now = () => ({ at: 'then', waits: [], planned: [], pressed: [], settled: [], done: [], decided: [], opens: {}, running: 1, stopped: false,
  projects: [{ project: 'p', name: 'p', streams: [], fixes: { flight: [running, { ...running, task: 't2', title: 'Refunds', state: 'stopped', stands: 'stopped' }], next: [], done_since: 0 } }] });
"""


def test_now_draws_a_row_for_work_at_work_and_for_stopped_work():
    from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
    from test_page_new import NEW as SCREENS

    code = (f"{BROWSER}const stored = {{}}, at = '#now', phone = false;\n{SETUP}{DRAWS}"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle();\n"
            "process.stdout.write(JSON.stringify(said())); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    shown = json.loads(done.stdout)
    assert "Gift notes" in shown and "Build, at work" in shown and "Stopped by you" in shown


def whole(scenario, at, before=""):
    """The new page as it runs, at an address, then what `scenario` puts in `out`. `before` says how things are."""
    from test_page_new import BROWSER, NODE, NODE_MAY_TAKE, SETUP
    from test_page_new import NEW as SCREENS

    code = (f"{BROWSER}const stored = {{}}, at = {json.dumps(at)}, phone = false;\n{SETUP}{WORK}{before}const out = [];\n"
            f"await import({(SCREENS / 'page.js').as_uri()!r}); await settle();\n{scenario}\n"
            "process.stdout.write(JSON.stringify(out)); process.exit(0);")
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


# One piece of work, as ae tells it, with no builder's chat unless a test gives it one.
WORK = r"""
let task = { id: 't1', rev: 1, project: 'p', title: 'Stock count as a file', ticket: '7', state: 'active', held: '', paused: false,
  worktree: '/w/shop-41', base: 'abc', turn: null, agreed: { what: 'A stock count file.', level: 'everyday' } };
let chats = [], attempts = [];
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }],
  tasks: [task], attempts, conversations: chats });
answers.work = () => ({ work: { task, stages: [{ id: 's1', name: 'build', state: 'going', plan: { role: 'builder', tool: 'claude', shows: [] } }],
  attempts, evidence: [], findings: [], decisions: [{ kind: 'work', choices: ['yes'], about: {} }], next: { do: 'owner' }, switch: {} }, worker_conversations: [] });
answers.chat = answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false, of: {} });
const screen = () => document.getElementById('chat');
const button = (words) => screen().querySelectorAll('button').find((one) => one.textContent === words);
const click = async (words) => { button(words).onclick({ currentTarget: button(words) }); await settle(); };
const asked = () => posted.filter(([name]) => !['here', 'opened'].includes(name));
"""


# Goes to another screen once `scenario` has said how things are.
GOES = "hears.then({ ...none(), rev: ++rev, tasks: [task], attempts, conversations: chats }); await settle();" \
       "location.hash = %s; heard.hashchange?.forEach((run) => run({ oldURL: 'http://ae/#now' })); await settle();"


def test_a_stopped_piece_of_work_can_be_carried_on_from_the_new_screens():
    words, sent = whole("out.push(screen().textContent); await click('Carry on'); out.push(asked());", "#work/t1",
                        "task.held = 'You stopped it.';")
    assert "You stopped it." in words and sent == [["carry_on", {"task": "t1"}]]


def test_ending_work_asks_twice_and_a_double_press_does_not_end_it():
    where, once, after, sent = whole(
        "const slot = () => screen().querySelectorAll('button.endslot')[0];"
        "await click('End this work'); out.push(slot().textContent, asked().length);"
        "slot().onclick(); await settle(); out.push(slot().textContent, asked());", "#work/t1")
    assert (where, once, after, sent) == ("Never mind", 0, "End this work", [])
    sent, = whole("await click('End this work'); await click('End it'); out.push(asked());", "#work/t1")
    assert sent == [["drop", {"task": "t1"}]]


@pytest.mark.parametrize("state, turn, says", [
    ("active", {"for": "agent", "words": "It waits for the agent that is at work."}, "Waits its turn."),
    ("proposed", None, "Getting its copy ready")])
def test_work_waiting_its_turn_or_getting_ready_opens_without_going_to_todays_page(state, turn, says):
    words, links = whole("out.push(screen().textContent, screen().querySelectorAll('a').map((one) => one.getAttribute('href')));",
                         "#work/t1", f"task.turn = {json.dumps(turn)}; task.state = '{state}';")
    assert says in words and "What you approved" in words and not any("index.html" in link for link in links)


def test_when_ae_is_not_running_it_says_so_and_keeps_what_you_typed():
    words, typed, off = whole(
        "const box = () => screen().querySelector('textarea'); box().value = 'Keep the old label'; box().oninput?.({ target: box() });"
        "answers.state = () => { throw new Error('gone'); }; await stops(); await passes(5000);"
        "out.push(screen().textContent, box().value,"
        " screen().querySelectorAll('button').find((one) => one.textContent.includes('Send')).disabled);", "#chat/c1",
        "attempts = [{ id: 'a1', task: 't1', role: 'builder', state: 'going', stage: 's1', number: 1, tool: 'claude' }];"
        "chats = [{ id: 'c1', rev: 1, project: 'p', attempt: 'a1', seen: 0, made: '2026-12-31T12:00:00Z' }];")
    assert "ae isn't running." in words and "What you type is kept. It can be sent once ae is back." in words
    assert typed == "Keep the old label" and off
