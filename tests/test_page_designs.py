"""Designs in the talk, and the place to try them.

The real page runs in Node, with stand-ins for the document and for the frames. So this shows what's drawn, what's
opened and what happens on a press. It doesn't show how it looks, nor what a browser lets a design do: for that, open it
with `scripts/try_page.py designs`, and `hostile`.
"""

import json
import re
import subprocess
import sys

import pytest
from designs_tools import a_set, played
from test_page_rules import NODE, RULES

from ae.service.store import Store
from ae.service.web import Requests

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def test_a_card_for_each_design_and_what_nobody_has_seen():
    (first, text), later, posted = played("""
        out.push([names(log), log.textContent]);
        for (const one of frames(log)) await word(one, 'opened');
        out.push(log.textContent, failures());
    """, [a_set(pick="B", says="**B** is the quickest.")])
    assert first == ["A", "B", "C"]
    for words in ("Three to try: The list", "A. Way A", "What B is.", "Try C", "B is the quickest.",
                  "No agent has seen them. On this laptop you look yourself."):
        assert words in text and words in later
    assert posted == []  # there's nothing to tell


def test_one_design_has_no_letter_and_an_older_version_is_one_line():
    text, shown = played("out.push(log.textContent, names(log));", [a_set(keys="A"), a_set("s2", 2, "A")])
    assert "The list, version 1: Way A" in text and "Version 2 to try: The list" in text and "Try it" in text
    assert "A. Way" not in text
    assert shown == ["A"]  # the older one doesn't run by itself


def test_trying_one_at_a_time_opens_each_once_and_keeps_what_was_done_in_it():
    got = played("""
        await click('A. Way A', log);
        out.push([el('trying').hidden, el('talk').hidden, frames(log).length, names(), document.activeElement === el('tryname')]);
        const a = frames()[0]; await word(a, 'opened');
        await click('B Way B', el('tools')); await word(frames()[1], 'opened');
        await click('A Way A', el('tools'));
        out.push([names(), frames()[0] === a, stage().children.map((one) => one.hidden), asks.length]);
        out.push(el('about').textContent);
    """, [a_set(pick="A", says="It's the safe one.")])
    assert got[0] == [False, True, 0, ["A"], True]  # and those in the talk have stopped
    assert got[1] == [["A", "B"], True, [False, True, True], 5]  # three in the talk and two here
    for words in ("A. Way Athe lead's pick", "+", "Quick.", "−", "Small.", 'The lead: "It\'s the safe one."', "No agent has seen this",
                  "You look yourself".lower(), "Look at these first", "Press it.", "Made withshop's own colours and type.",
                  "It opened here, as far as it says itself."):
        assert words in got[2], words


def test_side_by_side_only_where_there_is_room():
    got = played("""
        await click('A. Way A', log); out.push(el('tools').textContent.includes('Side by side'));
        room = true; await click('Laptop', el('tools')); out.push(el('tools').textContent.includes('Side by side'));
        await click('Side by side'); out.push([names(), el('trying').dataset.way, el('sdo').textContent, el('tools').textContent]);
        await click('One at a time'); out.push([names(), stage().children.map((one) => one.hidden)]);
    """, [a_set()])
    assert got[:2] == [False, True]
    assert got[2][:3] == [["A", "B", "C"], "2", "No agent has seen this. 2 things to look at.About it"]
    assert "of laptop size: for the overall look, not for reading." in got[2][3]
    assert got[3] == [["A", "B", "C"], [False, True, True]]


def test_one_that_does_not_open_says_so_and_the_others_go_on():
    got = played("""
        await click('A. Way A', log); await word(frames()[0], 'opened');
        await click('B Way B', el('tools')); await word(frames()[1], 'failed', 'shops is not defined');
        out.push(over(), names(), failures(), el('trystate').textContent, el('about').textContent.includes("It doesn't open. The others do"));
        await click('Try again', stage()); out.push([over(), names()]);
        await word(frames()[1], 'opened'); out.push(over(), el('trystate').textContent);
    """, [a_set()])
    assert len(got[0]) == 1 and "This one doesn't open" in got[0][0] and "What it said itself: shops is not defined" in got[0][0]
    assert got[1:5] == [["A"], [{"set": "s1", "key": "B", "opened": False, "words": "shops is not defined"}],
                        "Two to try, and one that doesn't open", True]
    assert got[5:] == [[[], ["A", "B"]], [], "Three to try"]


def test_a_failure_that_ae_kept_shows_in_the_talk_and_is_tried_again_when_opened():
    got = played("""
        out.push(names(log), log.textContent);
        await click("doesn't openB. Way B", log); await word(frames()[0], 'opened'); out.push(failures());
    """, [a_set(failed={"B": "Oh"})])
    assert got[0] == ["A", "C"]
    assert "Two to try, and one that doesn't open: The list" in got[1] and "See what's wrong" in got[1]
    assert got[2] == [{"set": "s1", "key": "B", "opened": True, "words": ""}]


