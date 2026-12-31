"""The settings on the page: what's shown, what's sent, and what comes of it.

The real page runs in Node, as in `test_page_designs`. What the service does with it is in `tests/gate/test_settings_page.py`.
To see it, use `scripts/try_page.py settings`.
"""

import pytest
from designs_tools import played
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

NASTY = "<img src=x onerror=alert(1)>"
TOOL = {"there": True, "install": "", "efforts": ["auto", "high"]}
LAPTOP = {
    "mark": "m1", "most": 6, "folder_note": "",
    "tools": [{**TOOL, "name": "claude", "label": "Claude Code", "models": ["auto", "opus"], "terminal": True},
              {**TOOL, "name": "codex", "label": "Codex", "models": ["auto"], "terminal": False}],
    "values": {"tool": "claude", "projects_folder": "~/Projects", "agents_at_once": "3", "claude.everyday.model": "mine", "claude.everyday.effort": "auto",
               "claude.reviews.model": "auto", "claude.reviews.effort": "high", "claude.risky.model": "auto", "claude.risky.effort": "high",
               "claude.permissions": "ask", "codex.everyday.model": "auto", "codex.everyday.effort": "auto", "codex.reviews.model": "auto",
               "codex.reviews.effort": "auto", "codex.risky.model": "auto", "codex.risky.effort": "high"},
}
SHOP = {
    "mark": "p1", "answered": True, "branches": ["main", "next"], "may_leave": True, "on_github": True, "has_gh": True, "origin": "someone/shop", "gone": "",
    "values": {"stays": "yes", "main": "main", "tickets": "files", "tickets_repo": "", "check_command": "make", "copy_env_files": "no",
               "install_dependencies": "yes", "lead_may_merge_small_fixes": "no"},
}
PAGE = """
let laptop = given, shop = its; const reads = [];
answers.settings = () => { reads.push('laptop'); return laptop; };
answers.project_settings = (path) => { reads.push(new URL(path, 'http://ae').searchParams.get('project')); return shop; };
const saves = () => posts.filter(([path]) => path.includes('/save_')).map(([path, given]) => [path.slice(5), given]);
answers.save_settings = () => { const { changed } = posts.at(-1)[1]; laptop = { ...laptop, mark: 'm2', values: { ...laptop.values, ...changed } }; return { saved: true, now: laptop }; };
answers.save_project = () => { const { changed } = posts.at(-1)[1]; shop = { ...shop, mark: 'p2', answered: true, values: { ...shop.values, ...changed } }; return { saved: true, now: shop }; };
const view = () => el('setview'), bar = () => el('setbar'), at = (f) => view().querySelector(`[data-f="${f}"]`);
const types = async (f, words) => { const box = at(f); box.value = words; box.oninput(); await settle(); };
const takes = async (f, value) => { const box = at(f); if (value !== undefined) box.value = value; box.onchange(); await settle(); };
const tab = (words) => click(words, el('settabs')), save = () => click('Save', bar());
el('prefs').onclick(); await settle();
"""


def shows(scenario, laptop=LAPTOP, shop=SHOP):
    return played(PAGE + scenario, [], given=laptop, its=shop)


def test_each_setting_of_this_laptop_and_its_tools_is_there():
    got = shows("""
        out.push(el('settings').hidden, el('app').attrs['data-view'], String(at('laptopprojects_folder').value), String(at('laptopagents_at_once').value), view().textContent);
        await tab('AI tools'); out.push(view().querySelectorAll('select').concat(view().querySelectorAll('input')).map((one) => one.attrs['data-f'].slice(6)), view().textContent, bar().textContent);
    """)
    assert got[:4] == [False, "settings", "~/Projects", "3"]
    assert "ae setup" in got[4] and "More than 6 counts as 6" in got[4]
    assert {one for one in LAPTOP["values"] if "." in one and "permissions" not in one} | {"claude.permissionsask", "claude.permissionsauto", "toolclaude", "toolcodex"} == set(got[5])
    assert "mine" in got[6]  # one that was put in the file by hand isn't lost by looking
    assert got[6].index("Risky work") < got[6].index("Only for agents in a terminal") < got[6].index("Permissions")
    assert "Nothing changed." in got[7]


