"""Approving and answering on the new screens, as the real page runs it (in Node, with the stand-ins of `test_page_copy`).

The five examples of ticket 339 are the first tests. After them, one for each kind of thing that can wait: what's on
the card, and exactly what a press sends.
"""

import json
import subprocess

import pytest
from gate.test_page_work import AGREED, SHA, TOOLS, attempt, question, saw, work
from stand_in import BROWSER
from test_page_new import SETUP
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

from ae.rules import workflow

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

# Under `SETUP`: the answers of ae that a card reads, and how a press and a few words are given.
PAGE = r"""
let clock = 1e12;
Date.now = () => clock;
location.replace = (to) => { location.hash = to.slice(to.indexOf('#')); };
// The lead's chat, and the chat of the builder of the piece of work `t`.
const talked = (id, more) => ({ id, project: 'p', rev: 1, title: '', made: '2026-01-01T00:00:00Z', stream: null, attempt: null, away: false, seen: 0, ...more });
answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }],
  design_sets: given.sets, conversations: [talked('talk')], worker_conversations: [talked('built', { attempt: 'a1' })],
  attempts: [{ id: 'a1', task: 't', role: 'builder', state: 'running', rev: 1 }],
  tasks: [{ id: 't', project: 'p', title: 'No plastic', state: 'going', base: 'abc', worktree: '/tmp/w', conversation: 'talk', stream: null, rev: 1,
    agreed: { into: 'main', lands: 'github' } }, ...given.tasks] });
answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false, of: {} });
const waits = given.waits, pressed = [];
answers.now = () => ({ at: 'then', waits: waits.filter((w) => !pressed.some((one) => one.decision === w.decision)), planned: [], pressed, settled: [],
  projects: [], done: [], decided: [], opens: {}, running: 0, stopped: false });
answers.tools = () => ({ tools: given.tools });
answers.work = (path) => given.works[new URL(path, 'http://ae').searchParams.get('id')];
answers.building = () => ({ secrets: ['.env'], terminal: [], not_held: '' });
answers.design = (path) => ({ problem: '', address: `/design/${new URL(path, 'http://ae').searchParams.get('key')}-word` });
const framed = () => document.querySelector('iframe');
answers.files = () => ({ since: '', to: given.sha, files: [{ path: 'src/a.py', how: 'changed', added: 1, removed: 0, text: '@@ -1 +1 @@\n+print()\n' }], more: 0 });
answers.answer = () => {
  const [, sent] = posted.at(-1);
  if (lost) { lost -= 1; throw new Error('gone'); }
  const w = waits.find((one) => one.decision === sent.decision);
  const press = `at-${sent.decision}`;
  pressed.push({ ...w, press, choices: sent.choices, left: 8 });
  return { decision: { id: w.decision, pressed: press }, seconds: 8 };
};
const byF = (f) => document.querySelector(`[data-f="${f}"]`);
const beside = () => (document.getElementById('screens').querySelector('.pane') || document.createElement('div'));
const chat = () => document.getElementById('chat');
// What's read and what's pinned under it go by a name of their own, inside the pane's parts.
const part = (cls) => beside().querySelectorAll(`div.${cls}`).find((one) => one.getAttribute('data-f'))?.textContent || '';
const read = () => part('read'), foot = () => part('foot');
const buttons = (within = beside()) => within.querySelectorAll('button.btn').map((one) => one.textContent);
const off = (within = beside()) => within.querySelectorAll('button.btn').filter((one) => one.getAttribute('disabled') !== null).map((one) => one.textContent);
const links = (within = beside()) => within.querySelectorAll('a').map((one) => one.getAttribute('href') || '');
const tap = async (f) => {
  const el = byF(f);
  if (!el) throw new Error(`no ${f} in ${document.body.textContent}${beside().textContent}`);
  clock += 700; document.elementFromPoint = () => el;
  await el.onclick({ currentTarget: el }); await settle();
};
const type = async (f, words) => { const box = byF(f); box.value = words; box.oninput(); await settle(); };
const tick = async (f) => { byF(f).onchange(); await settle(); };
const goes = async (hash) => { const was = `http://ae/new/index.html${location.hash}`; location.hash = hash; heard.hashchange[0]({ oldURL: was }); await settle(); receipt?.(); await settle(); await settle(); };
const opening = (id) => goes(`#now/${id}`);
const lines = () => document.getElementById('screens').querySelectorAll('a[data-line]').map((one) => one.dataset.line);
const line = (id) => document.getElementById('screens').querySelector(`a[data-line="${id}"]`)?.textContent || '';
const answersSent = () => posted.filter(([name]) => name === 'answer').map(([, body]) => body);
const sent = (name) => posted.filter(([one]) => one === name).map(([, body]) => body);
"""


def run(scenario, waits=(), works=None, tools=TOOLS, at="", phone=False, stored=None, sets=(), tasks=()):
    given = {"waits": list(waits), "works": works or {}, "tools": tools, "sha": SHA, "sets": list(sets), "tasks": list(tasks)}
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": stored or {}, "at": at, "phone": phone, "given": given}.items())
    code = f"{BROWSER}{names}{SETUP}{PAGE}const out = [];\nawait import({(NEW / 'page.js').as_uri()!r}); await settle(); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


