"""The list of a project's prototypes, on the page: which are in play, the archive, opening one and moving one.

The real page runs in Node, as in `test_page_designs`. To see it, use `scripts/try_page.py prototypes`.
"""

import pytest
from designs_tools import a_set, played
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def before(id="shop/docs/drawings/12-refund", name="Refunds", versions=(1,), archived=False, by_hand=False, why="Ticket 12 is ready", keys="A"):
    """One from before, as the service tells of it."""
    return {"id": id, "name": name, "version": versions[-1], "kept": [], "where": id.split("/", 1)[1], "ticket": "12", "archived": archived,
            "why": why, "by_hand": by_hand, "sets": [
                {"id": f"before:p:{number}:{id}", "before": id, "project": "p", "name": name, "version": number, "pick": "", "says": "", "failed": {},
                 "designs": [{"key": key, "name": name if len(keys) == 1 else "", "line": "", "good": "", "bad": "", "look": [],
                              "file": f"docs/drawings/12-refund/v{number}.html", "sha": "abcdef0123", "place": f"v{number}{key}"} for key in keys]} for number in versions]}


def kept(archived=False, ids=("s1",), **more):
    return {"id": "kept:talk:The list", "name": "The list", "version": len(ids), "kept": list(ids), "sets": [], "where": "", "ticket": "",
            "archived": archived, "by_hand": False, "why": "No ticket says whether it's built", **more}


LIST = """
let told_ = { prototypes: all, problem: '' }; const opened = [], looks = [];
answers.prototypes = (path) => { looks.push(path); return told_; };
answers.prototype = (path) => { const q = Object.fromEntries(new URL(path, 'http://ae').searchParams); opened.push(q); return { problem: '', address: `/design/old-${q.place.slice(-1)}-word` }; };
answers.shelve = () => ({});
const list = () => el('prototypes'), rows = () => list().querySelectorAll('.proto').map((one) => one.textContent);
const show = async () => { el('protos').onclick(); await settle(); };
hears.then({ ...none(), rev: ++rev, projects: [{ id: 'p', rev, name: 'shop', folders: [{ path: '/ours/shop', repository: true, there: true }], settings: '' }] }); await settle();
"""


def shows(scenario, sets=(), all=()):
    return played(LIST + scenario, list(sets), all=list(all))


def test_what_is_in_play_comes_first_and_the_archive_is_closed_below():
    got = shows("""
        out.push([list().hidden, looks.length, el('protos').hidden]);
        await show(); out.push(list().hidden, rows(), list().textContent, looks);
    """, [a_set()], [kept(), before(versions=(1, 2)), before("shop/drawings/9-old", "Old one", archived=True, why="Ticket 9 is done")])
    assert got[0] == [True, 0, False]  # nothing is asked for before it's opened
    assert got[1] is False
    assert [one.split("version")[0] for one in got[2]] == ["The list", "Refunds", "Old one"]
    assert "version 2 · Ticket 12 is ready" in got[2][1] and "version 1 · Ticket 9 is done" in got[2][2]
    assert got[3].index("In play") < got[3].index("Refunds") < got[3].index("Archive: 1") < got[3].index("Old one")
    assert len(got[4]) == 1 and "project=p" in got[4][0]


def test_one_that_ae_keeps_opens_as_from_the_talk_and_leads_back_to_the_list():
    got = shows("""
        await show(); await click('The list', list());
        out.push(el('trying').hidden, names(), location.hash, opened.length);
        await pressed('Escape'); out.push(list().hidden, document.activeElement.textContent.startsWith('The list'));
    """, [a_set(), a_set("s2", 2)], [kept(ids=("s1", "s2"))])
    assert got[0] is False and got[1] == ["A"] and got[3] == 0
    assert got[4:] == [False, True]


