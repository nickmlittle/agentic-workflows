import pytest
from contracts import StoreContract
from fake_github import REPO, FakeGitHub

from ae import process, tickets
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project

CHOSEN = ProjectSettings(tickets="github", tickets_repo=REPO)


@pytest.fixture
def github(gh, monkeypatch):
    fake = FakeGitHub()
    monkeypatch.setattr(gh, "run", fake.run)
    return fake


@pytest.fixture
def store(github):
    return tickets.open_store("shop", CHOSEN)


class TestGitHub(StoreContract):
    @pytest.fixture
    def store(self, store):
        return store


class TestGitHubInSmallPages(StoreContract):
    """The same again when every list arrives in pieces."""

    @pytest.fixture
    def store(self, store, github):
        github.page = 1
        return store


# Reading


def test_an_issue_written_by_hand_can_be_read(store, github):
    issue = github.add(
        "By hand",
        "**For:** you\r\n\r\n**Touches:** login page\r\n\r\n**Level:** high",
        ["Bug", "HIGH", "owner merges"],
    )
    issue.parent = {"number": 5, "repository": {"nameWithOwner": "someone/other"}}

    shown = store.show("1")

    assert (shown.type, shown.priority, shown.status) == ("bug", "high", "")
    assert shown.touches == "login page"
    assert shown.text == "**For:** you\n\n**Touches:** login page\n\n**Level:** high"
    assert shown.parent == "someone/other#5"


def test_a_closed_issue_is_done_whatever_its_labels_say(store, github):
    github.add("One", labels=["in review"], closed=True)

    assert store.show("1").status == "done"


# Writing


def test_a_ticket_is_an_ordinary_issue(store, github):
    store.new(tickets.Draft(title="One", text="It breaks.", type="bug", touches="login"))

    issue = github.issues[1]
    assert issue.body == "It breaks.\n\n**Touches:** login"
    assert issue.labels == ["bug", "medium", "idea"]


def test_a_new_status_keeps_the_other_labels(store, github):
    github.add("One", labels=["bug", "Ready", "owner merges"])

    store.set_status("1", "in review")
    assert github.issues[1].labels == ["bug", "owner merges", "in review"]

    store.set_status("1", "done")
    assert github.issues[1].labels == ["bug", "owner merges"]
    assert github.issues[1].state == "CLOSED"


def test_nothing_is_written_when_a_linked_ticket_is_not_there(store, github):
    with pytest.raises(AeError, match="no ticket 9"):
        store.new(tickets.Draft(title="One", blocked_by=("9",)))

    assert github.writes == []


def test_a_ticket_made_but_not_linked_is_reported_with_its_number(store, github):
    github.add("Epic")
    github.broken["addSubIssue"] = "HTTP 502"

    with pytest.raises(AeError, match="Ticket 2 was made") as error:
        store.new(tickets.Draft(title="One", parent="1"))

    assert "HTTP 502" in str(error.value)
    assert "again" in error.value.next_step


def test_a_new_ticket_is_not_looked_up_as_github_may_not_show_it_yet(store, github):
    epic = store.new(tickets.Draft(title="Epic", type="epic")).id
    github.calls.clear()

    made = store.new(tickets.Draft(title="One", parent=epic, blocked_by=(epic,), status="done"))

    looked_up = [call[2].get("number") for call in github.calls if call[0] == "query"]
    assert int(made.id) not in looked_up
    assert github.issues[2].state == "CLOSED"
    assert github.issues[2].parent == 1 and github.issues[2].blocked_by == [1]


def test_labels_github_leaves_out_are_reported(store, github):
    github.add("One")
    github.drops_labels = True

    with pytest.raises(AeError, match="ready"):
        store.set_status("1", "ready")


# When GitHub stops working


@pytest.mark.parametrize("said", ["gh: Bad credentials (HTTP 401)", "error connecting"])
def test_a_failure_stops_with_the_reason_and_never_uses_files(store, github, home, said):
    github.add("One")
    github.broken["query"] = said

    for attempt in (
        store.check,
        store.open_tickets,
        lambda: store.show("1"),
        lambda: store.new(tickets.Draft(title="Two", parent="1")),
        lambda: store.comment("1", "hello"),
        lambda: store.set_status("1", "ready"),
    ):
        with pytest.raises(AeError, match=said.split(" (")[0]) as error:
            attempt()
        assert "won't switch" in error.value.next_step
    assert github.writes == []
    assert not (home / ".local").exists()


@pytest.mark.parametrize("said", ["gh: HTTP 502", "error connecting to api.github.com"])
def test_a_lost_reply_does_not_lead_to_a_second_copy(store, github, said):
    github.add("One")
    github.broken["POST"] = said
    github.loses_replies = True

    for attempt, look in (
        (lambda: store.new(tickets.Draft(title="Two")), "ae ticket list"),
        (lambda: store.comment("1", "hello"), "ae ticket show 1"),
    ):
        with pytest.raises(AeError, match="may have gone through") as error:
            attempt()
        assert look in error.value.next_step and "won't switch" in error.value.next_step


def test_a_clear_no_is_not_called_a_maybe(store, github):
    github.broken["POST"] = "gh: Validation Failed (HTTP 422)"

    with pytest.raises(AeError, match="didn't do that"):
        store.new(tickets.Draft(title="Two"))


def test_an_answer_that_makes_no_sense_is_a_failure(gh):
    gh.when("api", stdout="<html>")

    with pytest.raises(AeError, match="no sense"):
        tickets.open_store("shop", CHOSEN).open_tickets()


def test_gh_missing_stops_too(monkeypatch):
    monkeypatch.setattr(process.shutil, "which", lambda _: None)

    with pytest.raises(AeError, match="gh isn't installed") as error:
        tickets.open_store("shop", CHOSEN).check()
    assert "won't switch" in error.value.next_step


@pytest.mark.parametrize("repo", ["", "shop", "a/b/c", "a/..", "a b/c"])
def test_a_repo_that_is_not_one_is_refused(repo):
    with pytest.raises(AeError):
        tickets.open_store("shop", ProjectSettings(tickets="github", tickets_repo=repo))


# Choosing GitHub


def test_github_is_used_only_once_tested_and_agreed(github):
    asked = []

    assert tickets.choose("shop", CHOSEN, lambda question: asked.append(question) or False) is False
    assert load_project("shop") is None

    assert tickets.choose("shop", CHOSEN, lambda question: True) is True
    assert load_project("shop") == CHOSEN
    assert REPO in asked[0] and "public" not in asked[0]
    assert github.writes == []


@pytest.mark.parametrize(
    "wrong",
    [{"hasIssuesEnabled": False}, {"viewerPermission": "READ"}, {"isArchived": True}],
    ids=str,
)
def test_a_repo_that_cannot_hold_tickets_is_refused_without_asking(github, wrong):
    github.info.update(wrong)

    with pytest.raises(AeError):
        tickets.choose("shop", CHOSEN, lambda question: pytest.fail("asked anyway"))
    assert load_project("shop") is None


def test_a_public_repo_comes_with_a_warning(github):
    github.info["visibility"] = "PUBLIC"
    asked = []

    tickets.choose("shop", CHOSEN, lambda question: asked.append(question) or False)

    assert "is public" in asked[0] and "comment" in asked[0] and "private repo" in asked[0]


def test_files_need_no_question():
    files = ProjectSettings()

    assert tickets.choose("shop", files, lambda question: pytest.fail("asked")) is True
    assert load_project("shop") == files
