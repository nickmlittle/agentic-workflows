"""Changing a design from beside it, going back, and dropping the idea, on the page. How it looks is for a browser:
`scripts/try_page.py changed`."""

import pytest
from designs_tools import a_set, played, played_with
from test_page_designer import draws, drawing
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")
MIX = "B, but with A's list"
CHANGE = {"version": 2, "from": 1, "changes": "The list is A's: by aisle.", "stays": "B's way to choose the meals.", "unsure": "Onions are in three meals.",
          "words": MIX, "said": "m1", "begins": []}


def work(id="t1", state="done", change=None, **more):
    made = drawing(1 if change else 3, state=state, attempts=[draws("finished" if state == "done" else "going")], id=id, conversation="talk",
                   made=f"2026-03-0{id[-1]}T09:00:00Z", **more)
    made["task"]["agreed"] |= {"change": change} if change else {}
    return made


FIRST = a_set(task="t1", dropped=None)
SECOND = a_set("s2", 2, "A", task="t2", dropped=None)
OPEN = "await click('B. Way B', log); await word(frames()[0], 'opened');"


def test_what_they_write_beside_a_design_goes_to_the_lead_with_which_one_it_is():
    """Example 1 of the sign-off, on the page: you type "B, but with A's list" under the design."""
    posted, line, about, empty = played_with(OPEN + """
        el('tsay').value = mix; el('tsay').oninput(); el('tline').onsubmit({ preventDefault() {} }); await settle();
        out.push(posts.filter(([path]) => path.endsWith('/say')).map(([, given]) => [given.conversation, given.text, given.set, given.key]));
        out.push([el('tsay').value, el('tline').hidden, el('thint').hidden]);
        await comes({ entries: [{ ...entries.at(-1), id: 'q1', place: 60, kind: 'message', by: 'owner', text: mix, design_set: null, data: { looking: { set: 's1', key: 'B' } } },
          { ...entries.at(-1), id: 'q2', place: 61, kind: 'message', by: 'lead', text: 'Version 2. What changes: the list.', design_set: null }] });
        out.push(el('about').querySelector('.talked').textContent, el('tsay').placeholder);
    """, [FIRST], [work()], mix=MIX)
    assert posted == [["talk", MIX, "s1", "B"]] and line == ["", False, True]
    assert MIX in about and "Version 2. What changes: the list." in about and empty == "Such as: B, but with A's list"


def test_while_version_2_is_made_the_first_can_be_tried_and_says_so():
    state, about, none = played_with(OPEN + """
        out.push(el('trystate').textContent, el('about').textContent, el('sdo').textContent);
    """, [FIRST], [work(), work("t2", "going", CHANGE)])
    assert state == "Version 2 is being made" and none == ""
    assert "Version 2 is being made" in about and "Go on trying this one meanwhile. It stays." in about
    assert "Drop the idea" not in about and "Show me three" not in about


def test_version_2_says_what_changed_what_stays_and_what_is_not_sure_and_1_is_still_there():
    about, older, names_ = played_with("""
        await click('Way A', log); await word(frames()[0], 'opened'); out.push(el('about').textContent);
        el('tools').querySelector('select').onchange({ target: { value: 's1' } }); await settle();
        out.push(el('about').textContent, el('tools').textContent);
    """, [FIRST, SECOND], [work(), work("t2", change=CHANGE)])
    for words in (f'You said: "{MIX}"', f"Changed: {CHANGE['changes']}", f"Stays: {CHANGE['stays']}", f"Not sure: {CHANGE['unsure']}", "Show me three", "Drop the idea"):
        assert words in about, words
    assert "Show me three others" not in about
    assert "This is version 1. Version 2 is ready." in older and all(f"Way {key}" in names_ for key in "ABC")


def test_none_of_these_and_show_me_three_are_said_to_the_lead():
    posted, *_ = played_with(OPEN + """
        await click('None of these', el('sdo')); await click('Show me three others', el('about'));
        out.push(posts.filter(([path]) => path.endsWith('/say')).map(([, given]) => [given.text, given.set, given.key]));
    """, [FIRST], [work()])
    assert posted == [["None of these", "s1", "B"], ["Show me three others", "s1", "B"]]


ASKED = {"id": "d1", "rev": 1, "project": "p", "conversation": "talk", "kind": "question", "state": "open", "question": "What's wrong in all three?", "about": {"designs": "The list"},
         "options": [{"id": "much", "label": "Too much on the screen", "detail": ""}], "pick": [], "pick_why": "", "choices": None, "words": "", "asked": "x",
         "answered": None, "why": "", "outcome": {}, "many": False, "replaces": None}
