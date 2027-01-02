"""Settings on the new screens (ticket 346), as the real page runs them (in Node, with the stand-ins of `test_page_copy`).

The four examples of the sign-off are the first tests. What ae does with a save is in `tests/gate/test_settings_page.py`.
"""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_new import SETUP
from test_page_now import NEW
from test_page_rules import NODE, NODE_MAY_TAKE

NASTY = "<img src=x onerror=alert(1)>"
TOOL = {"there": True, "install": "", "efforts": ["auto", "high"]}
LAPTOP = {
    "mark": "m1", "most": 6, "folder_note": "",
    "tools": [{**TOOL, "name": "claude", "label": "Claude Code", "models": ["auto", "opus"], "terminal": True},
              {**TOOL, "name": "codex", "label": "Codex", "models": ["auto"], "terminal": False}],
    "values": {"tool": "claude", "projects_folder": "~/Projects", "agents_at_once": "3", "claude.everyday.model": "mine", "claude.everyday.effort": "auto",
               "claude.reviews.model": "auto", "claude.reviews.effort": "high", "claude.risky.model": "auto", "claude.risky.effort": "high",
               "claude.permissions": "ask", "codex.everyday.model": "auto", "codex.everyday.effort": "auto", "codex.reviews.model": "auto",
               "codex.reviews.effort": "auto", "codex.risky.model": "auto", "codex.risky.effort": "high",
               "reviewers": "codex,claude", "review_out": "next"},
}
SHOP = {
    "mark": "p1", "answered": True, "branches": ["main", "next"], "may_leave": True, "on_github": True, "has_gh": True, "origin": "someone/shop", "gone": "",
    "values": {"stays": "yes", "main": "main", "tickets": "files", "tickets_repo": "", "check_command": "make", "copy_env_files": "no",
               "install_dependencies": "yes", "lead_may_merge_small_fixes": "no"},
}


pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

PAGE = r"""
let laptop = given.laptop, shops = given.shops; const reads = [];
const asked = (path) => new URL(path, 'http://ae').searchParams.get('project');
answers.state = () => ({ ...none(), rev, problem: '', ...given.state,
  projects: Object.keys(shops).map((id) => ({ id, rev: 1, name: id === 'p' ? 'shop' : id, folders: [], settings: id === 'p' ? 'shop' : id })) });
answers.settings = () => { reads.push('laptop'); return laptop; };
answers.project_settings = (path) => { reads.push(asked(path)); return shops[asked(path)]; };
answers.save_settings = () => { const { changed } = posted.at(-1)[1]; laptop = { ...laptop, mark: 'm2', values: { ...laptop.values, ...changed } }; return { saved: true, now: laptop }; };
answers.save_project = () => { const { project, changed } = posted.at(-1)[1]; const was = shops[project]; shops[project] = { ...was, mark: 'p2', answered: true, values: { ...was.values, ...changed } }; return { saved: true, now: shops[project] }; };
const saves = () => posted.filter(([name]) => name.startsWith('save_'));
const el = (id) => document.getElementById(id), screens = () => el('screens');
// What's opened beside the list, and the list where nothing is.
const view = () => screens().querySelector('.pane .read') || screens().querySelector('.screen .scroll');
const bar = () => screens().querySelector('.savebar') || new El('div'), head = () => screens().querySelector('.pane .head');
const rows = () => screens().querySelector('.screen .scroll');
const field = (f) => view().querySelector(`[data-f="${f}"]`), byF = (f) => document.querySelector(`[data-f="${f}"]`);
const types = async (f, words) => { const box = field(f); box.value = words; box.oninput(); await settle(); };
// As a browser does: a radio or a tick has changed by the time the page hears of it.
const takes = async (f, value) => { const box = field(f); if (value !== undefined) box.value = value; else if (box.type === 'radio') box.checked = true; else box.checked = !box.checked; box.onchange(); await settle(); };
const goes = async (hash) => { const was = `http://ae/new/index.html${location.hash}`; location.hash = hash; for (const run of heard.hashchange) run({ oldURL: was }); await settle(); receipt?.(); await settle(); };
const hit = async (f) => { const one = byF(f); if (!one) throw new Error(`no ${f} in ${document.body.textContent}${view().textContent}${bar().textContent}`); await one.onclick({}); await settle(); };
const save = () => hit('savesettings');
const shut = async () => { screens().querySelector('.pane .head .back').onclick({}); await settle(); };
const esc = async () => { for (const run of heard.keydown) run({ key: 'Escape', target: document.activeElement, preventDefault() {} }); await settle(); };
const enter = async (f) => { field(f).happen('keydown', { key: 'Enter' }); await settle(); };
"""


def shows(scenario, at="#settings/general", laptop=LAPTOP, shops=None, state=None, phone=False, before=""):
    given = {"laptop": laptop, "shops": shops if shops is not None else {"p": SHOP}, "state": state or {}}
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": {}, "at": at, "phone": phone, "given": given}.items())
    code = f"{BROWSER}{names}{SETUP}{PAGE}{before}\nconst out = [];\nawait import({(NEW.parent / 'mode.js').as_uri()!r}); await import({(NEW / 'page.js').as_uri()!r}); await settle(); await settle();\n" \
           f"{scenario}\nprocess.stdout.write(JSON.stringify(out)); process.exit(0);"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


# The sign-off's examples.


