from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from contracts import StoreContract
from fake_github import REPO, FakeGitHub

from ae import process, tickets
from ae.errors import AeError, MadeInPart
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


def test_every_open_ticket_comes_with_its_comments_in_one_go(store, github):
    first, second, done = (store.new(tickets.Draft(title)).id for title in ("One", "Two", "Three"))
    store.comment(first, "Said")
    store.comment(done, "Built")
    store.set_status(done, "done")
    github.calls.clear()
    found = {one.id: [said.text for said in one.comments] for one in store.open_with_comments()}
    assert found == {first: ["Said"], second: []} and len(github.calls) == 1


def test_a_ticket_with_more_comments_than_come_in_one_go_has_them_all(store, github):
    ticket = store.new(tickets.Draft("One")).id
    for number in range(102):  # GitHub gives 100 at most
        store.comment(ticket, f"Comment {number}")
    one, = store.open_with_comments()
    assert [said.text for said in one.comments] == [f"Comment {number}" for number in range(102)]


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


def test_an_issue_ae_did_not_drop_is_never_shown_as_dropped(store, github):
    """Issues closed as not planned before ae had the status stay as they were."""
    github.add("Before", closed=True).reason = "NOT_PLANNED"
    github.add("Opened again by hand", labels=["dropped", "ready"])
    github.add("Then merged", labels=["dropped"], closed=True)

    assert [store.show(number).status for number in "123"] == ["done", "ready", "done"]
    assert [ticket.id for ticket in store.open_tickets()] == ["2"]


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


def test_a_dropped_ticket_is_closed_as_not_planned(store, github):
    issue = github.add("One", labels=["bug", "Ready", "owner merges"])

    store.drop("1", "Not needed.")

    assert (issue.state, issue.reason) == ("CLOSED", "NOT_PLANNED")
    assert issue.labels == ["bug", "owner merges", "dropped"]


def test_what_was_called_done_can_still_be_called_dropped(store, github):
    """GitHub takes a reason only from an issue that's opened or closed by it."""
    issue = github.add("One", closed=True)

    store.drop("1", "Never built.")
    assert (issue.state, issue.reason, issue.labels) == ("CLOSED", "NOT_PLANNED", ["dropped"])

    store.set_status("1", "done")
    assert (issue.state, issue.reason, issue.labels) == ("CLOSED", "COMPLETED", [])


def test_an_issue_closed_before_is_not_opened_to_say_the_same(store, github):
    github.add("One", closed=True).reason = "NOT_PLANNED"

    store.set_status("1", "done")
    store.drop("1", "Never built.")

    assert not [payload for _, _, payload in github.writes if payload.get("state") == "open"]
    assert store.show("1").status == "dropped"


@pytest.mark.parametrize("breaks", ["_change", "_rest"], ids=["reply lost", "close fails"])
@pytest.mark.parametrize("change", ["drop", "done"])
def test_one_left_open_while_its_reason_changes_says_so(
    store, github, monkeypatch, change, breaks
):
    """`_change` breaks before the reply to opening it, and `_rest` after."""
    issue = github.add("One", labels=["dropped"] if change == "done" else [], closed=True)
    issue.reason = "NOT_PLANNED" if change == "done" else "COMPLETED"
    attempt = {
        "drop": lambda: store.drop("1", "Never built."),
        "done": lambda: store.set_status("1", "done"),
    }[change]
    really = getattr(github, breaks)

    def then_break(*args):
        reply = really(*args)
        github.broken["PATCH"] = "HTTP 502"
        return reply

    monkeypatch.setattr(github, breaks, then_break)
    if change == "drop":
        monkeypatch.setattr(store, "comment", lambda *_: None)  # so that only the PATCH breaks
    with pytest.raises(AeError, match="may still be open.*HTTP 502") as error:
        attempt()
    assert "again" in error.value.next_step
    assert issue.state == "OPEN"

    monkeypatch.setattr(github, breaks, really)
    github.broken.clear()
    attempt()
    assert store.show("1").status == ("dropped" if change == "drop" else "done")


def test_a_drop_that_stops_after_its_reason_says_so(store, github):
    github.add("One", labels=["ready"])
    github.broken["PATCH"] = "HTTP 502"

    with pytest.raises(AeError, match="reason is on ticket 1, but.*HTTP 502") as error:
        store.drop("1", "Not needed.")

    assert "ae ticket show 1" in error.value.next_step
    assert store.show("1").status == "ready"


