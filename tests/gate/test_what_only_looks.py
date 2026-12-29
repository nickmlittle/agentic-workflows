"""With let her rip off, ae says yes itself to a lead's command only if every part of it surely only looks, in the project. It has no
sandbox, so whatever gets through here simply runs."""

import sys

import pytest
from test_let_rip import asked, begins, bench, ours, questions, rips  # noqa: F401

from ae import sessions
from ae.service import opened


@pytest.fixture
def lead(bench, ours):  # noqa: F811
    (ours / "shop" / "docs").mkdir()
    (ours / "shop" / "docs" / "beans.md").write_text("Beans", encoding="utf-8")
    return begins(bench, ours)


@pytest.fixture
def judged(bench, lead, ours):  # noqa: F811
    """What becomes of a command: True for ae's own yes, and None if the owner is asked."""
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
    "git log -3 --format='%h %G?'; ls", 'git log -3 --pretty=format:"%G?"; ls', 'git log --output=format:"x"; ls', "git diff --ext-diff; ls", "git -c core.pager=x log; ls", "git log --output=x; ls",
    # Outside the project.
    "ls; cat ../papers/list.md", "ls; ls ..", "ls; cat ~/papers/list.md", "ls; cat /etc/hosts", "ls; cat C:/papers/list.md", "git status; git -C ../papers log",
    # What comes after it would run elsewhere, and so would the next one.
    "cd docs && ls", "cd docs; git status", "ls && cd docs",
    # PowerShell hands on what's in the files.
    "ls docs | cat", "ls; ls docs | cat", "ls docs\n| cat", "ls docs\n\n| cat", "head '@README.md'; ls", "ls; wc -l @README.md", "ls; grep -n '@README.md' docs/beans.md",
])
def test_all_else_is_still_the_owners(judged, command):
    assert judged(command) is None


@pytest.mark.parametrize("more", [
    {"note": "This could show what's in “.env”."}, {"usual": False}, {"at": ""}, {"at": "papers"}, {"what": sessions.EDIT}, {"what": sessions.OTHER},
])
def test_what_ae_cannot_be_sure_of_is_the_owners(judged, ours, monkeypatch, more):  # noqa: F811
    """A shut file, something typed into a program, a shell that's somewhere else or nobody knows where, and what's no command."""
    monkeypatch.chdir(ours / "shop")  # where ae itself is says nothing of that shell
    assert judged("ls; git status", **more) is None


def test_it_goes_by_where_the_shell_is_by_then(judged, ours):  # noqa: F811
    """A `cd` before can last."""
    assert judged("cat beans.md; ls", at="shop/docs") is True
    if sys.platform != "win32":  # a link needs a right of its own there
        (ours / "shop" / "docs" / "far").symlink_to(ours / "papers")
        assert judged("ls; cat far/list.md") is True  # there's no such place from here on
        assert judged("ls; cat far/list.md", at="shop/docs") is None
        assert judged("ls; cat docs/far/list.md") is None


def test_an_opened_folder_changes_nothing_for_joined_ones_out_there(bench, judged, ours, monkeypatch):  # noqa: F811
    monkeypatch.setattr(bench.store, "opened", lambda project: [str((ours / "papers").resolve())])
    assert opened.may_open(str((ours / "papers").resolve()), [ours / "shop"])
    assert judged("ls; cat README.md") is True
    assert judged(f"ls; cat {(ours / 'papers' / 'list.md').as_posix()}") is None


def test_while_she_rips_only_those_rules_count(bench, judged):  # noqa: F811
    """There a command that came back is for the owner, also one like these."""
    rips(bench)
    leads = bench.leads._leads[bench.chats["Shop"]]
    leads._came_back.add("ls; git status")
    leads._holds = True
    assert judged("ls; git status") is None
    rips(bench, False)
    assert judged("ls; git status") is True