@pytest.mark.parametrize("phone", [False, True])
def test_on_a_laptop_or_phone_you_can_change_any_setting_shown_without_going_to_the_old_page(phone):
    got = shows("""
        const names = () => view().querySelectorAll('input').concat(view().querySelectorAll('select')).map((one) => one.getAttribute('data-f'));
        out.push(names());
        await goes('#settings/tools'); out.push(names());
        await goes('#settings/projects/p'); out.push(names());
        out.push(view().querySelectorAll('a').concat(bar().querySelectorAll('a')).map((one) => one.getAttribute('href')));
        // One on each tab, saved from here.
        await takes('pticketsgithub'); await goes('#settings/tools'); await takes('laptopclaude.everyday.effort', 'high');
        await goes('#settings/general'); await types('laptopagents_at_once', '5'); await save(); out.push(saves().map(([name, body]) => [name, body.changed]));
    """, phone=phone)
    general, tools, project = (set(one) for one in got[:3])
    assert general == {"modedark", "modelight", "modesystem", "laptopagents_at_once", "laptopprojects_folder"}
    assert tools == {"laptopreviewerscodex,claude", "laptopreviewersclaude,codex", "laptopreview_outnext", "laptopreview_outwait",
                     "laptoptoolclaude", "laptoptoolcodex", "laptopcodex.everyday.effort", "laptopcodex.risky.effort", "laptopcodex.reviews.effort",
                     *(f"laptopclaude.{work}.{part}" for work in ("everyday", "risky", "reviews") for part in ("model", "effort"))}
    assert project == {"pstaysyes", "pstaysno", "pticketsfiles", "pticketsgithub"}  # nothing to type
    assert got[3] == []
    assert sorted(got[4]) == sorted([["save_project", {"tickets": "github", "tickets_repo": "someone/shop"}],
                                     ["save_settings", {"claude.everyday.effort": "high", "agents_at_once": "5"}]])


def test_you_change_who_reviews_save_and_reload_and_its_still_changed():
    got = shows("""
        await takes('laptopreviewersclaude,codex'); await save(); out.push(saves(), bar().textContent, laptop);
    """, at="#settings/tools")
    assert got[0] == [["save_settings", {"mark": "m1", "changed": {"reviewers": "claude,codex"}}]]
    assert got[1].startswith("Saved.") and "It counts from the next review." in got[1] and "Reviews by: Codex → Claude Code" in got[1]
    # A reload is a new page over what ae kept.
    got = shows("out.push(Boolean(field('laptopreviewersclaude,codex').checked), Boolean(field('laptopreviewerscodex,claude').checked), bar().textContent);",
                at="#settings/tools", laptop=got[2])
    assert got == [True, False, ""]


@pytest.mark.parametrize("phone", [False, True])
def test_an_unsaved_change_shows_as_unsaved_on_a_phone_too_and_doesnt_count(phone):
    got = shows("""
        out.push(bar().textContent);
        await types('laptopagents_at_once', '5'); out.push(bar().textContent, rows().textContent, view().textContent, document.querySelector('nav.side').textContent, (document.querySelector('nav.tabbar')?.textContent ?? ''), saves());
        await goes('#now'); out.push(document.querySelector('nav.side').textContent, (document.querySelector('nav.tabbar')?.textContent ?? ''));
        out.push(document.querySelector('nav.tabbar ul.menu').textContent);
        await goes('#settings/general'); out.push(String(field('laptopagents_at_once').value));
        await hit('putback'); out.push(String(field('laptopagents_at_once').value), bar().textContent, document.querySelector('nav.side').textContent, (document.querySelector('nav.tabbar')?.textContent ?? ''), saves());
    """, phone=phone)
    empty, said, tabs, form, side, phone_bar, sent, side_away, bar_away, more, kept, back, after, side_after, bar_after, sent_after = got
    assert empty == "" and "Not saved yet" in said and "Agents at once: 3 → 5" in said
    assert "not saved" in tabs and "not saved" in form and "Settingsnot saved" in side and phone_bar == "" and sent == []  # no bar on Settings
    assert "Settingsnot saved" in side_away and "Settingsnot saved" in bar_away and "Settingsnot saved" in more
    assert kept == "5" and back == "3" and after == "" and "not saved" not in side_after + bar_after and sent_after == []


@pytest.mark.parametrize("folder", ["Projects", "./code"])
def test_a_projects_folder_that_isnt_a_full_path_is_refused_and_it_says_why(folder):
    got = shows(f"""
        answers.save_settings = () => ({{ wrong: {{ projects_folder: 'Give the whole path, or start it with ~.' }} }});
        await types('laptopprojects_folder', {folder!r}); await save();
        const box = field('laptopprojects_folder');
        out.push(box.attrs['aria-invalid'], String(box.value), view().textContent, document.activeElement === box, bar().textContent);
    """)
    assert got[:2] == ["true", folder] and "Give the whole path, or start it with ~." in got[2] and got[3] is True
    assert "Not saved. Put right" in got[4] and "Saved." not in got[4]


# The rest of v3.


def test_auto_says_what_you_get_and_codex_has_no_model_to_choose():
    got = shows("""
        out.push(view().querySelectorAll('select').map((one) => [one.getAttribute('data-f'), one.querySelectorAll('option')[0].textContent]), view().textContent);
    """, at="#settings/tools")
    reads = dict(got[0])
    assert reads["laptopclaude.everyday.model"] == "auto (sonnet)" and reads["laptopclaude.everyday.effort"] == "auto (medium)"
    assert reads["laptopclaude.risky.model"] == "auto (opus)" and reads["laptopclaude.risky.effort"] == "auto (high)"
    assert reads["laptopclaude.reviews.model"] == "auto (by level)" and reads["laptopcodex.everyday.effort"] == "auto (its own)"
    assert "laptopcodex.everyday.model" not in reads and "ae can't list Codex's models" in got[1]
    assert got[1].count("A mistake there could expose secrets") == 1