def test_one_save_sends_only_what_was_changed_and_says_what_that_was():
    got = shows("""
        await types('laptopagents_at_once', '5'); await tab('AI tools'); await takes('laptopclaude.permissionsauto');
        await tab('Projects'); await types('pcheck_command', 'make test'); out.push(saves(), bar().textContent, el('prefs').textContent, [...reads]);
        await save(); out.push(saves(), bar().textContent, el('prefs').textContent);
        await types('pcheck_command', 'make'); await save(); out.push(saves().at(-1));
    """)
    assert got[0] == []
    assert "Agents at once: 3 > 5" in got[1] and "Claude Code: permissions: ask me > auto" in got[1] and "shop: Command that checks it: make > make test" in got[1]
    assert got[2] == "settings: not saved" and got[3] == ["laptop", "p"]  # it isn't read again under what they changed
    assert got[4] == [["save_settings", {"mark": "m1", "changed": {"agents_at_once": "5", "claude.permissions": "auto"}}],
                      ["save_project", {"project": "p", "agreed": [], "mark": "p1", "changed": {"check_command": "make test"}}]]
    assert got[5].startswith("Saved.") and "make > make test" in got[5] and "3 > 5" in got[5] and "Not saved yet" not in got[5]
    assert got[6] == "settings"
    assert got[7] == ["save_project", {"project": "p", "agreed": [], "mark": "p2", "changed": {"check_command": "make"}}]


def test_what_is_set_back_is_no_change_and_going_elsewhere_loses_nothing():
    got = shows("""
        await types('laptopagents_at_once', '5'); await types('laptopagents_at_once', '3'); out.push(bar().textContent);
        await types('laptopagents_at_once', '4'); el('setback').onclick(); await settle(); out.push(el('settings').hidden, el('prefs').textContent);
        el('prefs').onclick(); await settle(); out.push(String(at('laptopagents_at_once').value));
        await click('Put it back', bar()); out.push(String(at('laptopagents_at_once').value), el('prefs').textContent, saves());
    """)
    assert "Nothing changed." in got[0]
    assert got[1:] == [True, "settings: not saved", "4", "3", "settings", []]


def test_an_error_stands_by_its_field_and_what_was_typed_stays():
    got = shows("""
        await types('laptopagents_at_once', '0'); await tab('Projects');
        answers.save_settings = () => ({ wrong: { agents_at_once: 'Give a whole number, 1 or more.' } });
        await save(); const box = at('laptopagents_at_once');
        out.push(box.attrs['aria-invalid'], String(box.value), box.parent.parent.textContent, document.activeElement === box, bar().textContent);
        await types('laptopagents_at_once', '2'); out.push(bar().textContent);
    """)
    assert got[:2] == ["true", "0"] and "Give a whole number, 1 or more." in got[2] and got[3] is True
    assert "Not saved. Put right" in got[4] and "Saved." not in got[4]
    assert "Put right" not in got[5]


def test_when_the_file_changed_elsewhere_nothing_is_saved_until_it_was_read_again():
    got = shows("""
        await types('laptopagents_at_once', '5'); const usual = answers.save_settings;
        answers.save_settings = () => ({ elsewhere: 'These were changed elsewhere.' }); await save();
        out.push(bar().textContent, bar().querySelector('[data-f="savesettings"]').disabled ?? bar().querySelector('[data-f="savesettings"]').attrs.disabled);
        laptop = { ...laptop, mark: 'm9', values: { ...laptop.values, projects_folder: '~/Theirs' } }; answers.save_settings = usual;
        await click('Read them again', bar()); out.push(String(at('laptopprojects_folder').value), String(at('laptopagents_at_once').value)); await save(); out.push(saves().at(-1));
    """)
    assert "changed elsewhere" in got[0] and got[1] == ""
    assert got[2:4] == ["~/Theirs", "5"]
    assert got[4] == ["save_settings", {"mark": "m9", "changed": {"agents_at_once": "5"}}]


