"""The prototypes of a project: which there are, which of them are in play, and opening one from before."""

from contextlib import closing
from dataclasses import replace

import pytest
from designs_tools import a_design

from ae import tickets
from ae.errors import AeError
from ae.rules import designs as shows
from ae.rules import prototypes as rules
from ae.service import designs, prototypes
from ae.service.store import Store
from ae.service.web import Requests

PAGE = "<!doctype html><title>{}</title><h1>{}</h1>"


# What's a prototype, by its files


@pytest.mark.parametrize("names, found", [
    (["index.html", "v1.html", "v2.html"], {1: ["v1.html"], 2: ["v2.html"]}),
    (["v1a.html", "v1b.html", "v2.html", "v10.html"], {1: ["v1a.html", "v1b.html"], 2: ["v2.html"], 10: ["v10.html"]}),
    (["v1.html", "v1-page.html", "v1-build.py", "fonts.html", "a.png"], {1: ["v1.html"]}),
    (["index.html", "panel.js"], {1: ["index.html"]}),
    (["index.html", "photos.html"], {1: ["photos.html"]}),  # the first one only shows the other
    (["right.html", "a-finished.png"], {}),  # what was built, beside what was signed off
    (["notes.md"], {}), ([], {}), (["v0.html", "v12345.html"], {1: ["v0.html", "v12345.html"]}),
])
def test_the_versions_in_a_folder(names, found):
    assert rules.versions(names) == found


@pytest.mark.parametrize("path, ticket", [
    ("docs/drawings/12-refund", "12"), ("drawings/12-refund/v1.html", "12"), ("docs/drawings/refund", ""), ("designs/list/a.html", ""),
    ("docs/drawings/0-x", ""), ("docs/drawings/12", "12"), ("docs/drawings/12x", ""), ("docs/12-old/drawings/7-new", "7"),
    ("docs/12-old/list/a.html", ""),
])
def test_the_ticket_by_the_folder_s_name(path, ticket):
    assert rules.ticket_of(path) == ticket


@pytest.mark.parametrize("folder, name", [("12-refund-a-part", "Refund a part"), ("sketches", "Sketches"), ("12", "12"), ("12-", "12-")])
def test_a_name_out_of_the_folder_s(folder, name):
    assert rules.called(folder) == name


def a_ticket(id="12", status="in progress", text="", **more):
    return {"id": id, "title": f"Ticket {id}", "status": status, "text": text, "comments": (), **more}


def test_in_play_until_its_ticket_is_done():
    assert not rules.stands("12-refund", ["v1.html"], a_ticket(), [])["archived"]
    for status in ("done", "dropped"):
        assert rules.stands("12-refund", ["v1.html"], a_ticket(status=status), []) == {"archived": True, "why": f"Ticket 12 is {status}"}


def test_in_play_while_a_ticket_that_is_open_goes_by_it():
    """What was tried and agreed often gets built by another ticket, and its own is done by then."""
    builds = a_ticket("20", "ready", "**The version:** v2, `docs/drawings/12-refund/v2.html`, as agreed.")
    others = [a_ticket("21", text=text) for text in ("In docs/drawings/12-refund/, as in 12-refund", "drawings/112-refund/v2.html",
                                                     "drawings/12-refund/v2.html5", "drawings/12-refund/v3.html", "12-refund/v2.html")]
    done = a_ticket(status="done")
    assert rules.stands("12-refund", ["v1.html", "v2.html"], done, [*others, builds]) == {"archived": False, "why": "Still to be built, by ticket 20"}
    said = a_ticket("22", comments=("Go by drawings/12-refund/v1.html.",))
    assert rules.stands("12-refund", ["v1.html", "v2.html"], done, [builds, said])["why"] == "Still to be built, by tickets 20 and 22"
    assert rules.stands("12-refund", ["v1.html", "v2.html"], done, others)["archived"]


def test_without_a_ticket_it_is_in_play_and_says_so():
    assert rules.stands("refund", ["v1.html"], None, []) == {"archived": False, "why": "No ticket says whether it's built"}


@pytest.mark.parametrize("by_itself, by_hand, archived, forgets", [
    (False, None, False, False), (True, None, True, False), (False, "archive", True, False), (True, "play", False, False),
    (True, "archive", True, True), (False, "play", False, True),  # then the ticket says the same, so that counts again
])
def test_what_the_owner_moved_counts_over_the_ticket(by_itself, by_hand, archived, forgets):
    assert rules.moved(by_itself, by_hand) == (archived, forgets)


