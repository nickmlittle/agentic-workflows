"""What the service keeps: projects, conversations and decisions."""

import shutil
import sqlite3
import subprocess
import sys
import threading
from contextlib import closing

import patience
import pytest

from ae.errors import AeError
from ae.rules import flows
from ae.service import schema
from ae.service.leads import Leads
from ae.service.store import Store


@pytest.fixture
def path(home):
    return home / "service" / "ae.db"


@pytest.fixture
def store(path):
    store = Store(path)
    yield store
    store.close()


@pytest.fixture
def chat(store):
    """The id of a new project's conversation."""
    return store.make_project("Garden")["conversation"]["id"]


@pytest.fixture
def session(store, chat):
    return store.begin_session(chat, "standin")["id"]


def entries(store, chat):
    return store.conversation(chat)["entries"]


def texts(store, chat):
    return [(one["by"], one["text"], one["state"]) for one in entries(store, chat)]


def asked(store, chat, **more):
    options = [{"id": "a", "label": "Now"}, {"id": "b", "label": "Later"}]
    return store.ask(chat, "When do we plant?", options=options, **more)


# Projects.


def test_a_project_with_no_folder_is_made_talked_in_and_opened_again(path):
    store = Store(path)
    made = store.make_project("Garden")
    store.say(made["conversation"]["id"], "Beans or peas?", "1")
    store.close()

    again = Store(path)
    state = again.state()
    assert state["projects"] == [made["project"]]
    assert state["projects"][0]["folders"] == []
    assert state["conversations"] == [made["conversation"]]
    assert texts(again, made["conversation"]["id"]) == [("owner", "Beans or peas?", "waiting")]
    again.close()


def test_a_project_has_any_number_of_folders(store, tmp_path):
    folders = [tmp_path / "one", tmp_path / "two"]
    for folder in folders:
        folder.mkdir()
    made = store.make_project("Garden", [str(folder) for folder in (*folders, folders[0])])
    assert made["project"]["folders"] == [str(folder) for folder in folders]


@pytest.mark.parametrize("folder", ["", "beds", "../beds", "/no/such/folder"])
def test_a_folder_must_be_a_whole_path_that_is_there(store, folder):
    with pytest.raises(AeError):
        store.make_project("Garden", [folder])
    assert store.state()["projects"] == []


@pytest.mark.parametrize("name", ["", "  ", "x" * 101, "two\nlines"])
def test_a_name_that_will_not_do(store, name):
    with pytest.raises(AeError):
        store.make_project(name)


def test_making_a_project_again_with_the_same_once_gives_the_first(store):
    first = store.make_project("Garden", once="1")
    assert store.make_project("Garden", once="1") == first
    assert len(store.state()["projects"]) == 1
    with pytest.raises(AeError):
        store.make_project("Orchard", once="1")


def test_known_projects_are_added_once(store):
    store.know(["shop", "tides"])
    store.know(["shop", "tides", "recipes"])
    state = store.state()
    assert [one["settings"] for one in state["projects"]] == ["shop", "tides", "recipes"]
    assert len({one["id"] for one in state["projects"]}) == 3
    assert state["conversations"] == []  # the owner starts each chat
    rev = state["rev"]
    store.know(["shop"])  # nothing new, so nothing to tell a page
    assert store.state()["rev"] == rev


# Conversations.


def test_messages_keep_their_order_and_every_character(store, chat):
    said = ["  two  spaces ", "<b>not bold</b>\n\n", "é 日本 🌱", "'; DROP TABLE entry; --", "a\0b"]
    for number, text in enumerate(said):
        store.say(chat, text, str(number))
    assert [one["text"] for one in entries(store, chat)] == said
    assert [one["place"] for one in entries(store, chat)] == [1, 2, 3, 4, 5]


def test_saying_it_again_with_the_same_once_says_it_once(store, chat):
    first = store.say(chat, "Beans", "1")
    assert store.say(chat, "Beans", "1") == first
    with pytest.raises(AeError):
        store.say(chat, "Peas", "1")
    assert len(entries(store, chat)) == 1


def test_an_empty_message_or_an_unknown_conversation_is_refused(store, chat):
    with pytest.raises(AeError):
        store.say(chat, " \n", "1")
    with pytest.raises(AeError):
        store.say("nowhere", "Beans", "1")
    with pytest.raises(AeError):
        store.conversation("nowhere")


def test_a_message_waits_until_a_session_has_it(store, chat, session):
    first, second = store.say(chat, "One", "1"), store.say(chat, "Two", "2")
    assert store.waiting(chat) == [first, second]
    store.given(first["id"], session)
    assert store.waiting(chat) == [second]
    assert [(one["state"], one["session"]) for one in entries(store, chat)] == [
        ("done", session), ("waiting", None)]


def test_a_message_that_a_session_has_is_not_given_again(store, chat, session):
    said = store.say(chat, "One", "1")
    store.given(said["id"], session)
    store.given(said["id"], store.begin_session(chat, "another")["id"])
    assert entries(store, chat)[0]["session"] == session


def test_a_message_needs_no_once(store, chat):
    assert store.say(chat, "One", "")["id"] != store.say(chat, "One", "")["id"]


def test_a_long_conversation_comes_in_parts(store, chat):
    for number in range(1, 8):
        store.say(chat, str(number), str(number))
    last = store.conversation(chat, most=3)
    assert ([one["text"] for one in last["entries"]], last["more"]) == (["5", "6", "7"], True)
    before = store.conversation(chat, before=5, most=4)
    assert ([one["text"] for one in before["entries"]], before["more"]) == (list("1234"), False)


def test_what_a_session_does_becomes_entries_in_order(store, chat, session):
    for event in (
        {"kind": "began", "session": "tool-7"},
        {"kind": "turn_began"},
        {"kind": "saying", "id": "m1", "text": "Let me "},
        {"kind": "saying", "id": "m1", "text": "lo"},
        {"kind": "said", "id": "m1", "text": "Let me look."},
        {"kind": "doing", "id": "t1", "what": "read", "about": "beds.md"},
        {"kind": "doing", "id": "t2", "what": "run", "about": "make"},
        {"kind": "did", "id": "t2", "worked": False, "output": "no rule"},
        {"kind": "did", "id": "t1", "worked": True, "output": "12 beds"},
        {"kind": "used", "tokens_in": 5, "tokens_out": 6, "limits": []},
        {"kind": "something new", "id": "x"},
        {"kind": "said", "id": "m2", "text": "Twelve beds."},
        {"kind": "turn_ended", "how": "finished", "why": "", "until": ""},
    ):
        store.record(session, event)
    found = entries(store, chat)
    assert [(one["kind"], one["text"], one["state"], one["data"]) for one in found] == [
        ("message", "Let me look.", "done", {}),
        ("activity", "beds.md", "done", {"what": "read", "output": "12 beds"}),
        ("activity", "make", "failed", {"what": "run", "output": "no rule"}),
        ("message", "Twelve beds.", "done", {}),
    ]
    assert {(one["by"], one["session"]) for one in found} == {("lead", session)}
    (kept,) = store.state()["sessions"]
    assert (kept["tool"], kept["tool_id"], kept["state"]) == ("standin", "tool-7", "ready")


def test_a_new_id_in_the_middle_of_a_turn_does_not_end_the_turn(store, session):
    for event in ({"kind": "began", "session": "1"}, {"kind": "turn_began"},
                  {"kind": "began", "session": "2"}):
        store.record(session, event)
    (kept,) = store.state()["sessions"]
    assert (kept["tool_id"], kept["state"]) == ("2", "working")