def wait(kind, id=None, about=None, options=("yes", "no"), asked="Shall I?", task=None, **more):
    """One thing that waits, as /api/now says it."""
    options = [one if isinstance(one, dict) else {"id": one, "label": one.title(), "detail": ""} for one in options]
    return {"kind": kind, "decision": id or kind, "project": "p", "conversation": "talk", "question": asked,
            "about": about or {}, "options": options, "pick": [], "pick_why": "", "many": 0, "asked": "2026-03-01T10:20:00Z",
            "plan": False, "stream": None, "task": task, "ticket": "31" if task else "", "title": "No plastic" if task else "",
            **more}


def record(of, now="done", **more):
    """/api/work of the piece of work that `of` waits on, with that question in it."""
    decision = {**question(of["kind"], **of["about"]), "id": of["decision"], "options": of["options"], "question": of["question"]}
    made = work(now, decisions=[decision], **more)
    parts = ("task", "stages", "attempts", "evidence", "findings", "decisions")
    return {"work": {name: made[name] for name in parts}, "worker_conversations": [], "next": made["next"], "waits": "",
            "review": None, "doing": "", "pictures": [], "checking": None, "last_checks": None}


MERGE = {"sha": SHA, "checked": True, "fits": True, "reviewed": SHA, "main": [], "rounds": 2, "findings": [], "skipped": [],
         "unchecked": [{"stage": "build", "text": "With a real payment. The bank is made up."}]}


def a_merge(id="merge", **about):
    of = wait("merge", id, {**MERGE, **about}, [
        {"id": "yes", "label": "Merge a41c0de", "detail": ""},
        {"id": "first", "label": "I want something else first", "detail": "Write what."},
        {"id": "round", "label": "Another review first", "detail": ""}, {"id": "no", "label": "No", "detail": ""}], task="t")
    return of, record(of, evidence=[saw("checks", "fix", command="make check", said="218 passed")],
                      attempts=[attempt("build"), attempt("second review")])


def a_work(tool="claude", **agreed):
    stages = [{"name": name, "role": "builder" if name == "build" else "reviewer", "tool": tool if name == "build" else "codex",
               "model": "auto", "shows": []} for name in ("build", "first review", "second review")]
    about = {"title": "A tide table", "ticket": "12", "workflow": stages,
             "agreed": {"what": "A table of the tides.", "right": ["It shows a week."], "into": "main", "lands": "github",
                        "repo": "shop", "checks": "make check", "level": "everyday", **agreed}}
    return wait("work", about=about, options=[
        {"id": "yes", "label": "Yes, start it", "detail": "It starts once it's its turn."},
        {"id": "change", "label": "Change something first", "detail": ""},
        {"id": "no", "label": "No", "detail": "Nothing is started."}], task="t")


def a_held():
    of = wait("held", about={"why": "It failed 3 times"}, task="t", options=[
        {"id": "again", "label": "Carry on", "detail": ""}, {"id": "use codex", "label": "Have Codex build", "detail": "Codex does it."},
        {"id": "drop", "label": "Stop this work", "detail": ""}])
    failed = [saw("checks", "build", n, passed=False, said="1 failed, 3 passed") for n in (1, 2, 3)]
    return of, record(of, "build", attempts=[attempt("build", n, how="") for n in (1, 2, 3)], evidence=failed,
                      do="owner", held="It failed 3 times")


PERMISSION = wait("permission", about={"what": "run", "detail": "The page needs pictures.", "plainly": {"does": [[{"words": "It copies files"}]], "outside": ["/tmp/pics"]}},
                  asked="cp /tmp/pics/*.jpg public/", options=[{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}])
QUESTION = wait("question", about={"means": "Kept, it's there next time."}, asked="Keep the basket?",
                options=[{"id": "a", "label": "Keep it", "detail": ""}, {"id": "b", "label": "Empty it", "detail": ""}])
PLAN = wait("plan", about={"plan": "pl", "outcome": "Guests follow their order.", "agreed": [], "open": [], "new": ["t1", "t2"], "hours": 3,
                           "epic": "", "tickets": [
                               {"id": "t1", "chat": "talk", "title": "A page for one order", "text": "Shows the place.", "type": "feature", "waits": []},
                               {"id": "t2", "chat": "talk", "title": "Carrier asked twice a day", "ticket": "7", "as_written": "Ask at nine and at three.", "waits": []}]},
            options=[{"id": "yes", "label": "Agree and start", "detail": ""}, {"id": "no", "label": "Not now", "detail": ""}])
SWITCH = wait("switch", about={"repo": "shop", "setup": "uv sync", "checks": "uv run pytest", "leaves_out": "", "lands": "github", "into": "main"},
              options=[{"id": "yes", "label": "Yes, switch it on", "detail": ""}, {"id": "no", "label": "No, leave it off", "detail": ""}])