def test_one_from_before_opens_at_its_newest_version_and_says_what_is_known_of_it():
    got = shows("""
        await show(); await click('Refunds', list());
        out.push([...opened], frames()[0].attrs.sandbox, el('tryname').textContent, el('about').textContent, stage().textContent);
        await word(frames()[0], 'opened'); await says_(frames()[0], { ae: 'left' });
        out.push(over().length, posts.filter(([path]) => !/seen|opened$/.test(path) || path.endsWith('design_opened')));
        el('tools').querySelector('select').onchange({ target: { value: 'before:p:1:shop/docs/drawings/12-refund' } }); await settle();
        out.push(opened.at(-1), el('about').textContent.includes('This is version 1. Version 2 is ready.'));
        await pressed('Escape'); out.push(list().hidden, document.activeElement.textContent.startsWith('Refunds'));
    """, [], [before(versions=(1, 2))])
    assert got[0] == [{"project": "p", "place": "v2A"}] and got[1] == "allow-scripts" and got[2] == "Refunds"
    for words in ("Ticket 12 is ready", "docs/drawings/12-refund/v2.html", "abcdef0", "changes nothing"):
        assert words in got[3], words
    for words in ("Good", "Bad", "Look at these first", "No agent has seen", "undefined", "null"):
        assert words not in got[3], words
    assert got[5:7] == [1, []]  # how it went isn't kept: nothing of ae's changes
    assert got[7:] == [{"project": "p", "place": "v1A"}, True, False, True]


def test_two_designs_of_one_version_from_before_are_told_apart():
    got = shows("""
        await show(); await click('Refunds', list()); out.push(names(), el('about').textContent.includes('Design A'));
        await click('B', el('tools')); out.push(names(), el('about').textContent.includes('Design B'));
    """, [], [before(keys="AB")])
    assert got == [["A"], True, ["A", "B"], True]


def test_moving_one_to_the_archive_and_back():
    got = shows("""
        await show(); told_ = { prototypes: [{ ...all[0], archived: true, by_hand: true }], problem: '' };
        await click('To the archive', list()); out.push(posts.at(-1), list().textContent, looks.length, el('tell').textContent); const where = document.activeElement.textContent;
        told_ = { prototypes: all, problem: '' };
        await click('Back in play', list()); out.push(posts.at(-1), rows().length, el('tell').textContent, where, document.activeElement.textContent);
    """, [], [before()])
    id = "shop/docs/drawings/12-refund"
    assert got[0] == ["/api/shelve", {"project": "p", "id": id, "archived": True}]
    assert "Nothing is in play" in got[1] and "You put it here" in got[1] and got[2] == 2 and "archive" in got[3]
    assert got[4] == ["/api/shelve", {"project": "p", "id": id, "archived": False}] and got[5] == 1 and "in play" in got[6]
    assert got[7:] == ["Archive: 1ShowClose", "To the archive"]  # the keyboard goes where the design went, also if that's closed


def test_one_in_the_archive_opens_too_and_leads_back_to_it():
    got = shows("""
        const shut = () => !('open' in list().querySelector('details').attrs); await show(); out.push(shut());
        list().querySelector('details').querySelector('summary').onclick(); await settle();
        await click('Refunds', list()); out.push(names());
        await pressed('Escape'); out.push(document.activeElement.textContent.startsWith('Refunds'), shut());
    """, [], [before(archived=True)])
    assert got == [True, ["A"], True, False]


def test_the_browser_s_own_back_leads_to_its_line_too():
    got = shows("""
        await show(); await click('Refunds', list()); location.hash = '#talk'; for (const run of heard.popstate) run(); await settle();
        out.push(el('trying').hidden, list().hidden, document.activeElement.textContent.startsWith('Refunds'), 'open' in list().querySelector('details').attrs);
    """, [], [before(archived=True)])
    assert got == [True, False, True, True]


def test_the_list_is_asked_for_again_once_ae_is_back():
    got = shows("""
        await show(); told_ = { prototypes: [{ ...all[0], why: 'Ticket 12 is done', archived: true }], problem: '' };
        answers.state = ((was) => () => { const all = was(); return { ...all, projects: all.projects.map((one) => ({ ...one, folders: [{ path: '/ours/shop', repository: true, there: true }] })) }; })(answers.state);
        await stops(); await passes(1600); await settle(); out.push(looks.length, list().textContent);
    """, [], [before()])
    assert got[0] == 2 and "Ticket 12 is done" in got[1]


def test_a_new_list_leaves_the_one_that_is_open_as_it_is():
    """A design was added to its version meanwhile. The one on the screen has no place for it."""
    got = shows("""
        told_ = { prototypes: all.slice(0, 1), problem: '' }; await show(); let come; answers.prototypes = () => new Promise((then) => { come = then; });
        await click('Close', list()); await show(); await click('Refunds', list());
        come({ prototypes: all.slice(1), problem: '' }); await settle(); out.push(el('trying').hidden, names(), el('tools').querySelectorAll('button').some((one) => one.textContent.startsWith('B')));
        await pressed('Escape'); await click('Refunds', list()); out.push(el('about').textContent.includes('Design A'));
    """, [], [before(), before(keys="AB")])
    assert got == [False, ["A"], False, True]


