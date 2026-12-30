"""What ae knows of a project's streams: from its tickets, and from its own records."""

import dataclasses
import threading
from contextlib import closing

import patience
import pytest
from simulated_work import AGENTS, AGREED, switched_on
from team_tools import chat, office, on, propose  # noqa: F401  # fixtures too

from ae import tickets
from ae.errors import AeError
from ae.rules import workflow
from ae.service import streams
from ae.service.desk import tickets_of
from ae.service.store import Store


class Shop:
    """The records and the tickets: no agent and no git."""

    def __init__(self, path):
        self.store = Store(path)
        made = self.store.make_project("Shop")
        self.project, self.chat = made["project"]["id"], made["conversation"]["id"]
        self.tracker = tickets_of(made["project"])
        switched_on(self.store, self.chat, AGREED)
        self.planned = []

    def epic(self, title, text="", *beneath, **more):
        """An epic that's about to be planned, so the next look makes a stream of it."""
        epic = self.tracker.new(tickets.Draft(title, text, "epic", **more)).id
        self.planned.append(epic)
        return epic, *(self.tracker.new(tickets.Draft(one, parent=epic)).id for one in beneath)

    def look(self):
        for epic in [one for one in self.planned if not self.stream(one)] or [""]:
            assert streams.look(self.store, self.project, self.tracker, wanted=epic) == ""

    def work(self, ticket, chat="", **more):
        return self.store.propose(chat or self.chat, ticket=ticket, title="The gate", agreed=AGREED, agents=AGENTS, **more)

    def stream(self, epic):
        return self.store.stream_of(self.project, epic)

    def in_it(self, epic):
        return {one["ticket"]: one["status"] for one in self.store.tickets_of(self.stream(epic)["id"])}


@pytest.fixture
def shop(home):
    shop = Shop(home / "service" / "ae.db")
    yield shop
    shop.store.close()


# From the tickets.


def test_an_epic_with_no_plan_and_no_work_is_only_a_ticket(shop):
    idle, _ = shop.epic("Someday", "", "A shed")
    worked, slots = shop.epic("Prices", "", "Slots")
    shop.work(slots)
    assert streams.look(shop.store, shop.project, shop.tracker) == ""
    assert [one["epic"] for one in shop.store.streams(shop.project)] == [worked]
    assert shop.stream(idle) is None
    assert idle in [one.id for one in shop.tracker.epics()]  # still in the backlog


def test_every_open_epic_that_is_planned_is_a_stream_that_nobody_started(shop):
    first, *beneath = shop.epic("Delivery", "Orders arrive\nthe same day.\n\nAgreed: no weekends.", "Vans", "Slots", status="in progress")
    second, = shop.epic("Prices")
    old, = shop.epic("Old", status="done")
    shop.look()
    one, two = shop.store.streams(shop.project)
    assert (one["epic"], one["title"], one["outcome"]) == (first, "Delivery", "Orders arrive the same day.")
    # It can have begun on another laptop. That's to be seen, and isn't so here.
    assert (one["status"], one["state"], one["began"]) == ("in progress", "planned", None)
    assert (one["phases"], one["phase"], one["comes_after"]) == (["plan"], "plan", [])
    assert (two["epic"], two["place"] > one["place"]) == (second, True)
    assert shop.in_it(first) == {ticket: "idea" for ticket in beneath}
    assert shop.stream(old) is None


def test_looking_again_changes_nothing_and_no_page_hears_of_it(shop):
    shop.epic("Delivery", "", "Vans")
    shop.look()
    rev = shop.store.state()["rev"]
    shop.look()
    assert shop.store.state()["rev"] == rev