def test_an_agents_words_are_found_without_reading_the_whole_conversation(store):
    """It happens many times a second, and everyone else waits."""
    for query in ("SELECT * FROM entry WHERE state = 'going' AND session = 's' AND event = 'e'",
                  "SELECT * FROM entry WHERE state = 'waiting' AND conversation = 'c'",
                  "SELECT * FROM entry WHERE rev > 5",
                  "SELECT * FROM decision WHERE state = 'open' AND session = 's'",
                  "SELECT * FROM decision WHERE state = 'open'"):
        plan = [row["detail"] for row in store._db.execute(f"EXPLAIN QUERY PLAN {query}")]
        assert not [step for step in plan if step.startswith("SCAN")], (query, plan)


def test_words_show_as_they_come(store, chat, session):
    store.record(session, {"kind": "saying", "id": "m1", "text": "Let me "})
    store.record(session, {"kind": "saying", "id": "m1", "text": "look"})
    assert texts(store, chat) == [("lead", "Let me look", "going")]


def test_an_id_that_comes_back_later_is_something_else(store, chat, session):
    for text in ("One", "Two"):
        store.record(session, {"kind": "saying", "id": "m1", "text": text[0]})
        store.record(session, {"kind": "said", "id": "m1", "text": text})
    assert texts(store, chat) == [("lead", "One", "done"), ("lead", "Two", "done")]


@pytest.mark.parametrize("how", ["interrupted", "failed", "limit", "signed out"])
def test_a_turn_that_did_not_finish_says_so_and_keeps_its_words(store, chat, session, how):
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "saying", "id": "m1", "text": "Half a"})
    store.record(session, {"kind": "turn_ended", "how": how, "why": "Because.", "until": "18:00", "cut": True})
    half, note = entries(store, chat)
    assert (half["text"], half["state"]) == ("Half a", "cut off")
    assert (note["kind"], note["by"], note["text"]) == ("note", "ae", "Because.")
    cut = {"cut": True} if how in ("limit", "signed out") else {}
    assert note["data"] == {"how": how, "until": "18:00", **cut}
    assert store.state()["sessions"][0]["state"] == "ready"


def test_a_conversation_goes_through_several_sessions(store, chat, session):
    store.record(session, {"kind": "said", "id": "m1", "text": "One"})
    store.record(session, {"kind": "ended", "why": "It crashed."})
    second = store.begin_session(chat, "another")["id"]
    store.record(second, {"kind": "said", "id": "m1", "text": "Two"})
    sessions = store.state()["sessions"]
    assert [(one["id"], one["tool"], one["state"], one["why"]) for one in sessions] == [
        (session, "standin", "ended", "It crashed."), (second, "another", "starting", "")]
    assert [one["session"] for one in entries(store, chat) if one["kind"] == "message"] == [
        session, second]


def test_an_agent_that_crashes_in_a_turn_is_told_of_once(store, chat, session):
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "turn_ended", "how": "failed", "why": "It crashed."})
    store.record(session, {"kind": "ended", "why": "It crashed."})
    assert [one["data"]["how"] for one in entries(store, chat)] == ["failed"]
    store.record(session, {"kind": "ended", "why": "Something else."})
    assert [one["text"] for one in entries(store, chat)] == ["It crashed.", "Something else."]


def test_a_session_that_ended_can_be_resumed_and_then_counts_as_the_same(store, session):
    store.record(session, {"kind": "began", "session": "tool-7"})
    store.record(session, {"kind": "ended", "why": ""})
    again = store.resume_session(session)
    assert (again["id"], again["tool_id"], again["state"], again["ended"]) == (
        session, "tool-7", "starting", None)


def test_an_agents_broken_characters_do_not_stop_it(store, chat, session):
    store.record(session, {"kind": "said", "id": "m1", "text": "a\ud800b"})
    store.record(session, {"kind": "doing", "id": "t1", "what": "run", "about": "\udcff"})
    store.record(session, {"kind": "did", "id": "t1", "worked": True, "output": "\udcff"})
    assert [one["text"] for one in entries(store, chat)] == ["a?b", "?"]
    store.record(session, {"kind": "ended", "why": "\ud800"})
    assert store.state()["sessions"][0]["why"] == "?"


# Decisions.


def test_a_decision_keeps_the_question_the_pick_and_the_answer_word_for_word(path):
    store = Store(path)
    chat = store.make_project("Garden")["conversation"]
    made = asked(store, chat["id"], kind="plan", about={"tickets": [4, 7]}, pick=["b"],
                 pick_why="It's still cold.")
    store.answer(made["id"], ["b"], "  After the frost,\n please ")
    store.close()

    again = Store(path)
    (kept,) = again.conversation(chat["id"])["decisions"]
    again.close()
    assert kept["project"] == chat["project"]
    assert kept["question"] == "When do we plant?"
    assert (kept["kind"], kept["about"]) == ("plan", {"tickets": [4, 7]})
    assert (kept["pick"], kept["pick_why"]) == (["b"], "It's still cold.")
    assert (kept["state"], kept["choices"]) == ("answered", ["b"])
    assert kept["words"] == "  After the frost,\n please "
    assert made["asked"] <= kept["answered"]


def test_a_question_has_its_place_in_the_conversation(store, chat):
    store.say(chat, "One", "1")
    made = asked(store, chat)
    store.say(chat, "Two", "2")
    assert [(one["kind"], one["decision"]) for one in entries(store, chat)] == [
        ("message", None), ("question", made["id"]), ("message", None)]


@pytest.mark.parametrize("words", ["yes", "Now", "a", "When do we plant? Now", "approve"])
def test_a_message_never_answers_a_decision(store, chat, session, words):
    made = asked(store, chat, session=session)
    store.say(chat, words, "1")
    assert store.state()["decisions"] == [made]
    assert made["state"] == "open"


def test_an_answer_is_only_for_the_decision_it_names(store, chat):
    first, second = asked(store, chat), asked(store, chat)
    store.answer(second["id"], ["a"])
    assert store.state()["decisions"] == [first]
    with pytest.raises(AeError):
        store.answer("nothing", ["a"])


def test_an_answer_cannot_be_changed_but_can_be_sent_again(store, chat):
    made = asked(store, chat)
    first = store.answer(made["id"], ["a"], "ok")
    assert store.answer(made["id"], ["a"], "ok") == first
    for choices, words in ((["b"], "ok"), (["a"], "OK"), (None, "ok")):
        with pytest.raises(AeError):
            store.answer(made["id"], choices, words)
    assert store.conversation(chat)["decisions"] == [first]


@pytest.mark.parametrize("choices, words", [
    (None, ""), (None, "  "), ([], ""), (["c"], ""), (["a", "b"], ""), (["a", "a"], "")])
def test_an_answer_that_does_not_fit_one_of_a_few(store, chat, choices, words):
    made = asked(store, chat)
    with pytest.raises(AeError):
        store.answer(made["id"], choices, words)
    assert store.state()["decisions"] == [made]


def test_several_can_be_all_some_or_none(store, chat):
    for choices in (["a", "b"], ["b"], []):
        assert store.answer(asked(store, chat, many=True)["id"], choices)["choices"] == choices
    with pytest.raises(AeError):  # saying nothing isn't the same as none
        store.answer(asked(store, chat, many=True)["id"])


def test_words_alone_answer_a_question_but_not_a_permission(store, chat, session):
    assert store.answer(asked(store, chat)["id"], None, "In May")["choices"] is None
    store.record(session, permission())
    (made,) = store.state()["decisions"]
    with pytest.raises(AeError):
        store.answer(made["id"], None, "yes, go on")
    assert store.answer(made["id"], ["no"], "Not that folder")["words"] == "Not that folder"


def test_a_question_that_makes_no_sense_is_refused(store, chat):
    twice = [{"id": "a", "label": "Now"}, {"id": "a", "label": "Later"}]
    for more in ({"options": twice}, {"pick": ["a"]}, {"options": [{"id": "a"}]}):
        with pytest.raises(AeError):
            store.ask(chat, "When?", **more)
    with pytest.raises(AeError):
        store.ask(chat, " ")
    assert entries(store, chat) == []