def test_silence_is_not_opened_and_neither_is_going_somewhere_else():
    got = played("""
        await click('A. Way A', log); await passes(9900); out.push(over().length);
        await passes(200); out.push(over(), names());
        await click('B Way B', el('tools')); await word(frames()[0], 'opened'); await says_(frames()[0], { ae: 'failed' }); out.push(over().length);
        frames()[0].onload(); await settle(); out.push(over().at(-1), names(), failures().map((one) => one.words));
    """, [a_set()])
    assert got[0] == 0 and "It said nothing for 10 seconds" in got[1][0] and got[2] == []
    assert got[3] == 1  # B's first word counts, and only A is shut
    assert "It went to another address" in got[4] and got[5] == []
    assert got[6] == ["It said nothing for 10 seconds.", "It went to another address, or began again by itself."]


def test_ae_s_own_page_around_it_says_that_it_left():
    got = played("await click('A. Way A', log); await word(frames()[0], 'opened'); await says_(frames()[0], { ae: 'left' });"
                 "out.push(over()[0], names(), failures().map((one) => one.words));", [a_set()])
    assert "It went to another address" in got[0] and got[1:] == [[], ["It went to another address, or began again by itself."]]


def test_that_the_browser_stopped_it_on_its_way_is_said_too():
    got = played("await click('A. Way A', log); await word(frames()[0], 'opened'); await says_(frames()[0], { ae: 'stopped' });"
                 "out.push(over()[0], names(), failures().map((one) => one.words));", [a_set()])
    assert "Your browser says that it stopped that" in got[0]
    assert got[1:] == [[], ["It tried to go to another address, and the browser stopped it."]]


def test_without_its_scripts_a_design_is_only_looked_at_and_a_failure_that_ae_kept_stays():
    got = played("""
        await passes(1000); for (const one of frames(log)) await word(one, 'shown');
        out.push(names(log), log.textContent);
        await click("doesn't openB. Way B", log); await word(frames()[0], 'shown'); await passes(20000);
        out.push(names(), over(), el('trystate').textContent, el('about').textContent, failures());
        await pressed('Escape'); out.push(names(log), log.textContent.includes("See what's wrong"));
    """, [a_set(failed={"B": "shops is not defined"})], holds=False)
    assert got[0] == ["A", "C"]
    assert "Two to look at, and one that doesn't open: The list" in got[1] and "Look at A" in got[1] and "to try" not in got[1]
    assert got[2:5] == [["B"], [], "Two to look at, and one that doesn't open"]
    for words in ("It didn't open the last time that its scripts ran.", "What ae kept of that: shops is not defined", "An empty one may need its scripts."):
        assert words in got[5], words
    assert got[6:] == [[], ["A", "C"], True]


def test_a_failure_stays_while_the_design_is_opened_again_and_goes_once_it_opened():
    got = played("""
        const state = () => out.push(el('trystate').textContent);
        await click("doesn't openB. Way B", log); state(); await word(frames()[0], 'opened'); state();
    """, [a_set(failed={"B": "Oh"})])
    assert got == ["Two to try, and one that doesn't open", "Three to try"]


def test_silence_without_its_scripts_is_not_kept_as_nothing_there_could_take_it_back():
    got = played("await passes(1000); await click('A. Way A', log); await passes(10100); out.push(over().length, failures());"
                 "await click('Try again', stage()); await word(frames()[0], 'shown'); out.push(over().length, el('trystate').textContent);", [a_set()], holds=False)
    assert got == [1, [], 0, "Three to look at"]


def test_one_that_was_closed_for_another_version_says_nothing_afterwards():
    """Also while ae still has to answer for the new one."""
    got = played("""
        await click('Open', log); await passes(9000);
        answers.design = () => new Promise(() => {});
        await click('See version 2', el('about')); out.push(names()); await passes(5000); out.push(failures());
        await pressed('Escape'); await passes(20000); out.push(failures());
    """, [a_set(), a_set("s2", 2)])
    assert got == [[], [], []]


def test_a_failure_reaches_ae_once_it_is_back_and_only_the_last_word_counts():
    got = played("""
        const usual = globalThis.fetch; let away = false, tries = 0;
        globalThis.fetch = async (path, how) => { const its = path.endsWith('design_opened'); if (away) { if (its) tries++; throw new Error('gone'); } if (its) sets[0].failed = { A: JSON.parse(how.body).words }; return usual(path, how); };
        await click('A. Way A', log); await click('B Way B', el('tools')); away = true;
        await word(frames()[0], 'failed', 'At first'); await stops(); await passes(4000);
        await click('A Way A', el('tools')); away = false; await click('Start it again', stage()); away = true;
        await word(frames()[0], 'failed', 'Oh'); out.push(tries > 1, failures(), over().length);
        away = false; await passes(1600); out.push(failures(), el('trystate').textContent);
        await passes(3000); out.push(failures().length); // B would go silent after that
    """, [a_set()])
    assert got[:3] == [True, [], 1]
    assert got[3] == [{"set": "s1", "key": "A", "opened": False, "words": "Oh"}]
    assert got[4] == "Two to try, and one that doesn't open" and got[5] == 1