# The lead's question comes, and time goes by, as a press right after something came is meant for what was there before
ASKS = "let later = 0; const real = Date.now; Date.now = () => real() + later;\nanswers.answer = () => ({ decision: { ...asked, state: 'answered', rev: 99 } });\n" + OPEN + """
    const writes = async (words) => { el('tsay').value = words; el('tsay').oninput(); el('tline').onsubmit({ preventDefault() {} }); await settle(); };
    const went = () => posts.filter(([path]) => /say|answer/.test(path));
    await comes({ decisions: [asked], entries: [{ ...entries.at(-1), id: 'q2', place: 90, kind: 'question', by: 'lead', design_set: null, decision: 'd1', data: {} }] }); later = 1000;
"""
NONE = {"text": "None of these", "data": {"looking": {"set": "s1", "key": "B"}}}


@pytest.mark.parametrize("how, given", [
    ("await click('Too much on the screen', el('about'));", {"decision": "d1", "choices": ["much"], "words": ""}),
    ("await writes('Far too much text in each');", {"decision": "d1", "words": "Far too much text in each"})], ids=["a press", "written below"])
def test_the_leads_question_about_it_is_answered_beside_the_design(how, given):
    about, dock, posted, line = played_with(ASKS + f"out.push(el('about').querySelector('.talked').textContent, el('sdo').textContent); {how} out.push(went(), el('tsay').value);",
                                            [FIRST], [work()], [NONE], asked=ASKED)
    assert about.count("What's wrong in all three?") == 1 and "None of these" in about and "Or write it below." in about and dock == ""
    assert posted == [["/api/answer", given]] and line == ""


def test_the_question_stays_beside_it_whatever_else_was_said_there():
    about = played_with(ASKS + """
        await comes({ entries: [{ ...entries.at(-1), id: 'q3', place: 91, kind: 'message', by: 'owner', text: 'Show me three others', decision: null, data: { looking: { set: 's1', key: 'B' } } }] });
        out.push(el('about').textContent);""", [FIRST], [work()], [NONE], asked=ASKED)[0]
    assert about.count("What's wrong in all three?") == 1


@pytest.mark.parametrize("before", [{"text": "What else is ready?"}, {"text": "Make B bigger", "data": {"looking": {"set": "s1", "key": "B"}}}],
                         ids=["asked in the talk", "asked after words about a design"])
def test_what_is_written_beside_a_design_answers_no_question_about_something_else(before):
    about, posted, hint, line, dock, later = played_with(ASKS + """
        out.push(el('about').textContent); await writes('yes'); out.push(went(), el('thint').textContent, el('tsay').value); await writes('Bigger words, please'); out.push(el('sdo').textContent, went());
    """, [FIRST], [work()], [before], asked={**ASKED, "about": {}})
    assert "Or write it below." not in about and posted == [] and "Answer it there" in hint and line == "yes"
    assert "None of these" in dock and [(path, given["text"]) for path, given in later] == [("/api/say", "Bigger words, please")]


def test_none_of_these_can_not_be_sent_twice():
    posted, waits, working = played_with(OPEN + """
        answers.say = () => ({ entry: { id: 'new' } });
        const button = [...el('sdo').querySelectorAll('button')].find((one) => one.textContent === 'None of these'); button.onclick(); button.onclick(); await settle();
        out.push(posts.filter(([path]) => path.endsWith('/say')).length, el('sdo').textContent + el('about').textContent);
        session = { ...session, rev: 9, state: 'turn' };
        await comes({ sessions: [session], entries: [{ ...entries.at(-1), id: 'new', place: 60, kind: 'message', by: 'owner', text: 'None of these', design_set: null, state: 'waiting', data: { looking: { set: 's1', key: 'B' } } }] });
        out.push(el('sdo').textContent);
    """, [FIRST], [work()])
    assert posted == 1 and "None of these" not in waits and "Show me three" not in waits and "None of these" not in working


def test_what_they_wrote_is_told_with_the_design_that_was_there_as_they_wrote():
    posted, line = played_with(OPEN + """
        el('tsay').value = 'Make this bigger'; el('tsay').oninput();
        await click('C Way C', el('tools')); el('tline').onsubmit({ preventDefault() {} }); await settle();
        out.push(posts.filter(([path]) => path.endsWith('/say')).map(([, given]) => [given.text, given.key]), el('tsay').value);
    """, [FIRST], [work()])
    assert posted == [["Make this bigger", "B"]] and line == ""