def test_a_withdrawn_decision_says_why_and_takes_no_answer(store, chat):
    made = asked(store, chat)
    gone = store.withdraw(made["id"], "The lead asked something else.")
    assert (gone["state"], gone["why"]) == ("withdrawn", "The lead asked something else.")
    with pytest.raises(AeError, match="asked something else"):
        store.answer(made["id"], ["a"])
    answered = store.answer(asked(store, chat)["id"], ["a"])
    assert store.withdraw(answered["id"], "Too late.") == answered


def test_an_answer_waits_until_an_agent_has_it(path):
    """Or it would be lost if ae stopped in between."""
    store = Store(path)
    chat = store.make_project("Garden")["conversation"]["id"]
    first, second = asked(store, chat), asked(store, chat)
    asked(store, chat)
    assert store.untold(chat) == []
    store.answer(first["id"], ["a"])
    store.answer(second["id"], ["b"])
    store.close()

    again = Store(path)
    assert [one["id"] for one in again.untold(chat)] == [first["id"], second["id"]]
    told = again.told(first["id"])
    assert told["told"] and again.told(first["id"]) == told
    assert [one["id"] for one in again.untold(chat)] == [second["id"]]
    again.close()


@pytest.mark.parametrize("how, untold", [("yes", 0), ("no", 0), ("answered", 0), ("dropped", 1)])
def test_a_session_that_settles_a_question_has_the_answer(store, chat, session, how, untold):
    store.record(session, permission())
    made = store.state()["decisions"][0]
    store.answer(made["id"], ["yes"])
    store.record(session, {"kind": "settled", "id": "q1", "how": how})
    assert len(store.untold(chat)) == untold


def test_the_owner_sees_all_that_they_are_asked_to_approve(store, session):
    store.record(session, {**permission(), "what": "edit", "text": "beds.md",
                           "detail": "-12 beds\n+13 beds"})
    (made,) = store.state()["decisions"]
    assert (made["question"], made["about"]) == (
        "beds.md", {"what": "edit", "detail": "-12 beds\n+13 beds"})


def test_a_badly_formed_question_still_reaches_the_owner(store, session):
    store.record(session, {**permission("q1"), "text": " ", "what": ""})
    store.record(session, {"kind": "asks", "id": "q2", "about": "choice", "questions": [
        {"question": " ", "options": [{"label": ""}, {"label": "Peas"}, {}]}, {}]})
    store.record(session, {"kind": "asks", "id": "q3", "about": "choice"})
    found = store.state()["decisions"]
    assert [one["ask"] for one in found] == ["q1", "q2", "q2", "q3"]
    assert all(one["question"].strip() for one in found)
    assert [one["label"] for one in found[1]["options"]] == ["Option 1", "Peas", "Option 3"]


def permission(id="q1"):
    return {"kind": "asks", "id": id, "about": "permission", "what": "run", "text": "rm beds.md",
            "detail": "", "questions": []}


def test_a_permission_question_becomes_a_decision(store, chat, session):
    store.record(session, permission())
    (made,) = store.state()["decisions"]
    assert (made["kind"], made["question"], made["about"]) == (
        "permission", "rm beds.md", {"what": "run", "detail": ""})
    assert [one["id"] for one in made["options"]] == ["yes", "no"]
    assert (made["session"], made["ask"]) == (session, "q1")
    assert store.answers(session, "q1") is None
    done = store.answer(made["id"], ["yes"])
    assert store.answers(session, "q1") == [done]
    store.record(session, {"kind": "settled", "id": "q1", "how": "yes"})
    (kept,) = store.conversation(chat)["decisions"]
    assert (kept["state"], kept["choices"]) == ("answered", ["yes"])


def test_several_questions_at_once_are_a_decision_each(store, session):
    questions = [
        {"question": "Beans or peas?", "options": [
            {"label": "Beans", "detail": "Sooner"}, {"label": "Peas"}]},
        {"question": "Which beds?", "options": [{"label": "1"}, {"label": "2"}], "many": True},
    ]
    store.record(session, {"kind": "asks", "id": "q1", "about": "choice", "what": "", "text": "",
                           "questions": questions})
    first, second = store.state()["decisions"]
    assert (first["question"], second["question"]) == ("Beans or peas?", "Which beds?")
    assert (first["many"], second["many"]) == (False, True)
    assert first["options"] == [
        {"id": "1", "label": "Beans", "detail": "Sooner"}, {"id": "2", "label": "Peas", "detail": ""}]
    store.answer(first["id"], ["2"])
    assert store.answers(session, "q1") is None  # one is still open
    store.answer(second["id"], ["1", "2"])
    assert [one["choices"] for one in store.answers(session, "q1")] == [["2"], ["1", "2"]]


@pytest.mark.parametrize("event", [
    {"kind": "settled", "id": "q1", "how": "dropped"},
    {"kind": "turn_ended", "how": "interrupted", "why": "", "until": ""},
    {"kind": "ended", "why": ""},
])
def test_a_question_nobody_waits_for_any_more_is_withdrawn(store, chat, session, event):
    store.record(session, permission())
    mine = asked(store, chat)  # the lead's own, which no session is held up by
    store.record(session, event)
    assert store.state()["decisions"] == [mine]
    gone = store.conversation(chat)["decisions"][0]
    assert gone["state"] == "withdrawn" and gone["why"]


# What changed.


def lists(changes):
    return {name: value for name, value in changes.items() if name != "rev" and value}


def test_a_page_gets_what_it_missed_once_and_as_it_is_now(store, chat, session):
    rev = store.state()["rev"]
    store.say(chat, "One", "1")
    store.record(session, {"kind": "saying", "id": "m1", "text": "A"})
    store.record(session, {"kind": "said", "id": "m1", "text": "Answer"})
    missed = store.changes(rev)
    assert [one["text"] for one in missed["entries"]] == ["One", "Answer"]
    assert list(lists(missed)) == ["entries"]
    assert lists(store.changes(missed["rev"])) == {}


def test_nothing_is_missed_or_doubled_while_others_write(store, chat):
    def write(who):
        for number in range(40):
            store.say(chat, f"{who} {number}", f"{who} {number}")

    writers = [threading.Thread(target=write, args=(who,)) for who in "abc"]
    rev, seen = store.state()["rev"], []
    for writer in writers:
        writer.start()
    while len(seen) < 120:
        got = store.changes(rev, wait=5)
        assert got["rev"] > rev, "waited in vain"
        rev = got["rev"]
        seen += [one["place"] for one in got["entries"]]
    for writer in writers:
        writer.join()
    assert seen == list(range(1, 121))


def test_waiting_ends_with_the_next_change_or_when_the_store_closes(store, chat):
    rev, got = store.state()["rev"], []
    for act in (lambda: store.say(chat, "One", "1"), store.close):
        waiting = threading.Thread(target=lambda: got.append(store.changes(rev, wait=60)))
        waiting.start()
        act()
        patience.ends(waiting)
        assert not waiting.is_alive()
        rev = got[-1]["rev"]
    assert [len(one["entries"]) for one in got] == [1, 0]


def test_only_what_covers_everything_gives_a_place_to_go_on_from(store, chat):
    """A page that went on from a conversation's would miss what changed elsewhere before it."""
    rev = store.state()["rev"]
    store.make_project("Orchard")
    assert "rev" not in store.conversation(chat)
    assert [one["name"] for one in store.changes(rev)["projects"]] == ["Orchard"]


def test_a_page_that_is_ahead_is_told_to_load_again(store):
    with pytest.raises(AeError):
        store.changes(store.state()["rev"] + 1)


