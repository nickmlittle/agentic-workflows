"""The live plan against real tickets: what's listed, what a change writes to the tracker, and Undo."""

import dataclasses

import pytest

from ae import tickets
from ae.errors import AeError
from ae.service.known import tickets_of
from ae.service.live import Live
from ae.service.store import Store


@pytest.fixture
def made(tmp_path):
    store = Store(tmp_path / "ae.db")
    project = store.make_project("shop")["project"]
    yield store, project["id"], tickets_of(project), Live(store)
    store.close()


def titles(rows):
    return [one["title"] for one in rows]


def shown(view):
    return [titles(one["tickets"]) for one in view["builds"]], titles(view["backlog"])


def number(view, title):
    every = [*view["backlog"], *(one for build in view["builds"] for one in build["tickets"])]
    return next(one["id"] for one in every if one["title"] == title)


def jot(live, project, *names):
    for name in names:
        view = live.add(project, name)
    return view


def test_you_split_your_ui_first_example_into_two_builds_without_the_lead(made):
    """1. "You split your UI-first example into two builds on the page, without the lead"."""
    store, project, _, live = made
    view = jot(live, project, "New header", "New basket", "Wishlist", "Gift cards")
    view = live.move(project, [number(view, "New header")], "new")
    build = view["builds"][0]["id"]
    view = live.move(project, [number(view, name) for name in ("New basket", "Wishlist", "Gift cards")], build)
    view = live.move(project, [number(view, "Wishlist"), number(view, "Gift cards")], "new", after=build)
    assert shown(view) == ([["New header", "New basket"], ["Wishlist", "Gift cards"]], [])
    assert view["said"] == "Moved 2 tickets to a follow-up."
    assert Live(store).view(project)["builds"] == view["builds"]  # and it's kept


def test_a_jotted_ticket_is_an_idea_in_the_tracker_with_its_label_or_none(made):
    _, project, tracker, live = made
    view = live.add(project, "Emails arrive twice", "bug")
    view = live.add(project, "Something")
    assert [(one["title"], one["type"]) for one in view["backlog"]] == [("Emails arrive twice", "bug"), ("Something", "")]
    assert [(one.title, one.type, one.status) for one in tracker.open_tickets()] == \
        [("Emails arrive twice", "bug", "idea"), ("Something", "feature", "idea")]
    view = live.edit(project, number(view, "Something"), label="feature")
    assert view["backlog"][1]["type"] == "feature" and view["said"] == "“Something” is now labelled new feature."


def test_only_what_hasnt_started_is_listed(made):
    _, project, tracker, live = made
    epic = tracker.new(tickets.Draft("A feature", type="epic", status="ready")).id
    tracker.new(tickets.Draft("In a feature", status="ready", parent=epic))
    tracker.new(tickets.Draft("Being built", status="in progress"))
    tracker.new(tickets.Draft("Done", status="done"))
    tracker.new(tickets.Draft("Waiting", status="ready"))
    assert titles(live.view(project)["backlog"]) == ["Waiting"]


def test_edit_and_split_write_to_the_tracker_and_undo_takes_them_back(made):
    _, project, tracker, live = made
    view = jot(live, project, "Search")
    id = number(view, "Search")
    view = live.edit(project, id, title="Search on a phone", text="The box fits.")
    assert (tracker.show(id).title, tracker.show(id).text) == ("Search on a phone", "The box fits.")
    view = live.split(project, id, "Search box", "Search results")
    assert titles(view["backlog"]) == ["Search box", "Search results"]
    assert [one.text for one in tracker.open_tickets()] == ["The box fits.", "The box fits."]
    view = live.undo(project, view["undo"]["press"])
    assert titles(view["backlog"]) == ["Search on a phone"] and view["said"].startswith("Taken back: Split")
    assert titles(live.undo(project, view["undo"]["press"])["backlog"]) == ["Search"]
    assert [one.title for one in tracker.open_tickets()] == ["Search"]


def test_undo_takes_back_a_move_and_only_the_latest_change(made):
    _, project, _, live = made
    view = jot(live, project, "One", "Two")
    earlier = view["undo"]["press"]
    view = live.move(project, [number(view, "Two")], "backlog", top=True)
    with pytest.raises(AeError):
        live.undo(project, earlier)
    assert titles(live.undo(project, view["undo"]["press"])["backlog"]) == ["One", "Two"]


def test_undo_leaves_words_that_someone_else_changed_since(made):
    _, project, tracker, live = made
    view = jot(live, project, "Search")
    view = live.edit(project, number(view, "Search"), title="Find")
    tracker.edit(number(view, "Find"), tickets.Changes(title="Look up"))
    with pytest.raises(AeError):
        live.undo(project, view["undo"]["press"])
    assert tracker.open_tickets()[0].title == "Look up"


def test_a_dropped_ticket_is_closed_in_the_tracker_and_comes_back(made):
    _, project, tracker, live = made
    view = jot(live, project, "One", "Two")
    id = number(view, "One")
    view = live.drop(project, id)
    assert titles(view["backlog"]) == ["Two"] and titles(view["dropped"]) == ["One"]
    assert tracker.show(id).status == "dropped"
    undone = live.undo(project, view["undo"]["press"])
    assert titles(undone["backlog"]) == ["One", "Two"] and undone["dropped"] == []
    view = live.drop(project, id)
    view = live.put_back(project, id)
    assert titles(view["backlog"]) == ["Two", "One"] and tracker.show(id).status == "idea"