def test_what_changes_on_the_tickets_changes_here_and_what_is_only_here_stays(shop):
    epic, vans, slots = shop.epic("Delivery", "Fast.", "Vans", "Slots")
    shop.look()
    shop.store.change_stream(shop.stream(epic)["id"], state="under way", phases=["plan", "build"], phase="build")
    shop.tracker.edit(epic, tickets.Changes(title="Same day", text="Faster."))
    shop.tracker.edit(vans, tickets.Changes(title="Two vans"))
    shop.tracker.set_status(slots, "done")
    shop.look()
    its = shop.stream(epic)
    assert (its["title"], its["outcome"], its["state"], its["phase"]) == ("Same day", "Faster.", "under way", "build")
    assert {one["title"]: one["status"] for one in shop.store.tickets_of(its["id"])} == {"Two vans": "idea", "Slots": "done"}


def test_a_ticket_is_in_one_stream_and_its_work_goes_with_it(shop):
    delivery, vans = shop.epic("Delivery", "", "Vans")
    prices, = shop.epic("Prices")
    shop.look()
    work = shop.work(vans)
    assert work["stream"] == shop.stream(delivery)["id"]

    shop.tracker.link(vans, parent=prices)
    shop.look()
    assert (shop.in_it(delivery), shop.in_it(prices)) == ({}, {vans: "idea"})
    assert shop.store.work(work["id"]).task["stream"] == shop.stream(prices)["id"]

    shop.tracker.edit(vans, tickets.Changes(no_parent=True))
    shop.look()
    assert shop.in_it(prices) == {} and shop.store.work(work["id"]).task["stream"] is None


def test_work_from_before_its_epic_was_known_is_found_a_stream_and_a_small_fix_has_none(shop):
    epic, vans = shop.epic("Delivery", "", "Vans")
    alone = shop.tracker.new(tickets.Draft("A typo")).id
    before, fix = shop.work(vans), shop.work(alone)
    assert before["stream"] is fix["stream"] is None
    shop.look()
    assert shop.store.work(before["id"]).task == {
        **before, "stream": shop.stream(epic)["id"], "rev": shop.store.work(before["id"]).task["rev"]}
    assert shop.store.work(fix["id"]).task == fix


def test_an_epic_beneath_an_epic_is_a_stream_of_its_own(shop):
    big, = shop.epic("The shop")
    small, vans = shop.epic("Delivery", "", "Vans", parent=big)
    shop.look()
    assert shop.in_it(big) == {} and shop.in_it(small) == {vans: "idea"}


@pytest.mark.parametrize("how", ["done", "dropped"])
def test_an_epic_that_is_closed_ends_its_stream_and_keeps_its_tickets(shop, how):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    work = shop.work(vans)
    shop.tracker.set_status(epic, how) if how == "done" else shop.tracker.drop(epic, "Not needed.")
    shop.look()
    assert (shop.stream(epic)["state"], bool(shop.stream(epic)["ended"])) == (how, True)
    assert shop.in_it(epic) == {vans: "idea"} and shop.store.work(work["id"]).task["stream"]

    shop.tracker.set_status(epic, "ready")
    shop.look()
    assert (shop.stream(epic)["state"], shop.stream(epic)["ended"]) == ("planned", None)


def test_a_stream_that_ended_here_is_not_begun_again_as_its_epic_is_still_open(shop):
    epic, = shop.epic("Delivery")
    shop.look()
    for state in "under way", "done":
        shop.store.change_stream(shop.stream(epic)["id"], state=state)
    shop.look()
    assert shop.stream(epic)["state"] == "done"


def test_a_paused_stream_whose_epic_was_closed_and_opened_again_does_not_go_on_by_itself(shop):
    epic, = shop.epic("Delivery")
    shop.look()
    for state in "under way", "paused":
        shop.store.change_stream(shop.stream(epic)["id"], state=state)
    for status in "done", "ready":
        shop.tracker.set_status(epic, status)
        shop.look()
    assert shop.stream(epic)["state"] == "paused"


