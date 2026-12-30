"""Clearing away the old lead chats and the streams that never got a plan deletes those and nothing else, and a copy of
all of it is made first."""

import sqlite3
from contextlib import closing

import pytest
from planning_tools import WINTER, Talk
from simulated_work import a_moment_later

from ae import files, owner, settings
from ae.errors import AeError
from ae.service import clear_old
from ae.service.store import Store

# What must be there afterwards, row for row, but for what says which stream a thing is of.
ALL_STAY = ("project", "decision", "task", "plan", "design_set", "news", "aside", "stream_ticket", "decided", "span")


@pytest.fixture
def path(home):
    """Where ae keeps it."""
    return settings.data_dir() / "service" / "ae.db"


def rows(path, table, columns="*"):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(f"SELECT {columns} FROM {table} ORDER BY rowid").fetchall()


def ids(path, table):
    return {one[0] for one in rows(path, table, "id")}


def of_epic(store, project, epic, title):
    """A stream made from an epic, of which nothing was planned."""
    ticket = {"id": f"{epic}1", "title": f"In {title}", "type": "work", "status": "idea"}
    store.know_streams(project, [{"id": epic, "title": title, "text": "", "status": "ready", "tickets": [ticket]}], wanted=epic)
    return store.stream_of(project, epic)["id"]


def made(store, name):
    """A new project, with its old lead chat."""
    both = store.make_project(name)
    return both["project"]["id"], both["conversation"]["id"]


class Old:
    """Records as they were: a lead chat in each project, and streams from epics, with a plan or without."""

    def __init__(self, path):
        talk = Talk(path)  # its lead chat has a plan that was agreed to, and work under way
        talk.plan(**WINTER)
        talk.agrees()
        a_moment_later()
        task, started, _ = talk.work(talk.titled("Start and end by date").id)
        assert started
        self.store = store = talk.store
        store.placed(task, "/shop-sale", "sale", "a" * 40)
        attempt = store.start(task, "a" * 40)  # its builder, with a chat of its own
        self.builder = store.talk_of(attempt["id"])["id"]
        self.agreed, self.planned = talk.chat, talk.stream["id"]
        self.planned_chat = store.new_chat(talk.project, self.planned, once="of the plan")["id"]
        store.change_stream(self.planned, state="done")  # finished, and it had a plan

        garden, self.talked = made(store, "Garden")
        session = store.begin_session(self.talked, "claude")["id"]
        store.given(store.say(self.talked, "Beans or peas?", "1")["id"], session)
        self.quick = store.new_chat(garden, once="quick")["id"]
        self.gone = of_epic(store, garden, "7", "Paths")
        self.after = of_epic(store, garden, "8", "Beds")
        store.change_stream(self.after, comes_after=[self.gone])
        self.tied = store.new_chat(garden, self.gone, once="tied")["id"]

        _, self.asked = made(store, "Orchard")
        store.ask(self.asked, "Which trees?", options=[{"id": "a", "label": "Pears"}, {"id": "b", "label": "Plums"}])
        _, self.waits = made(store, "Pond")
        store.say(self.waits, "How deep?", "2")
        _, self.untouched = made(store, "Shed")
        store.close()


@pytest.fixture
def old(path):
    return Old(path)


def test_only_old_lead_chats_and_streams_without_a_plan_are_deleted(old, path):
    before = {table: ids(path, table) for table in ("conversation", "stream", "entry", "session")}
    stayed = {table: len(rows(path, table)) for table in ALL_STAY}

    done = clear_old()

    assert before["conversation"] - ids(path, "conversation") == {old.talked, old.untouched}
    assert {old.agreed, old.builder, old.planned_chat, old.quick, old.tied, old.asked, old.waits} == ids(path, "conversation")
    assert before["stream"] - ids(path, "stream") == {old.gone, old.after}
    assert ids(path, "stream") == {old.planned}
    assert {table: len(rows(path, table)) for table in ALL_STAY} == stayed
    assert rows(path, "entry", "conversation") and all(one != old.talked for (one,) in rows(path, "entry", "conversation"))
    assert [one["project"] for one in done["chats"]] == ["Garden", "Shed"]
    assert [one["title"] for one in done["streams"]] == ["Paths", "Beds"]
    assert sorted(one["project"] for one in done["kept"]) == ["Orchard", "Pond", "Shop"]

    assert dict(rows(path, "conversation", "id, stream"))[old.tied] is None  # it stays, of no stream
    store = Store(path)  # and it all still opens
    assert [one["state"] for one in store.streams(store.project_of(old.planned_chat)["id"])] == ["done"]
    store.close()

    # The copy is of all of it, as it was.
    assert done["copy"].parent == path.parent / "older"
    assert {table: ids(done["copy"], table) for table in before} == before


def test_a_second_time_deletes_nothing_and_makes_no_copy(old, path):
    clear_old()
    there = {table: rows(path, table) for table in (*ALL_STAY, "conversation", "entry", "session", "stream", "clock")}
    copies = sorted((path.parent / "older").iterdir())

    done = clear_old()

    assert (done["chats"], done["streams"], done["copy"]) == ([], [], None)
    assert {table: rows(path, table) for table in there} == there
    assert sorted((path.parent / "older").iterdir()) == copies


def test_without_a_copy_nothing_is_deleted(old, path):
    (path.parent / "older").write_text("In the way of the folder for copies.")
    before = ids(path, "conversation"), ids(path, "stream")
    with pytest.raises(AeError, match="Couldn't keep a copy") as error:
        clear_old()
    assert error.value.next_step == "Nothing was deleted."
    assert (ids(path, "conversation"), ids(path, "stream")) == before


def test_not_while_ae_runs(old, path):
    before = ids(path, "conversation")
    with files.lock(path.parent / "lock", 1.0) as held:
        assert held
        with pytest.raises(AeError, match="ae is running"):
            clear_old()
    assert ids(path, "conversation") == before and not (path.parent / "older").exists()


def test_the_owner_is_told_where_the_copy_is(old, path, ae, monkeypatch):
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)
    said = ae("app", "--clear-old")
    assert said.exit_code == 0, said.output
    (copy,) = (path.parent / "older").iterdir()
    assert f"A copy of all of it, as it was before, is in {copy}" in said.output
    assert "Deleted the old lead chat of Garden." in said.output
    assert "Deleted the stream without a plan “Paths” of Garden." in said.output
    assert "Kept the old lead chat of Orchard, as it has questions or decisions." in said.output
    assert "Kept the old lead chat of Pond, as a message in it still waits for its lead." in said.output
    assert "There's nothing to delete." in ae("app", "--clear-old").output


def test_an_agent_cannot_clear_anything(old, path, ae):
    before = ids(path, "conversation")
    assert ae("app", "--clear-old").exit_code != 0
    assert ids(path, "conversation") == before


def test_with_nothing_kept_yet_nothing_is_made(path):
    assert clear_old() is None
    assert not path.exists()