def test_what_has_to_be_asked_first_is_asked_and_a_no_saves_nothing():
    got = shows("""
        await tab('Projects'); await takes('pstaysno'); await takes('pticketsgithub'); await types('ptickets_repo', 'someone/shop');
        const usual = answers.save_project, both = ['Let its work go to GitHub?\\nIt can\\'t be taken back.', 'It is public.\\nMay AI tools read it?'];
        answers.save_project = () => (posts.at(-1)[1].agreed.length < 2 ? { asks: both } : usual());
        await save(); out.push(bar().textContent); await click('No, go back', bar()); out.push(bar().textContent, saves().length);
        await save(); await click('Yes, and save', bar()); out.push(bar().textContent); await click('Yes, and save', bar()); out.push(saves().at(-1)[1].agreed, bar().textContent);
    """)
    assert "shop: Let its work go to GitHub?" in got[0] and "taken back" in got[0]
    assert "Not saved yet" in got[1] and got[2] == 1
    assert "shop: May AI tools read it?" in got[3] and "It is public." in got[3]
    assert len(got[4]) == 2 and got[5].startswith("Saved.")


def test_while_its_work_stays_here_the_lead_cannot_be_let_merge():
    got = shows("""
        await tab('Projects'); const merge = () => at('plead_may_merge_small_fixes').attrs; out.push('disabled' in merge());
        await takes('pstaysno'); out.push('disabled' in merge()); await takes('plead_may_merge_small_fixes'); out.push(bar().textContent);
        await takes('pstaysyes'); out.push(bar().textContent);
    """)
    assert got[0] is True and got[1] is False
    assert "The lead merges small fixes: no > yes" in got[2] and "Nothing changed." in got[3]


def test_a_project_without_answers_or_without_a_repo():
    got = shows("""
        await tab('Projects'); out.push(view().textContent, bar().textContent); await click('Use them as they are', view()); await save(); out.push(saves(), view().textContent);
    """, shop={**SHOP, "answered": False, "mark": ""})
    assert "no answers from you yet" in got[0] and "Nothing changed." in got[1]
    assert got[2] == [["save_project", {"project": "p", "agreed": [], "mark": "", "changed": {}}]] and "no answers from you yet" not in got[3]
    got = shows("await tab('Projects'); out.push(view().textContent, view().querySelectorAll('input').length);", shop={"why_not": "It has no folder."})
    assert "It has no folder." in got[0] and got[1] == 0


def test_an_open_lead_is_named_as_it_keeps_what_it_began_with():
    session = "{ id: 's', rev: 9, conversation: 'talk', tool: 'claude', state: '%s', why: '' }"
    for state, named in (("ready", True), ("ended", False)):
        got = shows(f"""
            hears.then({{ ...none(), rev: ++rev, sessions: [{session % state}] }}); await settle(); await tab('AI tools'); out.push(view().textContent);
        """)[0]
        assert ("keeps what it began with: shop" in got and "/fresh" in got) is named


def test_without_ae_nothing_is_lost_and_nothing_can_be_saved():
    got = shows("""
        await types('laptopagents_at_once', '5'); await stops(); out.push(bar().textContent, 'disabled' in bar().querySelector('[data-f="savesettings"]').attrs, String(at('laptopagents_at_once').value));
    """)
    assert "ae isn't running" in got[0] and got[1:] == [True, "5"]


def test_what_is_in_the_files_is_text():
    got = shows(f"await tab('Projects'); await types('pcheck_command', {NASTY!r}); await save(); out.push(bar().textContent, bar().querySelectorAll('img').length + view().querySelectorAll('img').length);",
                shop={**SHOP, "values": {**SHOP["values"], "main": NASTY}, "branches": [NASTY]})
    assert NASTY in got[0] and got[1] == 0