def test_an_epic_that_is_an_ordinary_ticket_now_has_no_stream(shop):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    known, late = shop.work(vans), shop.tracker.new(tickets.Draft("Slots", parent=epic)).id
    unseen = shop.work(late, epic=epic)
    assert known["stream"] == unseen["stream"] == shop.stream(epic)["id"]
    shop.tracker.edit(epic, tickets.Changes(type="feature"))
    shop.look()
    assert (shop.stream(epic)["state"], shop.in_it(epic)) == ("dropped", {})
    assert {one["stream"] for one in shop.store.tasks()} == {None}
    assert shop.work(late, epic=epic)["stream"] is None
    shop.tracker.edit(epic, tickets.Changes(type="epic"))
    shop.look()
    assert shop.stream(epic)["state"] == "planned" and set(shop.in_it(epic)) == {vans, late}


def test_an_epic_that_was_closed_long_ago_ends_its_stream_all_the_same(shop, monkeypatch):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    shop.tracker.set_status(epic, "done")
    monkeypatch.setattr(shop.tracker, "epics", lambda: [])  # GitHub shows only those that were closed lately
    shop.look()
    assert shop.stream(epic)["state"] == "done" and shop.in_it(epic) == {vans: "idea"}


def test_an_epic_that_cannot_be_found_or_is_not_shown_yet_changes_nothing(shop, monkeypatch):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    before = shop.store.state()
    monkeypatch.setattr(shop.tracker, "epics", lambda: [])
    shop.look()

    def gone(ticket):
        raise AeError("There's no such ticket.")

    monkeypatch.setattr(shop.tracker, "show", gone)
    shop.look()
    assert shop.store.state() == before


def test_what_a_ticket_is_part_of_just_now_goes_before_what_was_seen_earlier(shop):
    delivery, vans = shop.epic("Delivery", "", "Vans")
    prices, = shop.epic("Prices")
    shop.look()
    shop.tracker.link(vans, parent=prices)
    assert shop.work(vans, epic=prices)["stream"] == shop.stream(prices)["id"]
    assert shop.work(vans, epic="")["stream"] is None


def test_a_small_fix_taken_out_of_an_epic_that_is_closed_stays_one(shop):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    shop.tracker.set_status(epic, "done")
    shop.look()
    shop.tracker.edit(vans, tickets.Changes(no_parent=True))
    work = shop.work(vans, epic="")
    shop.look()
    assert shop.store.work(work["id"]).task["stream"] is None


def test_nothing_more_is_asked_once_ae_is_stopping(shop, monkeypatch):
    epic, = shop.epic("Delivery")
    shop.look()
    asked = []
    monkeypatch.setattr(shop.tracker, "epics", lambda: asked.append("epics") or [])
    monkeypatch.setattr(shop.tracker, "glance", lambda ticket: asked.append(ticket))
    assert streams.look(shop.store, shop.project, shop.tracker, lambda: True) and asked == []
    streams.look(shop.store, shop.project, shop.tracker, lambda: bool(asked))  # it begins, and then ae is ended
    assert asked == ["epics"]


def test_a_look_that_began_earlier_is_never_saved_over_a_later_one(shop, monkeypatch):
    delivery, vans = shop.epic("Delivery", "", "Vans")
    prices, = shop.epic("Prices")
    shop.look()
    read, go_on, epics, calls = threading.Event(), threading.Event(), shop.tracker.epics, []

    def slow():
        found = epics()
        calls.append(1)
        if len(calls) == 1:
            read.set()
            go_on.wait()
        return found

    monkeypatch.setattr(shop.tracker, "epics", slow)
    first, second = threading.Thread(target=shop.look), threading.Thread(target=shop.look)
    first.start()
    read.wait()
    shop.tracker.link(vans, parent=prices)
    second.start()
    second.join(0.2)  # it would be over by then if it didn't wait
    go_on.set()
    patience.ends(first), patience.ends(second)
    assert shop.in_it(prices) == {vans: "idea"} and shop.in_it(delivery) == {}


def test_a_status_that_ae_gives_a_ticket_is_known_without_a_look(shop):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    shop.store.after(shop.work(vans)["id"], ticket_is="done")
    assert shop.in_it(epic) == {vans: "done"}


