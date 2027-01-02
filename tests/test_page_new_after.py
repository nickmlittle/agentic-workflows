"""What the new screens say of work once it's merged, which only Today's page said before (ticket 342), and of a list
of projects that can't be read. Run with Node where that's installed."""

import json

import pytest
from test_page_built import chat
from test_page_new import page
from test_page_now import NEW, js, needs_node

pytestmark = needs_node

# The work is merged by itself, from a design, and an agent says where it differs.
MERGED = """
task = { ...task, state: 'done', tidied: 'yes', version: 1, agreed: { ...task.agreed, design: { set: 'd1', key: 'B', version: 1, look: ['Does the note wrap?', 'Is the button in reach?'] } } };
const ae = { id: 'a2', rev: 1, task: 't1', stage: 's2', role: 'ae', tool: 'ae', number: 1, state: 'done', said: { by_itself: true }, began: '2026-12-31T15:00:00Z' };
attempts.push(ae); attempts[0].state = 'finished'; attempts[0].said = { differs: ['The button is blue, not black.'] };
const stages = [{ id: 's1', name: 'build', state: 'done', version: 1, sha: 'abc', plan: { role: 'builder', tool: 'claude', shows: [] } },
  { id: 's2', name: 'done', state: 'done', version: 1, sha: 'abc', plan: { role: 'ae', tool: 'ae', shows: [] } }];
answers.work = () => ({ work: { task, stages, attempts, evidence, findings: [], decisions: [] }, next: { do: 'done' }, switch: {}, worker_conversations: [] });
"""
TEXT = "out.push(screen().textContent);"


@pytest.mark.parametrize("phone", [False, True])
def test_design_work_that_merged_by_itself_says_what_to_look_at_and_what_differs(phone):
    said, ticks, after = chat(
        TEXT + "const box = screen().querySelectorAll('input').filter((one) => (one.getAttribute('data-f') || '').startsWith('built/t1look'));"
        "out.push(box.length); box[0].checked = true; box[0].onchange(); await settle();"
        "out.push(kept['ae-looked']);", before=MERGED, phone=phone)
    assert "No agent has seen this" in said and "It's merged by itself, so look at these now:" in said
    assert "Does the note wrap?" in said and "Is the button in reach?" in said
    assert "Different from what you chose" in said and "The button is blue, not black." in said
    assert ticks == 2 and json.loads(after) == {"built/t1": [0]}


def test_work_that_you_approved_or_has_no_design_has_no_such_list():
    said, = chat(TEXT, before=MERGED + "ae.said = {};")
    assert "look at these now" not in said and "Different from what you chose" not in said
    said, = chat(TEXT, before=MERGED + "task = { ...task, agreed: { what: 'A note.', level: 'everyday' } };")
    assert "look at these now" not in said


def test_an_agent_that_says_it_saw_it_is_said_to_say_so():
    said, = chat(TEXT, before=MERGED + "attempts[0].said.seen = 'I opened it at 390 wide.';")
    assert "An agent says that it saw how it looks" in said


def test_a_folder_that_ae_could_not_remove_is_said_with_why():
    said, = chat(TEXT, before=MERGED + "task = { ...task, tidied: 'Something in it is still running.' };")
    assert "Its folder is still there" in said and "/w/shop-41" in said and "Something in it is still running." in said


@pytest.mark.parametrize("tidied", ["yes", "", "kept"])
def test_a_folder_that_is_gone_kept_or_still_being_tidied_is_not_said(tidied):
    said, = chat(TEXT, before=MERGED + f"task = {{ ...task, tidied: {json.dumps(tidied)} }};")
    assert "Its folder is still there" not in said


def test_while_ae_asks_about_the_folder_the_question_says_it():
    said, = chat(TEXT, before=MERGED + "task = { ...task, tidied: 'Two files were never committed.' };"
                 "const plain = answers.now; answers.now = () => ({ ...plain(), waits: [{ decision: 'd1', kind: 'folder', task: 't1', "
                 "conversation: 'c1', project: 'p', title: 'Gift notes', question: 'Keep its folder?', options: [], about: { files: [] } }] });")
    assert "Its folder is still there" not in said


@pytest.mark.parametrize("phone", [False, True])
def test_a_list_of_projects_that_cant_be_read_is_said_on_now(phone):
    said, = page("out.push(document.getElementById('screens').textContent);", at="#now", phone=phone,
                 before="const plain = answers.state; answers.state = () => ({ ...plain(), problem: 'ae can\\'t read its list of projects.' });")
    assert "ae can't read its list of projects." in said


@pytest.mark.parametrize("phone", [False, True])
def test_when_ae_refuses_what_now_asks_it_says_why_and_not_that_ae_isnt_running(phone):
    """A settings file that can't be read: `state` says so, and `now` is refused."""
    why = "ae can't read config.json."
    said, = page("out.push(document.getElementById('main').textContent);", at="#now", phone=phone,
                 before=f"const plain = answers.state; answers.state = () => ({{ ...plain(), problem: `{why}` }});"
                        "const really = fetch; globalThis.fetch = async (path, given) => (path.startsWith('/api/now') "
                        f"? {{ ok: false, status: 400, json: async () => ({{ error: `{why}` }}) }} : really(path, given));")
    assert said.count("ae can't read config.json.") == 1 and "isn't running" not in said


