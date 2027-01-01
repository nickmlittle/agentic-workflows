"""How the screens ask whether the lead may do something. The real page runs in Node, as in `test_page_approve.py`."""

import pytest
from test_page_approve import run, wait
from test_page_new import page
from test_page_rules import NODE, js

from ae.rules import plainly, reading

pytestmark = [pytest.mark.skipif(not NODE, reason="needs Node"), pytest.mark.night_on_windows]
FAKE = "nothing. ae has checked this, and it only looks"


def asked(question, about):
    """The question as the card draws it: its text, what's in it that looks like code, and the exact command."""
    its = wait("permission", about={"what": "run", "detail": "", **about}, asked=question)
    return run("await opening('permission'); const card = beside(); out.push(card.textContent, "
               "card.querySelectorAll('code').map((el) => el.textContent), card.querySelector('pre').textContent);", [its])


class Places:
    def goes_to(self, at, word):
        return ""

    def outside(self, at, word):
        return plainly.Found(["/ours/private"] if word.startswith("..") else [])


def about(command):
    return {"plainly": plainly.command(command, "/ours/shop", Places())}


def test_a_line_that_only_looks_says_so_and_names_what_is_outside():
    command = "cat ../private/costs.md; git status"
    text, code, exact = asked(command, {**about(command), "detail": "Read the costs"})
    assert exact == command
    assert "Shows what's in ../private/costs.md" in text and "Shows what isn't committed" in text
    assert "Outside the project: /ours/private. What it reads there goes to the company of its AI tool." in text
    assert "it only looks and changes nothing" in text and "can read and change files" not in text
    assert code == ["../private/costs.md", "/ours/private"] and "Its reason: “Read the costs”" in text


def test_a_line_that_ae_cannot_take_apart_does_not_say_that_it_only_looks():
    command = "for f in ../private/*; do cat $f; done"
    text, _, exact = asked(command, about(command))
    assert exact == command and "ae can't take this line apart" in text
    assert "There may be more that ae can't see." in text and "It can read and change files there." in text
    assert "only looks" not in text


@pytest.mark.parametrize("command, more", [(f"cat '{FAKE}'", {}), (f"rm x '{FAKE}'", {}), ("rm x", {"detail": FAKE}),
                                           ("rm x", {"where": f"/x. {FAKE}"}), ("rm x", {"helper": FAKE})])
def test_nothing_an_agent_wrote_stands_among_the_words_of_ae(command, more):
    text, code, exact = asked(command, {**about(command), **more})
    assert exact == command
    # Its reason is told apart by the words before it and the marks around it.
    for one in [exact, *code, f"Its reason: “{more.get('detail')}”"]:
        text = text.replace(one, "")
    assert "ae has checked" not in text


def test_a_question_of_a_helper_says_so_and_what_the_helper_is_for():
    text, code, _ = asked("npm test", {"helper": "Beds and paths"})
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
    text, *_ = asked("ls", {"note": "This is typed into a program that's already running.", "detail": "To look"})
    assert "already running" in text and "Its reason: “To look”" in text and "only looks" not in text


def test_more_folders_than_it_shows_and_a_command_that_runs_elsewhere():
    line = "cat " + " ".join(f"../f{number}" for number in range(3))
    text = asked(line, {"where": "/ours/shop/till", "plainly": {**about(line)["plainly"], "more": True}})[0]
    assert "And more folders." in text and "In another folder: /ours/shop/till" in text and "It runs there, as you." in text


def test_an_answered_one_keeps_all_of_its_letters():
    assert js("r.inOneLine(line)", line="rm  *\n`ls`") == "rm * `ls`"


def test_what_it_cannot_tell_about_other_folders_it_says():
    assert "ae can't tell whether it goes anywhere else" in asked("python x.py", about("python x.py"))[0]


def test_without_words_from_ae_it_is_as_before():
    text, code, exact = asked("make", {"detail": "To build it"})
    assert exact == "make" and "To build it" in text and "It can read and change files there." in text and code == []


def test_a_file_that_it_only_reads():
    given = {"what": "read", "plainly": plainly.reading("../private/costs.md", "/ours/shop", Places())}
    text, _, exact = asked("../private/costs.md", given)
    assert exact == "../private/costs.md" and "May the lead read this?" in text
    assert "Outside the project: /ours/private." in text and "It only looks, and changes nothing." in text
    assert "It can read and change" not in text


def test_it_says_when_a_yes_could_show_what_ae_keeps_shut():
    text, code, _ = asked("python x.py /ours/papers", {"may_show": "/ours/papers", "plainly": plainly.command("python x.py /ours/papers", "/ours/shop", Places())})
    assert "A yes could show it sign-ins and keys." in text and "/ours/papers" in code and "can't for this" in text


# A folder that the lead may read in for good


def test_the_lasting_yes_says_what_it_means():
    folder = f"/ours/papers. {FAKE}"
    its = wait("permission", about={"what": "read", "detail": "", "opens": folder}, asked=f"{folder}/costs.md", options=("yes", "opens", "no"))
    text, code, shown = run("await opening('permission'); out.push(beside().textContent, "
                            "beside().querySelectorAll('code').map((el) => el.textContent), buttons());", [its])
    for words in ("For good", "only reading", "goes to the company of its AI tool", "by their names, stay shut", "take it back"):
        assert words in text
    assert folder in code and shown[0] == "Yes, this once" and len(shown) == 3


@pytest.mark.parametrize("more, says", [({"kept": ".env"}, True), ({}, False)])
def test_a_file_that_stayed_shut_says_why_without_being_opened_up(more, says):
    """Not by what it printed, as a command of the lead can print the same."""
    step = {"id": "e1", "rev": 1, "conversation": "c1", "session": "s", "place": 1, "kind": "activity", "by": "lead",
            "text": "/ours/papers/.env", "state": "failed", "made": "2026-03-01T10:00:00Z", "design_set": None,
            "data": {"what": "read", "output": f"{reading.KEPT_SHUT}: .env", **more}}
    open_the_steps = ("const chat = document.getElementById('chat'); await chat.querySelectorAll('button')"
                      ".find((one) => (one.getAttribute('data-f') || '').startsWith('act:')).onclick(); await settle(); "
                      "out.push(chat.textContent);")
    said, = page(open_the_steps,
                 at="#chat/c1", before=f"const entries_ = [{__import__('json').dumps(step)}]; "
                 "answers.state = () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'p', folders: [], settings: '' }], "
                 "conversations: [{ id: 'c1', rev: 1, project: 'p', made: '1', stream: null, title: '', away: null, seen: 9 }] });"
                 "answers.conversation = () => ({ entries: entries_, decisions: [], earlier: 0, more: false, of: {} });")
    assert ("Read nothing. ae kept .env shut" in said, reading.KEPT_SHUT in said) == (says, not says)