@pytest.mark.parametrize("page, title", [
    (b"<title>Pay &amp; go</title>", "Pay & go"), (b"<TITLE lang=en>\n  Two\n lines </TITLE>", "Two lines"), (b"<title></title>", ""), (b"<h1>x", ""),
    (b"<title>a\xe2\x80\xaeb</title>", "a b"), (b"<title>\xff</title>", ""), (b"<title>" + b"x" * 200 + b"</title>", "x" * shows.LONGEST["name"]),
])
def test_what_a_page_is_called(page, title):
    assert prototypes.title_of(page) == title


# The ones from before, in git


@pytest.fixture
def store(home):
    with closing(Store(home / "ae.db")) as store:
        yield store


@pytest.fixture
def project(store, repo):
    return store.make_project("Shop", [str(repo)])["project"]["id"]


@pytest.fixture
def draws(git, repo):
    """Commits these files, by their paths."""
    def commits(files, at=repo):
        for path, text in files.items():
            file = at / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(text if isinstance(text, bytes) else (PAGE.format(text, text)).encode())
        git("add", "-A", cwd=at)
        git("commit", "-qm", "Drawings", cwd=at)
        return git("rev-parse", "HEAD", cwd=at)

    return commits


class Tracker:
    """Its tickets, and how often each was looked up."""

    def __init__(self):
        self.all, self.shown, self.down = {}, [], False

    def add(self, id, status="in progress", text="", parent="", comment=""):
        said = [tickets.Comment(comment, "2026-03-01T10:00:00Z")] if comment else []
        self.all[id] = tickets.Ticket(f"Ticket {id}", text, status=status, id=id, parent=parent, comments=said)

    def open_tickets(self):
        if self.down:
            raise AeError("GitHub can't be reached.")
        return [replace(one, comments=[]) for one in self.all.values() if one.status not in tickets.CLOSED]  # as from GitHub

    def show(self, id):
        self.shown.append(id)
        if id not in self.all:
            raise AeError(f"There's no ticket {id}.")
        return self.all[id]


@pytest.fixture
def tracker(monkeypatch):
    tracker = Tracker()
    monkeypatch.setattr(prototypes, "tickets_of", lambda project: tracker)
    return tracker


@pytest.fixture
def shelf(store):
    return prototypes.Prototypes(store)


def by_name(told):
    """By their folders, or by the name if ae keeps it."""
    return {one["where"].split("/")[-1] or one["name"]: one for one in told["prototypes"]}


def test_those_from_before_are_in_the_right_half(shelf, project, draws, tracker):
    draws({"docs/drawings/12-refund/index.html": "Give it back", "docs/drawings/12-refund/v1.html": "v1", "docs/drawings/12-refund/v2.html": "v2",
           "docs/drawings/13-till/v1.html": "A till", "drawings/14-stock/v1.html": "v1", "docs/drawings/15-shelf/right.html": "Is it right?",
           "docs/drawings/old/index.html": "Old one"})
    tracker.add("12"), tracker.add("13", "done"), tracker.add("14", "dropped")
    told = shelf.of(project)
    found = by_name(told)
    assert told["problem"] == ""
    assert {name: (one["archived"], one["ticket"], one["version"]) for name, one in found.items()} == {
        "12-refund": (False, "12", 2), "13-till": (True, "13", 1), "14-stock": (True, "14", 1), "old": (False, "", 1)}
    assert {one["name"] for one in told["prototypes"]} == {"Give it back", "Till", "Stock", "Old one"}
    assert found["12-refund"]["why"] == "Ticket 12 is in progress"
    assert not any(one["by_hand"] for one in told["prototypes"])


def test_what_was_agreed_in_a_comment_of_the_ticket_it_is_part_of_counts_too(shelf, project, draws, tracker):
    draws({"docs/drawings/12-refund/v1.html": "one", "docs/drawings/13-till/v1.html": "two"})
    tracker.add("10", "ready", comment="**The version:** v1, `docs/drawings/12-refund/v1.html`")
    tracker.add("12", "done", parent="10"), tracker.add("13", "done", parent="10")
    found = by_name(shelf.of(project))
    assert (found["12-refund"]["archived"], found["12-refund"]["why"]) == (False, "Still to be built, by ticket 10")
    assert found["13-till"]["archived"]
    tracker.add("10", "done")
    assert by_name(shelf.of(project))["12-refund"]["archived"]


