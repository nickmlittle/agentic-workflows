import json
import os
import subprocess
import sys

import pytest

from ae import cli, settings, tickets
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


def test_a_ticket_is_changed_while_it_is_planned(ae, ask):
    epic, other = ask("new", "Epic")["id"], ask("new", "Other")["id"]
    ticket = ask(
        "new", "One", "--text", "Old.", "--parent", epic, "--blocked-by", other, "--blocked-by", epic
    )["id"]  # fmt: skip

    said = ask(
        "edit", f"#{ticket}", "--title", "- Two", "--text", "-", "--type", "bug",
        "--priority", "low", "--touches", "menu", "--no-parent",
        "--not-blocked-by", f"#{other}", "--not-blocked-by", epic, input=b"New.\r\nLonger.\n",
    )  # fmt: skip

    shown = ask("show", ticket)
    assert said == {"id": ticket}
    assert (shown["title"], shown["text"], shown["touches"]) == ("- Two", "New.\nLonger.", "menu")
    assert (shown["type"], shown["priority"], shown["status"]) == ("bug", "low", "idea")
    assert (shown["parent"], shown["blocked_by"]) == ("", [])
    assert f"ticket {ticket}" in ae("ticket", "edit", ticket, "--text=").stdout
    assert ask("show", ticket)["text"] == ""


@pytest.mark.parametrize("piped", [b"", b"\n", b" \r\n"])
def test_a_command_that_failed_does_not_empty_a_ticket(ae, ask, piped):
    ticket = ask("new", "One", "--text", "Old.")["id"]

    result = ae("ticket", "edit", ticket, "--text", "-", input=piped)

    assert result.exit_code == 1
    assert "piped" in result.stderr
    assert ask("show", ticket)["text"] == "Old."


def test_dropping_a_ticket_names_what_waited_for_it(ae, ask):
    big, small, other = (ask("new", title)["id"] for title in ("Big", "Small", "Other"))
    waits = ask("new", "Search", "--blocked-by", big, "--blocked-by", other)["id"]
    ask("status", ask("new", "Finished", "--blocked-by", big)["id"], "done")

    said = ae("ticket", "status", big, "dropped", "--reason", "- Split.", "--replaced-by", f"#{small}")

    assert f"Ticket {big} is now: dropped." in said.stdout
    assert f"{waits}  Search" in said.stdout and "Finished" not in said.stdout
    assert ask("show", big)["comments"][0]["text"] == f"Dropped: - Split.\n\nReplaced by: #{small}"
    assert f"(waits for {other})" in ae("ticket", "list").stdout


def test_dropping_a_ticket_nobody_waits_for(ae, ask):
    ticket = ask("new", "One")["id"]

    said = ask("status", ticket, "dropped", "--reason", "-", input=b"Not needed.\n")

    assert said == {"id": ticket, "status": "dropped", "waited": []}
    assert ask("show", ticket)["comments"][0]["text"] == "Dropped: Not needed."
    again = ae("ticket", "status", ticket, "dropped", "--reason", "Still not.")
    assert again.stdout == f"Ticket {ticket} is now: dropped.\n"


def test_a_ticket_dropped_without_a_reason_is_told_how(ae, ask):
    ask("new", "One")

    result = ae("ticket", "status", "1", "dropped")

    assert result.exit_code == 1
    assert "--reason" in result.stderr


