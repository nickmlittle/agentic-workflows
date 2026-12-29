"""Where ae has no sandbox, it says yes to a lead's command only if every part of it surely only looks, and else no. Nobody is asked,
and whatever gets through here simply runs."""

import pytest
from test_never_asks import asked, begins, bench, ours, questions  # noqa: F401

from ae import sessions
from ae.service import leads


@pytest.fixture
def lead(bench, ours):  # noqa: F811
    (ours / "shop" / "docs").mkdir()
    (ours / "shop" / "docs" / "beans.md").write_text("Beans", encoding="utf-8")
    session = begins(bench, ours)
    bench.leads._leads[bench.chats["Shop"]]._holds = False  # as on Windows
    return session


@pytest.fixture
def judged(bench, lead, ours):  # noqa: F811
    """What becomes of a command: True for ae's yes and False for its no."""
    def one(command, at="shop", **more):
        answer = asked(bench, lead, command, begins=str((ours / at).resolve()) if at else "", **more)
        return answer and answer[1]
    return one


def test_joined_commands_that_only_look_ask_nothing(bench, judged):  # noqa: F811
    for command in (
        "git status --short; git log -3 --format='%h %s'", 'git status --short; git log -3 --format="%h %an: %s"', "git log -3 --pretty='format:%h|%s' && git status -sb",
        'git log -3 --pretty=format:"%h %s"; git status', "git log -3 --format=tformat:'%h|%s'; ls",
        "git log --oneline -5 && git diff --stat | tail -5", "ls docs; cat README.md | head -20", "grep -n 'Beans' docs/beans.md | head -5",
        "sed -n '1,30p' README.md; wc -l README.md", "echo '---'; git show HEAD --stat 2>&1 | head -40", "find docs -name '*.md' | head",
    ):
        assert judged(command) is True, command
    assert not questions(bench)


@pytest.mark.parametrize("command", [
    # Writes, runs or goes online, also as the last of several.
    "git status; rm README.md", "git status && npm test", "git log -3 > log.txt", "ls; git fetch origin", "git status; gh pr list", "ls; curl https://example.com",
    "git status; git commit -m 'Count beans'", "git status; git branch -D beans", "ls | xargs rm", "sed -i 's/a/b/' README.md; ls", "find . -delete; ls",
    "git status; $(rm README.md)", "git status `rm README.md`", "git status & rm README.md", "ls\nrm README.md", "PYTHONPATH=docs ls; ls",
    # Another thing to each shell.
    "type README.md; ls",
    # git starts a program for these.
    'git log --output=format:"x"; ls', "git diff --ext-diff; ls", "git -c core.pager=x log; ls", "git log --output=x; ls",
])
def test_what_writes_runs_or_goes_online_is_refused(judged, command):
    assert judged(command) is False


@pytest.mark.parametrize("command", [
    "ls docs | cat", "ls; ls docs | cat", "ls docs\n| cat", "ls docs\n\n| cat", "head '@README.md'; ls", "ls; wc -l @README.md",
    "ls; grep -n '@README.md' docs/beans.md",
])
def test_on_windows_what_hands_on_what_is_in_the_files_is_refused(judged, monkeypatch, command):
    monkeypatch.setattr(leads, "WINDOWS", True)
    assert judged(command) is False


@pytest.mark.parametrize("more", [
    {"note": "This could show what's in “.env”."}, {"usual": False}, {"what": sessions.EDIT}, {"what": sessions.OTHER},
])
def test_a_shut_file_and_what_is_no_command_are_refused(judged, more):
    """A shut file, something typed into a program, and what's no command."""
    assert judged("ls; git status", **more) is False


def test_it_may_look_outside_the_project_too(bench, judged):  # noqa: F811
    assert judged("ls; cat ../papers/list.md") is True and not questions(bench)