def test_a_model_put_in_the_file_by_hand_is_not_lost_from_sight():
    values = {**LAPTOP["values"], "codex.everyday.model": "mine"}
    got = shows("out.push(field('laptopcodex.everyday.model').textContent);", at="#settings/tools", laptop={**LAPTOP, "values": values})
    assert "mine" in got[0]


def test_without_codex_claude_code_reviews_and_codex_cannot_be_chosen():
    tools = [LAPTOP["tools"][0], {**LAPTOP["tools"][1], "there": False, "install": "See its site."}]
    got = shows("""
        const off = (f) => 'disabled' in field(f).attrs;
        out.push(off('laptopreviewerscodex,claude'), field('laptopreviewersclaude,codex').checked, off('laptopreview_outnext'), off('laptoptoolcodex'), view().textContent);
    """, at="#settings/tools", laptop={**LAPTOP, "tools": tools})
    assert got[:4] == [True, True, True, True] and "there is no one to wait for" in got[4]


def test_the_projects_say_how_each_stands_by_what_is_saved():
    on = {"id": "sw", "rev": 1, "conversation": "talk", "project": "p", "kind": "switch", "state": "answered", "choices": ["yes"],
          "asked": "2026-03-01T10:00:00Z", "outcome": {}, "about": {"repo": "shop", "checks": "make", "setup": "", "lands": "github", "into": "main"}}
    shops = {"p": SHOP, "off": SHOP, "new": {**SHOP, "answered": False}, "bare": {"why_not": "It has no folder."}}
    got = shows("""
        const lines = () => rows().querySelectorAll('span.why').slice(3).map((one) => one.textContent);
        out.push(lines(), view().textContent); await takes('pstaysno'); out.push(lines()[0]);
    """, at="#settings/projects/p", shops=shops, state={"switches": [on]})
    assert got[0] == ["work on, goes to GitHub", "work off, stays on this laptop", "no answers yet", "no folder"]
    assert "goes by what you said yes to" in got[1] and got[2] == "work on, goes to GitHub · not saved"


def test_saving_a_project_sends_only_what_was_changed_so_what_is_off_the_page_is_kept():
    shop = {**SHOP, "values": {**SHOP["values"], "copy_env_files": "yes", "lead_may_merge_small_fixes": "yes"}}
    got = shows("""
        await takes('pticketsgithub'); await save(); out.push(saves(), view().textContent);
    """, at="#settings/projects/p", shops={"p": shop})
    assert got[0] == [["save_project", {"project": "p", "agreed": [], "mark": "p1", "changed": {"tickets": "github", "tickets_repo": "someone/shop"}}]]
    assert ".env" not in got[1] and "small fixes" not in got[1]


def test_what_has_to_be_asked_first_is_asked_and_a_no_saves_nothing():
    got = shows("""
        await takes('pstaysno');
        const usual = answers.save_project, question = 'Let its work go to GitHub?\\nIt can\\'t be taken back.';
        answers.save_project = () => (posted.at(-1)[1].agreed.length ? usual() : { asks: [question] });
        await save(); out.push(bar().textContent); await hit('goback'); out.push(bar().textContent, saves().length);
        await save(); await hit('agree'); out.push(saves().at(-1)[1].agreed, bar().textContent);
    """, at="#settings/projects/p")
    assert "shop: Let its work go to GitHub?" in got[0] and "taken back" in got[0]
    assert "Not saved yet" in got[1] and got[2] == 1
    assert len(got[3]) == 1 and got[4].startswith("Saved.")


def test_when_the_file_changed_elsewhere_nothing_is_saved_until_it_was_read_again():
    got = shows("""
        await types('laptopagents_at_once', '5'); const usual = answers.save_settings;
        answers.save_settings = () => ({ elsewhere: 'These were changed elsewhere.' }); await save();
        out.push(bar().textContent, 'disabled' in byF('savesettings').attrs);
        laptop = { ...laptop, mark: 'm9' }; answers.save_settings = usual; await hit('readlaptop'); await save(); out.push(saves().at(-1)[1]);
    """)
    assert "changed elsewhere" in got[0] and got[1] is True
    assert got[2] == {"mark": "m9", "changed": {"agents_at_once": "5"}}


def test_without_ae_nothing_is_lost_and_nothing_can_be_saved():
    got = shows("""
        await types('laptopagents_at_once', '5'); await stops(); out.push(bar().textContent, 'disabled' in byF('savesettings').attrs, String(field('laptopagents_at_once').value));
    """)
    assert "ae isn't running" in got[0] and got[1:] == [True, "5"]


def test_no_projects_yet():
    got = shows("out.push(view().textContent);", at="#settings/projects", shops={})
    assert "There are no projects yet." in got[0]


def test_an_open_lead_is_named_once_the_leads_tool_is_changed():
    state = {"conversations": [{"id": "talk", "project": "p", "rev": 1, "stream": None, "attempt": None, "title": "", "made": "1", "away": False}],
             "sessions": [{"id": "s", "rev": 1, "conversation": "talk", "tool": "claude", "state": "ready", "why": ""}]}
    got = shows("await takes('laptoptoolcodex'); await save(); out.push(bar().textContent);", at="#settings/tools", state=state)
    assert "keeps what it began with: shop" in got[0] and "/fresh" in got[0] and "ae setup" in got[0]


def test_what_is_in_the_files_is_text():
    shop = {**SHOP, "values": {**SHOP["values"], "main": "main"}, "branches": ["main", NASTY], "gone": "old"}
    got = shows(f"await takes('pmain', {NASTY!r}); await takes('pticketsgithub'); await save(); out.push(bar().textContent, bar().querySelectorAll('img').length + view().querySelectorAll('img').length);",
                at="#settings/projects/p", shops={"p": shop})
    assert NASTY in got[0] and got[1] == 0


