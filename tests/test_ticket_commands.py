import json

import pytest

from ae import settings, tickets
from ae.settings import ProjectSettings


@pytest.fixture(autouse=True)
def in_repo(repo, monkeypatch):
    monkeypatch.chdir(repo)
    return repo


@pytest.fixture
def ask(ae):
    def run(*args, **kwargs):
        result = ae("ticket", *args, "--json", **kwargs)
        assert result.exit_code == 0, result.output
        return json.loads(result.stdout)

    return run


def test_a_ticket_from_idea_to_done(ae, ask):
    epic = ask("new", "The shop", "--type", "epic")["id"]
    made = ask(
        "new", "Fix the login", "--text", "It breaks.", "--type", "bug", "--priority", "high",
        "--status", "ready", "--touches", "login page", "--parent", epic,
    )  # fmt: skip
    other = ask("new", "Other")["id"]
    assert made["parent"] == epic

    ask("comment", made["id"], "Started")
    ask("status", made["id"], "in progress")
    ask("link", made["id"], "--blocked-by", other, "--blocked-by", epic)

    shown = ask("show", f"#{made['id']}")
    assert shown["comments"][0]["text"] == "Started"
    assert shown["blocked_by"] == [other, epic]
    listed = ae("ticket", "list").stdout
    assert "Fix the login" in listed and "in progress" in listed
    assert f"waits for {other}, {epic}" in listed
    text = ae("ticket", "show", made["id"]).stdout
    for part in ("Fix the login", "bug", "high", "login page", "It breaks.", "Started"):
        assert part in text

    ask("status", other, "done")
    assert f"(waits for {epic})" in ae("ticket", "list").stdout
    ask("status", made["id"], "done")
    assert [ticket["id"] for ticket in ask("list")["tickets"]] == [epic]


def test_nothing_open(ae, ask):
    assert ask("list") == {"tickets": []}
    assert "No open tickets" in ae("ticket", "list").stdout


@pytest.mark.parametrize(
    "text",
    ["- did it", "-h is help", "--json is odd", "- how\n- what", "--text is an option"],
)
def test_text_may_start_with_a_dash(ask, text):
    title = text.split("\n")[0]
    ticket = ask("new", title, "--text", text, "--touches", title)["id"]
    ask("comment", ticket, text)

    shown = ask("show", ticket)

    assert (shown["title"], shown["text"], shown["touches"]) == (title, text, title)
    assert shown["comments"][0]["text"] == text


@pytest.mark.parametrize("mistake", ["--jsno", "--tex=two words", "-x"])
def test_a_mistyped_option_is_not_taken_for_text(ae, ask, mistake):
    ticket = ask("new", "One")["id"]

    assert ae("ticket", "comment", ticket, mistake).exit_code == 2
    assert ae("ticket", "comment", ticket, "- hello", "--text").exit_code == 2
    assert ask("show", ticket)["comments"] == []


def test_a_double_dash_still_ends_the_options(ae, ask):
    ticket = ask("new", "One")["id"]

    assert ae("ticket", "comment", ticket, "--", "--json").exit_code == 0
    assert ask("show", ticket)["comments"][0]["text"] == "--json"


def test_an_option_without_its_value_is_refused(ae):
    result = ae("ticket", "new", "- One", "--text")

    assert result.exit_code == 2
    assert "--text" in result.stderr


def test_long_text_can_be_piped_in(ask):
    long = "Überall\n\n- one\n" * 5000
    ticket = ask("new", "One", "--text", "-", input=long.encode())["id"]
    ask("comment", ticket, "-", input=b"\xef\xbb\xbfhello\r\nthere\r\n")

    shown = ask("show", ticket)
    assert shown["text"] == long.strip("\n")
    assert shown["comments"][0]["text"] == "hello\nthere"


@pytest.mark.parametrize(
    "args",
    [
        ["comment", "1", "  "],
        ["comment", "1", "-"],
        ["link", "1"],
        ["link", "1", "--parent", "1"],
        ["link", "1", "--blocked-by", "1"],
        ["status", "1", "lost"],
        ["show", "9"],
        ["new", "two\nlines"],
        ["new", "One", "--touches", "two\nlines"],
        ["new", "One", "--type", "wish"],
    ],
    ids=str,
)
def test_what_makes_no_sense_is_refused(ae, ask, args):
    ask("new", "One")

    result = ae("ticket", *args, "--json")

    assert result.exit_code == 1
    assert json.loads(result.stdout)["error"]
    assert len(ask("list")["tickets"]) == 1


def test_a_worktree_shares_its_projects_tickets(ask, git, in_repo, tmp_path, monkeypatch):
    ask("new", "One")
    git("worktree", "add", "-b", "fix-login", str(tmp_path / "shop-fix-login"), cwd=in_repo)
    inside = tmp_path / "shop-fix-login" / "deep"
    inside.mkdir()
    monkeypatch.chdir(inside)

    assert [ticket["title"] for ticket in ask("list")["tickets"]] == ["One"]


def test_outside_a_project_it_says_where_to_go(ae, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    result = ae("ticket", "list")

    assert result.exit_code == 1
    assert "project's folder" in result.stderr


def test_the_projects_own_store_is_used(ae, gh):
    settings.save_project(
        "shop", ProjectSettings(tickets="github", tickets_repo="someone/shop-tickets")
    )
    gh.when("api", code=1, stderr="gh: Bad credentials (HTTP 401)")

    result = ae("ticket", "new", "One")

    assert result.exit_code == 1
    assert "Bad credentials" in result.stderr
    assert tickets.open_store("shop", ProjectSettings()).open_tickets() == []