def test_one_that_is_only_on_a_branch_shows_too_and_main_s_own_files_come_first(shelf, project, draws, tracker, repo, git):
    draws({"docs/drawings/12-refund/v1.html": "main's"})
    git("checkout", "-qb", "12-refund", cwd=repo)
    on_branch = draws({"docs/drawings/12-refund/v1.html": "changed", "docs/drawings/12-refund/v2.html": "newer", "docs/drawings/13-till/v1.html": "new"})
    git("checkout", "-q", "-", cwd=repo)
    tracker.add("12"), tracker.add("13")
    found = by_name(shelf.of(project))
    assert set(found) == {"12-refund", "13-till"}
    first, second = [one["designs"][0] for one in found["12-refund"]["sets"]]
    assert first["sha"] != on_branch and second["sha"] == on_branch
    assert b"main's" in prototypes.read(shelf.place(project, found["12-refund"]["id"], 1, "A"))
    assert b"newer" in prototypes.read(shelf.place(project, found["12-refund"]["id"], 2, "A"))


def test_a_and_b_are_two_designs_of_one_version(shelf, project, draws, tracker):
    draws({"drawings/12-refund/v1a.html": "a", "drawings/12-refund/v1b.html": "b"})
    one, = shelf.of(project)["prototypes"]
    assert [(each["key"], each["file"]) for each in one["sets"][0]["designs"]] == [
        ("A", "drawings/12-refund/v1a.html"), ("B", "drawings/12-refund/v1b.html")]
    assert b"<h1>b</h1>" in prototypes.read(shelf.place(project, one["id"], 1, "B"))


def test_opening_one_shows_what_the_commit_has_and_changes_nothing(shelf, store, project, draws, tracker, repo, git, home):
    draws({"docs/drawings/12-refund/v1.html": "committed"})
    (repo / "docs/drawings/12-refund/v1.html").write_text("only in the folder", encoding="utf-8")
    (repo / "docs/drawings/12-refund/v2.html").write_text(PAGE.format("x", "not in git"), encoding="utf-8")
    one, = shelf.of(project)["prototypes"]
    was, state = git("status", "--porcelain", cwd=repo), store.state()
    assert one["version"] == 1
    assert b"committed" in prototypes.read(shelf.place(project, one["id"], 1, "A"))
    assert git("status", "--porcelain", cwd=repo) == was and store.state() == state


@pytest.mark.parametrize("id, version, key", [
    ("{repo}/docs/drawings/12-refund", 2, "A"), ("{repo}/docs/drawings/12-refund", 1, "B"), ("{repo}/docs/drawings/12-refund/../../..", 1, "A"),
    ("{repo}/docs", 1, "A"), ("{repo}/secret", 1, "A"), ("other/docs/drawings/12-refund", 1, "A"), ("", 1, "A"), ("--help", 1, "A"),
])
def test_only_what_ae_lists_itself_can_be_opened(shelf, project, draws, tracker, repo, id, version, key):
    draws({"docs/drawings/12-refund/v1.html": "one", "secret/v1.html": "no drawing", "docs/v1.html": "neither"})
    with pytest.raises(AeError):
        shelf.place(project, id.format(repo=repo.name), version, key)


def test_a_link_and_what_is_no_page_are_not_opened(shelf, project, draws, tracker, repo, tmp_path):
    (tmp_path / "secret.html").write_text(PAGE.format("s", "secret"), encoding="utf-8")
    folder = repo / "docs/drawings/12-refund"
    folder.mkdir(parents=True)
    try:
        (folder / "v1.html").symlink_to(tmp_path / "secret.html")
    except OSError:
        pytest.skip("needs links")
    draws({"docs/drawings/12-refund/v2.html": b"no page in here"})
    one, = shelf.of(project)["prototypes"]
    for version, why in ((1, "ordinary"), (2, "no page")):
        with pytest.raises(AeError, match=why):
            prototypes.read(shelf.place(project, one["id"], version, "A"))


# Those that ae keeps itself


def test_a_set_that_ae_keeps_is_one_prototype_with_all_its_versions(shelf, store, project, draws, tracker, repo):
    chat = store.state()["conversations"][0]["id"]
    for version in (1, 2):
        sha = draws({"designs/list/a.html": f"Version {version}"})
        designs.take(store, chat, name="The list", version=version, folder=repo, commit=sha, designs=[a_design(file="designs/list/a.html")])
    one, = shelf.of(project)["prototypes"]
    assert (one["name"], one["version"], one["ticket"], one["archived"]) == ("The list", 2, "", False)
    assert one["kept"] == [each["id"] for each in store.state()["design_sets"]] and one["sets"] == []