def test_a_failure_halfway_changes_nothing(store, chat, monkeypatch):
    before = store.state(), store.conversation(chat)
    store._db.execute("CREATE TEMP TRIGGER full BEFORE INSERT ON entry "
                      "BEGIN SELECT RAISE(ABORT, 'disk is full'); END")
    with pytest.raises(AeError, match="disk is full"):
        asked(store, chat)
    store._db.execute("DROP TRIGGER full")
    assert (store.state(), store.conversation(chat)) == before
    asked(store, chat)


# Killed, and opened again.


def whole(store):
    """Nothing in it is half there."""
    assert store._db.execute("PRAGMA integrity_check").fetchall()[0][0] == "ok"
    assert store._db.execute("PRAGMA foreign_key_check").fetchall() == []
    state = store.state()
    chats = {one["project"]: one["id"] for one in state["conversations"]}
    assert set(chats) == {one["id"] for one in state["projects"]}
    assert all(one["state"] == "ended" for one in state["sessions"])
    for chat in chats.values():
        found = store.conversation(chat, most=500)
        assert [one["place"] for one in found["entries"]] == list(range(1, len(found["entries"]) + 1))
        assert not [one for one in found["entries"] if one["state"] == "going"]
        asked = [one["decision"] for one in found["entries"] if one["kind"] == "question"]
        assert asked == [one["id"] for one in found["decisions"]]
        for one in found["decisions"]:
            assert (one["answered"] is not None) == (one["state"] == "answered")
            assert not (one["session"] and one["state"] == "open")


class Copies:
    """The files as they are before each thing the database is told: what a kill there leaves."""

    def __init__(self, path, where, monkeypatch):
        self.path, self.where, self.taken, self.known = path, where, [], []
        copies, connect = self, sqlite3.connect

        class Watched(sqlite3.Connection):
            def execute(self, *args):
                copies.take()
                return super().execute(*args)

        monkeypatch.setattr(sqlite3, "connect", lambda *args, **more: connect(
            *args, **{"factory": Watched, **more}))

    def take(self):
        folder = self.where / str(len(self.taken))
        folder.mkdir(parents=True)
        for file in self.path.parent.glob("ae.db*"):
            if not file.name.endswith("-shm"):  # made again from the others
                shutil.copy(file, folder / file.name)
        self.taken.append((folder / self.path.name, list(self.known)))


def test_killed_at_any_moment_it_opens_with_nothing_half_written(path, tmp_path, monkeypatch):
    with monkeypatch.context() as patch:
        copies = Copies(path, tmp_path / "copies", patch)
        store = Store(path)
        chat = store.make_project("Garden")["conversation"]["id"]
        known = copies.known
        known.append(store.say(chat, "Beans?", "1")["text"])
        session = store.begin_session(chat, "standin")["id"]
        store.record(session, {"kind": "turn_began"})
        store.record(session, {"kind": "saying", "id": "m1", "text": "Let me look"})
        known.append("Let me look")
        store.record(session, permission())
        known.append("rm beds.md")
        (made,) = store.state()["decisions"]
        store.answer(made["id"], ["yes"], "Go on")
        known.append("Go on")
        asked(store, chat)
        known.append("When do we plant?")
        store.close()
    assert len(copies.taken) > 30
    for copy, known in copies.taken:
        again = Store(copy)
        whole(again)
        kept = str([again.conversation(one["id"]) for one in again.state()["conversations"]])
        assert [text for text in known if text not in kept] == []
        again.close()


def test_the_database_is_told_to_save_safely(store):
    """The copies above are from between two saves. During one, these two see to it."""
    assert store._db.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert store._db.execute("PRAGMA synchronous").fetchone()[0] == 2  # full


def test_what_was_going_on_when_it_was_killed(path, tmp_path):
    store = Store(path)
    chat = store.make_project("Garden")["conversation"]["id"]
    session = store.begin_session(chat, "standin")["id"]
    store.given(store.say(chat, "Beans?", "1")["id"], session)
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "saying", "id": "m1", "text": "Let me"})
    store.record(session, {"kind": "doing", "id": "t1", "what": "read", "about": "beds.md"})
    store.record(session, permission())
    mine = asked(store, chat)
    store.say(chat, "And peas?", "2")
    copy = tmp_path / "killed" / "ae.db"
    copy.parent.mkdir()
    for file in path.parent.glob("ae.db*"):
        if not file.name.endswith("-shm"):
            shutil.copy(file, copy.with_name(file.name))
    store.close()

    again = Store(copy)
    assert texts(again, chat) == [
        ("owner", "Beans?", "done"),
        ("lead", "Let me", "cut off"),
        ("lead", "beds.md", "cut off"),
        ("lead", "", "done"),
        ("lead", "", "done"),
        ("owner", "And peas?", "waiting"),
        ("ae", "", "done"),
    ]
    assert entries(again, chat)[-1]["data"] == {"how": "ae stopped"}
    assert again.state()["decisions"] == [mine]
    again.close()
    third = Store(copy)  # and it's said only once
    assert len(entries(third, chat)) == 7
    third.close()


KILLED = """
import sys
from pathlib import Path
from ae.service.store import Store
store = Store(Path(sys.argv[1]))
chat = store.make_project("Garden")["conversation"]["id"]
session = store.begin_session(chat, "standin")["id"]
for number in range(100000):
    store.say(chat, f"<{number}>", str(number) + chat)
    store.record(session, {"kind": "saying", "id": "m", "text": "word "})
    decision = store.ask(chat, f"[{number}]")
    store.answer(decision["id"], None, "ok")
    print(number, flush=True)
"""


@pytest.mark.timing
def test_a_real_kill_loses_nothing_that_was_saved(path):
    for lines in (1, 7, 23):
        child = subprocess.Popen([sys.executable, "-c", KILLED, str(path)],
                                 stdout=subprocess.PIPE, encoding="utf-8")
        with child:
            for _ in range(lines):
                saved = int(child.stdout.readline())
            child.kill()
        store = Store(path)
        whole(store)
        chat = store.state()["conversations"][-1]["id"]
        found = store.conversation(chat, most=500)
        said = [one["text"] for one in found["entries"] if one["by"] == "owner"]
        assert said[: saved + 1] == [f"<{number}>" for number in range(saved + 1)]
        assert [one["words"] for one in found["decisions"]][: saved + 1] == ["ok"] * (saved + 1)
        store.close()


# Flows.


def flow_of_a_new_bug(store, **given):
    project = store.make_project("Garden")["project"]["id"]
    made = store.start_flow(**{"project": project, "kind": "bug", "words": "The map is grey.", "mode": "prove",
                               "once": "press", **given})
    return project, made


def stands(flow):
    return [(one["block"], one["state"], one["press"]) for one in flow["steps"]]


def test_a_chat_thats_started_as_a_fix_has_its_flow_at_the_first_step_also_after_a_restart(path):
    store = Store(path)
    _, made = flow_of_a_new_bug(store, mode="merge")
    flow = store.flow_of(made["id"])
    assert (flow["kind"], flow["mode"], flow["at"]) == ("bug", "merge", "investigate")
    assert stands(flow) == [
        ("investigate", "now", "press"), ("fix", "todo", ""), ("review", "todo", ""), ("check", "todo", "")]
    assert texts(store, made["id"]) == [("owner", "The map is grey.", "waiting")]
    store.close()
    again = Store(path)
    assert again.flow_of(made["id"]) == flow
    again.close()


def test_the_same_press_makes_one_flow(store):
    project, made = flow_of_a_new_bug(store)
    before = store.state()
    assert store.start_flow(project, "bug", "The map is grey.", "prove", "press") == made
    for words, mode in (("Something else", "prove"), ("The map is grey.", "merge")):
        with pytest.raises(AeError):
            store.start_flow(project, "bug", words, mode, "press")
    assert store.state() == before
    assert len(store.records_of_now()["flows"]) == 1