TICKETS = wait("tickets", about={"name": "Tidy up", "why": "", "changes": [{"id": "1", "what": "New ticket", "title": "A bench", "now": "Nothing", "then": "There"}]},
               options=[{"id": "1", "label": "New ticket", "detail": "A bench"}], many=1)


def eight():
    merge, merged = a_merge()
    held, stuck = a_held()
    held = {**held, "task": "u"}
    waits = [PERMISSION, held, merge, a_work(), QUESTION, TICKETS, PLAN, SWITCH]
    waits[3] = {**waits[3], "task": "v"}
    return waits, {"t": merged, "u": stuck}


# The five examples of the ticket.


def test_with_eight_things_waiting_you_can_answer_all_eight_without_going_to_todays_page():
    """1. With eight things waiting, you can answer all eight without going to Today's page."""
    waits, works = eight()
    presses = {"permission": "yes", "held": "again", "merge": "yes", "work": "yes", "question": "a", "tickets": "+yes",
               "plan": "yes", "switch": "yes"}
    out = run("".join(f"""
        await opening('{id}');
        out.push(links().filter((one) => one.includes('index.html')));
        await tap('{id}:{choice}');
    """ for id, choice in presses.items()) + "out.push(answersSent(), lines());", waits, works)
    assert out[:8] == [[]] * 8
    got, left = out[8], out[9]
    assert [(one["decision"], one.get("choices"), one["undoable"]) for one in got] == [
        ("permission", ["yes"], True), ("held", ["again"], True), ("merge", ["yes"], True), ("work", ["yes"], True),
        ("question", ["a"], True), ("tickets", ["1"], True), ("plan", ["yes"], True), ("switch", ["yes"], True)]
    assert left == []


def test_answering_one_removes_its_line_at_once_nothing_else_jumps_and_undo_brings_it_back():
    """2. Answering one removes its line at once, nothing else jumps, and Undo brings it back."""
    other = wait("question", "other", asked="Which colour?", options=("red", "blue"))
    last = wait("question", "last", asked="Which day?", options=("mon", "tue"))
    before, after, next_, undone = run("""
        out.push(lines());
        answers.take_answer_back = () => { pressed.length = 0; return { decision: { id: 'question' } }; };
        await opening('question'); await tap('question:a');
        out.push(lines(), location.hash);
        await tap('undo:question'); out.push(lines());
    """, [QUESTION, other, last])
    assert before == ["question", "other", "last"]
    assert after == ["other", "last"]
    assert next_ == "#now/other"  # the next one opens
    assert undone == ["question", "other", "last"]


def test_a_merge_shows_the_commit_and_any_nobody_checked_right_by_the_button():
    """3. A merge shows the commit and any "Nobody checked" right by the button."""
    merge, merged = a_merge()
    by_the_button, all_of_it, choices = run("""
        await opening('merge'); out.push(foot(), read(), buttons());
    """, [merge], {"t": merged})
    assert "a41c0de" in by_the_button and "Nobody checked" in by_the_button
    assert "how it looks" in by_the_button.lower() and "with a real payment" in by_the_button.lower()
    assert "The bank is made up." in all_of_it and "make check" in all_of_it and "218 passed" in all_of_it
    assert "A yes is for a41c0de only" in all_of_it and "src/a.py" in all_of_it
    assert choices == ["Merge a41c0de", "No, don't merge it", "I want something else first"]


def test_a_merge_has_no_button_until_all_that_it_covers_is_on_the_card():
    """3. Without the record of the work there's no "Nobody checked" to show, so there's nothing to press either."""
    merge, merged = a_merge()
    other = {**merged, "work": {**merged["work"], "decisions": []}}  # an older record, without this question
    got, = run("await opening('merge'); out.push(buttons());", [merge], {"t": other})
    assert got == []


def test_talk_about_it_opens_that_chat_at_that_question():
    """4. "Talk about it" opens that chat at that question."""
    merge, merged = a_merge()
    href, asked = run("""
        await opening('merge');
        const link = beside().querySelector('a[data-f="talk:merge"]');
        out.push(link.getAttribute('href'));
        await goes(link.getAttribute('href'));
        out.push(chat().querySelector('aside.pane').textContent);
    """, [merge], {"t": merged})
    assert href == "#chat/talk//merge"
    assert "No plastic" in asked and "a41c0de" in asked and "Merge a41c0de" in asked


def test_if_an_answer_doesnt_get_through_the_line_stays_and_says_so():
    """5. If an answer doesn't get through, the line stays and says so."""
    lines_, words = run("lost = 1; await opening('question'); await tap('question:a'); out.push(lines(), line('question'));",
                        [QUESTION])
    assert lines_ == ["question"] and "Your answer didn't get through." in words


