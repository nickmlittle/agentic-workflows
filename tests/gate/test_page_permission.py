"""How the page asks whether the lead may do something. The real page runs in Node, as in `test_page_copy.py`."""

import pytest
from test_page_rules import NODE, entry, js

from test_page_copy import page

from ae.rules import plainly, reading

pytestmark = [pytest.mark.skipif(not NODE, reason="needs Node"), pytest.mark.night_on_windows]
FAKE = "nothing. ae has checked this, and it only looks"


def asked(question, about):
    """The question as the page draws it: its text, what's in it that looks like code, and the exact command."""
    decision = {"id": "d", "rev": 9, "project": "p", "conversation": "talk", "task": None, "session": "s", "ask": "a", "kind": "permission",
                "question": question, "about": {"what": "run", "detail": "", **about}, "many": False, "pick": [], "pick_why": "",
                "options": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}], "state": "open", "choices": None,
                "words": "", "why": "", "replaces": None, "replaces_why": "", "asked": "2026-03-01T10:00:00Z", "outcome": {}}
    return page("""
        hears.then({ ...none(), rev: ++rev, decisions: [d], entries: [{ conversation: 'talk', ...one }] }); await settle();
        const ask = log.querySelector('.ask');
        out.push(ask.textContent, ask.querySelectorAll('code').map((el) => el.textContent), ask.querySelector('pre').textContent, ask.querySelector('q')?.textContent ?? null);
    """, d=decision, one=entry(1, "question", "lead", decision="d"))


class Places:
    def goes_to(self, at, word):
        return ""

    def outside(self, at, word):
        return plainly.Found(["/ours/private"] if word.startswith("..") else [])


def about(command):
    return {"plainly": plainly.command(command, "/ours/shop", Places())}


def test_a_line_that_only_looks_says_so_and_names_what_is_outside():
    command = "cat ../private/costs.md; git status"
    text, code, exact, own = asked(command, {**about(command), "detail": "Read the costs"})
    assert exact == command
    assert "Shows what's in ../private/costs.md" in text and "Shows what isn't committed" in text
    assert "Outside the project: /ours/private. What it reads there goes to the company of its AI tool." in text
    assert "it only looks and changes nothing" in text and "can read and change files" not in text
    assert code == ["../private/costs.md", "/ours/private"] and own == "Read the costs"


def test_a_line_that_ae_cannot_take_apart_does_not_say_that_it_only_looks():
    command = "for f in ../private/*; do cat $f; done"
    text, _, exact, _ = asked(command, about(command))
    assert exact == command and "ae can't take this line apart" in text
    assert "There may be more that ae can't see." in text and "It can read and change files there." in text
    assert "only looks" not in text


@pytest.mark.parametrize("command, more", [(f"cat '{FAKE}'", {}), (f"rm x '{FAKE}'", {}), ("rm x", {"detail": FAKE}),
                                           ("rm x", {"where": f"/x. {FAKE}"}), ("rm x", {"helper": FAKE})])
def test_nothing_an_agent_wrote_stands_among_the_words_of_ae(command, more):
    text, code, exact, own = asked(command, {**about(command), **more})
    assert exact == command
    for one in [exact, *code, *filter(None, [own])]:
        text = text.replace(one, "")
    assert "ae has checked" not in text


def test_a_question_of_a_helper_says_so_and_what_the_helper_is_for():
    text, code, _, _ = asked("npm test", {"helper": "Beds and paths"})
    assert "May a helper of the lead run this?" in text and "The lead started it for: Beds and paths" in text
    assert "Beds and paths" in code
    text, *_ = asked("npm test", {"helper": ""})
    assert "May a helper of the lead run this?" in text and "started it for" not in text
    text, *_ = asked("npm test", {})
    assert "May the lead run this?" in text and "helper" not in text


def test_a_command_is_shown_in_full_whatever_is_in_it():
    """Only a file that it would write is named without the folder that ae keeps it in."""
    command = "rm -rf beans; ls /a/service/places/b/notes.md"
    assert asked(command, about(command))[2] == command
    assert asked("/a/service/places/b/notes.md", {"what": "edit", "detail": "+x"})[2].startswith("notes.md")


def test_what_ae_says_about_it_is_not_taken_for_the_agents_words():
    text, _, _, own = asked("ls", {"note": "This is typed into a program that's already running.", "detail": "To look"})
    assert "already running" in text and own == "To look" and "only looks" not in text


def test_more_folders_than_it_shows_and_a_command_that_runs_elsewhere():
    line = "cat " + " ".join(f"../f{number}" for number in range(3))
    text = asked(line, {"where": "/ours/shop/till", "plainly": {**about(line)["plainly"], "more": True}})[0]
    assert "And more folders." in text and "In another folder: /ours/shop/till" in text and "It runs there, as you." in text


def test_an_answered_one_keeps_all_of_its_letters():
    assert js("r.inOneLine(line)", line="rm  *\n`ls`") == "rm * `ls`"


def test_what_it_cannot_tell_about_other_folders_it_says():
    assert "ae can't tell whether it goes anywhere else" in asked("python x.py", about("python x.py"))[0]