def test_a_press_that_made_a_plain_chat_makes_no_flow_of_it(store):
    project = store.make_project("Garden")["project"]["id"]
    made = store.start_chat(project, "The map is grey.", "press")
    with pytest.raises(AeError):
        store.start_flow(project, "bug", "The map is grey.", "prove", "press")
    assert store.flow_of(made["id"]) is None


@pytest.mark.parametrize("given", [{"kind": "repo"}, {"mode": "now"}, {"words": "  "}])
def test_a_flow_that_cant_be_started_leaves_nothing_behind(store, given):
    project = store.make_project("Garden")["project"]["id"]
    before = store.state()
    with pytest.raises(AeError):
        store.start_flow(**{"project": project, "kind": "bug", "words": "Grey.", "mode": "prove", "once": "press", **given})
    assert store.state() == before and store.records_of_now()["flows"] == []


def test_a_move_is_kept_with_the_owners_press_and_one_thats_refused_changes_nothing(path):
    store = Store(path)
    _, made = flow_of_a_new_bug(store)
    flow = store.flow_of(made["id"])["id"]
    store.move_flow(flow, lambda run: flows.advance(run, {"found": True}))
    moved = store.move_flow(flow, lambda run: flows.back(run, "investigate"), "back")
    assert stands(moved)[:2] == [("investigate", "now", "back"), ("fix", "todo", "back")]
    with pytest.raises(AeError):
        store.move_flow(flow, lambda run: flows.advance(run, {}), "on")
    assert store.flow_of(made["id"]) == moved
    skipped = store.move_flow(flow, lambda run: flows.skip(run, {}), "skip")
    store.close()
    again = Store(path)
    assert again.flow_of(made["id"]) == skipped
    assert (skipped["at"], stands(skipped)[0]) == ("fix", ("investigate", "skipped", "skip"))
    again.close()


def test_a_step_is_skipped_only_with_the_owners_press_and_one_press_moves_once(store):
    _, made = flow_of_a_new_bug(store)
    flow = store.flow_of(made["id"])["id"]
    skip = lambda run: flows.skip(run, {})  # noqa: E731
    before = store.flow_of(made["id"])
    with pytest.raises(AeError):
        store.move_flow(flow, skip)
    assert store.flow_of(made["id"]) == before
    once = store.move_flow(flow, skip, "skip")
    assert store.move_flow(flow, skip, "skip") == once  # a page that didn't hear back asks again
    assert (once["at"], store.flow_of(made["id"])["at"]) == ("fix", "fix")


def a_bug(store):
    """A new quick bug fix: its chat and its flow."""
    _, made = flow_of_a_new_bug(store)
    return made["id"], store.flow_of(made["id"])["id"]


def said(store, chat):
    return [one["text"] for one in store.conversation(chat)["entries"] if one["data"].get("how") == "flow"]


def dated(flow):
    return [(one["block"], one["state"], one["press"], one["changed"]) for one in flow["steps"]]


def test_a_skip_is_kept_with_the_press_and_said_in_the_talk_once(store):
    chat, flow = a_bug(store)
    skipped = store.flow_skip(flow, "investigate", "skip")
    assert stands(skipped)[:2] == [("investigate", "skipped", "skip"), ("fix", "now", "skip")]
    assert store.flow_skip(flow, "investigate", "skip") == skipped  # a page that didn't hear back asks again
    (line,) = said(store, chat)
    assert line.startswith("You skipped Investigate, ")
    assert store._trouble_now(chat) is None  # it isn't something in the way of a lead


def test_a_press_from_an_older_page_skips_nothing(store):
    chat, flow = a_bug(store)
    before = store.flow_skip(flow, "investigate", "first")
    with pytest.raises(AeError):
        store.flow_skip(flow, "investigate", "second")
    assert store.flow_of(chat) == before


def test_your_check_cant_be_skipped_while_nothing_says_the_work_isnt_sensitive(store):
    chat, flow = a_bug(store)
    for number, block in enumerate(("investigate", "fix", "review")):
        store.flow_skip(flow, block, f"skip {number}")
    before = store.flow_of(chat)
    with pytest.raises(AeError):
        store.flow_skip(flow, "check", "skip check")
    assert store.flow_of(chat) == before and len(said(store, chat)) == 3


def test_a_step_thats_signed_off_cant_be_skipped(store):
    project = store.make_project("Garden")["project"]["id"]
    chat = store.start_flow(project, "feature", "Gift cards.", "prove", "press", onto_build=False)["id"]
    flow = store.flow_of(chat)["id"]
    store.flow_step_by_lead(chat, "Interview", "", False, {"face": "front", "face_why": "A page."})
    store.flow_skip(flow, "interview", "skip")
    before = store.flow_of(chat)
    with pytest.raises(AeError, match="sign"):
        store.flow_skip(flow, "design", "skip design")
    assert store.flow_of(chat) == before


def test_going_back_is_said_and_its_undo_puts_the_skips_back_as_they_were(store):
    chat, flow = a_bug(store)
    store.flow_skip(flow, "investigate", "skip 0")
    store.flow_skip(flow, "fix", "skip 1")
    before = store.flow_of(chat)
    back = store.flow_back(flow, "investigate", "back")
    assert [one["state"] for one in back["steps"]] == ["now", "todo", "todo", "todo"]
    assert back["undo"] == "investigate"
    assert store.flow_back(flow, "investigate", "back") == back
    # The record of the skips stays in the talk, so that an old press moves nothing.
    assert store.flow_skip(flow, "investigate", "skip 0") == back
    undone = store.flow_back(flow, "investigate", "undo", undo=True)
    assert dated(undone) == dated(before) and undone["at"] == before["at"] and undone["undo"] == ""
    assert store.flow_back(flow, "investigate", "undo", undo=True) == undone
    assert [line.split(",")[0] for line in said(store, chat)] == [
        "You skipped Investigate", "You skipped Fix", "You went back to Investigate",
        "You undid going back to Investigate"]


def test_an_undo_is_only_for_the_going_back_that_still_stands(store):
    chat, flow = a_bug(store)
    with pytest.raises(AeError):
        store.flow_back(flow, "investigate", "nothing", undo=True)
    store.flow_skip(flow, "investigate", "skip 0")
    store.flow_back(flow, "investigate", "back")
    store.flow_skip(flow, "investigate", "skip again")
    before = store.flow_of(chat)
    assert before["undo"] == ""
    with pytest.raises(AeError):
        store.flow_back(flow, "investigate", "undo", undo=True)
    assert store.flow_of(chat) == before


def test_only_an_earlier_step_can_be_gone_back_to(store):
    chat, flow = a_bug(store)
    before = store.flow_of(chat)
    for block in ("investigate", "fix", "nonsense"):
        with pytest.raises(AeError):
            store.flow_back(flow, block, block)
    assert store.flow_of(chat) == before and said(store, chat) == []


def test_a_pause_stays_over_a_restart_until_its_continued(path):
    store = Store(path)
    chat, flow = a_bug(store)
    assert not store.flow_of(chat)["paused"]
    since = store.flow_pause(flow)["paused"]
    assert since and store.flow_pause(flow)["paused"] == since
    store.close()
    again = Store(path)
    assert again.flow_of(chat)["paused"] == since
    assert not again.flow_resume(flow)["paused"]
    again.close()


# From another version.


@pytest.fixture
def older(path, monkeypatch):
    """A database from before a step that's now there."""
    store = Store(path)
    chat = store.make_project("Garden")["conversation"]["id"]
    store.say(chat, "Beans?", "1")
    store.close()
    monkeypatch.setattr(schema, "STEPS", (
        *schema.STEPS,
        ("ALTER TABLE project ADD COLUMN colour TEXT", "UPDATE project SET colour = 'green'"),
    ))
    return chat