def test_a_line_with_a_half_written_reply_is_marked_draft():
    """Moved here from 338: the "draft" mark on a line with a half-written reply."""
    before, after, kept = run("""
        out.push(line('question'));
        await opening('question'); await tap('question:own'); await type('question:box:own', 'Ask them first');
        out.push(line('question'));
        await goes('#now'); await opening('question'); out.push(byF('question:box:own').value);
    """, [QUESTION])
    assert "draft" not in before and "· draft" in after and kept == "Ask them first"


# Each kind.


def test_a_question_takes_words_of_their_own():
    got, = run("""
        await opening('question'); await tap('question:own'); await type('question:box:own', ' Ask them first ');
        await tap('question:send:own'); out.push(answersSent());
    """, [QUESTION])
    assert got == [{"decision": "question", "words": "Ask them first", "undoable": True}]


def test_a_question_with_no_choices_is_answered_in_a_box():
    free = wait("question", asked="What should the sale be called?", options=())
    shown, got = run("""
        await opening('question'); out.push(buttons());
        await type('question:box:write', 'Harbor week'); await tap('question:send:write'); out.push(answersSent());
    """, [free])
    assert shown == ["Answer"] and got == [{"decision": "question", "words": "Harbor week", "undoable": True}]


def test_several_answers_go_by_their_ticks():
    many = wait("question", many=1, pick=["a", "b"], options=("a", "b", "c"), asked="Which pages?")
    first, second, got = run("""
        await opening('question'); out.push(buttons());
        await tick('question:tick:b'); await tick('question:tick:c'); out.push(buttons());
        await tap('question:+yes'); out.push(answersSent());
    """, [many])
    assert first == ["Choose these 2", "None of them"] and second == ["Choose these 2", "None of them"]
    assert got == [{"decision": "question", "choices": ["a", "c"], "undoable": True}]


def test_a_change_to_what_was_decided_shows_what_it_is_now_and_takes_no_words():
    keep = wait("question", asked="Ask for a phone number after all?", options=("yes", "keep"),
                replaces={"id": "d0", "question": "Ask for a phone number?", "choices": ["no"], "words": "", "many": 0,
                          "options": [{"id": "no", "label": "No", "detail": ""}], "state": "answered", "kind": "question",
                          "about": {}, "outcome": {}}, replaces_why="The carrier added texts.")
    words, shown = run("await opening('question'); out.push(read(), buttons());", [keep])
    assert "Ask for a phone number?" in words and "No" in words and "Why change it: The carrier added texts." in words
    assert shown == ["Yes", "Keep"]


def test_a_permission_shows_all_that_a_yes_covers():
    edit = wait("permission", "edit", {"what": "edit", "detail": "# Late orders\n+ Ask once a day.\n- Ask every hour."},
                asked="/x/service/places/p/notes/late.md")
    opens = wait("permission", "opens", {"what": "read", "opens": "/tmp/brand", "may_show": "/tmp/brand",
                                         "plainly": {"does": [], "outside": []}}, asked="/tmp/brand/a.pdf",
                 options=("yes", "opens", "no"))
    run_, write, read_ = run("""
        await opening('permission'); out.push(read());
        await opening('edit'); out.push([read(), buttons()]);
        await opening('opens'); out.push(read() + foot());
    """, [PERMISSION, edit, opens])
    assert "cp /tmp/pics/*.jpg public/" in run_ and "Its reason: “The page needs pictures.”" in run_
    assert "It copies files" in run_ and "Outside the project: /tmp/pics" in run_
    assert "+ Ask once a day." in write[0] and "- Ask every hour." in write[0] and write[1] == ["Yes, write it", "No"]
    assert "A yes could show it sign-ins and keys." in read_ and "For good: all that's in /tmp/brand" in read_


def test_a_folder_is_shown_with_every_file_that_a_yes_would_delete():
    names = [f"notes/{n}.txt" for n in range(12)]
    folder = wait("folder", about={"files": [{"name": one, "how": "new"} for one in names]}, options=[
        {"id": "keep", "label": "Keep the folder", "detail": "And its branch."},
        {"id": "delete", "label": "Delete the folder, with the 12 files", "detail": "They can't be got back."}], task="t")
    words, by, got = run("""
        await opening('folder'); out.push(read(), foot()); await tap('folder:delete'); out.push(answersSent());
    """, [folder])
    assert all(one in words for one in names)
    assert "They can't be got back." in by
    assert got == [{"decision": "folder", "choices": ["delete"], "undoable": True}]


def test_a_stuck_step_says_why_and_takes_something_to_tell():
    held, stuck = a_held()
    words, shown, got = run("""
        await opening('held'); out.push(read(), buttons());
        await tap('held:tell'); await type('held:box:tell', 'The bank is slow'); await tap('held:send:tell'); out.push(answersSent());
    """, [held], {"t": stuck})
    assert "ae's own run says it isn't" in words and "1 failed, 3 passed" in words
    assert shown == ["Have Codex go on with it", "Let it try once more", "Stop here", "Tell the builder something"]
    assert got == [{"decision": "held", "choices": ["again"], "words": "The bank is slow", "undoable": True}]