BY_HAND = "**For:** you\r\n\r\n**Touches:** login page\r\n\r\n**Level:** high"


def test_an_edit_writes_only_what_changes(store, github):
    github.add("One", BY_HAND, ["Bug", "HIGH", "owner merges"])

    store.edit("1", tickets.Changes(title="New"))
    store.edit("1", tickets.Changes(type="feature"))

    assert [payload for _, _, payload in github.writes] == [
        {"title": "New"},
        {"labels": ["HIGH", "owner merges", "feature"]},
    ]
    assert github.issues[1].body == BY_HAND


@pytest.mark.parametrize(
    "change, body",
    [
        ({"touches": "menu"}, "**For:** you\n\n**Touches:** menu\n\n**Level:** high"),
        ({"touches": ""}, "**For:** you\n\n**Level:** high"),
        ({"text": "New."}, "New.\n\n**Touches:** login page"),
        ({"text": "**Touches:** menu\n\nNew."}, "**Touches:** menu\n\nNew."),
        ({"text": "New.", "touches": "menu"}, "New.\n\n**Touches:** menu"),
    ],
    ids=str,
)
def test_a_touches_line_written_by_hand_stays_where_it_is(store, github, change, body):
    github.add("One", BY_HAND)

    store.edit("1", tickets.Changes(**change))

    assert github.issues[1].body == body


@pytest.mark.parametrize(
    "change, body",
    [
        ({"touches": "menu"}, "**Touches:** a\n\nText.\n\n**Touches:** menu"),
        ({"touches": ""}, "Text."),
        ({"text": "New."}, "New.\n\n**Touches:** b"),
        ({"text": "**Touches:** c\n\nNew."}, "**Touches:** c\n\nNew."),
        ({"text": "**Touches:** c\n\nNew.", "touches": "d"}, "**Touches:** d\n\nNew."),
        ({"text": "**Touches:** c\n\nNew.", "touches": ""}, "New."),
        ({"text": "New.\n\n**Touches:** c", "touches": "d"}, "New.\n\n**Touches:** d"),
    ],
    ids=str,
)
def test_an_edit_never_adds_a_second_touches_line(store, github, change, body):
    github.add("One", "**Touches:** a\n\nText.\n\n**Touches:** b")

    store.edit("1", tickets.Changes(**change))

    assert github.issues[1].body == body
    if "touches" in change:
        assert store.show("1").touches == change["touches"]


def test_touches_can_be_added_to_an_issue_without_any(store, github):
    github.add("One", "Text.")
    github.add("Two")

    for ticket in ("1", "2"):
        store.edit(ticket, tickets.Changes(touches="menu"))

    assert github.issues[1].body == "Text.\n\n**Touches:** menu"
    assert github.issues[2].body == "**Touches:** menu"


def test_links_to_another_repo_can_be_taken_away(store, github):
    issue = github.add("One")
    issue.parent = {"id": "I_x", "number": 5, "repository": {"nameWithOwner": "someone/other"}}
    issue.blocked_by = [{**issue.parent, "id": "I_y", "number": 6}]

    store.edit("1", tickets.Changes(no_parent=True, not_blocked_by=("someone/other#6",)))

    assert issue.parent is None and issue.blocked_by == []


def test_an_edit_that_stops_half_way_says_so(store, github):
    github.add("Epic")
    github.add("One").parent = 1
    github.broken["removeSubIssue"] = "HTTP 502"

    with pytest.raises(AeError, match="Part of") as error:
        store.edit("2", tickets.Changes(title="New", no_parent=True))
    assert "HTTP 502" in str(error.value) and "ae ticket show 2" in error.value.next_step

    with pytest.raises(AeError, match="didn't do that"):
        store.edit("2", tickets.Changes(no_parent=True))


def test_an_edit_reports_labels_github_leaves_out(store, github):
    github.add("One")
    github.drops_labels = True

    with pytest.raises(AeError, match="bug"):
        store.edit("1", tickets.Changes(type="bug"))


@pytest.mark.timing
def test_changes_that_cross_on_the_way_are_all_kept(store, github):
    issue = github.add("One", "Old.\n\n**Touches:** login", ["bug", "high", "idea"])
    github.travel = 0.05

    with ThreadPoolExecutor(4) as pool:
        for attempt in [
            pool.submit(store.edit, "1", tickets.Changes(text="New.")),
            pool.submit(store.edit, "1", tickets.Changes(touches="menu")),
            pool.submit(store.edit, "1", tickets.Changes(type="feature")),
            pool.submit(store.set_status, "1", "ready"),
        ]:
            attempt.result()

    assert issue.body == "New.\n\n**Touches:** menu"
    assert sorted(issue.labels) == ["feature", "high", "ready"]


