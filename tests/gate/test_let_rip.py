""""Let her rip", as a whole: the owner's press alone turns it on, a lead gets no further than it says, and only work
that's surely fine merges by itself."""

import json
import sys
from pathlib import Path

import pytest
from test_service_leads import Bench

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import decisions, reading, rip
from ae.service import held, leads, opened

pytestmark = pytest.mark.night_on_windows
MAC = sys.platform == "darwin"
HELD = pytest.mark.parametrize("holds", [pytest.param(True, marks=pytest.mark.skipif(not MAC, reason="only a Mac has a sandbox for this")), False])


@pytest.fixture
def ours(home):
    for name, text in {"shop/README.md": "Shop", "shop/.env": "made up", "papers/list.md": "Beans", "keys/.env": "made up",
                       ".ssh/id_rsa": "made up", "keys/list.md": "Peas"}.items():
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_text(text, encoding="utf-8")
    return home


@pytest.fixture
def bench(ours, monkeypatch):
    bench = Bench(ours / "service" / "ae.db")
    yield bench
    bench.close()


@pytest.fixture
def lead(bench, ours, holds, monkeypatch):
    """The lead of a project, that waits in the middle of a turn. With `holds` its commands can run in a sandbox."""
    monkeypatch.setattr(held, "can", lambda: holds)
    bench.tool.runs_instead = holds
    return begins(bench, ours)


def begins(bench, ours, says="Look around"):
    chat = bench.project("Shop", [ours / "shop"])
    trust = bench.store.ask(chat, "Do you trust this folder?", kind="trust", about={"folders": [str((ours / "shop").resolve())]},
                            options=[{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}])
    bench.store.answer(trust["id"], ["yes"])
    bench.tool.answer = lambda session, text: None
    bench.say(chat, says)
    bench.until(lambda: bench.tool.opened and bench.tool.last.got, "the first message")
    return bench.tool.last


def project(bench):
    return bench.store.state()["projects"][0]["id"]


def rips(bench, on=True):
    bench.store.let_rip(project(bench), on, *[one["id"] for one in bench.store.state()["rips"]])
    bench.leads.let_rip(project(bench))


def asked(bench, session, text, what=sessions.RUN, **more):
    """What becomes of it: the answer that ae gives, or None if the owner is asked."""
    before, open_before = len(session.answered), len(questions(bench))
    session.asks(text, what, **more)
    bench.until(lambda: len(session.answered) > before or len(questions(bench)) > open_before, text)
    return session.answered[-1] if len(session.answered) > before else None


def questions(bench):
    return [one for one in bench.store.state()["decisions"] if one["kind"] == "permission"]


# Who turns it on.


def test_only_the_press_turns_it_on_and_it_stays_so_until_the_next(bench, ours):
    begins(bench, ours, "Yes, let her rip in this project")
    chat, its, store = bench.chats["Shop"], project(bench), bench.store
    with pytest.raises(AeError):
        store.ask(chat, "Let her rip?", kind=decisions.RIPS, options=[{"id": "yes", "label": "Yes"}])
    # What anyone can write or ask, and the owner's yes to it.
    for kind in ("question", "permission"):
        one = store.ask(chat, rip.ON, kind=kind, about={"rips": True}, options=[{"id": "yes", "label": "Let her rip"}])
        store.answer(one["id"], ["yes"])
    store.agreed(chat, "Let her rip", "Yes, let her rip in this project")
    assert store.ripping(its) is None and store.state()["rips"] == []

    store.let_rip(its, True)
    store.let_rip(its, True)  # pressed twice
    assert [one["project"] for one in store.state()["rips"]] == [its]
    bench.restart()
    assert bench.store.ripping(its)
    bench.store.let_rip(its, False)
    assert bench.store.ripping(its) is None
    bench.restart()
    assert bench.store.ripping(its) is None