def test_one_from_before_a_lead_heard_of_the_work_has_room_for_that(path, monkeypatch):
    now, last = schema.STEPS, next(at for at, step in enumerate(schema.STEPS) if "TABLE news" in step[0])
    monkeypatch.setattr(schema, "STEPS", now[:last])
    chat = "c"
    with closing(schema.connect(path)) as old:  # as the store of today has columns that weren't there yet
        for statement in (
            "INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)",
            "INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', '', 'then', 1)",
            "INSERT INTO entry (id, conversation, place, kind, by, text, data, state, made, once, rev) "
            "VALUES ('e', 'c', 1, 'message', 'owner', 'Beans?', '{}', 'waiting', 'then', '1', 2)",
        ):
            old.execute(statement)
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    assert store.news(chat) == [] and texts(store, chat) == [("owner", "Beans?", "waiting")]
    store.close()


def test_one_from_before_there_were_flows_keeps_its_rows(path, monkeypatch):
    now = schema.STEPS
    first = next(at for at, step in enumerate(now) if any("TABLE flow (" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:first])
    with closing(schema.connect(path)) as old:
        for statement in (
            "INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)",
            "INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', 'Beds', 'then', 1)",
            "INSERT INTO entry (id, conversation, place, kind, by, text, data, state, made, once, rev) "
            "VALUES ('e', 'c', 1, 'message', 'owner', 'Beans?', '{}', 'waiting', 'then', '1', 2)",
            "INSERT INTO task (id, project, conversation, ticket, title, agreed, workflow, version, state, held, why, made, rev) "
            "VALUES ('t', 'p', 'c', '7', 'The gate', '{}', '[]', 1, 'proposed', '', '', 'then', 3)",
        ):
            old.execute(statement)
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    assert texts(store, "c") == [("owner", "Beans?", "waiting")]
    assert [(one["id"], one["ticket"], one["title"]) for one in store.state()["tasks"]] == [("t", "7", "The gate")]
    assert store._db.execute("SELECT flow FROM task").fetchall()[0][0] is None and store.flow_of("c") is None
    store.close()
    assert len(copies_of(path)) == 1


def test_one_from_before_a_flow_could_be_paused_keeps_its_flows(path, monkeypatch):
    now = schema.STEPS
    added = next(at for at, step in enumerate(now) if any("flow ADD COLUMN paused" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:added])
    with closing(schema.connect(path)) as old:
        for statement in (
            "INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)",
            "INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', 'Beds', 'then', 1)",
            "INSERT INTO flow (id, conversation, kind, mode, at, face, face_why, made, rev) "
            "VALUES ('f', 'c', 'bug', 'prove', 'fix', '', '', 'then', 2)",
            "INSERT INTO flow_step (id, flow, block, state, changed, press, rev) "
            "VALUES ('s', 'f', 'investigate', 'skipped', 'then', 'press', 3)",
        ):
            old.execute(statement)
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    flow = store.flow_of("c")
    assert (flow["id"], flow["at"], flow["paused"], stands(flow)) == ("f", "fix", None, [("investigate", "skipped", "press")])
    store.close()
    assert len(copies_of(path)) == 1


def test_one_from_before_a_step_had_a_write_up_keeps_its_flows(path, monkeypatch):
    now = schema.STEPS
    added = next(at for at, step in enumerate(now) if any("flow_step ADD COLUMN write_up" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:added])
    with closing(schema.connect(path)) as old:
        for statement in (
            "INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)",
            "INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', 'Beds', 'then', 1)",
            "INSERT INTO flow (id, conversation, kind, mode, at, face, face_why, made, paused, rev) "
            "VALUES ('f', 'c', 'bug', 'prove', 'fix', '', '', 'then', 'later', 2)",
            "INSERT INTO flow_step (id, flow, block, state, changed, press, rev) "
            "VALUES ('s', 'f', 'investigate', 'skipped', 'then', 'press', 3)",
        ):
            old.execute(statement)
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    flow = store.flow_of("c")
    assert (flow["at"], flow["paused"], stands(flow)) == ("fix", "later", [("investigate", "skipped", "press")])
    assert [one["write_up"] for one in flow["steps"]] == [""]
    store.close()
    assert len(copies_of(path)) == 1


def test_work_already_queued_in_a_flows_chat_is_of_that_flow_after_the_update(path, monkeypatch):
    """Or it would start, and merge, whatever step the flow is at."""
    now = schema.STEPS
    added = next(at for at, step in enumerate(now) if any("flow_step ADD COLUMN write_up" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:added])
    with closing(schema.connect(path)) as old:
        old.execute("INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)")
        for chat in ("c", "plain"):
            old.execute("INSERT INTO conversation (id, project, title, made, rev) VALUES (?, 'p', 'Beds', 'then', 1)", (chat,))
        old.execute("INSERT INTO flow (id, conversation, kind, mode, at, face, face_why, made, rev) "
                    "VALUES ('f', 'c', 'bug', 'prove', 'investigate', '', '', 'then', 2)")
        for task, chat, state in (("queued", "c", "proposed"), ("begun", "c", "going"), ("over", "c", "done"),
                                  ("outside", "plain", "proposed")):
            old.execute("INSERT INTO task (id, project, conversation, ticket, title, agreed, workflow, version, state, held, "
                        "why, made, rev) VALUES (?, 'p', ?, '1', 'Beds', '{}', '[]', 1, ?, '', '', 'then', 3)",
                        (task, chat, state))
        old.commit()
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    assert dict(store._db.execute("SELECT id, flow FROM task").fetchall()) == {
        "queued": "f", "begun": "f", "over": None, "outside": None}
    store.close()


def test_a_flow_from_before_the_update_has_no_fix_ticket_yet(path, monkeypatch):
    now = schema.STEPS
    added = next(at for at, step in enumerate(now) if any("flow ADD COLUMN ticket" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:added])
    with closing(schema.connect(path)) as old:
        old.execute("INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)")
        old.execute("INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', 'Beds', 'then', 1)")
        old.execute("INSERT INTO flow (id, conversation, kind, mode, at, face, face_why, made, rev) "
                    "VALUES ('f', 'c', 'bug', 'prove', 'fix', '', '', 'then', 2)")
        old.commit()
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    assert (store.flow_row("f")["at"], store.flow_row("f")["ticket"], store.flow_row("f")["draft"]) == ("fix", "", None)
    store.close()


def copies_of(path):
    return sorted((path.parent / "older").glob("*.db"))


def test_an_older_database_is_brought_up_to_date_after_a_copy_is_kept(path, older):
    store = Store(path)
    assert store._db.execute("SELECT name, colour FROM project").fetchall()[0][:] == ("Garden", "green")
    assert texts(store, older) == [("owner", "Beans?", "waiting")]
    store.close()
    (copy,) = copies_of(path)
    kept = sqlite3.connect(copy)
    assert kept.execute("SELECT text FROM entry").fetchall() == [("Beans?",)]
    assert "colour" not in [row[1] for row in kept.execute("PRAGMA table_info(project)")]
    kept.close()
    Store(path).close()
    assert copies_of(path) == [copy]


def test_a_new_or_up_to_date_database_needs_no_copy(path):
    Store(path).close()
    Store(path).close()
    assert copies_of(path) == []


def test_a_step_that_fails_leaves_the_database_as_it_was(path, older, monkeypatch):
    good = schema.STEPS
    monkeypatch.setattr(schema, "STEPS", (*good, ("UPDATE project SET name = 'x'", "NONSENSE")))
    with pytest.raises(AeError):
        Store(path)
    assert len(copies_of(path)) == 1
    monkeypatch.setattr(schema, "STEPS", good[:-1])
    store = Store(path)
    assert store.state()["projects"][0]["name"] == "Garden"
    store.close()


def test_files_that_are_let_go_of_late_are_waited_for(path, monkeypatch):
    Store(path).close()
    look, tries = schema._version, []

    def late(*args):
        tries.append(1)
        if len(tries) < 3:
            raise sqlite3.OperationalError("disk I/O error")
        return look(*args)

    monkeypatch.setattr(schema, "_version", late)
    Store(path).close()
    assert len(tries) == 3
    monkeypatch.setattr(schema, "PATIENCE", 0)
    tries.clear()
    with pytest.raises(AeError, match="disk I/O"):
        Store(path)