def test_a_look_that_fails_says_why_and_changes_nothing(shop, monkeypatch):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    before = shop.store.state()

    def fails(error):
        def epics():
            raise error
        monkeypatch.setattr(shop.tracker, "epics", epics)
        return streams.look(shop.store, shop.project, shop.tracker)

    assert fails(AeError("GitHub didn't answer.", "Try again.")) == "GitHub didn't answer. Try again."
    assert "ae" in fails(KeyError("nodes"))
    assert shop.store.state() == before


def test_projects_do_not_share_tickets_of_the_same_number(shop):
    other = shop.store.make_project("Garden")
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    switched_on(shop.store, other["conversation"]["id"], AGREED)
    assert shop.work(vans, other["conversation"]["id"])["stream"] is None
    assert shop.store.streams(other["project"]["id"]) == []


# While a lead is at work.


def test_the_work_that_a_lead_proposes_knows_its_stream(office, chat, on):
    """Nobody has looked at the tickets before. Also after the lead moved one, once that's approved."""
    project = office.store.state()["projects"][0]
    tracker = tickets_of(project)
    epic = tracker.new(tickets.Draft("A quiet garden", "Nothing squeaks.", "epic")).id
    tracker.link("1", parent=epic)
    lead = office.lead(chat)
    propose(lead)
    office.until(lambda: office.store.tasks()[0]["stream"], "its stream")
    (its,), (task,) = office.store.streams(project["id"]), office.store.tasks()
    assert (its["epic"], its["state"], task["stream"]) == (epic, "planned", its["id"])

    worked, told = lead.uses("propose_tickets", name="Sort them", changes=[
        {"kind": "add", "title": "The lamp", "type": "epic", "why": "It's a thing of its own"}, {"kind": "edit", "ticket": "1", "parent": "", "why": "It's small"}])
    assert worked, told
    office.answer(office.question("tickets"), ["1", "2"])
    office.until(lambda: office.store.tasks()[0]["stream"] is None, "the work to leave the stream")
    # The new epic has no plan and no work, so it's only a ticket.
    assert "The lamp" in [one.title for one in tracker.epics()]
    assert [one["epic"] for one in office.store.streams(project["id"])] == [epic]


def test_a_lead_never_waits_for_the_epics(office, chat, on, monkeypatch):
    from ae.tickets import files

    go_on, looked = threading.Event(), []

    def slow(self):
        go_on.wait()
        looked.append(1)
        raise AeError("It took too long.")

    monkeypatch.setattr(files.Files, "epics", slow)
    try:
        propose(office.lead(chat))
        assert [one["stream"] for one in office.store.tasks()] == [None] and not looked
    finally:
        go_on.set()
    office.until(lambda: looked, "the look")


# Only here.


@pytest.fixture
def three(shop):
    for title in "abc":
        shop.epic(title)
    shop.look()
    return [one["id"] for one in shop.store.streams(shop.project)]


def test_how_far_a_stream_is(shop, three):
    change = shop.store.change_stream
    began = change(three[0], state="under way", phases=["plan", "design", "build", "uat"], phase="design")
    assert began["began"] and not began["ended"]
    assert change(three[0], state="paused")["phase"] == "design"
    assert change(three[0], state="under way")["began"] == began["began"]
    assert change(three[0], state="done")["ended"]
    for wrong in {"state": "paused"}, {"state": "asleep"}, {"phase": "qa"}, {"phases": ["plan"]}, {"comes_after": [three[0]]}:
        before = shop.store.stream(three[0])
        with pytest.raises(AeError):
            change(three[0], **wrong)
        assert shop.store.stream(three[0]) == before
    with pytest.raises(AeError):
        change("nowhere", state="under way")


def test_streams_come_after_others_without_going_round(shop, three):
    a, b, c = three
    assert shop.store.change_stream(b, comes_after=[a, a])["comes_after"] == [a]
    shop.store.change_stream(c, comes_after=[a, b])
    with pytest.raises(AeError, match="itself"):
        shop.store.change_stream(a, comes_after=[c])
    assert shop.store.change_stream(b, comes_after=[])["comes_after"] == []


