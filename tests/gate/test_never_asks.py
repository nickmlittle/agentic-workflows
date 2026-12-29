"""The owner is never asked about what a lead looks at or runs: ae says yes or no by itself, and what stays shut stays shut."""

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


def asked(bench, session, text, what=sessions.RUN, **more):
    """What becomes of it: the answer that ae gives, or None if the owner is asked, which should never be."""
    before, open_before = len(session.answered), len(questions(bench))
    session.asks(text, what, **more)
    bench.until(lambda: len(session.answered) > before or len(questions(bench)) > open_before, text)
    return session.answered[-1] if len(session.answered) > before else None


def questions(bench):
    return [one for one in bench.store.state()["decisions"] if one["kind"] == "permission"]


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
    assert asked(bench, lead, command)[1:3] == (False, rip.NOT_HELD)


@pytest.mark.parametrize("holds", [False])
def test_on_windows_ae_does_not_look_on_another_computer(bench, lead, monkeypatch):
    for module in (leads, opened):
        monkeypatch.setattr(module, "WINDOWS", True)
    looked, resolve = [], Path.resolve
    monkeypatch.setattr(Path, "resolve", lambda path, *more, **given: (looked.append(path.as_posix()), resolve(path, *more, **given))[1])
    assert asked(bench, lead, "cat //made-up/papers/list.md")[1] is False
    assert not [one for one in looked if "made-up" in one]


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows has such places")
@pytest.mark.parametrize("holds", [False])
def test_places_as_a_lead_on_windows_writes_them(bench, lead, ours):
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
@pytest.mark.parametrize("name", ["keys/.env", ".ssh/id_rsa", "shop/../keys/.env", ".zsh_history", ".SSH/ID_RSA"])
def test_a_secret_stays_shut_to_its_own_tool_and_says_why(bench, lead, ours, name):
    answer = asked(bench, lead, str(ours / name), sessions.READ)
    assert answer[1] is False and reading.KEPT_SHUT in answer[2] and not questions(bench)


@HELD
def test_ae_keeps_its_own_records_shut_too(bench, lead):
    for place in (settings.data_dir() / "service" / "ae.db", settings.config_dir() / "projects" / "other.md"):
        assert asked(bench, lead, str(place), sessions.READ)[1] is False


@HELD
def test_a_link_with_another_name_opens_nothing(bench, lead, ours):
    (ours / "papers" / "plain.md").symlink_to(ours / "keys" / ".env")
    assert asked(bench, lead, str(ours / "papers" / "plain.md"), sessions.READ)[1] is False
    asked(bench, lead, str(ours / "papers" / "list.md"), sessions.READ)
    assert lead.places[-1] == str((ours / "papers" / "list.md").resolve())  # so it can't become another in between


@HELD
def test_a_search_that_would_go_through_secrets_is_refused_with_another_way(bench, lead, ours):
    assert asked(bench, lead, "Peas", sessions.SEARCH, where=str(ours / "papers"))[1]
    answer = asked(bench, lead, "Peas", sessions.SEARCH, where=str(ours / "keys"))
    assert answer[1] is False and "stay shut" in answer[2]
    answer = asked(bench, lead, "Peas", sessions.SEARCH, where="", note="This could show what's in “.env”.")
    assert answer[1] is False and not questions(bench)


@pytest.mark.parametrize("holds", [False])
def test_another_tool_chosen_meanwhile_changes_nothing_for_the_one_that_is_open(bench, lead, monkeypatch):
    """That one would run the command as it was, outside of any sandbox."""
    monkeypatch.setattr(held, "can", lambda: True)
    bench.tool.runs_instead = True
    assert asked(bench, lead, "npm test")[1] is False


@HELD
def test_a_no_while_it_is_on_says_that_it_is_from_ae(bench, lead, ours, monkeypatch):
    """Codex gets it as a message, and would take it for the owner's."""
    given, really = [], lead._answer
    monkeypatch.setattr(lead, "_answer", lambda asks, answer: (given.append(answer), really(asks, answer)))
    asked(bench, lead, str(ours / "keys" / ".env"), sessions.READ)
    asked(bench, lead, "x", sessions.SEARCH, where=str(ours / "keys"))
    asked(bench, lead, "npm test", usual=False)
    assert len(given) == 3 and all(one.yes is False and one.note and one.from_ae for one in given)


@pytest.mark.parametrize("holds", [False])
@pytest.mark.parametrize("command", ["rm -rf ../papers", "npm test", "cat ../keys/.env; ls", "python3 x.py", "git status && rm x", "curl -X POST https://example.com"])
def test_without_a_sandbox_what_may_do_more_is_refused_also_the_second_time(bench, lead, command):
    first, second = asked(bench, lead, command), asked(bench, lead, command)
    assert first[1] is False and second[1:3] == first[1:3] and not questions(bench)


@pytest.mark.parametrize("holds", [pytest.param(True, marks=pytest.mark.skipif(not MAC, reason="only on a Mac"))])
def test_a_command_runs_in_the_sandbox_every_time_also_one_that_it_kept_from_something(bench, lead, holds):
    instead = []
    lead._answer = lambda asks, answer: (instead.append(answer.instead), type(lead)._answer(lead, asks, answer))
    for command, output in [("npm test", "2 tests failed"), ("touch x", f"touch: x: Operation not permitted\n{rip.FAILED}")]:
        for _ in range(2):
            assert asked(bench, lead, command)[1] and "run.sh" in instead[-1] and command in instead[-1]
            lead.does(command, output)
    assert not questions(bench)


@HELD
def test_a_lead_changes_no_file_of_a_project_and_the_owner_is_not_asked(bench, lead):
    answer = asked(bench, lead, "notes.md", sessions.EDIT)
    assert answer[1:3] == (False, rip.NOT_THIS) and not questions(bench)


@HELD
def test_what_else_a_tool_wants_is_refused(bench, lead):
    answer = asked(bench, lead, "More permissions", sessions.OTHER)
    assert answer[1:3] == (False, rip.NOT_THIS) and not questions(bench)


@HELD
def test_a_lead_is_told_from_the_start_how_it_goes(bench, lead, holds):
    assert rip.told(holds) in lead.start.instructions


@HELD
def test_a_choice_is_still_the_owners(bench, lead):
    lead._ask(sessions.Asks("c1", sessions.CHOICE, questions=({"question": "Which one?", "options": [{"id": "0", "label": "A"}], "many": False},)))
    bench.until(lambda: [one for one in bench.store.state()["decisions"] if one["kind"] == "question" and one["state"] == "open"], "the question")
