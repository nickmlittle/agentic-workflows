"""A big screen (233): the work beside the talk from 1600 wide, and on the first page from 1100.

The real page runs in Node with the stand-ins of `test_page_bar`. Widths can't be measured there: what `look.css` says is
looked at here, and the page itself was measured in a browser. To see it: `scripts/try_page.py several`.
"""

import json
import re

import pytest
from test_page_bar import NOW, THREE, counted, fixing, going, one, reviewing, seen
from test_page_copy import entry
from test_page_look import CSS
from test_page_rules import NODE
from test_page_work import AGENTS, question, work

from ae.rules import workflow

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

WIDE = r"""
let wide_ = 1920; globalThis.matchMedia = (what) => { const [, way, at] = what.match(/(min|max)-width: (\d+)px/) || []; return { get matches() { return way === 'min' ? wide_ >= at : way === 'max' ? wide_ <= at : false; }, addEventListener() {} }; };
"""
SETS = r"""
$$('app').append($$('scroll'), $$('board'), $$('about1')); $$('board').append($$('cards')); $$('scroll').append($$('log'));
const cards = () => $$('cards').querySelectorAll('.piece').map((el) => el.attrs['aria-label']), card = (title) => $$('cards').querySelectorAll('.piece').find((el) => el.attrs['aria-label'] === title);
const clock = Date.now, later = () => { const to = Date.now() + 5000; Date.now = () => to; }, given = () => posts.filter(([name]) => name === 'answer').map(([, { decision, choices }]) => [decision, ...choices]);
const push = async (el) => { el.onclick({ target: el, detail: 1 }); await settle(); };
const hits = async (key, more = {}) => { let went = false; const e = { key, ...more, get defaultPrevented() { return went; }, preventDefault() { went = true; } }; const list = document.activeElement?.closest?.('.opts'); list?.onkeydown(e); if (!went) await document.hears_keydown(e); await settle(); return went; };
"""
MAY = {**question("permission", what="run"), "question": "make beds", "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}]}
ASKS = one("t1", "A till", {**going(), "decisions": [MAY]})


def big(scenario, *works, wide=1920, **more):
    return seen(f"wide_ = {wide};\n{SETS}\n{scenario}", *works, before=WIDE.replace("1920", str(wide)), **more)


# 3. At 1920 wide, opening a piece of work doesn't move the talk.


def within(wide):
    """The rules that count in a window of that width, as [selector, what it says]. All of them, not only what differs."""
    at, rules, depth, counts = 0, [], 0, [True]
    for found in re.finditer(r"([^{}]*)([{}])", CSS):
        text, mark = found[1].strip(), found[2]
        if mark == "}":
            if counts.pop() and at and text and not at.startswith("@"):
                rules.append((at, text))
            at = ""
            continue
        sizes = re.findall(r"(min|max)-width: (\d+)px", text) if text.startswith("@media") else []
        counts.append(counts[-1] and all(wide >= int(px) if way == "min" else wide <= int(px) for way, px in sizes))
        at = text
    return rules


@pytest.mark.parametrize("wide", [1600, 1920, 2560])
def test_opening_a_piece_of_work_does_not_move_the_talk(wide):
    """3. "At 1920 wide, opening a piece of work doesn't move the talk". Both have the same columns, and nothing in the talk
    looks another way for it. (Measured in a browser too.)"""
    rules = within(wide)
    columns = {view: [says for at, says in rules if f'[data-view="{view}"]' in at and "grid-template-columns" in says and "#agent" not in at][-1] for view in ("talk", "beside")}
    assert columns["talk"] == columns["beside"] and "var(--beside)" in columns["talk"]
    assert [at for at, _ in rules if "beside" in at and re.search(r"#(talk|head|lead|keys|scroll|dock)\b", at)] == []


def test_the_open_one_takes_the_place_of_the_cards_and_gives_it_back():
    """3. What's said and what's typed stay as they are, too."""
    out = big("""
        await hit(row('p')); types('say', 'And make it'); $$('scroll').scrollTop = 40;
        out.push([view(), $$('board').hidden, $$('agent').hidden, cards()]);
        await push(card('A bell').children[0]); out.push([view(), $$('board').hidden, $$('agent').hidden, $$('aname').textContent, $$('say').value, $$('scroll').scrollTop]);
        $$('aclose').onclick(); await settle(); out.push([view(), $$('board').hidden, $$('agent').hidden, cards(), $$('say').value]);
    """, *THREE)
    assert out == [["talk", False, True, ["A till", "A bell"]], ["beside", True, False, "A bell", "And make it", 40],
                   ["talk", False, True, ["A till", "A bell"], "And make it"]]


@pytest.mark.parametrize("wide, there", [(1599, False), (1600, True)])
def test_the_work_is_beside_the_talk_from_1600(wide, there):
    assert big("await hit(row('p')); out.push(!$$('board').hidden, cards());", *THREE, wide=wide) == [there, ["A till", "A bell"] if there else []]


# What a card says


def test_each_card_says_how_it_stands_who_is_at_it_and_its_steps():
    till, bell, lamp = big("""
        const all_ = (title) => { const one = card(title); return [one.querySelector('.how1').textContent, one.querySelector('.now1').textContent, one.querySelector('.path').children.map((el) => el.textContent), one.querySelectorAll('.tiny').length]; };
        out.push(all_('A till'), all_('A bell'), all_('A lamp'));
    """, *THREE)
    assert till[0] == "Building, 2 minutes in." and till[1] == "Builder: is starting" and till[2][:2] == ["Build", "-First review, not started"] and till[3] == 1
    assert bell[0] == "First review, tests running: 143 of 214." and bell[1].startswith("Reviewer: ") and bell[2][:2] == ["✓Build, done", "First review"]
    assert lamp[0] == "2 of 5 fixed." and lamp[3] == 1


def test_the_first_page_has_the_work_of_every_project_from_1100():
    scenario = "out.push(!$$('board').hidden, $$('boardhead').textContent, $$('cards').querySelectorAll('h4').map((el) => el.textContent), cards());"
    assert big(scenario, *THREE, wide=1100) == [True, "All the work3 at work", ["shop", "garden"], ["A till", "A bell", "A lamp"]]
    assert big(scenario, *THREE, wide=1099) == [False, "", [], []]


def test_with_nothing_going_on_it_says_so():
    assert big("await hit(row('p')); out.push($$('boardhead').textContent, $$('cards').textContent);") == [
        "Work in shopnobody at work", "Nothing is going on here. Work that you approve is shown here while it's built."]


def test_merged_work_is_a_line_below_the_cards():
    done = work("done", [], state="done", ended=NOW, tidied="yes")
    out = big("Date.now = () => Date.parse('2026-03-01T12:00:00Z'); await hit(row('p')); out.push(cards(), $$('cards').querySelectorAll('.lately li').map((el) => el.textContent.slice(0, -5)));", one("t1", "A till", done), THREE[1])
    assert out == [["A bell"], ["✓A till"]]


def test_what_was_merged_before_today_has_its_day():
    old = one("t9", "A till", work("done", [], state="done", ended=NOW, tidied="yes"))
    out = big("""
        Date.now = () => Date.parse('2026-03-02T12:00:00Z'); await hit(row('p')); out.push($$('cards').querySelector('.over').textContent, $$('cards').querySelector('.lately li').textContent.slice(0, 18));
    """, old)
    assert out == ["Merged", "✓A tillYesterday, "]


def test_an_agents_own_words_are_text_on_a_card():
    assert big("await hit(row('p')); out.push(cards(), $$('cards').querySelectorAll('img').length);", one("t1", "<img src=x>")) == [["<img src=x>"], 0]


def test_what_changes_with_the_time_draws_nothing_again():
    """So what they have open or marked in it stays, and nothing moves below the mouse."""
    out = big("""
        await hit(row('p')); const had = card('A bell'), line = () => had.querySelector('.how1').textContent; out.push(line());
        await change(then[0]); out.push(line(), card('A bell') === had);
    """, *THREE, then=[one("t2", "A bell", reviewing(checking=counted(200)))])
    assert out == ["First review, tests running: 143 of 214.", "First review, tests running: 200 of 214.", True]


# What needs the owner can be answered there


def test_a_question_is_answered_on_its_card():
    out = big("""
        await hit(row('p')); const one = card('A till'); out.push(one.className.includes('you'), one.textContent.includes('make beds'), one.querySelectorAll('.opts button').map((el) => el.textContent));
        await push(one.querySelectorAll('.opts button')[0]); out.push(given()); later(); await push(card('A till').querySelectorAll('.opts button')[0]); out.push(given());
    """, ASKS)
    assert out == [True, True, ["1.Yes, this once", "2.NoIt carries on without."], [], [["t1-q-permission-open", "yes"]]]


@pytest.mark.parametrize("where, counts", [("document.body", False), ("$$('scroll')", False), ("$$('cards')", False), ("card('A till').children[0]", True), ("card('A bell').children[0]", False)])
def test_a_number_only_answers_the_card_that_has_the_keyboard(where, counts):
    """From the talk it would be a yes to something that they may not even look at."""
    out = big(f"await hit(row('p')); later(); document.activeElement = {where}; await hits('1'); out.push(given().length);", ASKS, THREE[1])
    assert out == [int(counts)]


# Several that ask at once: a yes is only ever to the one it was given in

TWO = [one("t1", "A till", {**going(), "decisions": [MAY]}), one("t2", "A bell", {**going(), "decisions": [{**MAY, "question": "make tea"}]})]
QUIET = one("t1", "A till", {**going(), "decisions": [{**MAY, "state": "answered", "choices": ["yes"]}]})
WAYS = {"number": "answer_(title).focus(); await hits('1')", "enter or the mouse": "await push(answer_(title))"}


@pytest.mark.parametrize("way", WAYS)
@pytest.mark.parametrize("title, id", [("A till", "t1"), ("A bell", "t2")])
def test_with_two_cards_that_ask_only_the_one_theyre_in_is_answered(way, title, id):
    out = big(f"""
        const title = '{title}', answer_ = (title) => card(title).querySelectorAll('.opts button')[0];
        await hit(row('p')); later(); {WAYS[way]}; out.push(given());
    """, *TWO)
    assert out == [[[f"{id}-q-permission-open", "yes"]]]


@pytest.mark.parametrize("way", WAYS)
@pytest.mark.parametrize("before, then", [(TWO, QUIET), ([QUIET, TWO[1]], TWO[0])], ids=["went", "came"])
def test_just_after_another_card_came_or_went_nothing_is_answered(way, before, then):
    """What was below the finger or the mouse a moment ago is another question now."""
    out = big(f"""
        const title = 'A bell', answer_ = (title) => card(title).querySelectorAll('.opts button')[0];
        await hit(row('p')); later(); await change(then[0]); {WAYS[way]}; out.push(given(), card('A bell').textContent.includes('That came too soon'));
        later(); {WAYS[way]}; out.push(given());
    """, *before, then=[then])
    assert out == [[], True, [["t2-q-permission-open", "yes"]]]


@pytest.mark.parametrize("way", WAYS)
def test_just_after_a_card_moved_nothing_is_answered(way):
    """Also if only another one above it got a line more."""
    out = big(f"""
        const title = 'A bell', answer_ = (title) => card(title).querySelectorAll('.opts button')[0];
        await hit(row('p')); const line = card('A till').querySelector('.how1'), had = line.textContent;
        answer_(title).getBoundingClientRect = () => {{ const top = line.textContent === had ? 100 : 130; return {{ top, bottom: top + 20 }}; }}; $$('cards').getBoundingClientRect = () => ({{ top: 0, bottom: 900 }});
        card(title).querySelectorAll('.opts button')[1].getBoundingClientRect = () => ({{ top: 200, bottom: 220 }});
        await change(ones[0]); later(); await change(then[0]); {WAYS[way]}; out.push(given(), card(title).textContent.includes('That came too soon')); later(); {WAYS[way]}; out.push(given());
    """, one("t1", "A till", reviewing(checking=counted(143))), TWO[1], then=[one("t1", "A till", reviewing(checking=counted(200)))])
    assert out == [[], True, [["t2-q-permission-open", "yes"]]]


def test_after_an_answer_the_keyboard_is_at_none_of_the_others():
    out = big("""
        await hit(row('p')); later(); card('A till').querySelectorAll('.opts button')[0].focus(); await hits('1'); out.push(document.activeElement === $$('cards'));
        await change(then[0]); later(); await hits('1'); await hits('Enter'); out.push(given());
    """, *TWO, then=[QUIET])
    assert out == [True, [["t1-q-permission-open", "yes"]]]


LEADS = {**question("permission", what="run"), "id": "of-lead", "question": "make fire", "task": "", "conversation": "lead-p", "project": "p", "pick": [], "outcome": {},
         "options": [{"id": "yes", "label": "Yes", "detail": ""}, {"id": "no", "label": "No", "detail": ""}]}
ENTRY = json.dumps({**entry(9, "question", "lead", decision="of-lead"), "conversation": "lead-p"})


def test_when_the_question_on_a_card_goes_away_a_number_isnt_for_the_leads():
    """Answered in another window, say. The keyboard was in the card, so what they press next is never a yes to the lead."""
    out = big("""
        await hit(row('p')); hears.then({ ...none(), rev: ++rev, entries: [ENTRY] }); await settle(); out.push($$('log').querySelectorAll('.opts').length);
        later(); card('A till').querySelectorAll('.opts button')[0].focus(); await change(then[0]);
        out.push(document.activeElement === $$('cards')); later(); await hits('1'); out.push(given(), $$('say').value);
    """.replace("ENTRY", ENTRY), ASKS, then=[QUIET], asked=[LEADS])
    assert out == [1, True, [], ""]


def test_nor_when_the_question_of_the_work_thats_open_goes_away():
    out = big("""
        $$('agent').append($$('ahead'), $$('about1')); $$('ahead').append($$('aname')); await hit(row('p')); hears.then({ ...none(), rev: ++rev, entries: [ENTRY] }); await settle(); await push(card('A till').children[0]);
        later(); $$('about1').querySelectorAll('.opts button')[0].focus(); await change(then[0]);
        out.push(document.activeElement === $$('aname')); later(); await hits('1'); out.push(given());
    """.replace("ENTRY", ENTRY), ASKS, then=[QUIET], asked=[LEADS])
    assert out == [True, []]


def test_a_press_on_a_card_puts_the_keyboard_in_it():
    """So "1 to 2 answers at once" is true there. Without a question a number does nothing, and isn't written to the lead."""
    out = big("""
        await hit(row('p')); later(); out.push(card('A till').attrs.tabindex); card('A bell').focus(); await hits('1'); $$('cards').focus(); await hits('1'); out.push(given(), document.activeElement === $$('cards'));
        card('A till').focus(); await hits('1'); out.push(given().length);
    """, ASKS, THREE[1])
    assert out == ["-1", [], True, 1]


def test_a_number_on_the_first_page_still_opens_a_project():
    assert big("later(); document.activeElement = document.body; await hits('2'); out.push(given().length, view(), $$('name').textContent);", ASKS, THREE[2]) == [0, "talk", "garden"]


def test_escape_on_a_card_goes_to_the_box_and_stops_nobody():
    out = big("""
        await hit(row('p')); hears.then({ ...none(), rev: ++rev, sessions: [{ id: 's', rev, conversation: 'lead-p', state: 'working' }] }); await settle();
        card('A till').querySelectorAll('.opts button')[0].focus(); await hits('Escape'); out.push(posts.filter(([name]) => name === 'stop').length, document.activeElement === $$('say'));
        await hits('Escape'); out.push(posts.filter(([name]) => name === 'stop').length);
    """, ASKS)
    assert out == [0, True, 1]


def test_what_the_lead_asks_about_begun_work_is_only_in_its_talk():
    """Two lists for one question, and nobody knows which one a key is for."""
    again = {**question("work", title="A till", ticket="1", agreed={"what": "- A till", "right": [], "checks": "", "lands": "laptop"}, workflow=workflow.plan(AGENTS)), "options": []}
    out = big("await hit(row('p')); out.push(cards(), card('A till').querySelectorAll('.opts').length, card('A till').querySelector('.how1').textContent);", one("t1", "A till", {**going(), "decisions": [again]}))
    assert out == [["A till"], 0, "The lead asks you about this in the talk."]


def test_the_fix_is_said_on_the_card_as_in_the_bar():
    assert big("await hit(row('p')); out.push(card('A lamp').querySelector('.how1').textContent);", one("t3", "A lamp", fixing(5))) == ["5 of 5 fixed."]


# Around it


def test_the_work_opened_on_a_card_has_the_keyboard():
    """The card that was pressed isn't in view any more."""
    assert big("await hit(row('p')); const at_ = card('A bell').children[0]; at_.focus(); await push(at_); out.push(document.activeElement === $$('aname'));", *THREE) == [True]


def test_f6_goes_to_the_cards_too():
    assert big("$$('talk').append($$('scroll'), $$('say')); await hit(row('p')); $$('say').focus(); const seen_ = []; for (let i = 0; i < 3; i++) { await hits('F6'); seen_.push(document.activeElement.closest('.piece')?.attrs['aria-label']); } out.push(seen_.filter(Boolean));", THREE[1], ASKS) == [["A till"]]


def test_each_projects_name_has_a_line_of_its_own_on_a_phone():
    """A project without a repository had its name cut to one letter there."""
    says = [(at, what) for at, what in within(360) if at.startswith("#head")]
    assert any(at == "#head" and "flex-wrap: wrap" in what for at, what in says)
    assert not [at for at, _ in says if ":has(:is(#protos" in at]