def test_the_order_is_changed_by_naming_what_goes_first(shop, three):
    a, b, c = three
    assert [one["id"] for one in shop.store.order_streams(shop.project, [c, a])] == [c, a, b]
    shop.epic("d")
    shop.look()
    assert [one["title"] for one in shop.store.streams(shop.project)] == ["c", "a", "b", "d"]
    with pytest.raises(AeError):
        shop.store.order_streams(shop.project, ["nowhere"])


def test_a_talk_is_a_streams_or_tied_to_nothing(shop, three):
    a, b, _ = three
    quick = shop.store.new_chat(shop.project, title="A question")
    assert (quick["stream"], quick["attempt"], quick["title"]) == (None, None, "A question")
    chat = shop.store.new_chat(shop.project, a, once="1")
    assert shop.store.new_chat(shop.project, a, once="1") == chat
    shop.store.say(quick["id"], "Could we deliver?", "2")
    assert shop.store.tie(quick["id"], a)["stream"] == a
    assert {one["id"] for one in shop.store.chats_of(a)} == {chat["id"], quick["id"]}
    assert shop.store.tie(chat["id"], b)["stream"] == b and shop.store.tie(quick["id"], None)["stream"] is None
    assert [one["text"] for one in shop.store.conversation(quick["id"])["entries"]] == ["Could we deliver?"]
    other = shop.store.make_project("Garden")
    for wrong in (lambda: shop.store.tie(other["conversation"]["id"], a), lambda: shop.store.new_chat("nowhere"),
                  lambda: shop.store.new_chat(shop.project, "nowhere")):
        chats = shop.store.state()["conversations"]
        with pytest.raises(AeError):
            wrong()
        assert shop.store.state()["conversations"] == chats


def test_a_workers_conversation_is_never_a_streams(shop, three):
    work = shop.work("1")["id"]
    shop.store.answer(shop.store.ask_about(work, "work")["id"], ["yes"])
    shop.store.placed(work, "/shop-1", "1-gate", "0" * 40)
    attempt = shop.store.start(work, "0" * 40)
    with pytest.raises(AeError, match="worker"):
        shop.store.tie(shop.store.talk_of(attempt["id"])["id"], three[0])


def test_designs_for_a_thought_are_of_the_talks_stream(shop, three):
    shop.store.tie(shop.chat, three[1])
    made = shop.store.ask_for_designs(shop.chat, ticket="", title="The list", agent=AGENTS["builder"], agreed={
        "what": "A list.", "count": 3, "repo": AGREED["repo"], "into": "main", "right": [], "setup": "", "checks": ""})
    assert workflow.is_design(made) and made["stream"] == three[1]


def test_a_page_is_told(shop):
    rev = shop.store.state()["rev"]
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    changes, state = shop.store.changes(rev), shop.store.state()
    assert [one["epic"] for one in changes["streams"]] == [one["epic"] for one in state["streams"]] == [epic]
    assert [one["ticket"] for one in changes["stream_tickets"]] == [one["ticket"] for one in state["stream_tickets"]] == [vans]
    assert state["conversations"][0]["stream"] is None


def test_it_is_all_there_after_ae_was_ended(shop):
    epic, vans = shop.epic("Delivery", "", "Vans")
    shop.look()
    shop.store.change_stream(shop.stream(epic)["id"], state="under way", phases=["plan", "build"], phase="build")
    before = shop.store.state()
    path = shop.store.path
    shop.store.close()
    with closing(Store(path)) as again:
        assert {name: again.state()[name] for name in ("streams", "stream_tickets")} == {
            name: before[name] for name in ("streams", "stream_tickets")}


def test_what_an_epic_has_is_what_a_look_needs():
    assert {"id", "title", "text", "status", "type", "tickets"} <= {one.name for one in dataclasses.fields(tickets.Epic)}