def test_settings_are_reached_from_the_new_screens():
    got = shows("""
        const href = (f) => byF(f)?.getAttribute('href') || '';
        out.push(href('settings'));
        await hit('menu:projects'); out.push(Boolean(byF('today')));
        out.push(href('settings:p'));
        out.push(href('moresettings'));
    """, at="#now", phone=True)
    assert got[:2] == ["#settings", False]
    assert got[2:] == ["#settings/projects/p", "#settings"]


# What the review found.


def test_work_that_was_switched_on_before_the_page_was_opened_shows_as_on():
    """ae tells of those in `switches`: `decisions` has only what's still open."""
    on = {"id": "sw", "rev": 1, "conversation": "talk", "project": "p", "kind": "switch", "state": "answered", "choices": ["yes"],
          "asked": "2026-03-01T10:00:00Z", "outcome": {"try": {"state": "passed"}}, "about": {"repo": "shop", "checks": "make", "setup": "", "lands": "laptop", "into": "main"}}
    got = shows("out.push(rows().textContent, view().textContent);", at="#settings/projects/p", state={"switches": [on], "decisions": []})
    assert "work on, stays on this laptop" in got[0] and "goes by what you said yes to" in got[1]


def test_a_save_that_also_changes_what_isnt_on_the_screen_still_says_saved():
    shop = {**SHOP, "values": {**SHOP["values"], "stays": "no", "lead_may_merge_small_fixes": "yes"}}
    got = shows("""
        answers.save_project = () => ({ saved: true, now: { ...shops.p, mark: 'p2', values: { ...shops.p.values, stays: 'yes', lead_may_merge_small_fixes: 'no' } } });
        await takes('pstaysyes'); await save(); out.push(bar().textContent);
    """, at="#settings/projects/p", shops={"p": shop})
    assert got[0].startswith("Saved.") and "The lead merges small fixes: yes → no" in got[0] and "Not saved" not in got[0]


def test_a_read_that_comes_back_late_does_not_move_what_a_change_was_made_on():
    got = shows("""
        let then; const usual = answers.settings;
        answers.settings = async () => { await new Promise((done) => { then = done; }); return { ...laptop, mark: 'late' }; };
        await goes('#settings/tools'); await goes('#settings/general'); await types('laptopagents_at_once', '5');
        answers.settings = usual; then(); await settle(); await save(); out.push(saves()[0][1].mark);
    """)
    assert got == ["m1"]


def test_saving_the_laptop_from_a_project_reads_the_project_again():
    got = shows("""
        await takes('laptopreviewersclaude,codex'); await goes('#settings/projects/p'); await save(); out.push(view().textContent);
    """, at="#settings/tools")
    assert "Looking at it" not in got[0] and "Its tickets" in got[0]


def test_what_was_saved_stays_on_screen_when_the_page_goes_to_a_wrong_field():
    got = shows("""
        await takes('pticketsgithub'); await goes('#settings/general'); await types('laptopagents_at_once', '0'); await goes('#settings/projects/p');
        answers.save_settings = () => ({ wrong: { agents_at_once: 'Give a whole number, 1 or more.' } });
        await save(); await goes(location.hash); out.push(location.hash, bar().textContent);
    """, at="#settings/projects/p")
    assert got[0] == "#settings/general" and "Saved." in got[1] and "files on this laptop → GitHub Issues" in got[1] and "Not saved. Put right" in got[1]


def test_opened_while_ae_is_not_running_it_says_so():
    got = shows("out.push(view().textContent);", before="answers.state = () => { throw new Error('gone'); };")
    assert got == ["ae isn't running."]


def test_after_no_go_back_the_keyboard_is_on_save():
    got = shows("""
        await takes('pstaysno'); answers.save_project = () => ({ asks: ['Let it?'] });
        await save(); await hit('goback'); out.push(document.activeElement.getAttribute('data-f'));
    """, at="#settings/projects/p")
    assert got == ["savesettings"]


# Switching work off, folders taken back and the phone's project picker (ticket 361).

HOME = "/".join(["", "Users", "sam"])  # made up, and built here as the privacy check looks for such a path
ON = {"id": "sw", "rev": 1, "conversation": "talk", "project": "p", "kind": "switch", "state": "answered", "choices": ["yes"],
      "asked": "2026-03-01T10:00:00Z", "outcome": {"try": {"state": "passed"}}, "about": {"repo": "shop", "checks": "make", "setup": "", "lands": "laptop", "into": "main"}}
OFF = {**ON, "id": "off", "rev": 2, "choices": ["off"], "asked": "2026-03-02T10:00:00Z", "about": {"ends": ["sw"]}}
READS = [{"id": name, "rev": 1, "conversation": "talk", "project": "p", "kind": "permission", "state": "answered", "choices": ["opens"],
          "asked": "2026-03-01T10:00:00Z", "outcome": {}, "about": {"opens": f"{HOME}/{name}"}} for name in ("harbor-docs", "prices")]
CHAT = {"id": "talk", "rev": 1, "project": "p", "seen": 99, "attempt": None, "stream": None, "title": "", "made": "1", "away": False}
ROUTES = r"""
const sends = [];
answers.switch_off = () => { sends.push(['switch_off', posted.at(-1)[1]]); return {}; };
answers.close_folder = () => { sends.push(['close_folder', posted.at(-1)[1]]); return {}; };
answers.say = () => { sends.push(['say', posted.at(-1)[1]]); return {}; };
answers.building = () => ({ secrets: ['.env'], terminal: given.terminal || [], not_held: '' });
const comes = async (more) => { hears.then({ ...none(), rev: ++rev, ...more }); await settle(); await settle(); };
"""
AT = "#settings/projects/p"