def test_stop_here_on_a_stuck_step_asks_twice_and_a_double_press_does_not_end_the_work():
    held, stuck = a_held()
    first, once, back, sent = run("""
        await opening('held'); await tap('held:drop'); out.push([byF('held:drop').textContent, foot()], answersSent().length);
        await tap('held:drop'); out.push([byF('held:drop').textContent, Boolean(byF('held:endit'))], answersSent());
    """, [held], {"t": stuck})
    assert first[0] == "Never mind" and "End this work? Nothing is merged, and its files are kept in" in first[1]
    assert once == 0 and back == ["Stop here", False] and sent == []
    got, = run("await opening('held'); await tap('held:drop'); await tap('held:endit'); out.push(answersSent());",
               [held], {"t": stuck})
    assert got == [{"decision": "held", "choices": ["drop"], "undoable": True}]


def test_a_press_meant_for_stop_here_does_not_reach_end_it():
    held, stuck = a_held()
    got, = run("""
        await opening('held'); await tap('held:drop'); const end = byF('held:endit');
        document.elementFromPoint = () => end; await end.onclick({ currentTarget: end }); await settle(); out.push(answersSent());
    """, [held], {"t": stuck})
    assert got == []


ESCAPE = ("const esc = { key: 'Escape', target: {}, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };"
          "heard.keydown.forEach((run) => run(esc)); await settle();")


def test_escape_takes_back_stop_here_and_leaves_the_card_open():
    held, stuck = a_held()
    before, at, asks, stop = run(f"""
        await opening('held'); await tap('held:drop'); out.push(Boolean(byF('held:endit'))); {ESCAPE}
        out.push(location.hash, Boolean(byF('held:endit')), byF('held:drop')?.textContent);
    """, [held], {"t": stuck})
    assert (before, at, asks, stop) == (True, "#now/held", False, "Stop here")


def test_leaving_takes_back_stop_here():
    held, stuck = a_held()
    got, = run("await opening('held'); await tap('held:drop'); await goes('#now'); await opening('held'); "
               "out.push(Boolean(byF('held:endit')));", [held], {"t": stuck})
    assert got is False


def test_escape_still_takes_it_back_after_a_press_on_end_it_that_came_too_soon():
    held, stuck = a_held()
    at, asks, sent = run(f"""
        await opening('held'); await tap('held:drop'); const end = byF('held:endit');
        document.elementFromPoint = () => end; await end.onclick({{ currentTarget: end }}); await settle(); {ESCAPE}
        out.push(location.hash, Boolean(byF('held:endit')), answersSent());
    """, [held], {"t": stuck})
    assert (at, asks, sent) == ("#now/held", False, [])


def test_another_choice_takes_back_stop_here_even_if_it_doesnt_get_through():
    held, stuck = a_held()
    got, = run("await opening('held'); await tap('held:drop'); lost = 1; await tap('held:again'); "
               "out.push([Boolean(byF('held:drop')), Boolean(byF('held:endit'))]);", [held], {"t": stuck})
    assert got == [True, False]


def test_leaving_a_designers_stuck_version_says_that_the_earlier_ones_stay():
    held, stuck = a_held()
    held = {**held, "options": [{"id": "again", "label": "Try again", "detail": ""}, {
        "id": "drop", "label": "Leave it", "detail": "Nothing comes of this version. The earlier ones stay as they are."}]}
    stuck = json.loads(json.dumps(stuck).replace('"role": "builder"', '"role": "designer"'))
    stuck["work"]["stages"] = [one for one in stuck["work"]["stages"] if one["plan"]["role"] == "designer"]
    stuck["work"]["decisions"] = [{**one, "options": held["options"]} if one["id"] == "held" else one for one in stuck["work"]["decisions"]]
    words, = run("await opening('held'); await tap('held:drop'); out.push(foot());", [held], {"t": stuck})
    assert "End this work? Nothing comes of this version. The earlier ones stay as they are." in words
    assert "Nothing is merged" not in words


def test_a_merge_can_be_answered_with_something_else_first():
    merge, merged = a_merge()
    got, = run("""
        await opening('merge'); await tap('merge:first'); await type('merge:box:first', 'Name the button Pay');
        await tap('merge:send:first'); out.push(answersSent());
    """, [merge], {"t": merged})
    assert got == [{"decision": "merge", "choices": ["first"], "words": "Name the button Pay", "undoable": True}]


@pytest.mark.parametrize("box, words, choice", [("add", "Keep it small", "yes"), ("change", "Leave out the chart", "change")])
def test_work_is_approved_with_something_added_or_sent_back(box, words, choice):
    got, = run(f"""
        await opening('work'); await tap('work:{box}'); await type('work:box:{box}', '{words}');
        await tap('work:send:{box}'); out.push(answersSent());
    """, [a_work()])
    assert got == [{"decision": "work", "choices": [choice], "words": words, "undoable": True}]