def test_it_is_kept_until_it_is_sent_and_never_sent_twice():
    """The answer of ae is lost, and they press Enter again. What they add meanwhile stays."""
    kept_, same, line = played_with(OPEN + """
        let lose = true, go; answers.say = () => { if (lose) throw new Error('gone'); return new Promise((then) => { go = () => then({ entry: { id: 'new' } }); }); };
        const enter = async () => { el('tline').onsubmit({ preventDefault() {} }); await settle(); };
        el('tsay').value = mix; el('tsay').oninput(); await enter(); out.push(Object.values(JSON.parse(localStorage.getItem('ae-drafts'))));
        lose = false; await comes({}); await enter(); await enter(); el('tsay').value = `${mix} And more`; el('tsay').oninput(); go(); await settle();
        const said = posts.filter(([path]) => path.endsWith('/say')); out.push([said.length, new Set(said.map(([, given]) => given.once)).size], el('tsay').value);
    """, [FIRST], [work()], mix=MIX)
    assert kept_ == [MIX] and same == [2, 1] and line == "And more"


def test_what_was_sent_in_one_talk_hides_nothing_beside_the_designs_of_another():
    dock = played_with(OPEN + """
        answers.say = () => ({ entry: { id: 'never' } }); await click('None of these', el('sdo')); out.push(el('sdo').textContent);
        await comes({ conversations: [{ id: 'other', rev: 9, project: 'p', seen: 99 }], design_sets: [{ ...sets[0], id: 's9', rev: 9, conversation: 'other', name: 'Another', task: 't9' }], tasks: [{ ...works[0].task, id: 't9', rev: 9, conversation: 'other', title: 'Another' }] });
        location.hash = '#designs/s9/A'; for (const run of heard.popstate) run(); await settle(); out.push(el('sdo').textContent, el('tryname').textContent);
    """, [FIRST], [work()])
    assert dock[0] == "" and "None of these" in dock[1] and dock[2] == "Another"


def test_what_could_not_be_sent_stays_in_the_line():
    line = played_with(OPEN + """
        answers.say = () => { throw new Error('gone'); };
        el('tsay').value = mix; el('tsay').oninput(); el('tline').onsubmit({ preventDefault() {} }); await settle();
        out.push([el('tsay').value, el('thint').hidden]);
    """, [FIRST], [work()], mix=MIX)[0]
    assert line == [MIX, False]


def test_on_a_phone_where_the_rest_is_folded_away_it_says_so_beside_the_line():
    small = "globalThis.matchMedia = () => ({ matches: true, addEventListener() {} });\n"
    docks = [played_with(OPEN + "out.push(el('sdo').textContent);", [its], works, before=small)[0]
             for its, works in ((FIRST, [work()]), (FIRST, [work(), work("t2", "going", CHANGE)]), ({**FIRST, "dropped": "x"}, [work()]))]
    assert "No agent has seen this." in docks[0] and "Version 2 is being made." in docks[1] and "This idea was dropped." in docks[2]


# Dropping it


def test_the_idea_is_dropped_with_a_press_and_picked_up_again_beside_the_design():
    posted, state, about, line = played_with(OPEN + """
        await click('Drop the idea', el('about'));
        await comes({ design_sets: [{ ...sets[0], rev: 9, dropped: '2026-03-02T10:00:00Z' }], entries: [{ ...entries.at(-1), id: 'q1', place: 60, kind: 'note', by: 'owner', design_set: 's1', data: { how: 'dropped', on: '' } }] });
        out.push(posts.at(-1), el('trystate').textContent, el('about').textContent, el('tline').hidden);
        await click('Pick it up again', el('about')); out.push(posts.at(-1));
    """, [FIRST], [work()])[:4]
    assert posted == ["/api/drop_designs", {"set": "s1"}] and state == "Dropped" and line is True
    assert "You dropped this idea" in about and "Nothing was built. You can still try the designs." in about


def note(how, by="owner", **data):
    return {"kind": "note", "by": by, "design_set": "s1", "data": {"how": how, **data}}