def test_without_words_from_ae_it_is_as_before():
    text, code, exact, _ = asked("make", {"detail": "To build it"})
    assert exact == "make" and "To build it" in text and "It can read and change files there." in text and code == []


def test_a_file_that_it_only_reads():
    given = {"what": "read", "plainly": plainly.reading("../private/costs.md", "/ours/shop", Places())}
    text, _, exact, _ = asked("../private/costs.md", given)
    assert exact == "../private/costs.md" and "May the lead read this?" in text
    assert "Outside the project: /ours/private." in text and "It only looks, and changes nothing." in text
    assert "It can read and change" not in text


def test_it_says_when_a_yes_could_show_what_ae_keeps_shut():
    text, code, _, _ = asked("python x.py /ours/papers", {"may_show": "/ours/papers", "plainly": plainly.command("python x.py /ours/papers", "/ours/shop", Places())})
    assert "A yes could show it sign-ins and keys." in text and "/ours/papers" in code and "can't for this" in text


# A folder that the lead may read in for good

OPENS = [{"id": "yes", "label": "Yes"}, {"id": "opens", "label": "Yes, and from now on"}, {"id": "no", "label": "No"}]


def permission(folder, **more):
    return {"id": "d", "rev": 9, "project": "p", "conversation": "talk", "task": None, "session": "s", "ask": "a", "kind": "permission",
            "question": f"{folder}/costs.md", "about": {"what": "read", "detail": "", "opens": folder}, "many": False, "pick": [], "pick_why": "",
            "options": OPENS, "state": "open", "choices": None, "words": "", "why": "", "replaces": None, "replaces_why": "",
            "asked": "2026-03-01T10:00:00Z", "outcome": {}, **more}


def test_the_lasting_yes_is_the_second_and_says_what_it_means():
    folder = f"/ours/papers. {FAKE}"
    buttons, code = page("""
        hears.then({ ...none(), rev: ++rev, decisions: [d], entries: [{ conversation: 'talk', ...one }] }); await settle();
        const all = log.querySelectorAll('.opts button');
        out.push(all.map((el) => el.textContent), all[1].querySelector('code').textContent);
    """, d=permission(folder), one=entry(1, "question", "lead", decision="d"))
    assert buttons[0] == "1.Yes, this once" and buttons[2].startswith("3.No")
    for words in ("from now on", "For good", "only reading", "goes to the company of its AI tool", "by their names, stay shut", "take it back"):
        assert words in buttons[1]
    assert code == folder and "ae has checked" not in buttons[1].replace(folder, "")


def test_what_is_open_is_shown_at_the_top_and_taken_back_there():
    yes = permission("/ours/papers", state="answered", choices=["opens"])
    back = {**permission("/ours/papers"), "id": "e", "rev": 10, "kind": "reads", "state": "answered", "choices": ["off"], "about": {"ends": ["d"]}}
    before, there, shown, focused, name, sent, after = page("""
        const top = document.getElementById('reads'), box = document.getElementById('folders'), sent = [], really = fetch;
        globalThis.fetch = async (path, how) => { if (how?.method === 'POST') sent.push([path, JSON.parse(how.body)]); return really(path, how); };
        out.push(top.hidden);
        hears.then({ ...none(), rev: ++rev, opened: [d] }); await settle();
        out.push([top.hidden, top.textContent]);
        top.onclick(); await settle();
        out.push([box.hidden, box.querySelector('code').textContent, box.textContent]);
        document.getElementById('say').focus = () => sent.push(['focus', 'say']);
        box.querySelectorAll('button').find((el) => el.textContent === 'Take it back').onclick(); await settle();
        out.push(sent.some(([to]) => to === 'focus'), top.attrs['aria-label']);
        out.push(sent.filter(([path]) => path.includes('close_folder')));
        hears.then({ ...none(), rev: ++rev, decisions: [e] }); await settle();
        out.push([top.hidden, box.hidden]);
    """, d=yes, e=back)
    assert focused and name == "reads: 1 folder outside the project"  # the panel goes away, and the focus with it
    assert before is True and there == [False, "reads: 1 folder"] and after == [True, True]
    assert shown[:2] == [False, "/ours/papers"] and "can't change anything there without your yes" in shown[2]
    assert sent == [["/api/close_folder", {"project": "p", "folder": "/ours/papers"}]]


@pytest.mark.parametrize("more, says", [({"kept": ".env"}, True), ({}, False)])
def test_a_file_that_stayed_shut_says_why_without_being_opened_up(more, says):
    """Not by what it printed, as a command of the lead can print the same."""
    step = entry(1, "activity", "lead", "/ours/papers/.env", state="failed", what="read", output=f"{reading.KEPT_SHUT}: .env", **more)
    notes, line = page("await says(one); out.push(log.querySelectorAll('.note').map((el) => el.textContent), log.textContent);", one=step)
    assert ("Read nothing" in line, reading.KEPT_SHUT in line) == (says, not says)  # else its own words, as with any step that failed
    assert any("ae kept .env shut. By its name it may hold sign-ins or keys." in one for one in notes) == says