def test_nothing_can_be_typed_while_it_saves_so_nothing_is_lost():
    got = shows("""
        await types('laptopagents_at_once', '5'); const usual = answers.save_settings; let then;
        answers.save_settings = async () => { await new Promise((done) => { then = done; }); return usual(); };
        await save(); out.push(view().inert, bar().textContent); await types('laptopprojects_folder', '~/Lost'); then(); await settle();
        out.push(view().inert, saves()[0][1].changed, bar().textContent, String(at('laptopprojects_folder').value));
    """)
    assert got[0] is True and "Saving..." in got[1]
    assert got[2] is False and got[3] == {"agents_at_once": "5"} and got[4].startswith("Saved.") and got[5] == "~/Projects"


@pytest.mark.parametrize("fails, words", [("throw new Error('No room on the disk.')", "No room on the disk."), ("return { why_not: 'It isn\\'t there.' }", "shop: It isn't there.")])
def test_why_it_was_not_saved_stays_on_screen_also_on_another_tab(fails, words):
    got = shows(f"""
        const really_ = fetch; globalThis.fetch = async (path, how) => {{ try {{ return await really_(path, how); }} catch (error) {{ return {{ ok: false, status: 400, json: async () => ({{ error: error.message }}) }}; }} }};
        await tab('Projects'); await types('pcheck_command', 'x'); await tab('General'); answers.save_project = () => {{ {fails}; }};
        await save(); out.push(bar().textContent, el('prefs').textContent); await tab('Projects'); await types('pcheck_command', 'y'); out.push(bar().textContent);
    """)
    assert f"Not saved. {words}" in got[0] and "make > x" in got[0] and got[1] == "settings: not saved"
    assert words not in got[2]


def test_where_work_is_on_it_says_what_goes_on_counting():
    switch = """{ id: 'sw', rev: 9, conversation: 'talk', project: 'p', kind: 'switch', state: 'answered', choices: ['yes'], asked: '2026-03-01T10:00:00Z', outcome: {},
        about: { repo: 'shop', checks: 'make old', setup: 'npm ci', lands: 'laptop', into: 'main' } }"""
    begin = f"""hears.then({{ ...none(), rev: ++rev, projects: [{{ id: 'p', rev, name: 'shop', folders: [], settings: 'shop' }}], switches: [{switch}] }}); await settle(); await tab('Projects');"""
    got = shows(begin + "out.push(view().textContent); await types('pcheck_command', 'make new'); await save(); out.push(bar().textContent, el('tell').textContent); await takes('pcopy_env_files'); await save(); out.push(bar().textContent);")
    for words in ("goes by your yes from then: it stays on this laptop, into main, checked with make old, got ready with npm ci", "switch work off and on again"):
        assert words in got[0]
    assert "Work is on in shop" in got[1] and "off and on again" in got[2] and "for what starts from now on" not in got[1]
    assert "for what starts from now on" in got[3]


def test_a_reload_asks_first_only_while_something_is_not_saved():
    assert shows("""
        let asked = 0; const leaves = () => heard.beforeunload.forEach((run) => run({ preventDefault() { asked += 1; } }));
        leaves(); out.push(asked); await types('laptopagents_at_once', '5'); leaves(); out.push(asked); await click('Put it back', bar()); out.push(document.activeElement.id); leaves(); out.push(asked);
    """) == [0, 1, "setname", 1]


BOTH = "await types('laptopagents_at_once', '5'); await tab('Projects'); await types('pcheck_command', 'make test'); "


@pytest.mark.parametrize("comes, says", [
    ("{ wrong: { check_command: 'Give it on one line.' } }", "Not saved. Put right"),
    ("{ elsewhere: 'Changed elsewhere.' }", "shop: Changed elsewhere."),
    ("{ why_not: 'It is gone.' }", "Not saved. shop: It is gone."),
    ("{ asks: ['May it?'] }", "shop: May it?"),
])
def test_when_one_of_two_is_saved_it_says_so_of_each_and_keeps_the_other(comes, says):
    got = shows(BOTH + f"""
        const usual = answers.save_project; answers.save_project = () => ({comes}); await save();
        out.push(bar().textContent, String(at('pcheck_command').value), el('prefs').textContent, laptop.values.agents_at_once);
        if (bar().textContent.includes('May it?')) {{ answers.save_project = usual; await click('Yes, and save', bar()); out.push(bar().textContent, saves().at(-1)[1].agreed, saves().length); }}
    """)
    assert says in got[0] and got[1:4] == ["make test", "settings: not saved", "5"]
    if "May it?" in says:
        assert "Agents at once: 3 > 5" in got[4] and "make > make test" in got[4] and got[5:] == [["May it?"], 3]
    else:
        assert "Saved." in got[0] and "Agents at once: 3 > 5" in got[0] and "Not saved yet:" in got[0] and "make > make test" in got[0]