def test_a_set_in_a_ticket_s_folder_goes_by_that_ticket_and_is_there_once(shelf, store, project, draws, tracker, repo):
    file, chat = "docs/drawings/12-refund/v1.html", store.state()["conversations"][0]["id"]
    designs.take(store, chat, name="Refunds", version=1, folder=repo, commit=draws({file: "one"}), designs=[a_design(file=file)])
    tracker.add("12", "done")
    one, = shelf.of(project)["prototypes"]
    assert (one["name"], one["ticket"], one["archived"]) == ("Refunds", "12", True)
    draws({"docs/drawings/12-refund/v2.html": "a version that ae doesn't keep"})
    assert set(by_name(shelf.of(project))) == {"Refunds", "12-refund"}


def test_another_project_s_are_not_in_it(shelf, store, project, draws, tracker, repo, tmp_path):
    other = store.make_project("Garden")
    designs.take(store, store.state()["conversations"][0]["id"], name="The list", version=1, folder=repo, commit=draws({"a.html": "x"}), designs=[a_design()])
    assert len(shelf.of(project)["prototypes"]) == 1
    assert shelf.of(other["project"]["id"]) == {"prototypes": [], "problem": ""}


# Moving one by hand


def test_the_owner_moves_one_and_back_and_it_stays_so_after_ae_was_closed(store, project, draws, tracker, home):
    draws({"docs/drawings/12-refund/v1.html": "one", "docs/drawings/13-till/v1.html": "two"})
    tracker.add("12"), tracker.add("13", "done")
    shelf = prototypes.Prototypes(store)
    ids = {name: one["id"] for name, one in by_name(shelf.of(project)).items()}
    shelf.move(project, ids["12-refund"], True), shelf.move(project, ids["13-till"], False)
    store.close()
    with closing(Store(home / "ae.db")) as again:
        shelf = prototypes.Prototypes(again)
        found = by_name(shelf.of(project))
        assert [(one["archived"], one["by_hand"]) for one in (found["12-refund"], found["13-till"])] == [(True, True), (False, True)]
        shelf.move(project, ids["12-refund"], False)
        now = by_name(shelf.of(project))["12-refund"]
        assert (now["archived"], now["by_hand"]) == (False, False)
        tracker.add("12", "done")  # and from then on its ticket counts again
        assert by_name(shelf.of(project))["12-refund"]["archived"]


def test_only_one_that_is_there_can_be_moved(shelf, store, project, tracker):
    with pytest.raises(AeError):
        shelf.move(project, "shop/docs/drawings/12-refund", True)
    with pytest.raises(AeError):
        shelf.move("no", "x", True)
    assert store.shelved(project) == {}


# When the tickets can't be read


def test_without_the_tickets_none_is_archived_by_itself_and_it_says_so(shelf, project, draws, tracker):
    draws({"docs/drawings/12-refund/v1.html": "one", "docs/drawings/13-till/v1.html": "two"})
    tracker.add("12", "done"), tracker.add("13")
    ids = {name: one["id"] for name, one in by_name(shelf.of(project)).items()}
    shelf.move(project, ids["12-refund"], False), shelf.move(project, ids["13-till"], True)
    shelf = prototypes.Prototypes(shelf.store)
    tracker.down = True
    told = shelf.of(project)
    assert "GitHub can't be reached." in told["problem"]
    found = by_name(told)
    assert found["12-refund"]["why"] == "ae can't read its ticket now" and not found["12-refund"]["archived"]
    assert found["13-till"]["archived"]
    tracker.down = False
    assert by_name(shelf.of(project))["12-refund"]["by_hand"]  # what they moved wasn't forgotten meanwhile


def test_a_closed_ticket_is_looked_up_once_and_one_that_is_not_there_says_so(shelf, project, draws, tracker):
    draws({"docs/drawings/12-refund/v1.html": "one", "docs/drawings/99-gone/v1.html": "two"})
    tracker.add("12", "done")
    for _ in range(2):
        found = by_name(shelf.of(project))
    assert tracker.shown.count("12") == 1
    assert (found["99-gone"]["archived"], found["99-gone"]["why"]) == (False, "There's no ticket 99 to go by")
    tracker.add("12", "ready")
    assert not by_name(shelf.of(project))["12-refund"]["archived"]


# What the page can ask


def test_the_page_moves_one(store, project, draws, tracker):
    draws({"docs/drawings/12-refund/v1.html": "one"})
    asks = Requests(store, None)
    one, = asks.prototypes(project)["prototypes"]
    asks.shelve(project, one["id"], True)
    one, = asks.prototypes(project)["prototypes"]
    assert one["archived"] and one["by_hand"]