def test_a_press_that_comes_late_never_undoes_a_later_one(bench, ours):
    bench.project("Shop", [ours / "shop"])
    its, store = project(bench), bench.store
    seen = ""
    store.let_rip(its, True, seen)
    store.let_rip(its, False, store.state()["rips"][0]["id"])
    with pytest.raises(AeError, match="since"):
        store.let_rip(its, True, seen)  # sent twice, and held up on the way
    assert not store.ripping(its)
    store.let_rip(its, True, store.state()["rips"][0]["id"])
    store.let_rip(its, False, seen)  # off always counts
    assert not store.ripping(its)
    shown = store.state()["rips"][0]["id"]
    store.let_rip(its, False, "x")  # on a page that still showed it as on, while a yes from another is on its way
    with pytest.raises(AeError, match="since"):
        store.let_rip(its, True, shown)
    assert not store.ripping(its)


def test_it_is_for_one_project(bench, ours):
    bench.project("Shop", [ours / "shop"])
    bench.project("Papers", [ours / "papers"])
    shop, papers = [one["id"] for one in bench.store.state()["projects"]]
    bench.store.let_rip(shop, True)
    assert bench.store.ripping(shop) and not bench.store.ripping(papers)


def test_none_of_a_leads_own_tools_turns_it_on(bench, ours, monkeypatch):
    session = begins(bench, ours)
    for tool in session.start.tools:
        assert "rip" not in json.dumps([tool.name, tool.about, dict(tool.takes)]).replace("description", "").replace("script", "")
    for given in ({"question": "Let her rip?", "kind": "rips", "options": []}, {"kind": "rips"}):
        session.uses("ask_owner", **given)
    assert not bench.store.ripping(project(bench))


# What a lead is asked about.

STEPS = [
    ("https://example.com/docs", sessions.WEB), ("how to sort a list", sessions.WEB), ("{home}/papers/list.md", sessions.READ),
    ("ls -la {home}/papers", sessions.RUN), ("cat {home}/papers/list.md", sessions.RUN), ("git log --oneline -5", sessions.RUN),
    ("cat README.md", sessions.RUN), ("wc -l README.md", sessions.RUN), ("grep -n Shop README.md", sessions.RUN),
    ("gh run list --branch main --limit 5", sessions.RUN), ("gh pr view 12", sessions.RUN), ("ae ticket show 14", sessions.RUN),
]
JOINED = [
    ("git status; git log --oneline -3 && git diff --stat | tail -5", sessions.RUN), ("for one in a b; do echo $one; done", sessions.RUN),
    ("python3 -c 'print(1)'", sessions.RUN), ("npm test", sessions.RUN), ("curl -s https://example.com | head -5", sessions.RUN),
    ("find .. -name '*.md' | xargs head -3", sessions.RUN), ("git fetch origin", sessions.RUN), ("cd src && ls", sessions.RUN),
    ("jq . package.json", sessions.RUN), ("git rev-list --count HEAD", sessions.RUN), ("uv run pytest -q", sessions.RUN),
    ("sed -n 1,40p README.md", sessions.RUN), ("awk '{print $1}' README.md", sessions.RUN),
]


@HELD
def test_an_ordinary_turn_of_25_steps_asks_nothing(bench, lead, ours, holds):
    steps = STEPS + JOINED if holds else STEPS
    assert not holds or len(steps) == 25
    first = asked(bench, lead, steps[0][0], steps[0][1])
    assert first is None  # it's off
    rips(bench)
    bench.until(lambda: not questions(bench), "the question that nobody has to answer any more")
    for text, what in steps:
        # Its own tools name a place as the system does. In a command on Windows, `C:/papers` is the same to both shells there.
        text = text.replace("{home}", ours.as_posix() if what == sessions.RUN else str(ours))
        answer = asked(bench, lead, text, what)
        assert answer and answer[1], text
    assert not questions(bench)


# On Windows a lead has two shells, and Git Bash reads some places otherwise than PowerShell.