def test_it_says_of_each_when_it_counts():
    got = shows("""
        await types('laptopagents_at_once', '5'); await save(); out.push(bar().textContent);
        await types('laptopagents_at_once', '4'); await tab('AI tools'); await takes('laptopclaude.permissionsauto'); await save(); out.push(bar().textContent);
        await tab('Projects'); await takes('pticketsgithub'); out.push(String(at('ptickets_repo').value)); await save(); out.push(bar().textContent, saves().at(-1)[1].changed);
    """)
    assert "This counts at once, also for what's open: Agents at once." in got[0] and "from now on" not in got[0]
    assert "at once, also for what's open: Agents at once. The rest counts for what starts from now on." in got[1]
    assert got[2] == "someone/shop" and "at once, also for what's open: shop: Its tickets; shop: The repo for its tickets." in got[3] and "from now on" not in got[3]
    assert got[4] == {"tickets": "github", "tickets_repo": "someone/shop"}


def test_choosing_files_again_leaves_no_repo_behind():
    assert "Nothing changed." in shows("await tab('Projects'); await takes('pticketsgithub'); await takes('pticketsfiles'); out.push(bar().textContent);")[0]


def test_the_keyboard_keeps_its_place_after_a_save_and_after_a_no():
    got = shows("""
        const place = () => document.activeElement.id || document.activeElement.attrs['data-f'];
        await types('laptopagents_at_once', '5'); await save(); out.push(place());
        await tab('Projects'); await types('pcheck_command', 'x'); const usual = answers.save_project; answers.save_project = () => ({ asks: ['May it?'] });
        await save(); await click('No, go back', bar()); out.push(place());
        answers.save_project = () => ({ elsewhere: 'Changed elsewhere.' }); await save(); out.push(place());
    """)
    assert got == ["setname", "savesettings", "setname"]


def test_a_project_that_is_gone_when_it_is_read_again_says_so_and_loses_nothing():
    got = shows("""
        await tab('Projects'); await types('pcheck_command', 'x'); answers.save_project = () => ({ elsewhere: 'Changed elsewhere.' }); await save();
        const was = shop; shop = { why_not: 'It is gone.' }; await click('Read them again', bar()); out.push(bar().textContent, view().textContent);
        shop = was; await tab('General'); await click('Put it back', bar()); await tab('Projects'); out.push(bar().textContent, String(at('pcheck_command').value));
    """)
    assert "shop: It is gone." in got[0] and "Changed elsewhere" not in got[0] and "> x" in got[0] and "It is gone." in got[1]
    assert "Nothing changed." in got[2] and got[3] == "make"


def test_what_ae_tidied_to_what_it_was_is_said_as_no_difference():
    got = shows("await types('laptopagents_at_once', '03'); answers.save_settings = () => ({ saved: true, now: laptop }); await save(); out.push(bar().textContent);")[0]
    assert "nothing was different" in got and "answers as they are" not in got and "counts" not in got


def test_an_error_goes_as_soon_as_its_field_is_changed():
    got = shows("""
        await types('laptopagents_at_once', '0'); answers.save_settings = () => ({ wrong: { agents_at_once: 'Give a whole number.' } }); await save();
        const box = at('laptopagents_at_once'); out.push(view().textContent.includes('Give a whole number.')); await types('laptopagents_at_once', '4');
        out.push(view().textContent.includes('Give a whole number.'), box.attrs['aria-invalid'] || '', at('laptopagents_at_once') === box);
    """)
    assert got == [True, False, "", True]