def working(state=None, terminal=(), scenario="", **more):
    given = {"conversations": [CHAT], "switches": [ON], "opened": READS, **(state or {})}
    return shows(scenario, at=more.pop("at", AT), state=given, before=f"given.terminal = {json.dumps(list(terminal))};{ROUTES}", **more)


@pytest.mark.parametrize("phone", [False, True])
def test_building_can_be_switched_off_from_settings_and_it_asks_twice(phone):
    got = working(phone=phone, scenario=f"""
        out.push(view().textContent);
        await hit('workoff'); out.push(view().textContent, sends.length, document.activeElement === byF('nevermind'));
        await hit('nevermind'); out.push(view().textContent, sends.length, document.activeElement === byF('workoff'));
        await hit('workoff'); await hit('workoffsure'); out.push(sends);
        await comes({{ decisions: [{json.dumps(OFF)}] }}); out.push(view().textContent, document.activeElement === byF('asklead'));
    """)
    assert "Work is on. Agents build here what you approve." in got[0]
    assert "Switch work off in shop? Nothing more is built or merged. Folders, branches and what was agreed all stay" in got[1]
    assert got[2:4] == [0, True]
    assert "Switch work off in" not in got[4] and got[5:7] == [0, True]
    assert got[7] == [["switch_off", {"project": "p"}]]
    assert "Work is off. You can talk to the lead, and nothing is built here." in got[8] and got[9] is True


def test_a_builder_at_work_is_said_to_be_stopped():
    state = {"attempts": [{"id": "a", "rev": 1, "task": "k"}], "tasks": [{"id": "k", "rev": 1, "project": "p", "state": "going"}],
             "worker_conversations": [{**CHAT, "id": "built", "attempt": "a"}],
             "worker_sessions": [{"id": "s", "rev": 1, "conversation": "built", "tool": "claude", "state": "working", "why": ""}]}
    got = working(state=state, scenario="await hit('workoff'); out.push(view().textContent);")
    assert "Switch work off in shop? The builder that's at work is stopped. Nothing more is built" in got[0]


def test_an_agent_still_open_in_a_terminal_is_warned_about():
    got = working(terminal=[{"name": "shop-try", "role": "builder", "ticket": "3"}], scenario="""
        out.push(view().textContent); await hit('holds'); out.push(view().textContent);
    """)
    assert "shop-try may still be open in a terminal. ae can't see what it does there, or stop it: let it finish, or close it." in got[0]
    assert "Nobody has finished" not in got[0]
    assert "It can read most other files on this laptop." in got[1] and "Your .env file never gets into an agent's folder." in got[1]
    assert "may still be open" not in working(scenario="out.push(view().textContent);")[0]


def test_work_that_is_off_offers_to_have_the_lead_ask():
    got = working(state={"switches": []}, terminal=[{"name": "shop-try"}], scenario="""
        out.push(view().textContent); await hit('asklead'); out.push(sends.map(([name, body]) => [name, body.conversation, body.text]), location.hash);
    """)
    assert "Work is off." in got[0] and "may still be open" not in got[0]
    assert got[1] == [["say", "talk", "I'd like to have work built in this project. Look up how it's got ready and checked, and ask me to switch it on."]]
    assert got[2].startswith("#chat/talk")


def test_while_ae_is_not_running_nothing_can_be_switched_off_or_taken_back():
    got = working(scenario="await stops(); out.push('disabled' in byF('workoff').attrs, 'disabled' in byF('take0').attrs);")
    assert got == [True, True]


@pytest.mark.parametrize("phone", [False, True])
def test_a_folder_taken_back_can_no_longer_be_read_by_the_lead(phone):
    """What ae does with the call is in `tests/gate/test_reading_in_an_opened_folder.py`."""
    closes = lambda folder: {"id": f"end-{folder}", "rev": 2, "conversation": "talk", "project": "p", "kind": "reads", "state": "answered",
                            "choices": ["off"], "asked": "2026-03-02T10:00:00Z", "about": {"ends": [folder]}}
    got = working(phone=phone, scenario=f"""
        out.push(view().textContent);
        await hit('take0'); out.push(sends);
        await comes({{ decisions: [{json.dumps(closes("harbor-docs"))}] }}); out.push(view().textContent, document.activeElement === byF('take0'));
        await hit('take0'); await comes({{ decisions: [{json.dumps(closes("prices"))}] }});
        out.push(view().textContent, document.activeElement?.className);
    """)
    assert "Folders the lead may read" in got[0] and "~/harbor-docs" in got[0] and "~/prices" in got[0]
    assert got[1][0] == ["close_folder", {"project": "p", "folder": f"{HOME}/harbor-docs"}]
    assert "~/harbor-docs" not in got[2] and "Taken back. The lead asks again from its next look on." in got[2] and got[3] is True
    assert "None. When the lead asks to read a folder outside the project" in got[4] and "folderhead" in got[5]


def test_on_a_phone_settings_can_change_project():
    got = shows("""
        await hit('setp'); out.push(location.hash, head().textContent);
        await shut(); await hit('setq'); out.push(location.hash, head().textContent);
    """, at="#settings", phone=True, shops={"p": SHOP, "q": SHOP})
    assert got[0] == "#settings/projects/p" and "shop" in got[1]
    assert got[2] == "#settings/projects/q" and "q" in got[3]


def test_on_a_phone_the_back_arrow_leaves_settings_after_the_project_was_changed():
    got = shows("""
        await goes('#settings/projects/p'); await goes('#settings/projects/q'); await hit('setback'); out.push(location.hash);
    """, at="#now", phone=True, shops={"p": SHOP, "q": SHOP})
    assert got == ["#now"]