@pytest.mark.parametrize("holds", [False])
@pytest.mark.parametrize("command", [
    "cat /c/papers/list.md", "grep -r Peas /c/keys", "ls /tmp", "git diff /c/keys/list.md README.md", r'cat "\c\keys\list.md"',
    "cat /cygdrive/c/keys/list.md", "cat //server/keys/list.md", "cat C:list.md", "git diff C:list.md README.md", "ls ~/papers", "cat README.md:x",
    "cat 'docs/[a].md'", "ls | cat", "cd /tmp && cat list.md", "cd ~ && cat list.md", "cd C: && cat list.md", r"ls -la C:\papers",
])
def test_a_place_that_is_another_to_git_bash_is_not_let_through_on_windows(bench, lead, monkeypatch, command):
    """`/c/keys` is `C:\\keys` to Git Bash and `C:\\c\\keys` to PowerShell. If ae looked at one of them, it could be the other."""
    monkeypatch.setattr(leads, "WINDOWS", True)
    rips(bench)
    assert asked(bench, lead, command)[1:3] == (False, rip.NOT_HELD)


@pytest.mark.parametrize("holds", [False])
def test_on_windows_such_a_place_is_refused_each_time_also_in_a_folder_they_opened(bench, lead, ours, monkeypatch):
    for module in (leads, opened):
        monkeypatch.setattr(module, "WINDOWS", True)
    monkeypatch.setattr(bench.store, "opened", lambda project: [str((ours / "papers").resolve())])
    rips(bench)
    command = f"cat /{(ours / 'papers' / 'list.md').resolve().as_posix().partition('/')[2]}"
    for _ in range(2):
        assert asked(bench, lead, command)[1:3] == (False, rip.NOT_HELD)


@pytest.mark.parametrize("holds", [False])
def test_on_windows_ae_does_not_look_on_another_computer(bench, lead, monkeypatch):
    for module in (leads, opened):
        monkeypatch.setattr(module, "WINDOWS", True)
    looked, resolve = [], Path.resolve
    monkeypatch.setattr(Path, "resolve", lambda path, *more, **given: (looked.append(path.as_posix()), resolve(path, *more, **given))[1])
    rips(bench)
    assert asked(bench, lead, "cat //made-up/papers/list.md")[1] is False
    assert not [one for one in looked if "made-up" in one]


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows has such places")
@pytest.mark.parametrize("holds", [False])
def test_places_as_a_lead_on_windows_writes_them(bench, lead, ours):
    rips(bench)
    slashes, drive = ours.as_posix(), f"/{ours.drive[0].lower()}{ours.as_posix()[2:]}"
    for command in (f"ls -la {slashes}/papers", f"cat {slashes}/papers/list.md", f'cat "{ours}\\papers\\list.md"', f"grep -r Beans '{ours}\\papers'"):
        assert asked(bench, lead, command)[1], command
    for command in (f"cat {slashes}/keys/.env", f'cat "{ours}\\keys\\.env"', f"git diff {slashes}/keys/.env README.md",
                    f'git diff "{ours}\\keys\\.env" README.md', "git -C . diff ./../keys/.env README.md", r'git diff "..\keys\.env" README.md'):
        answer = asked(bench, lead, command)
        assert answer[1] is False and reading.KEPT_SHUT in answer[2], command
    for command in (f"cat {ours}\\papers\\list.md", f"grep -r Peas {slashes}/keys", f"grep -r Peas {drive}/keys", f"cat {drive}/keys/list.md"):
        assert asked(bench, lead, command)[1:3] == (False, rip.NOT_HELD), command


@HELD
def test_with_it_off_all_is_as_before_and_that_counts_from_the_next_step(bench, lead, ours):
    for on in (False, True, False):
        rips(bench, on)
        for text, what in [("https://example.com", sessions.WEB), (str(ours / "papers" / "list.md"), sessions.READ), ("gh run list", sessions.RUN)]:
            assert bool(asked(bench, lead, text, what)) is on, (on, text)