def test_work_with_a_missing_ai_tool_waits_until_another_is_chosen():
    gone = [{**one, "there": one["name"] != "claude"} for one in TOOLS]
    shown, dead, words, got = run("""
        await opening('work'); out.push(buttons(), off(), read());
        const select = byF('work:who:builder'); select.value = 'codex|auto'; await select.onchange({ target: select }); await settle();
        out.push(sent('use'));
    """, [a_work()], tools=gone)
    assert shown[0] == "Choose who builds first" and dead == ["Choose who builds first"]
    assert "Claude Code isn't on this laptop. Choose another." in words
    assert got == [{"task": "t", "role": "builder", "tool": "codex", "model": "auto"}]


def test_work_shows_all_that_a_yes_covers():
    words, = run("await opening('work'); out.push(read());", [a_work(know="It's slow.", **{"not": ["A chart."]})])
    for said in ("A table of the tides.", "It shows a week.", "It's slow.", "A chart.", "make check", "It's merged into main on GitHub",
                 "Ticket #31", "One review"):
        assert said in words, said


def test_a_plans_tickets_from_the_backlog_show_their_text():
    words, shown = run("await opening('plan'); out.push(read(), buttons());", [PLAN])
    assert "Ask at nine and at three." in words and "#7, from the backlog" in words and "Shows the place." in words
    assert shown == ["Agree and start", "Not now"]


def test_switching_building_on_says_how_it_is_done_and_what_holds_an_agent():
    words, = run("await opening('switch'); out.push(read());", [SWITCH])
    for said in ("uv sync", "uv run pytest", "It goes to GitHub.", "What holds an agent, and what doesn't",
                 "Nobody has finished an independent check of this.", "Your .env file never gets into an agent's folder."):
        assert said in words, said


def test_a_ticket_change_that_isnt_on_the_card_is_not_covered_by_a_yes():
    more = wait("tickets", about=TICKETS["about"], many=1, options=[*TICKETS["options"], {"id": "2", "label": "Drop it", "detail": ""}])
    got, = run("await opening('tickets'); await tap('tickets:+yes'); out.push(answersSent());", [more])
    assert got == [{"decision": "tickets", "choices": ["1"], "undoable": True}]


def test_checks_that_didnt_pass_can_be_tried_again_or_used_as_they_are():
    failed = wait("switch", about=SWITCH["about"], options=SWITCH["options"],
                  failed={"state": "failed", "why": "2 tests failed.", "said": "2 failed, 212 passed"})
    words, shown, again, anyway = run("""
        await opening('switch'); out.push(read(), buttons());
        await tap('switch:again'); out.push(sent('retry'));
        await opening('switch'); await tap('switch:anyway'); out.push(sent('anyway'));
    """, [failed])
    assert "didn't pass. 2 tests failed." in words and "2 failed, 212 passed" in words
    assert shown == ["Try it again", "Use it as it is"]
    assert again == [{"decision": "switch", "part": "try"}] and anyway == [{"decision": "switch"}]


def test_every_kind_of_question_can_be_answered_in_the_leads_chat():
    """Builders' and leads' chats can answer the same things, including merges."""
    merge, merged = a_merge()
    writeup, sent = run("""
        out.push(buttons(chat()).concat(chat().querySelectorAll('button.btn').map((one) => one.dataset.f)));
        out.push(chat().querySelector('aside.pane').textContent);
        await tap('merge:yes'); await tap('question:a'); out.push(answersSent());
    """, [QUESTION, merge], {"t": merged}, at="#chat/talk")[1:]
    assert "Merge a41c0de" in writeup and "Nobody checked" in writeup
    assert [(one["decision"], one["choices"]) for one in sent] == [("merge", ["yes"]), ("question", ["a"])]


@pytest.mark.parametrize("phone", [False, True])
def test_a_question_in_a_chat_is_the_design_systems_card_as_on_now(phone):
    got, = run("""
        out.push(chat().querySelectorAll('div.question').map((one) => one.querySelector('h3').textContent));
    """, [QUESTION], at="#chat/talk", phone=phone)
    assert got == [QUESTION["question"]]


def test_a_builders_chat_has_the_merge_of_its_work():
    """A builder's chat had no merge card: the question is in the lead's talk, and it's about the builder's work."""
    merge, merged = a_merge()
    got, = run("""
        out.push(chat().textContent);
    """, [merge], {"t": merged}, at="#chat/built")
    assert "Merge a41c0de" in got and "Nobody checked" in got
    assert "Talk about it" not in got  # as drawn: it's a chat already


def test_on_a_laptop_a_long_question_in_a_chat_is_beside_it_with_a_line_that_says_so():
    """As drawn: no box with "Read and answer" under the talk, as it's open beside already. A phone has the box."""
    merge, merged = a_merge()
    said = "out.push(chat().textContent);"
    laptop, = run(said, [merge], {"t": merged}, at="#chat/built")
    phone, = run(said, [merge], {"t": merged}, at="#chat/built", phone=True)
    assert "waits beside" in laptop and "Read and answer" not in laptop and "Merge a41c0de" in laptop
    assert "Read and answer" in phone and "waits beside" not in phone


# Designs.