# What the review found.


def test_a_folder_is_only_said_to_be_taken_back_once_it_is():
    got = working(scenario="""
        let then; answers.close_folder = async () => { await new Promise((done) => { then = done; }); return {}; };
        await hit('take0'); out.push(view().textContent); then(); await settle(); out.push(view().textContent);
    """)
    assert "Taken back" not in got[0] and "Taken back" not in got[1]  # still listed, as ae hasn't said


@pytest.mark.parametrize("press, words", [(["take0"], "Not taken back. ae isn't running."),
                                          (["workoff", "workoffsure"], "Not switched off. ae isn't running.")])
def test_what_ae_could_not_do_is_said_there_and_can_be_tried_again(press, words):
    got = working(scenario=f"""
        const fail = () => {{ throw new Error('gone'); }}; answers.close_folder = fail; answers.switch_off = fail;
        for (const f of {json.dumps(press)}) await hit(f);
        out.push(view().textContent, 'disabled' in byF({json.dumps(press[0])}).attrs);
    """)
    assert words in got[0] and "Taken back" not in got[0] and got[1] is False


def test_what_holds_an_agent_is_not_promised_before_the_tools_are_known():
    got = working(scenario="await hit('holds'); out.push(view().textContent);")
    assert "Each can only change files" not in got[0] and "ae couldn't check what holds an agent here yet." in got[0]


def test_escape_shuts_the_question_and_stays_in_settings():
    got = working(scenario="""
        await hit('workoff'); for (const run of heard.keydown) run({ key: 'Escape', target: document.body, preventDefault() {} });
        await settle(); out.push(view().textContent, location.hash, document.activeElement === byF('workoff'));
    """)
    assert "Switch work off in" not in got[0] and got[1:] == [AT, True]


def test_how_it_was_set_up_stays_in_sight_once_work_is_off():
    got = working(state={"switches": [], "was_on": [ON]}, scenario="out.push(view().textContent);")
    assert "Checked withmake" in got[0] and "Have the lead look again" in got[0] and "Not set up yet" not in got[0]
    got = working(scenario=f"await comes({{ decisions: [{json.dumps(OFF)}] }}); out.push(view().textContent);")
    assert "Checked withmake" in got[0] and "Not set up yet" not in got[0]


# The rest of a project's settings (ticket 368), as drawn in docs/drawings/367-settings-rest/v2.html.

APPFIELDS = ("page_command", "page_address", "page_files", "page_setup")
MORE = ("page_data", "page_listen", "install_dependencies", "copy_env_files", "lead_may_merge_small_fixes")
FULL = {**SHOP, "values": {**SHOP["values"], "page_command": "python3 demo.py", "page_address": "http://127.0.0.1:8000/", "page_files": "demo.py, web",
                           "page_setup": "npm ci", "page_data": "", "page_listen": ""}}
APPON = {**ON, "about": {**ON["about"], "checks": "make", "setup": "npm ci", "page_command": "serve", "page_address": "http://127.0.0.1:9000/",
                         "page_files": "web", "page_setup": "npm ci"}, "outcome": {"try": {"state": "passed"}, "see": {"state": "cant"}}}
CHANGES = r"""
const has = (f) => Boolean(field(f));
const opens = async (f) => { if (!has(f)) await hit(`changep|${f}`); };
"""


def project(scenario, shop=FULL, switches=(), phone=False, **more):
    return shows(CHANGES + scenario, at=AT, shops={"p": shop}, state={"switches": list(switches), "conversations": [CHAT], **more}, phone=phone)


@pytest.mark.parametrize("phone", [False, True])
def test_every_project_setting_and_ai_tool_permission_can_be_edited_on_laptop_and_phone(phone):
    """Right when 1: all that Today's page can edit."""
    got = project("""
        await hit('pmore');
        await types('pcheck_command', 'make test'); await takes('pmain', 'next');
        for (const f of ['page_command', 'page_address', 'page_files', 'page_setup']) await types(`p${f}`, f === 'page_address' ? 'http://127.0.0.1:1/' : 'x');
        await types('ppage_data', 'data'); await types('ppage_listen', '-p {port}');
        await takes('pinstall_dependencies'); await takes('pcopy_env_files'); await takes('pstaysno'); await takes('plead_may_merge_small_fixes');
        await takes('pticketsgithub'); await types('ptickets_repo', 'someone/other');
        await save(); out.push(saves()[0][1].changed);
        await goes('#settings/tools'); await hit('terminal'); await takes('laptopclaude.permissionsauto'); await save(); out.push(saves()[1][1].changed, bar().textContent);
    """, phone=phone)
    assert got[0] == {"check_command": "make test", "main": "next", "page_command": "x", "page_address": "http://127.0.0.1:1/", "page_files": "x",
                      "page_setup": "x", "page_data": "data", "page_listen": "-p {port}", "install_dependencies": "no", "copy_env_files": "yes",
                      "stays": "no", "lead_may_merge_small_fixes": "yes", "tickets": "github", "tickets_repo": "someone/other"}
    assert got[1] == {"claude.permissions": "auto"} and "Claude Code: permissions: ask me → auto" in got[2]


def test_while_work_is_on_the_apps_four_settings_cannot_be_changed_there_and_it_says_why():
    """Right when 2."""
    got = project("""
        await hit('pmore');
        out.push(['page_command', 'page_address', 'page_files', 'page_setup'].map((f) => has(`p${f}`) || Boolean(byF(`changep|${f}`))), view().textContent);
        out.push(Boolean(byF('changep|check_command')), Boolean(byF('changep|main')), has('ppage_data'));
    """, switches=[APPON])
    assert got[0] == [False] * 4
    assert "These four are what you said yes to. To change them, tell the lead." in got[1] and "Starts the appserve" in got[1] and "Passed" in got[1]
    assert got[2:] == [True, True, True]