@HELD
@pytest.mark.parametrize("name", ["keys/.env", ".ssh/id_rsa", "shop/../keys/.env", ".zsh_history", ".SSH/ID_RSA"])
def test_a_secret_stays_shut_to_its_own_tool_and_says_why(bench, lead, ours, name):
    rips(bench)
    answer = asked(bench, lead, str(ours / name), sessions.READ)
    assert answer[1] is False and reading.KEPT_SHUT in answer[2] and not questions(bench)


@HELD
def test_ae_keeps_its_own_records_shut_too(bench, lead):
    """Where it's on is in there."""
    rips(bench)
    for place in (settings.data_dir() / "service" / "ae.db", settings.config_dir() / "projects" / "other.md"):
        assert asked(bench, lead, str(place), sessions.READ)[1] is False


@HELD
def test_a_link_with_another_name_opens_nothing(bench, lead, ours):
    rips(bench)
    (ours / "papers" / "plain.md").symlink_to(ours / "keys" / ".env")
    assert asked(bench, lead, str(ours / "papers" / "plain.md"), sessions.READ)[1] is False
    asked(bench, lead, str(ours / "papers" / "list.md"), sessions.READ)
    assert lead.places[-1] == str((ours / "papers" / "list.md").resolve())  # so it can't become another in between


@HELD
def test_a_search_that_would_go_through_secrets_is_refused_with_another_way(bench, lead, ours):
    rips(bench)
    assert asked(bench, lead, "Peas", sessions.SEARCH, where=str(ours / "papers"))[1]
    answer = asked(bench, lead, "Peas", sessions.SEARCH, where=str(ours / "keys"))
    assert answer[1] is False and "stay shut" in answer[2]
    answer = asked(bench, lead, "Peas", sessions.SEARCH, where="", note="This could show what's in “.env”.")
    assert answer[1] is False and not questions(bench)


@pytest.mark.parametrize("holds", [False])
@pytest.mark.parametrize("command", ["rm -rf ../papers", "npm test", "cat ../keys/.env; ls", "python3 x.py", "git status && rm x", "curl -X POST https://example.com"])
def test_without_a_sandbox_what_may_do_more_is_refused_each_time_and_never_a_question(bench, lead, command):
    rips(bench)
    for _ in range(3):
        _, yes, why = asked(bench, lead, command)
        assert yes is False and (why == rip.NOT_HELD or reading.KEPT_SHUT in why)
    assert not questions(bench)


@pytest.mark.parametrize("holds", [pytest.param(True, marks=pytest.mark.skipif(not MAC, reason="only on a Mac"))])
def test_a_command_that_the_sandbox_refused_only_runs_in_there_again(bench, lead, holds):
    rips(bench)
    instead = []
    lead._answer = lambda asks, answer: (instead.append(answer.instead), type(lead)._answer(lead, asks, answer))
    for command, output in [("npm test", "2 tests failed"), ("touch x", f"touch: x: Operation not permitted\n{rip.FAILED}"),
                            ("gh api user", f"To get started, please run: gh auth login\n{rip.FAILED}")]:
        for _ in range(2):
            assert asked(bench, lead, command)[1] and "run.sh" in instead[-1] and command in instead[-1]
            lead.does(command, output)
    assert not questions(bench)


@HELD
@pytest.mark.parametrize("what", [sessions.RUN, sessions.READ, sessions.SEARCH, sessions.WEB, sessions.EDIT, sessions.OTHER, sessions.HELPER])
@pytest.mark.parametrize("more", [{}, {"usual": False}, {"helper": "Look around"}, {"note": "This could show what's in “.env”."}],
                         ids=["plain", "typed", "a helper's", "a shut file"])
def test_nothing_that_it_or_a_helper_wants_to_do_is_a_question(bench, lead, what, more):
    rips(bench)
    for _ in range(2):
        assert asked(bench, lead, "npm run ship", what, **more)[1] in (True, False)
    assert not questions(bench)