ONE_PAGE = {"key": "A", "name": "One page", "line": "Everything on one page.", "good": "Nobody has to press Next.",
            "bad": "A lot to look at.", "look": ["With a long street name."], "file": "designs/a.html"}
SET = {"id": "s1", "rev": 1, "conversation": "talk", "name": "Checkout", "version": 1, "pick": "A", "says": "",
       "failed": {}, "task": "d1", "pictures": 0, "dropped": None,
       "designs": [ONE_PAGE, {**ONE_PAGE, "key": "B", "name": "Two steps", "file": "designs/b.html"}]}


def a_design():
    chosen = {"set": "s1", "key": "A", "version": 1, "one_of": 2, "name": "Checkout", "called": "A. One page", "change": None,
              "loose": [{"what": "Where the code goes.", "pick": "Under the total.", "said": ""}],
              **{name: ONE_PAGE[name] for name in ("line", "good", "bad", "look")}}
    of = a_work(design=chosen)
    return {**of, "about": {**of["about"], "code": "7c41e9"}, "options": [
        {"id": "yes", "label": "Build version 1", "detail": "This yes to the design also starts the build."},
        {"id": "change", "label": "Change something first", "detail": ""}, {"id": "no", "label": "Not yet", "detail": ""}]}


def test_a_design_is_shown_with_all_that_a_yes_to_it_covers():
    words, by, shown, got = run("""
        await opening('work'); out.push(read(), foot(), buttons());
        await tap('work:yes'); out.push(answersSent());
    """, [a_design()], sets=[SET])
    for said in ("Exactly this design, with what's said here: 7c41e9", "Where the code goes.", "Under the total.",
                 "Nobody has to press Next.", "A lot to look at.", "With a long street name.", "A table of the tides."):
        assert said in words, said
    # As drawn: what's loose, what nobody checked, then the design.
    assert words.index("Still loose: 1") < words.index("Nobody checked") < words.index("The design: A. One page")
    assert "7c41e9" in by and "Nobody checked" in by
    # As drawn: the question heads the card, and the buttons come in the order that the server offers them.
    assert words.startswith(a_design()["question"])
    assert shown == ["Build version 1", "Change something first", "Not yet"]
    assert got == [{"decision": "work", "choices": ["yes"], "undoable": True}]


def test_a_design_is_tried_on_the_whole_screen_and_is_shut_in():
    attrs, = run("""
        await opening('work'); await tap('work:try');
        out.push(['sandbox', 'referrerpolicy', 'src'].map((name) => framed().getAttribute(name)));
    """, [a_design()], sets=[SET])
    assert attrs == ["allow-scripts", "no-referrer", "/design/A-word"]


def test_a_design_that_doesnt_open_cant_be_built():
    """A second load is a design that led its frame somewhere, or tried to."""
    shown, dead, told, gone = run("""
        await opening('work'); await tap('work:try');
        const frame = framed(); frame.onload(); frame.onload(); await settle();
        await tap('tryback'); out.push(buttons(), off(), sent('design_opened'), framed());
    """, [a_design()], sets=[SET])
    assert "It doesn't open, so it can't be built" in shown and "It doesn't open, so it can't be built" in dead
    assert [(one["set"], one["key"], one["opened"]) for one in told] == [("s1", "A", False)] and gone is None


def test_a_yes_to_a_design_waits_for_what_is_written_in_the_message_box():
    words, dead = run("await opening('work'); out.push(foot(), off());", [a_design()], sets=[SET],
                      stored={"ae-drafts": json.dumps({"talk": "And a field for a note"})})
    assert "What you wrote in the message box isn't in it yet. Send it or clear it first." in words
    assert dead == ["Build version 1"]


def test_a_choice_between_designs_can_try_them_and_be_answered():
    pick = wait("question", about={"designs": "Checkout"}, asked="Which of the two?",
                options=[{"id": "a", "label": "A: one page", "detail": ""}, {"id": "b", "label": "B: two steps", "detail": ""}])
    src, got = run("""
        await opening('question'); await tap('question:try'); out.push(framed().getAttribute('src'));
        await tap('trykeyB'); out.push(framed().getAttribute('src'));
        await tap('tryback'); await tap('question:b'); out.push(answersSent());
    """, [pick], sets=[SET])[1:]
    assert src == "/design/B-word" and got == [{"decision": "question", "choices": ["b"], "undoable": True}]


# What the review found.

# The lead's talk has a line for each question in it, and a plan beside it: then nothing long opens by itself.
TALKED = """answers.conversation = () => ({ entries: given.waits.filter((w) => w.kind !== 'plan').map((w, n) => ({ id: `e${n}`, place: n + 1,
    kind: 'question', state: 'done', by: 'lead', made: w.asked, data: {}, text: '', decision: w.decision })),
  decisions: given.waits.map((w) => ({ ...w, id: w.decision, state: w.failed ? 'answered' : 'open', choices: w.failed ? ['yes'] : null, words: '' })),
  earlier: 0, more: false, of: {} });
"""