def test_one_that_is_gone_says_what_ae_says():
    got = played("told = () => ({ problem: \"Its file isn't in commit 0000000.\", address: '' }); await click('A. Way A', log);"
                 "out.push(over(), names(), failures());", [a_set()])
    assert "Its file isn't in commit 0000000." in got[0][0] and got[1:] == [[], []]


def test_an_older_version_can_be_opened_and_says_that_there_is_a_newer_one():
    got = played("""
        await click('Open', log); out.push(frames()[0].attrs.src, el('about').textContent, stage().textContent);
        await click('See version 2', el('about')); out.push(frames().map((one) => one.attrs.src), el('about').textContent.includes('This is version'));
        el('tools').querySelector('select').onchange({ target: { value: 's1' } }); await settle(); out.push(frames()[0].attrs.src);
    """, [a_set(), a_set("s2", 2)])
    assert got[0] == "/design/s1-A-word#run" and "This is version 1. Version 2 is ready." in got[1] and "version 1" in got[2]
    assert got[3:] == [["/design/s2-A-word#run"], False, "/design/s1-A-word#run"]


def test_starting_again_the_whole_window_and_escape():
    got = played("""
        await click('A. Way A', log); const a = frames()[0]; await word(a, 'opened');
        await click('Start it again', stage()); out.push([names(), frames()[0] !== a]);
        await click('Whole window'); out.push(el('trying').dataset.whole);
        await pressed('Escape'); out.push([el('trying').dataset.whole, el('trying').hidden]);
        await pressed('Escape'); out.push([el('trying').hidden, el('talk').hidden, frames().length, document.activeElement.textContent.startsWith('A. Way A')]);
    """, [a_set()])
    assert got == [[["A"], True], "true", ["false", False], [True, False, 0, True]]


def test_what_was_looked_at_is_kept_in_the_browser():
    got = played("""
        await click('A. Way A', log); const tick = () => el('about').querySelectorAll('input')[1];
        tick().onchange(); await settle(); out.push('checked' in tick().attrs, JSON.parse(kept['ae-looked']));
        tick().onchange(); out.push(JSON.parse(kept['ae-looked']));
    """, [a_set()])
    assert got == [True, {"s1/A": [1]}, {"s1/A": []}]


def test_ae_away_for_a_moment_leaves_a_design_as_it_is():
    got = played("""
        await click('A. Way A', log); const a = frames()[0]; await word(a, 'opened');
        await stops(); await passes(1600); out.push(frames()[0] === a, over());
    """, [a_set()])
    assert got == [True, []]


def test_a_new_version_comes_while_an_older_one_is_tried():
    got = played("""
        await click('A. Way A', log); const a = frames()[0]; await word(a, 'opened');
        hears.then({ ...none(), rev: ++rev, design_sets: [newer], entries: [{ ...entries[0], id: 'e9', place: 9, design_set: 's2' }] }); await settle();
        out.push(frames()[0] === a, el('about').textContent.includes('Version 2 is ready.'));
    """, [a_set()], newer=a_set("s2", 2))
    assert got == [True, True]


# What `scripts/try_page.py` begins with


@pytest.fixture
def shown(home, monkeypatch, tmp_path, git):
    """The designs of one of its states, and what's sent for each."""
    monkeypatch.syspath_prepend(str(RULES.parents[4] / "scripts"))
    path = sys.path[:]
    import try_page

    from ae.service import designs

    sys.path[:] = path
    folder = tmp_path / "recipe-box"
    folder.mkdir()
    git("init", "-qb", "main", cwd=folder)
    store = Store(tmp_path / "ae.db")
    talk = store.make_project("recipe-box", [str(folder)])["conversation"]["id"]

    def of(state):
        kept = try_page.show_designs(store, talk, folder, state)
        return try_page, store, [(one, {each["key"]: designs.read(store, one["id"], each["key"]).decode() for each in one["designs"]
                                        if not (state == "unopened" and each["key"] == "C")}) for one in kept]  # that one isn't there

    yield of
    store.close()


@pytest.mark.git
@pytest.mark.parametrize("state", ["design", "designs", "versions", "unopened", "hostile"])
def test_each_state_to_try_has_designs_that_can_be_shown(shown, state):
    try_page, store, kept = shown(state)
    assert state in try_page.STATES and set(try_page.SETS) <= set(try_page.STATES)
    for one, pages in kept:
        assert not any(Requests(store, None).design(one["id"], key)["problem"] for key in pages)
        for text in pages.values():
            for script in re.findall(r"<script>(.*?)</script>", text, re.S):
                done = subprocess.run([NODE, "--check", "-"], input=script, capture_output=True, text=True, encoding="utf-8")
                assert done.returncode == 0, done.stderr
    if state == "unopened":  # so one doesn't open in any browser, also where no scripts run
        assert "isn't in commit" in Requests(store, None).design(kept[0][0]["id"], "C")["problem"]
    if state == "versions":
        assert "By aisle, version 2" in kept[1][1]["A"] and "version 2" not in kept[0][1]["A"]
        assert "only in the folder" not in json.dumps([pages for _, pages in kept])