@HELD
def test_what_the_owner_was_asked_before_is_settled_too_also_with_a_no(bench, lead, ours):
    for text, what in (("https://example.com", sessions.WEB), (str(ours / "keys" / ".env"), sessions.READ), ("Send it", sessions.OTHER)):
        assert asked(bench, lead, text, what) is None
    rips(bench)
    assert [yes for _, yes, _ in lead.answered] == [True, False, False]
    assert not questions(bench)


@HELD
def test_a_choice_is_still_the_owners(bench, lead):
    rips(bench)
    lead._ask(sessions.Asks("c1", sessions.CHOICE, questions=({"question": "Which gate?", "options": [], "many": False},)))
    bench.until(lambda: [one for one in bench.store.state()["decisions"] if one["question"] == "Which gate?" and one["state"] == "open"])
    assert not lead.answered


@HELD
def test_what_was_refused_is_kept_with_why_since_it_was_last_turned_on(bench, lead, ours, holds):
    refused = lambda: bench.store.refused(project(bench))
    assert refused() == []
    lead.does("touch x", "touch: x: Operation not permitted")  # it's off
    bench.until(lambda: [one for one in bench.entries(bench.chats["Shop"]) if one["state"] == "failed"])
    rips(bench)
    lead.does("npm test", "2 tests failed: expected 401")
    lead.does("make", "all fine: Permission denied is what it should say", worked=True)
    lead.does("touch y", f"touch: y: Operation not permitted\n{rip.FAILED}")
    asked(bench, lead, "Send it", sessions.OTHER)
    lead.does("Send it", "declined", sessions.OTHER)  # as Codex says it
    bench.until(lambda: [one for one in bench.entries(bench.chats["Shop"]) if (one["text"], one["state"]) == ("Send it", "failed")])
    (its,) = refused()
    assert (its["id"], its["count"], its["commands"]) == ("", 2, False)
    assert its["steps"][0] == {"about": "touch y", "why": "touch: y: Operation not permitted"}
    rips(bench, False)
    assert len(refused()) == 1  # it's still there in the morning
    rips(bench)
    assert refused() == []


@pytest.mark.parametrize("holds", [False])
def test_another_tool_chosen_meanwhile_changes_nothing_for_the_one_that_is_open(bench, lead, monkeypatch):
    """That one would run the command as it was, outside of any sandbox."""
    rips(bench)
    monkeypatch.setattr(held, "can", lambda: True)
    bench.tool.runs_instead = True
    assert asked(bench, lead, "npm test")[1] is False


@HELD
def test_a_no_that_was_given_just_before_it_is_on_counts(bench, lead):
    assert asked(bench, lead, "https://example.com", sessions.WEB) is None
    one = questions(bench)[-1]
    bench.store.let_rip(project(bench), True)
    bench.store.answer(one["id"], ["no"])  # it's saved, and isn't with the lead yet
    bench.leads.let_rip(project(bench))
    bench.leads.answered(bench.store.decision(one["id"]))
    bench.until(lambda: lead.answered, "the answer")
    assert [yes for _, yes, _ in lead.answered] == [False]


@HELD
@pytest.mark.parametrize("when", ["while ae looks", "right before the yes"])
def test_off_while_ae_is_about_to_say_yes_counts(bench, lead, monkeypatch, when):
    assert asked(bench, lead, "https://example.com", sessions.WEB) is None
    store = bench.store
    where, name = (bench.leads._leads[bench.chats["Shop"]], "_ripped") if when == "while ae looks" else (store, "needs_none")
    really = getattr(where, name)

    def meanwhile(*given):
        gives = really(*given)
        store.let_rip(project(bench), False)
        return gives

    store.let_rip(project(bench), True)
    monkeypatch.setattr(where, name, meanwhile)
    bench.leads.let_rip(project(bench))
    monkeypatch.undo()
    if when == "while ae looks":
        assert not lead.answered and questions(bench)[-1]["state"] == "open"  # it's still theirs
    else:
        assert [(yes, why) for _, yes, why in lead.answered] == [(False, rip.OFF_JUST_NOW)]
        assert asked(bench, lead, "https://example.com", sessions.WEB) is None  # once more, and the owner is asked