def test_in_a_chat_with_a_plan_beside_it_a_long_question_has_a_way_to_open_it():
    merge, merged = a_merge()
    got, = run(TALKED + """
        await goes('#chat/talk'); await tap('read:merge'); out.push(chat().querySelector('aside.pane').textContent);
    """, [PLAN, merge], {"t": merged})
    assert "Merge a41c0de" in got


def test_checks_that_didnt_pass_can_be_opened_from_the_chat_too():
    """The talk already has that question, as an answered one."""
    failed = wait("switch", about={**SWITCH["about"]}, options=SWITCH["options"], failed={"state": "failed", "why": "2 tests failed.", "said": ""})
    got, = run(TALKED + """
        await goes('#chat/talk'); await tap('read:switch'); out.push(chat().querySelector('aside.pane').textContent);
    """, [PLAN, failed])
    assert "Try it again" in got


def test_a_work_card_says_one_thing_about_merging():
    words, = run("await opening('work'); out.push(read());", [a_work()])
    assert "It's merged into main on GitHub by itself if all is fine. Otherwise you're asked." in words
    assert "only after your yes" not in words and words.count("by itself") == 1


def test_a_key_that_was_taken_by_what_has_the_focus_moves_nothing_on_now():
    """What's typed into a tried screen goes there, and not to Now as well."""
    got, = run("""
        await opening('question');
        for (const key of ['Escape', 'j']) for (const hear of heard.keydown) hear({ key, defaultPrevented: true, preventDefault() {}, stopImmediatePropagation() {}, target: { tagName: 'DIV', closest: () => null } });
        await settle(); out.push(location.hash);
    """, [QUESTION, PERMISSION])
    assert got == "#now/question"


def test_a_design_that_others_also_build_or_ask_about_says_so():
    design = a_design()
    other = wait("work", id="other", about={**design["about"], "ticket": "44"}, options=design["options"], task="o")
    built = {"id": "u", "project": "p", "title": "Another", "ticket": "52", "state": "going", "base": "abc", "worktree": "/tmp/x",
             "conversation": "talk", "stream": None, "rev": 1, "agreed": {"design": design["about"]["agreed"]["design"]}}
    words, = run("await opening('work'); out.push(read());", [design, other], sets=[SET], tasks=[built])
    assert "This one is being built already, for ticket 52. A yes builds it for ticket 12 too." in words
    assert "You're asked about A of version 1 for ticket 44 too." in words


def test_checks_that_cant_be_tried_again_just_now_leave_the_line_saying_so():
    failed = wait("switch", about={**SWITCH["about"]}, options=SWITCH["options"], failed={"state": "failed", "why": "2 tests failed.", "said": ""})
    said, at = run("""
        answers.retry = () => { throw new Error('gone'); };
        await opening('switch'); out.push(foot()); await tap('switch:again'); out.push(line('switch'));
    """, [failed])
    assert "Work can fail on this too." in said and "Your answer didn't get through." in at



@pytest.mark.parametrize("at", ["#now/merge", "#chat/talk"])
def test_a_merge_that_reviews_found_things_in_says_each_one(at):
    """On Now they're drawn with the design system's list, and in a chat as before (ticket 420)."""
    merge, merged = a_merge()
    merged["work"]["findings"] = [{"id": "f1", "stage": "first review", "weight": "must fix", "state": "fixed", "text": "The date is a day out. It uses UTC.",
                                   "place": "a.py:3", "fix": "Use the shop's own time.", "came": "", "tried": 1, "settled_by": None}]
    opening_it = "await opening('merge'); out.push(beside().textContent);" if at == "#now/merge" else (
        "await goes('#chat/talk'); await tap('read:merge'); out.push(chat().querySelector('aside.pane').textContent);")
    words, = run((TALKED if at != "#now/merge" else "") + opening_it, [PLAN, merge], {"t": merged})
    for part in ("The date is a day out", "It uses UTC.", "a.py:3", "Use the shop's own time."):
        assert part in words


def test_a_press_on_a_tried_screen_is_sent_as_where_it_was():
    """An event as React hands it on has where it is on the page, and not where it is on the picture (ticket 420)."""
    sent, = run(f"""
        const trying = await import({(NEW.parent / 'trying.js').as_uri()!r});
        const told = [], real_ = globalThis.fetch;
        globalThis.fetch = async (path, given) => {{
            if (!String(path).includes('screen_')) return real_(path, given);
            if (String(path).includes('screen_do')) told.push(JSON.parse(given.body).act);
            return {{ ok: true, status: 200, json: async () => ({{ screen: 'x', url: '/x.png', width: 800 }}) }};
        }};
        trying.start('a', {{}}, () => {{}}); await settle();
        const picture = trying.view('a', 'Screen', () => {{}}).querySelector('img');
        picture.clientWidth = 400; picture.getBoundingClientRect = () => ({{ left: 10, top: 20 }});
        picture.onclick({{ target: picture, currentTarget: {{ parentElement: {{ focus() {{}} }} }}, clientX: 60, clientY: 45 }});
        await settle(); out.push(told);
    """)
    assert sent == [{"click": "100,50"}]