def test_killed_while_it_is_brought_up_to_date(path, older, tmp_path, monkeypatch):
    with monkeypatch.context() as patch:
        copies = Copies(path, tmp_path / "copies", patch)
        Store(path).close()
    for copy, _ in copies.taken:
        again = Store(copy)
        assert again._db.execute("SELECT colour FROM project").fetchone()[0] == "green"
        assert texts(again, older) == [("owner", "Beans?", "waiting")]
        again.close()


def test_a_newer_database_is_refused_and_left_alone(path, older, monkeypatch):
    Store(path).close()
    before = path.read_bytes()
    monkeypatch.setattr(schema, "STEPS", schema.STEPS[:-1])
    with pytest.raises(AeError, match="newer"):
        Store(path)
    assert path.read_bytes() == before


@pytest.mark.parametrize("what", ["text", "another program's"])
def test_a_file_that_is_not_its_own_is_refused_and_left_alone(path, what):
    path.parent.mkdir()
    if what == "text":
        path.write_text("my notes, which are long enough to be read as a database's start" * 9)
    else:
        other = sqlite3.connect(path)
        other.execute("CREATE TABLE project (id)")
        other.commit()
        other.close()
    before = path.read_bytes()
    with pytest.raises(AeError):
        Store(path)
    assert path.read_bytes() == before


@pytest.mark.skipif(sys.platform == "win32", reason="Windows folders are the user's already")
def test_nobody_else_on_the_laptop_can_read_it(store, path):
    assert path.parent.stat().st_mode & 0o077 == 0


def test_a_closed_store_says_so(store, chat):
    store.close()
    store.close()
    with pytest.raises(AeError):
        store.say(chat, "One", "1")


def test_two_conversations_at_once_stay_apart(store):
    chats = [store.make_project(name)["conversation"]["id"] for name in ("Garden", "Orchard")]
    one, two = (store.begin_session(chat, "standin")["id"] for chat in chats)
    for chat, session in zip(chats, (one, two)):
        store.say(chat, chat, chat)
        store.record(session, {"kind": "saying", "id": "m1", "text": session})
        for ask in ("q1", "q2"):
            store.record(session, permission(ask))
    assert [e["text"] for e in store.waiting(chats[0])] == [chats[0]]
    going = [e["text"] for chat in chats for e in entries(store, chat) if e["state"] == "going"]
    assert going == [one, two]
    made = {(d["session"], d["ask"]): d["id"] for d in store.state()["decisions"]}
    for key in ((one, "q1"), (one, "q2"), (two, "q1")):
        store.answer(made[key], ["yes"])
    assert [d["id"] for d in store.answers(one, "q1")] == [made[one, "q1"]]
    store.record(one, {"kind": "settled", "id": "q1", "how": "yes"})
    assert [d["id"] for d in store.untold(chats[0])] == [made[one, "q2"]]
    assert [d["id"] for d in store.untold(chats[1])] == [made[two, "q1"]]
    store.record(two, {"kind": "settled", "id": "q1", "how": "yes"})
    assert [d["id"] for d in store.state()["decisions"]] == [made[two, "q2"]]
    store.record(one, {"kind": "turn_ended", "how": "finished"})
    assert [e["text"] for e in entries(store, chats[1]) if e["state"] == "going"] == [two]


# What the lead page needs


def choices(*labels):
    return [{"id": str(number), "label": label} for number, label in enumerate(labels, 1)]


def test_only_the_owners_answer_replaces_a_decision(store, chat):
    old = asked(store, chat)
    store.answer(old["id"], ["a"])
    new = store.ask(chat, "Plant later?", options=choices("After the frost"), replaces=old["id"], replaces_why="Frost")
    assert [one["label"] for one in new["options"]] == ["After the frost", "Keep it as it is"]
    with pytest.raises(AeError, match="choices"):
        store.answer(new["id"], None, "yes, later")  # words would leave ae to guess
    other = store.ask(chat, "Or never?", options=choices("Never"), replaces=old["id"], replaces_why="Slugs")
    answered = store.answer(new["id"], ["1"], "please")
    assert (answered["replaces"], answered["replaces_why"]) == (old["id"], "Frost")
    assert store.decision(other["id"])["state"] == "withdrawn"
    with pytest.raises(AeError, match="count"):
        store.ask(chat, "Again?", options=choices("Now"), replaces=old["id"], replaces_why="x")


def test_keeping_a_decision_leaves_other_questions_about_it_open(store, chat):
    old = asked(store, chat)
    store.answer(old["id"], ["a"])
    one, other = (store.ask(chat, "Later?", options=choices(label), replaces=old["id"], replaces_why="x")
                  for label in ("May", "June"))
    store.answer(one["id"], ["keep"])
    assert store.decision(other["id"])["state"] == "open"


@pytest.mark.parametrize("more", [
    {"options": []}, {"options": choices("Later"), "many": True}, {"options": choices("Later"), "replaces_why": " "},
    {"options": choices("Later"), "replaces": "nothing"},
])
def test_a_replacement_that_makes_no_sense_is_refused(store, chat, more):
    old = asked(store, chat)
    store.answer(old["id"], ["a"])
    with pytest.raises(AeError):
        store.ask(chat, "Later?", **{"replaces": old["id"], "replaces_why": "Frost", **more})


def test_an_open_or_passing_decision_cannot_be_replaced(store, chat):
    still_open = asked(store, chat)
    other = store.make_project("Orchard")["conversation"]["id"]
    elsewhere = asked(store, other)
    store.answer(elsewhere["id"], ["a"])
    passing = asked(store, chat, kind="trust")
    store.answer(passing["id"], ["a"])
    for one in (still_open, elsewhere, passing):
        with pytest.raises(AeError):
            store.ask(chat, "Later?", options=choices("Later"), replaces=one["id"], replaces_why="x")


def test_what_was_agreed_needs_the_owners_own_words(store, chat, session):
    said = store.say(chat, "Yes, beans in the first bed. Peas can wait.", "1")
    with pytest.raises(AeError, match="didn't say"):
        store.agreed(chat, "Beans first", "beans in the first bed")  # it's still waiting
    store.given(said["id"], session)
    with pytest.raises(AeError, match="didn't say"):
        store.agreed(chat, "Beans first", "beans everywhere")
    store.record(session, {"kind": "said", "id": "m", "text": "Corn in the third bed"})
    with pytest.raises(AeError, match="didn't say"):
        store.agreed(chat, "Corn", "corn in the third bed")  # those are the lead's
    made = store.agreed(chat, "Beans go in the first bed", "beans in the first bed")
    assert (made["kind"], made["state"], made["words"]) == ("said", "answered", "beans in the first bed")
    assert made["about"]["entry"] == said["id"]
    assert store.untold(chat) == []


def test_a_waiting_message_can_be_taken_back_once(store, chat, session):
    one, two = store.say(chat, "One", "1"), store.say(chat, "Two", "2")
    store.take_back(one["id"])
    store.take_back(one["id"])
    assert [entry["text"] for entry in store.waiting(chat)] == ["Two"]
    store.given(one["id"], session)
    assert store.conversation(chat)["entries"][0]["state"] == "cut off"
    store.given(two["id"], session)
    with pytest.raises(AeError):
        store.take_back(two["id"])


def test_messages_nobody_did_anything_with_wait_again(store, chat, session):
    one = store.say(chat, "One", "1")
    store.given(one["id"], session)
    store.give_back([one["id"]])
    assert [entry["text"] for entry in store.waiting(chat)] == ["One"]