def test_cancelling_a_build_gives_its_tickets_back(made):
    _, project, _, live = made
    view = jot(live, project, "One", "Two")
    view = live.move(project, [number(view, "Two")], "new")
    view = live.cancel(project, view["builds"][0]["id"], "backlog")
    assert shown(view) == ([], ["Two", "One"])
    assert shown(live.undo(project, view["undo"]["press"])) == ([["Two"]], ["One"])


def test_when_the_tickets_cant_be_read_the_last_list_stays_and_nothing_is_changed(made, monkeypatch):
    _, project, tracker, live = made
    jot(live, project, "One")

    def down(_):
        raise AeError("GitHub can't be reached.")

    monkeypatch.setattr(type(tracker), "open_tickets", down)
    live.stale(project)
    view = live.view(project)
    assert titles(view["backlog"]) == ["One"] and view["problem"].startswith("GitHub can't be reached.")
    with pytest.raises(AeError):
        live.move(project, [view["backlog"][0]["id"]], "new")


def test_work_that_has_started_since_is_never_dropped_by_drop_or_undo(made):
    _, project, tracker, live = made
    view = jot(live, project, "Search")
    id = number(view, "Search")
    tracker.set_status(id, "in progress")  # the list on the page is older than this
    for press in (lambda: live.drop(project, id), lambda: live.undo(project, view["undo"]["press"])):
        with pytest.raises(AeError):
            press()
        assert tracker.show(id).status == "in progress"


def test_a_ticket_that_was_reopened_elsewhere_isnt_put_back_over_that(made):
    _, project, tracker, live = made
    view = jot(live, project, "Search")
    id = number(view, "Search")
    live.drop(project, id)
    tracker.set_status(id, "ready")
    with pytest.raises(AeError):
        live.put_back(project, id)
    assert tracker.show(id).status == "ready"


def test_a_split_that_fails_halfway_leaves_no_second_ticket_and_its_undo_can_be_tried_again(made, monkeypatch):
    _, project, tracker, live = made
    view = jot(live, project, "Search")
    id = number(view, "Search")

    def down(*_):
        raise AeError("GitHub can't be reached.")

    with monkeypatch.context() as patch:
        patch.setattr(type(tracker), "edit", down)
        with pytest.raises(AeError):
            live.split(project, id, "Box", "Results")
    assert [one.title for one in tracker.open_tickets()] == ["Search"]
    view = live.split(project, id, "Box", "Results")
    with monkeypatch.context() as patch:
        patch.setattr(type(tracker), "drop", down)
        with pytest.raises(AeError):
            live.undo(project, view["undo"]["press"])
    assert titles(live.undo(project, view["undo"]["press"])["backlog"]) == ["Search"]


def test_an_issue_with_no_labels_can_be_split_labelled_and_dropped(made, monkeypatch):
    _, project, tracker, live = made
    id = tracker.new(tickets.Draft("Filed on GitHub")).id
    bare = lambda one: dataclasses.replace(one, type="", priority="", status="") if one.id == id and one.status != "dropped" else one
    for name in "open_tickets", "show":
        real = getattr(type(tracker), name)
        monkeypatch.setattr(type(tracker), name, lambda self, *args, real=real: (
            [bare(one) for one in real(self)] if not args else bare(real(self, *args))))
    view = live.split(project, id, "Filed on GitHub", "The rest")
    assert titles(view["backlog"]) == ["Filed on GitHub", "The rest"]
    live.undo(project, view["undo"]["press"])
    view = live.edit(project, id, label="bug")
    view = live.undo(project, view["undo"]["press"])
    assert view["backlog"][0]["type"] == ""
    view = live.drop(project, id)
    assert titles(live.undo(project, view["undo"]["press"])["backlog"]) == ["Filed on GitHub"]


def test_a_change_that_went_in_is_answered_even_if_the_tickets_cant_be_read_after(made, monkeypatch):
    _, project, tracker, live = made
    jot(live, project, "One")
    real = type(tracker).new

    def slow(self, draft):
        made = real(self, draft)
        live.stale(project)
        monkeypatch.setattr(type(tracker), "open_tickets", lambda _: (_ for _ in ()).throw(AeError("Gone.")))
        return made

    monkeypatch.setattr(type(tracker), "new", slow)
    assert titles(live.add(project, "Two")["backlog"]) == ["One", "Two"]


def test_one_that_is_under_way_for_a_while_keeps_its_place_in_its_build(made):
    _, project, tracker, live = made
    view = jot(live, project, "One", "Two")
    id = number(view, "One")
    view = live.move(project, [id], "new")
    tracker.set_status(id, "in progress")
    live.stale(project)
    assert shown(live.add(project, "Three")) == ([], ["Two", "Three"])
    tracker.set_status(id, "ready")
    live.stale(project)
    assert shown(live.view(project)) == ([["One"]], ["Two", "Three"])