@pytest.mark.timing
def test_a_change_waits_its_turn_but_not_for_ever(store, github, monkeypatch):
    github.add("One")
    monkeypatch.setattr("ae.tickets.github.PATIENCE", 0.05)

    with store._one_at_a_time():
        with pytest.raises(AeError, match="[Aa]nother") as error:
            store.edit("1", tickets.Changes(title="New"))
    assert "again" in error.value.next_step
    assert github.writes == []


def test_nothing_is_written_when_a_linked_ticket_is_not_there(store, github):
    with pytest.raises(AeError, match="no ticket 9"):
        store.new(tickets.Draft(title="One", blocked_by=("9",)))

    assert github.writes == []


def test_a_ticket_made_but_not_linked_is_reported_with_its_number(store, github):
    github.add("Epic")
    github.broken["addSubIssue"] = "HTTP 502"

    with pytest.raises(MadeInPart, match="Ticket 2 was made") as error:
        store.new(tickets.Draft(title="One", parent="1"))
    assert error.value.made == "2"  # whoever asked keeps it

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
        lambda: store.drop("1", "Not needed."),
        lambda: store.edit("1", tickets.Changes(title="New")),
    ):
        with pytest.raises(AeError, match=said.split(" (")[0]) as error:
            attempt()
        assert "won't switch" in error.value.next_step
    assert github.writes == []
    assert not (home / ".local" / "share" / "ae" / "tickets").exists()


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


def test_looking_at_the_repo_does_not_wait_for_ever(monkeypatch):
    waited = []

    def run(args, text=None, timeout=None):
        waited.append(timeout)
        raise process.NoAnswer("gh didn't answer.")

    monkeypatch.setattr(process, "run", run)

    with pytest.raises(AeError, match="didn't answer"):
        tickets.open_store("shop", CHOSEN).setup_question()
    assert waited == [process.QUICK]


# Epics


def test_epics_come_in_one_go_and_a_slow_github_is_not_waited_for(store, github, monkeypatch):
    store.new(tickets.Draft("Shop", type="epic"))
    github.calls.clear()
    waited = []
    run = process.run
    monkeypatch.setattr(process, "run", lambda *args, timeout=None, **more: waited.append(timeout) or run(*args, timeout=timeout, **more))
    assert [one.title for one in store.epics()] == ["Shop"]
    assert len(github.calls) == 1 and 0 < waited[0] <= 4
    assert store.glance("1").title == "Shop" and len(github.calls) == 2 and 0 < waited[1] <= 4


def test_epics_on_many_pages_are_given_up_on_when_the_time_is_over(store, github, monkeypatch):
    from ae.tickets import github as module

    for title in "One", "Two", "Three":
        store.new(tickets.Draft(title, type="epic"))
    github.page = 1
    assert len(store.epics()) == 3
    now = iter([0.0, 1.0, 5.0])  # it begins, the first page, and the second
    monkeypatch.setattr(module, "time", SimpleNamespace(monotonic=lambda: next(now)))
    github.calls.clear()
    with pytest.raises(AeError, match="too much"):
        store.epics()
    assert len(github.calls) == 1


def test_a_risky_ticket_is_a_label_and_a_line_that_says_why(store, github):
    draft = tickets.Draft("Old files", text="Sweep them.", touches="storage", level="risky", why="It loses work.")

    ticket = store.new(draft).id
    store.edit(ticket, tickets.Changes(touches="storage, the list", text="Sweep the old ones."))

    issue = github.issues[int(ticket)]
    assert "risky" in issue.labels
    assert issue.body == "Sweep the old ones.\n\n**Risky:** It loses work.\n\n**Touches:** storage, the list"
    found = store.show(ticket)
    assert (found.text, found.why) == ("Sweep the old ones.", "It loses work.")


def test_reading_every_ticket_gives_up_rather_than_wait_for_ever(store, github, monkeypatch):
    waited = []
    monkeypatch.setattr(store, "_every", lambda query, part, until=None: waited.append(until) or [])

    store.every_ticket()

    assert waited[0] is not None