def test_with_work_off_the_apps_four_settings_are_changed_where_they_are_shown():
    got = project("""
        await hit('changep|page_files'); await types('ppage_files', 'web, x'); await save(); out.push(saves()[0][1].changed);
    """, switches=[], was_on=[APPON])
    assert got == [{"page_files": "web, x"}]


def test_where_a_yes_covers_no_app_its_four_settings_count_at_once_also_while_work_is_on():
    got = project("""
        await hit('pmore'); await types('ppage_command', 'x'); await save(); out.push(view().textContent, bar().textContent);
    """, switches=[ON])
    assert "No screen yet" not in got[0] and "Run as set under More settings." in got[0]
    assert "This counts at once, also for what's open: shop: Starts the app." in got[1]


def test_a_check_saved_while_work_is_on_waits_and_the_page_says_so():
    got = project("""
        await hit('changep|check_command'); out.push(document.activeElement === field('pcheck_command'));
        await types('pcheck_command', 'make test'); out.push(saves()); await save(); out.push(view().textContent, bar().textContent);
    """, switches=[APPON])
    assert got[0] is True and got[1] == []
    assert "Saved here: make test. Used when work is next switched on, if the lead names no check." in got[2]
    assert "The check command is used only when work is next switched on, if the lead names none." in got[3]


@pytest.mark.parametrize("answer, said", [
    ("({ wrong: { page_files: 'Name files inside the project.' } })", "Not saved. Put right what's marked"),
    ("({ why_not: 'The disk is full.' })", "Not saved. shop: The disk is full."),
    ("({ elsewhere: 'Changed elsewhere.' })", "Changed elsewhere."),
])
def test_a_save_that_fails_says_so_and_keeps_what_was_typed(answer, said):
    """Right when 3."""
    got = project(f"""
        await hit('pmore'); await types('ppage_files', '../web'); out.push(saves());
        answers.save_project = () => {answer}; await save(); out.push(bar().textContent, String(field('ppage_files').value));
    """)
    assert got[0] == [] and said in got[1] and got[2] == "../web"


def test_a_save_partly_done_says_what_was_saved_and_keeps_the_rest():
    got = shows(CHANGES + """
        await hit('changep|check_command'); await types('pcheck_command', 'new'); await goes('#settings/projects/q');
        await hit('changeq|check_command'); await types('qcheck_command', 'other');
        const usual = answers.save_project;
        answers.save_project = () => (posted.at(-1)[1].project === 'q' ? { wrong: { check_command: 'Give it on one line.' } } : usual());
        await save(); out.push(bar().textContent, String(field('qcheck_command').value), location.hash);
    """, at=AT, shops={"p": FULL, "q": FULL}, state={"switches": [ON, {**ON, "id": "sq", "project": "q", "about": {**ON["about"], "repo": "q"}}]})
    assert "Saved." in got[0] and "Not saved. Put right" in got[0] and "shop: Checked with: make → new" in got[0] and "Not saved yet" in got[0]
    assert got[1:] == ["other", "#settings/projects/q"]


def test_tickets_that_cannot_move_are_named_by_the_bar_and_marked():
    got = project("""
        await takes('pticketsgithub'); answers.save_project = () => ({ wrong: { tickets: 'There\\'s work that goes by its tickets: Gift notes. Change this once that\\'s done or dropped.' } });
        await save(); out.push(bar().textContent, view().textContent, view().querySelector('fieldset[aria-invalid="true"]') !== null);
    """)
    assert "Not saved. shop: its tickets can't move yet. Why is under “Its tickets”." in got[0] and "Gift notes" in got[1] and got[2] is True


@pytest.mark.parametrize("change, question", [("pstaysno", "Let its work go to GitHub?"), ("pticketsgithub", "May AI tools read and write issues in someone/shop?")])
def test_leaving_this_laptop_or_a_public_tickets_repo_asks_before_it_saves(change, question):
    """Right when 4. The server asks; nothing is saved till the yes."""
    got = project(f"""
        const usual = answers.save_project; await takes({change!r});
        answers.save_project = () => (posted.at(-1)[1].agreed.length ? usual() : {{ asks: [{question!r}] }});
        await save(); out.push(bar().textContent); await hit('agree'); out.push(saves().at(-1)[1].agreed, bar().textContent);
    """)
    assert f"shop: {question}" in got[0] and "Yes saves:" in got[0] and got[1] == [question] and got[2].startswith("Saved.")


def test_escape_puts_an_opened_line_back_and_enter_saves():
    got = project("""
        await hit('changep|check_command'); await types('pcheck_command', 'x'); field('pcheck_command').focus(); await esc();
        out.push(has('pcheck_command'), location.hash, bar().textContent, document.activeElement === byF('changep|check_command'));
        await hit('changep|check_command'); await types('pcheck_command', 'y'); await enter('pcheck_command'); out.push(saves().at(-1)[1].changed);
    """, switches=[APPON])
    assert got[:4] == [False, AT, "", True] and got[4] == {"check_command": "y"}


def test_on_this_laptop_the_lead_may_not_merge_and_a_yes_for_it_is_taken_back():
    got = project("""
        await hit('pmore'); out.push('disabled' in field('plead_may_merge_small_fixes').attrs);
        await takes('pstaysno'); await takes('plead_may_merge_small_fixes'); await takes('pstaysyes'); out.push(bar().textContent);
    """)
    assert got[0] is True and "small fixes" not in got[1]