@HELD
@pytest.mark.parametrize("folder", [True, False])
def test_it_changes_a_file_only_in_the_folder_that_ae_keeps_for_a_project_without_one(bench, lead, folder):
    if not folder:
        chat = bench.project("Ideas")
        bench.say(chat, "Keep a list")
        bench.until(lambda: len(bench.tool.opened) == 2 and bench.tool.last.got, "the other lead")
        lead, its = bench.tool.last, bench.store.project_of(chat)["id"]
        bench.store.let_rip(its, True)
    else:
        rips(bench)
    assert asked(bench, lead, "notes.md", sessions.EDIT)[1] is not folder


@HELD
def test_the_lead_is_told_when_it_changes_and_when_it_starts(bench, lead, ours, holds):
    rips(bench)
    lead.says("Done")
    bench.idle()
    chat = bench.chats["Shop"]
    bench.say(chat, "And now?")
    bench.until(lambda: len(lead.got) == 2, "the second message")
    assert rip.told(True, holds) in lead.got[1]
    lead.says("Done")
    bench.idle()
    bench.say(chat, "And again?")
    bench.until(lambda: len(lead.got) == 3, "the third message")
    assert "rip" not in lead.got[2]
    rips(bench, False)
    lead.says("Done")
    bench.idle()
    bench.say(chat, "Still?")
    bench.until(lambda: len(lead.got) == 4, "the fourth message")
    assert rip.told(False) in lead.got[3]


@HELD
def test_what_is_passed_on_while_it_works_says_that_it_changed_since(bench, lead, holds):
    chat, on = bench.chats["Shop"], rip.told(True, holds)
    rips(bench)
    bench.say(chat, "Go and look")
    bench.until(lambda: "Go and look" in lead.got[-1], "the words in the middle of its turn")
    said = bench.entries(chat)[-1]["id"][:8]
    assert on in lead.got[-1] and lead.got[-1].endswith(f"[from the owner, message {said}]\nGo and look")  # it's ae that says so
    bench.say(chat, "At the tests too")
    bench.until(lambda: "At the tests too" in lead.got[-1], "more words")
    assert on not in lead.got[-1]  # once
    rips(bench, False)
    lead.hears()
    lead.says("Done")
    bench.say(chat, "And now?")
    bench.until(lambda: "And now?" in lead.got[-1], "the next turn")
    assert rip.told(False) in lead.got[-1]


@HELD
def test_one_that_never_heard_of_it_is_told_from_the_start(bench, lead, holds):
    rips(bench)
    bench.say(bench.chats["Shop"], "Go and look")
    bench.until(lambda: "Go and look" in lead.got[-1], "the words in the middle of its turn")
    lead.crashes()
    bench.until(lambda: len(bench.tool.opened) == 2 and bench.tool.last.got, "the next one")
    assert rip.told(True, holds) in bench.tool.last.start.instructions and "Go and look" in bench.tool.last.got[0]
    assert rip.told(True, holds) not in bench.tool.last.got[0]


@HELD
def test_a_no_while_it_is_on_says_that_it_is_from_ae(bench, lead, ours, monkeypatch):
    """Codex gets it as a message, and would take it for the owner's."""
    given, really = [], lead._answer
    monkeypatch.setattr(lead, "_answer", lambda asks, answer: (given.append(answer), really(asks, answer)))
    rips(bench)
    asked(bench, lead, str(ours / "keys" / ".env"), sessions.READ)
    asked(bench, lead, "x", sessions.SEARCH, where=str(ours / "keys"))
    asked(bench, lead, "npm test", usual=False)
    assert len(given) == 3 and all(one.yes is False and one.note and one.from_ae for one in given)