def test_what_was_seen_never_goes_back_or_past_the_end(store, chat):
    store.say(chat, "One", "1")
    store.say(chat, "Two", "2")

    def seen():
        return store.state()["conversations"][0]["seen"]

    assert seen() == 0
    for place, now in ((1, 1), (2, 2), (1, 2), (99, 2)):
        store.see(chat, place)
        assert seen() == now
    rev = store.state()["rev"]
    store.see(chat, 2)
    assert store.state()["rev"] == rev


def test_trouble_is_noted_once_while_it_lasts(store, chat, session):
    store.trouble(chat, "missing", "Not here.")
    store.trouble(chat, "missing", "Still not here.")
    (note,) = entries(store, chat)
    assert (note["text"], note["data"]["how"]) == ("Still not here.", "missing")
    store.record(session, {"kind": "turn_ended", "how": "limit", "why": "Enough.", "until": 99})
    assert [one["data"].get("over") for one in entries(store, chat)] == [True, None]
    store.trouble_over(chat)
    store.trouble_over(chat)
    assert [one["data"].get("over") for one in entries(store, chat)] == [True, True]
    store.trouble(chat, "missing")
    assert len(entries(store, chat)) == 3


def test_a_limit_before_a_word_was_said_cut_nothing_off(store, chat, session):
    store.given(store.say(chat, "Beans?", "1")["id"], session)
    store.record(session, {"kind": "turn_began"})
    store.record(session, {"kind": "turn_ended", "how": "limit"})
    assert entries(store, chat)[-1]["data"]["cut"] is False


def test_a_new_lead_says_that_it_took_over_and_from_what(store, chat, session):
    assert store.last_session(chat)["id"] == session
    assert entries(store, chat) == []  # there was none before
    second = store.begin_session(chat, "standin", "Beans go first.")
    (note,) = entries(store, chat)
    assert (note["data"]["how"], note["data"]["told"]) == ("fresh", "Beans go first.")
    assert store.briefing(second["id"]) == "Beans go first."
    assert store.last_session(chat)["id"] == second["id"]


def test_what_came_of_each_part_is_kept(store, chat):
    made = asked(store, chat, many=True)
    store.answer(made["id"], ["a", "b"])
    store.outcome(made["id"], "a", {"state": "made"})
    store.outcome(made["id"], "b", {"state": "failed"})
    assert store.decision(made["id"])["outcome"] == {"a": {"state": "made"}, "b": {"state": "failed"}}


@pytest.mark.parametrize("command, always", [("npm test -- beds", "npm test"), ("rm beds", None)])
def test_a_yes_for_good_is_offered_only_where_it_can_stand(store, session, command, always):
    store.record(session, {"kind": "asks", "id": "p", "about": "permission", "what": "run", "text": command})
    (one,) = store.state()["decisions"]
    assert one["about"].get("always") == always
    assert ("always" in [option["id"] for option in one["options"]]) == bool(always)


def test_messages_are_found_by_all_the_words(store, chat, session):
    for number, text in enumerate(("Beans in bed 1", "100% beans", "Peas_and beans!", "Peas")):
        store.given(store.say(chat, text, str(number))["id"], session)
    store.say(chat, "Beans that wait", "w")

    def found(*words, most=9):
        return [one["text"] for one in store.find_messages(chat, words, most)]

    assert found("beans") == ["Beans in bed 1", "100% beans", "Peas_and beans!"]
    assert found("beans", most=1) == ["Peas_and beans!"]
    assert found("beans", "peas") == ["Peas_and beans!"]
    assert (found("0%"), found("s_a"), found("s!"), found("_"), found("corn")) == (
        ["100% beans"], ["Peas_and beans!"], ["Peas_and beans!"], ["Peas_and beans!"], [])
    assert [one["text"] for one in store.messages(chat, 2)] == ["Peas_and beans!", "Peas"]


def test_a_database_from_the_first_version_works_as_before(path, monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(schema, "STEPS", schema.STEPS[:1])
        db = schema.connect(path)
        for statement in (
            "INSERT INTO project VALUES ('p', 'Garden', '[]', NULL, 'then', NULL, 1)",
            "INSERT INTO conversation VALUES ('c', 'p', '', 'then', 1)",
            "INSERT INTO session VALUES ('s', 'c', 'claude', 't', 'ended', '', 'then', 'then', 1)",
            "INSERT INTO decision VALUES ('d', 'p', 'c', NULL, NULL, 'question', 'Beans?', '{}', '[]', 0, '[]', "
            "'', 'answered', '', NULL, 'Yes', 'then', 'then', NULL, 1)",
        ):
            db.execute(statement)
        db.close()
    store = Store(path)
    assert store.decision("d")["replaces"] is None and store.decision("d")["outcome"] == {}
    assert store.state()["conversations"][0]["seen"] == 0
    assert store.briefing("s") == ""
    store.close()


def test_a_message_that_waited_comes_after_what_was_said_meanwhile(store, chat, session):
    store.given(store.say(chat, "One", "1")["id"], session)
    two, three = store.say(chat, "Two", "2"), store.say(chat, "Three", "3")
    store.record(session, {"kind": "said", "id": "m", "text": "About one"})
    for one in (two, three):
        store.given(one["id"], session)
    assert [one["text"] for one in entries(store, chat)] == ["One", "About one", "Two", "Three"]
    assert store.conversation(chat, most=2)["earlier"] == 2
    assert store.conversation(chat)["earlier"] == 0


def test_one_from_before_a_new_feature_could_be_interviewed_keeps_its_flows(path, monkeypatch):
    now = schema.STEPS
    added = next(at for at, step in enumerate(now) if any("flow ADD COLUMN still_open" in str(one) for one in step))
    monkeypatch.setattr(schema, "STEPS", now[:added])
    with closing(schema.connect(path)) as old:
        for statement in (
            "INSERT INTO project (id, name, folders, made, rev) VALUES ('p', 'Garden', '[]', 'then', 1)",
            "INSERT INTO conversation (id, project, title, made, rev) VALUES ('c', 'p', 'Beds', 'then', 1)",
            "INSERT INTO flow (id, conversation, kind, mode, at, face, face_why, made, rev) "
            "VALUES ('f', 'c', 'bug', 'prove', 'fix', '', '', 'then', 2)",
        ):
            old.execute(statement)
    monkeypatch.setattr(schema, "STEPS", now)
    store = Store(path)
    flow = store.flow_of("c")
    assert (flow["at"], flow["agreed"], flow["still_open"]) == ("fix", None, None)
    store.close()
    assert len(copies_of(path)) == 1


@pytest.mark.parametrize("cut_off", [None, 99.0])
def test_ae_starts_when_a_chats_latest_note_has_no_data(store, cut_off):
    """And a limit that was noted before that line still stands."""
    project = store.make_project("shop")["project"]["id"]
    chat = store.start_flow(project, "feature", "Orders overnight.", "prove", "new")["id"]
    flow = store.flow_of(chat)["id"]
    store.flow_step_by_lead(chat, "Interview", "The orders go out.", False,
                            interview={"agreed": ["Overnight"], "still_open": [], "face": "back", "face_why": "So it is."})
    store.flow_agree(flow, "agree")
    example = {"goes_in": "3 paid orders.", "comes_out": "A file at 02:00.", "failure": "It tries again each hour."}
    store.flow_step_by_lead(chat, "Example", "", False, example=example)
    store.flow_sign_example(flow, example, "sign")
    if cut_off:
        store.trouble(chat, "limit", "Enough for now.", cut_off, cut=True)
    store.move_flow(flow, lambda run: flows.advance(run, {"looked": True}))  # the last move, with no line after it
    assert entries(store, chat)[-1]["data"] == {}
    Leads(store, lambda name: None, runs=False).close()
    assert store.cut_off_until(chat) == cut_off
    assert (store.trouble_now(chat) or {}).get("text") == ("Enough for now." if cut_off else None)