def test_a_status_nobody_knows_is_what_is_wrong_whatever_comes_with_it(ae, ask):
    ask("new", "One")

    result = ae("ticket", "status", "1", "Dropped", "--reason", "Split.")

    assert result.exit_code == 1
    assert "'Dropped' isn't a ticket status" in result.stderr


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
        ["edit", "1"],
        ["edit", "1", "--title", ""],
        ["edit", "1", "--not-blocked-by", "2"],
        ["edit", "1", "--not-blocked-by", ""],
        ["edit", "9", "--title", "Two"],
        ["link", "1"],
        ["link", "1", "--parent", "1"],
        ["link", "1", "--blocked-by", "1"],
        ["link", "1", "--blocked-by", ""],
        ["link", "1", "--parent", "#"],
        ["new", "One", "--blocked-by", ""],
        ["new", "One", "--parent", ""],
        ["status", "1", "lost"],
        ["status", "1", "dropped"],
        ["status", "1", "dropped", "--reason", " "],
        ["status", "1", "dropped", "--reason", "-"],
        ["status", "1", "dropped", "--reason", "Split.", "--replaced-by", "1"],
        ["status", "1", "dropped", "--reason", "Split.", "--replaced-by", "9"],
        ["status", "1", "dropped", "--reason", "Split.", "--replaced-by", ""],
        ["status", "1", "done", "--reason", "Split."],
        ["status", "1", "done", "--replaced-by", "1"],
        ["new", "One", "--status", "dropped"],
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


def test_the_list_does_not_pretend_to_know_the_comments(ask):
    ask("comment", ask("new", "One")["id"], "hello")

    assert "comments" not in ask("list")["tickets"][0]


def test_it_says_when_a_project_has_no_settings(ae):
    assert "shop has no settings yet" in ae("ticket", "list").stderr

    settings.save_project("shop", ProjectSettings())
    assert ae("ticket", "list").stderr == ""


def test_text_arrives_as_typed_from_a_real_command_line(ask, in_repo):
    """Typer would otherwise fill in $NAMES, ~ and * on Windows."""
    typed = "$DEMO %DEMO% ~ *"
    command = [sys.executable, "-m", "ae.cli", "ticket"]
    environment = {**os.environ, "DEMO": "filled in"}

    for args in (["new", typed], ["new", "~"], ["comment", "1", typed]):
        subprocess.run([*command, *args], cwd=in_repo, env=environment, check=True)

    assert ask("show", "1")["title"] == typed
    assert ask("show", "1")["comments"][0]["text"] == typed
    assert ask("show", "2")["title"] == "~"


def test_the_command_line_is_told_not_to_fill_anything_in(monkeypatch):
    """The same on every system, as the test above can only fail on Windows."""
    given = {}
    monkeypatch.setattr("ae.cli.app", lambda **options: given.update(options))

    cli.main()

    assert given["windows_expand_args"] is False


def test_a_repo_elsewhere_with_the_same_name_does_not_get_these_tickets(
    ae, ask, git, tmp_path, monkeypatch
):
    ask("new", "One")
    elsewhere = tmp_path / "shop"
    elsewhere.mkdir()
    git("init", cwd=elsewhere)
    monkeypatch.chdir(elsewhere)

    result = ae("ticket", "list")

    assert result.exit_code == 1
    assert "project's folder" in result.stderr


def test_a_ticket_is_everyday_unless_it_says_it_is_risky_and_why(ae, ask):
    plain = ask("new", "Tidy the list")["id"]
    risky = ask("new", "Clear old files", "--level", "risky", "--why", "A mistake loses work.")["id"]

    assert (ask("show", plain)["level"], ask("show", plain)["why"]) == ("everyday", "")
    assert "Level: everyday" in ae("ticket", "show", plain).output
    assert "Level: risky, as A mistake loses work." in ae("ticket", "show", risky).output
    assert "risky" in ae("ticket", "list").output

    ask("edit", risky, "--level", "everyday")
    ask("edit", plain, "--level", "risky", "--why", "It deletes branches.")

    assert (ask("show", risky)["level"], ask("show", risky)["why"]) == ("everyday", "")
    assert (ask("show", plain)["level"], ask("show", plain)["why"]) == ("risky", "It deletes branches.")


@pytest.mark.parametrize("asked", [
    ["--level", "risky"], ["--why", "Nothing is risky here."], ["--level", "high"],
])
def test_a_level_that_does_not_add_up_changes_nothing(ae, ask, asked):
    ticket = ask("new", "One")["id"]

    assert ae("ticket", "edit", ticket, *asked).exit_code
    assert ae("ticket", "new", "Two", *asked).exit_code
    assert ask("show", ticket)["level"] == "everyday"
    assert len(ask("list")["tickets"]) == 1