NONE = "answers.state = () => ({ ...none(), rev, problem: '', projects: [] });"
SEEN = "const main = () => document.getElementById('screens').textContent;"


@pytest.mark.parametrize("phone", [False, True])
def test_with_no_project_yet_now_offers_to_add_one(phone):
    said, named = page(SEEN + "out.push(main());"
                       "await document.getElementById('screens').querySelector('button[data-f=\"firstproject\"]').onclick(); await settle();"
                       "out.push(Boolean(document.getElementById('side').querySelector('form.newproject')));",
                       at="#now", phone=phone, before=NONE)
    assert "A project is where work begins." in said and "New project" in said
    assert named is True


def test_with_no_project_the_phones_backlog_tab_opens_new():
    href, = page("out.push(document.getElementById('tabs').querySelector('a[data-f=\"tab:backlog\"]').getAttribute('href'));",
                 at="#now", phone=True, before=NONE)
    assert href == "#new"


# Where an address of the page that was here before leads. `c1` is a chat that ae has.
@pytest.mark.parametrize("old, new", [
    ("#c1", "#chat/c1"), ("#c1/t1", "#work/t1"), ("#inbox/d7", "#now/d7"), ("#inbox/work-t1", "#work/t1"), ("#inbox", "#now"),
    ("#work/t1/build", "#work/t1/build"), ("#designs/d1/B", "#designs/d1/B"), ("#settings/projects/p", "#settings/projects/p"),
    ("#chat/c1", "#chat/c1"), ("#nothing", "#nothing"), ("", "")])
def test_an_old_address_leads_to_its_new_one(old, new):
    assert js("r.newAddress(old, (id) => id === 'c1')", rules=NEW / "chat-rules.js", old=old) == new


def test_an_old_bookmark_of_a_talk_opens_its_chat():
    at, = page("out.push(location.hash);", at="#c1",
               before="location.replace = (to) => { const from = location.hash; location.hash = to; "
                      "for (const run of heard.hashchange || []) run({ oldURL: `http://ae/new/index.html${from}` }); };"
                      "answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'p', folders: [], settings: '' }], "
                      "conversations: [{ id: 'c1', rev: 1, project: 'p', made: '1', stream: null, title: '', away: null, seen: 0 }] });"
                      "answers.conversation = () => ({ entries: [], decisions: [], earlier: 0, more: false, of: {} });")
    assert at == "#chat/c1"


# What the review found.

# A chat of a builder at the work `t`, with one answer that has a command in it.
BUILDER = (
    "const chats = { ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'p', folders: [], settings: '' }], "
    "conversations: [{ id: 'c1', rev: 1, project: 'p', made: '1', stream: null, title: '', away: null, seen: 9, attempt: 'a1' }], "
    "attempts: [{ id: 'a1', rev: 1, task: 't', stage: 's1', role: 'builder', number: 1, state: 'finished' }] };"
    "answers.state = () => chats;"
    "answers.conversation = () => ({ entries: [{ id: 'e1', rev: 1, conversation: 'c1', session: 's', place: 1, kind: 'message', by: 'lead', "
    "text: 'Run:\\n\\n```\\nmake check\\n```', state: 'done', made: '2026-03-01T10:00:00Z', design_set: null, data: {} }], "
    "decisions: [], earlier: 0, more: false, of: {} });"
)


def test_a_command_in_an_answer_has_a_button_that_copies_it():
    copied, = page("const chat = document.getElementById('chat'); let got; "
                   "Object.defineProperty(globalThis, 'navigator', { value: { clipboard: { writeText: async (text) => { got = text; } } } });"
                   "await chat.querySelectorAll('button').find((one) => one.textContent === 'Copy').onclick(); await settle(); out.push(got);",
                   at="#chat/c1", before=BUILDER)
    assert copied == "make check"


def test_what_was_typed_to_a_builder_on_the_page_before_is_in_the_box():
    box, = page("out.push(document.getElementById('chat').querySelector('textarea').value);", at="#chat/c1",
                before=BUILDER + "kept['ae-drafts'] = JSON.stringify({ 'w-s1': 'Use the old colours.' });")
    assert box == "Use the old colours."


CUT = (
    "answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'p', folders: [], settings: '' }], "
    "conversations: [{ id: 'c1', rev: 1, project: 'p', made: '1', stream: null, title: '', away: null, seen: 9 }] });"
    "answers.conversation = () => ({ entries: [{ id: 'e1', rev: 1, conversation: 'c1', session: 's', place: 1, kind: 'note', by: 'ae', "
    "text: '', state: 'done', made: '2026-03-01T10:00:00Z', design_set: null, data: { how: 'interrupted' } }], "
    "decisions: [], earlier: 0, more: false, of: {} });"
)


def test_an_answer_that_was_cut_off_can_be_carried_on():
    sent, = page("await document.getElementById('chat').querySelectorAll('button').find((one) => one.textContent === 'Carry on').onclick();"
                 "await settle(); out.push(posted.filter(([name]) => name === 'say').map(([, body]) => [body.conversation, body.text]));",
                 at="#chat/c1", before=CUT)
    assert sent == [["c1", "Carry on where you stopped."]]