def test_the_talk_says_that_the_lead_dropped_it_and_on_which_words_with_the_way_back_beside_it():
    text, posted = played_with("""
        out.push(log.textContent); await click('Pick it up again', log); out.push(posts.at(-1));
    """, [{**FIRST, "dropped": "2026-03-02T10:00:00Z"}], [work()], [note("dropped", "lead", on="Forget it")])
    assert 'The lead dropped "The list", as you wrote: "Forget it". Nothing was built. The designs stay in' in text
    assert posted == ["/api/pick_up", {"entry": "m50"}]


def test_beside_the_design_there_is_one_way_back_and_not_two():
    about = played_with(OPEN + "out.push(el('about').textContent);", [{**FIRST, "dropped": "2026-03-02T10:00:00Z"}], [work()], [
        {"text": "Forget it", "data": {"looking": {"set": "s1", "key": "B"}}}, note("dropped", "lead", on="Forget it")])[0]
    assert about.count("Pick it up again") == 1 and "Forget it" in about and "The lead dropped this idea" in about


def test_once_it_is_picked_up_no_note_offers_that_any_more():
    text = played_with("out.push(log.textContent);", [FIRST], [work()], [note("dropped", on=""), note("picked up")])[0]
    assert 'You dropped "The list".' in text and "Pick it up again" not in text and 'You picked "The list" up again.' in text


def test_picked_up_it_says_which_version_is_begun_again():
    text = played_with("out.push(log.textContent);", [FIRST], [work()], [note("picked up", version=2)])[0]
    assert "Version 2, which was being made, is begun again." in text and "just as you left it" not in text


@pytest.mark.parametrize("change, words, button", [(None, 'You dropped "The list". Nothing was built.', "Pick it up again"),
                                                   (CHANGE, 'You left version 2 of "The list". The earlier ones stay.', "Make it after all")])
def test_a_designer_that_was_stopped_can_begin_again_from_the_talk(change, words, button):
    its = {"kind": "note", "data": {"how": "dropped", "on": "", "task": "t2", "name": "The list", "version": 2 if change else 1}}
    text, posted = played_with(f"out.push(log.textContent); await click({button!r}, log); out.push(posts.at(-1));", [FIRST] if change else [],
                               [*([work()] if change else []), work("t2", "dropped", change)], [its])
    assert words in text and posted == ["/api/pick_up", {"entry": "m50"}]


# Going back


def test_an_older_version_that_the_lead_shows_again_is_on_the_screen_at_once():
    before, after = played_with("""
        await click('Way A', log); out.push(el('about').textContent);
        await comes({ entries: [{ ...entries.at(-1), id: 'q1', place: 61, kind: 'note', by: 'lead', design_set: 's1', data: { how: 'shown', key: 'C' } }] });
        out.push(el('about').textContent);
    """, [FIRST, SECOND], [work(), work("t2", change=CHANGE)])
    assert "C. Way C" not in before and "C. Way C" in after and "This is version 1" in after


def test_but_not_while_they_write_about_the_one_that_is_there():
    before, after = played_with("""
        await click('Way A', log); el('tsay').value = 'Bigger'; el('tsay').oninput();
        await comes({ entries: [{ ...entries.at(-1), id: 'q1', place: 61, kind: 'note', by: 'lead', design_set: 's1', data: { how: 'shown', key: 'C' } }] });
        await comes({ entries: [{ ...entries.at(-1), id: 'q2', place: 62, kind: 'message', by: 'lead', text: 'Hm', design_set: null, data: {} }] }); // and it stays offered
        out.push(el('about').textContent); await click('See version 1', el('about')); out.push(el('about').textContent);
    """, [FIRST, SECOND], [work(), work("t2", change=CHANGE)])
    assert "C. Way C" not in before and "The lead went back to version 1" in before
    assert "C. Way C" in after and "The lead went back" not in after


def test_and_stands_in_the_talk_with_a_way_to_open_it():
    text, name = played_with("""
        out.push(log.textContent); await click('Open it', log); out.push(el('about').textContent);
    """, [FIRST, SECOND], [work(), work("t2", change=CHANGE)], [note("shown", "lead", key="B")])
    assert 'Back to version 1 of "The list", B. Way B. The later ones stay.' in text and "B. Way B" in name


# What no designer of ae's made


def test_one_that_no_designer_made_has_no_line_and_nothing_to_drop():
    hidden, about = played(OPEN + "out.push(el('tline').hidden, el('about').textContent);", [a_set()])
    assert hidden and "Drop the idea" not in about and "Show me three" not in about