def test_links_down_the_page_and_what_a_project_never_set_up_has_under_more():
    got = project("""
        out.push(view().querySelectorAll('nav.jump button').map((one) => one.textContent)); await hit('pmore');
        out.push(view().querySelectorAll('input').map((one) => one.getAttribute('data-f')));
    """)
    assert got[0] == ["Work", "How it's set up", "More settings"]
    assert {"pcheck_command", "ppage_command", "ppage_data", "pcopy_env_files"} <= set(got[1])


# What the review of ticket 368 found.


def test_what_was_typed_for_the_app_is_not_saved_once_a_yes_covers_it():
    got = project(f"""
        await hit('pmore'); await types('ppage_command', 'x');
        await comes({{ decisions: [{json.dumps({**APPON, "state": "answered"})}] }}); await save(); out.push(saves(), bar().textContent);
    """.replace("await comes", "await (async (more) => { hears.then({ ...none(), rev: ++rev, ...more }); await settle(); await settle(); })"), switches=[])
    assert got[0] == [] and "Your yes covers its app now" in got[1] and "→ x" in got[1]


def test_escape_while_it_saves_keeps_what_was_typed():
    got = project("""
        await hit('changep|check_command'); await types('pcheck_command', 'x'); let then;
        answers.save_project = async () => { await new Promise((done) => { then = done; }); return { why_not: 'The disk is full.' }; };
        const going = byF('savesettings').onclick({}); await settle(); await esc(); then(); await going; await settle(); await settle();
        out.push(bar().textContent, String(field('pcheck_command').value), location.hash);
    """, switches=[APPON])
    assert "The disk is full." in got[0] and got[1:] == ["x", AT]


@pytest.mark.parametrize("see", ["failed", "going"])
def test_why_the_app_cannot_be_changed_is_said_also_while_it_is_tried_or_could_not_be_seen(see):
    yes = {**APPON, "outcome": {"try": {"state": "passed"}, "see": {"state": see, "why": "It did not start."}}}
    got = project("out.push(view().textContent);", switches=[yes])
    assert "what you said yes to. To change them, tell the lead." in got[0]


def test_enter_leaves_the_keyboard_on_the_box_and_the_main_branch_has_its_help():
    got = project("""
        await hit('pmore'); await types('ppage_data', 'data'); document.activeElement = document.body;
        await enter('ppage_data'); out.push(document.activeElement === field('ppage_data'));
        await hit('changep|main'); out.push(field('pmain').attrs['aria-describedby']);
    """, switches=[APPON])
    assert got == [True, "hint-main"]


# The list, and what's opened beside it (ticket 419).


@pytest.mark.parametrize("phone", [False, True])
def test_settings_is_a_list_of_this_laptops_and_each_projects_with_nothing_opened(phone):
    got = shows("""
        out.push(screens().querySelectorAll('.group h2').map((one) => one.textContent));
        out.push(rows().querySelectorAll('span.name').map((one) => one.textContent), rows().querySelectorAll('span.why').map((one) => one.textContent));
        out.push(Boolean(screens().querySelector('.pane')), bar().textContent);
    """, at="#settings", phone=phone, shops={"p": SHOP, "q": SHOP})
    assert got[0] == ["This laptop", "Projects"]
    assert got[1] == ["General", "AI tools", "Phone", "shop", "q"]
    assert got[2] == ["Light or dark, alerts, this laptop", "Claude Code builds, Codex reviews", "Use ae from your phone",
                      "work off, stays on this laptop", "work off, stays on this laptop"]
    assert got[3:] == [False, ""]


@pytest.mark.parametrize("phone", [False, True])
@pytest.mark.parametrize("row, address, words", [("sec:general", "#settings/general", "How ae looks"), ("sec:tools", "#settings/tools", "Reviews by"),
                                                 ("setp", "#settings/projects/p", "Its tickets")])
def test_a_row_opens_beside_the_list_and_back_returns_to_it(phone, row, address, words):
    got = shows(f"""
        await hit('{row}'); out.push(location.hash, view().textContent, Boolean(rows()), byF('{row}').getAttribute('aria-current'));
        await shut(); out.push(location.hash, Boolean(screens().querySelector('.pane')));
        await hit('{row}'); await esc(); out.push(location.hash); await esc(); out.push(location.hash);
    """, at="#settings", phone=phone)
    assert got[0] == address and words in got[1] and got[2:] == [True, "true", "#settings", False, "#settings", "#now"]


def test_what_isnt_saved_is_saved_from_what_is_opened_and_from_the_list():
    got = shows("""
        await types('laptopagents_at_once', '5'); const foot = () => Boolean(screens().querySelector('.pane .foot .savebar'));
        out.push(foot()); await shut(); out.push(foot(), bar().textContent, rows().textContent);
        await save(); out.push(saves().map(([name, body]) => body.changed), bar().textContent);
    """)
    assert got[0] is True and got[1] is False and "Agents at once: 3 → 5" in got[2] and "not saved" in got[3]
    assert got[4] == [{"agents_at_once": "5"}] and got[5].startswith("Saved.")


def test_a_project_that_isnt_there_says_so():
    got = shows("out.push(view().textContent);", at="#settings/projects/gone")
    assert got == ["This project isn't here."]


@pytest.mark.parametrize("phone", [False, True])
def test_put_it_back_and_close_keep_you_in_what_is_opened(phone):
    got = shows("""
        const here = () => document.activeElement.getAttribute('data-f');
        await types('laptopagents_at_once', '5'); await hit('putback'); out.push(here());
        await types('laptopagents_at_once', '5'); await save(); byF('closesaved').focus(); await hit('closesaved'); out.push(here());
    """, phone=phone)
    assert got == ["setitle", "setitle"]
