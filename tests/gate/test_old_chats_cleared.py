"""Clearing away the old lead chats and the streams that never got a plan deletes those and nothing else, and a copy of
all of it is made first."""

import sqlite3
from contextlib import closing

import pytest
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from simulated_work import AGENTS, AGREED, a_moment_later, switched_on

from ae import files, owner, settings
from ae.errors import AeError
from ae.service import clear_old, times
from ae.service.store import Store

pytestmark = pytest.mark.usefixtures("plain_plans_build")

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


def from_before(path):
    """The projects so far, and their lead chats, are from when every project got one."""
    with closing(sqlite3.connect(path)) as db, db:
        for table, column in (("project", "id"), ("conversation", "project")):
            db.execute(f"UPDATE {table} SET made = '2026-01-01' || substr(made, 11) "
                       f"WHERE {column} IN (SELECT id FROM project)" + (" AND once IS NULL" if table == "conversation" else ""))


def found_by_know(store, name):
    """A project that the terminal ae has settings for, as it was found: with no lead chat."""
    store.know([name])
    return next(one["id"] for one in store.state()["projects"] if one["settings"] == name)


def at_work(store, project):
    """A lead chat that's in the middle of an answer, with all of the owner's message heard."""
    chat = store.new_chat(project)["id"]
    session = store.begin_session(chat, "claude")["id"]
    store.given(store.say(chat, "Count the beds.", f"count {chat}")["id"], session)
    store.record(session, {"kind": "turn_began"})
    return chat, session


def as_lead_chat(path, chat):
    """Make a chat that was made just now into its project's old lead chat: the only one of it, from the same moment."""
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE project SET made = '2026-01-01T00:00:00.000Z' WHERE id = (SELECT project FROM conversation WHERE id = ?)", (chat,))
        db.execute("UPDATE conversation SET made = '2026-01-01T00:00:00.000Z' WHERE id = ?", (chat,))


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
        from_before(path)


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


def test_a_quick_chat_from_the_same_moment_as_its_project_stays(path):
    """A project found by `know` has no lead chat, so a quick chat made just then can look just like one."""
    store = Store(path)
    project = found_by_know(store, "shop")
    quick = store.new_chat(project)["id"]
    store.close()
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE conversation SET made = (SELECT made FROM project)")

    assert clear_old()["chats"] == []
    assert ids(path, "conversation") == {quick}


def test_the_lead_chat_of_a_project_found_before_the_change_is_deleted_also_once_used(path):
    store = Store(path)
    chat = store.new_chat(found_by_know(store, "shop"))["id"]
    session = store.begin_session(chat, "claude")["id"]
    store.given(store.say(chat, "Beans or peas?", "1")["id"], session)
    store.record(session, {"kind": "saying", "id": "a", "text": "Peas."})
    store.see(chat, 2)
    store.close()
    as_lead_chat(path, chat)

    assert [one["project"] for one in clear_old()["chats"]] == ["shop"]
    assert ids(path, "conversation") == set()


def test_a_lead_chat_where_something_was_decided_without_them_stays(path):
    store = Store(path)
    chat = store.new_chat(found_by_know(store, "shop"))["id"]
    store.record_decided(chat, "Added a gate.", "It was needed.", "Take it out again.")
    store.close()
    as_lead_chat(path, chat)

    done = clear_old()

    assert done["kept"] == [{"project": "shop", "why": "something was decided there without you"}]
    assert ids(path, "conversation") == {chat}


@pytest.mark.parametrize("stopped",["as it should", "killed", "killed and started again", "a helper at work"])
def test_a_lead_chat_that_was_at_work_stays(path, stopped):
    store = Store(path)
    chat, session = at_work(store, found_by_know(store, "shop"))
    if stopped == "as it should":
        store.record(session, {"kind": "turn_ended", "how": "ae stopped"})
        store.record(session, {"kind": "ended"})
    elif stopped == "a helper at work":
        store.record(session, {"kind": "doing", "id": "h", "what": "helper", "about": "Look at the beds."})
        store.record(session, {"kind": "turn_ended", "how": "finished"})
        store.record(session, {"kind": "ended"})
    store.close()
    if stopped == "killed and started again":
        Store(path).close()
    as_lead_chat(path, chat)

    done = clear_old()

    assert done["kept"] == [{"project": "shop", "why": "its lead was at work when ae stopped"}]
    assert ids(path, "conversation") == {chat}


def test_nothing_that_was_going_on_is_changed_before_the_copy(path):
    store = Store(path)
    chat, session = at_work(store, found_by_know(store, "shop"))
    store.ask(chat, "Which beds?", options=[{"id": "a", "label": "Raised"}], session=session, ask="q")
    made(store, "Shed")
    store.close()
    tables = ("decision", "session", "entry", "span", "conversation")
    before = {table: rows(path, table) for table in tables}

    (path.parent / "older").write_text("In the way of the folder for copies.")
    with pytest.raises(AeError, match="Couldn't keep a copy"):
        clear_old()
    assert {table: rows(path, table) for table in tables} == before

    (path.parent / "older").unlink()
    done = clear_old()
    assert {table: rows(done["copy"], table) for table in tables} == before
    assert dict(rows(path, "session", "id, state")) == {session: "working"}


def test_the_times_of_a_deleted_chat_stay(path):
    store = Store(path)
    chat, session = at_work(store, found_by_know(store, "shop"))
    store.record(session, {"kind": "doing", "id": "r", "what": "run", "about": "pytest -q"})
    store.record(session, {"kind": "did", "id": "r", "worked": True, "output": "Passed."})
    store.record(session, {"kind": "turn_ended", "how": "finished"})
    store.record(session, {"kind": "ended"})
    store.close()
    as_lead_chat(path, chat)
    before = times.read(path)
    assert {"session", "turn", "step"} <= {one["kind"] for one in before}

    assert clear_old()["chats"]

    assert times.read(path) == before
    with closing(sqlite3.connect(path)) as db:
        assert not [line for line in db.iterdump() if "pytest -q" in line or "Count the beds" in line]


def test_a_deleted_stream_stays_away_until_it_has_a_plan(path):
    store = Store(path)
    project = found_by_know(store, "shop")
    chat = store.new_chat(project, once="c")["id"]
    switched_on(store, chat, AGREED)
    task = store.propose_together(chat, [
        {"ticket": "71", "epic": "7", "title": "Lay them", "agreed": AGREED, "agents": AGENTS}])[0]["id"]
    ticket = {"id": "71", "title": "Lay them", "type": "work", "status": "ready"}
    epics = [{"id": "7", "title": "Paths", "text": "", "status": "ready", "tickets": [ticket]}]
    store.know_streams(project, epics)
    assert store.stream_of(project, "7")
    store.close()

    assert [one["title"] for one in clear_old()["streams"]] == ["Paths"]
    store = Store(path)
    store.know_streams(project, epics)  # as the Now screen does
    assert store.streams(project) == [] and dict(rows(path, "task", "id, stream")) == {task: None}
    store.close()
    assert clear_old()["streams"] == []

    store = Store(path)
    store.know_streams(project, epics, wanted="7")  # as for a plan of it
    assert store.stream_of(project, "7")
    store.close()