def test_an_empty_list_one_that_is_on_its_way_and_one_that_did_not_come():
    got = shows("""
        const usual = answers.prototypes; let come; answers.prototypes = () => new Promise((then) => { come = then; });
        await show(); out.push(list().textContent); come({ prototypes: [], problem: "ae can't read the tickets now." }); await settle(); out.push(list().textContent);
        await click('Close', list()); out.push(list().hidden, document.activeElement === el('protos'));
        answers.prototypes = () => { throw new Error('Something went wrong in ae.'); };
        await show(); out.push(list().textContent); answers.prototypes = usual;
        await click('Try again', list()); out.push(rows().length);
    """, [], [before()])
    assert "Looking" in got[0]
    assert "None yet" in got[1] and "can't read the tickets" in got[1]
    assert got[2:4] == [True, True]
    assert "couldn't be read" in got[4] and got[5] == 1


def test_the_address_of_one_from_before_opens_it_again():
    got = played("const opened = []; answers.prototypes = () => ({ prototypes: all, problem: '' });"
                 "answers.prototype = () => { opened.push(1); return { problem: '', address: '/design/old-A-word' }; };"
                 "location.hash = `#designs/${encodeURIComponent(all[0].sets[0].id)}/A`; await stops(); await passes(1600); for (const run of heard.popstate) run(); await settle();"
                 "out.push(el('trying').hidden, opened.length, el('tryname').textContent);", [], all=[before()])
    assert got == [False, 1, "Refunds"]


def test_someone_who_went_elsewhere_while_it_was_looked_for_stays_there():
    got = played("let come; answers.prototypes = () => new Promise((then) => { come = then; }); let there = '';"
                 "Object.defineProperty(location, 'hash', { get: () => there, set: (to) => { there = to; }, configurable: true });"
                 "there = `#designs/${encodeURIComponent(all[0].sets[0].id)}/A`; for (const run of heard.popstate) run(); await settle();"
                 "there = '#talk'; come({ prototypes: all, problem: '' }); await settle(); out.push(el('trying').hidden, there);", [], all=[before()])
    assert got == [True, "#talk"]


def test_one_that_was_opened_by_its_address_leads_back_to_the_list_as_it_is_only_there():
    got = played("answers.prototypes = () => ({ prototypes: all, problem: '' }); answers.prototype = () => ({ problem: '', address: '/design/old-A-word' });"
                 "hears.then({ ...none(), rev: ++rev, projects: [{ id: 'p', rev, name: 'shop', folders: [{ path: '/ours/shop', repository: true, there: true }], settings: '' }] }); await settle();"
                 "location.hash = `#designs/${encodeURIComponent(all[0].sets[0].id)}/A`; for (const run of heard.popstate) run(); await settle();"
                 "await pressed('Escape'); out.push(el('trying').hidden, el('prototypes').hidden, document.activeElement.textContent.startsWith('Refunds'));", [], all=[before()])
    assert got == [True, False, True]


def test_one_opened_in_the_talk_leads_back_to_the_talk_also_with_the_list_open():
    got = shows("""
        await show(); await click('Way A', el('log')); out.push(el('trying').hidden);
        await pressed('Escape'); out.push(el('trying').hidden, document.activeElement.textContent.includes('Try'), 'open' in list().querySelector('details').attrs);
    """.replace("Way A", "A."), [a_set()], [kept(archived=True)])
    assert got == [False, True, True, False]


def test_an_address_is_tried_again_if_ae_was_away_just_then():
    got = played("answers.prototype = () => ({ problem: '', address: '/design/old-A-word' }); answers.prototypes = () => { throw new TypeError('gone'); };"
                 "let there = `#designs/${encodeURIComponent(all[0].sets[0].id)}/A`; const was = there;"
                 "Object.defineProperty(location, 'hash', { get: () => there, set: (to) => { there = to; }, configurable: true }); const left = history.replaceState; const moved = []; history.replaceState = history.pushState = (_, __, to) => { moved.push(to); };"
                 "el('back').onclick(); await settle(); moved.length = 0; there = was; for (const run of heard.popstate) run(); await settle(); out.push(el('trying').hidden, moved.length);"
                 "answers.prototypes = () => ({ prototypes: all, problem: '' }); await stops(); await passes(1600); await settle(); out.push(el('trying').hidden);", [], all=[before()])
    assert got == [True, 0, False]
