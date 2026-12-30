"""A quick chat is a talk with a lead that's tied to nothing. It can be put away and found again."""

import pytest
from planning_tools import Talk
from test_service_leads import Bench

from ae import agents, tickets
from ae.errors import AeError
from ae.service.desk import Desk, tickets_of
from ae.settings import ProjectSettings, Settings, save_project, save_settings


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    yield talk
    talk.store.close()


def chat_of(talk, id):
    return next(one for one in talk.store.state()["conversations"] if one["id"] == id)


def test_it_is_put_away_and_brought_back(talk):
    chat = talk.store.new_chat(talk.project, title="A thought")["id"]
    talk.store.put_away(chat, True)
    assert chat_of(talk, chat)["away"]
    talk.store.put_away(chat, False)
    assert not chat_of(talk, chat)["away"]


@pytest.mark.parametrize("title,said,named,later", [
    ("", "late orders, SHOP-212.\nThey double up.", "Late orders, SHOP-212", "Late orders, SHOP-212"),
    ("New stream", "I'd like to plan a new stream: a tide table for next week please", "A tide table for next week…",
     "A tide table for next week…"),
    ("New stream", "I'd like to plan a new stream: ", "New stream", "And another matter"),
    ("A thought", "Something else entirely", "A thought", "A thought"),
])
def test_an_unnamed_chat_is_named_from_what_is_first_said_in_it(talk, title, said, named, later):
    chat = talk.store.new_chat(talk.project, title=title, once="press")["id"]
    talk.store.say(chat, said, "")
    assert chat_of(talk, chat)["title"] == named
    talk.store.say(chat, "And another matter", "")
    assert chat_of(talk, chat)["title"] == later


def test_saying_something_in_it_brings_it_back(talk):
    chat = talk.store.new_chat(talk.project)["id"]
    talk.store.put_away(chat, True)
    talk.store.say(chat, "One more thing", "")
    assert not chat_of(talk, chat)["away"]


def test_a_reply_from_its_lead_brings_it_back(talk):
    chat = talk.store.new_chat(talk.project)["id"]
    lead = talk.store.begin_session(chat, "claude")["id"]
    talk.store.put_away(chat, True)
    talk.store.record(lead, {"kind": "said", "id": "1", "text": "The fix is in."})
    assert not chat_of(talk, chat)["away"]


def test_the_talk_with_a_worker_is_not_put_away(talk):
    said = talk.says("Yes, fix the gate.")
    piece = {"ticket": "1", "title": "The gate", "agreed": talk_agreed(), "agents": talk_agents()}
    (task,) = talk.store.propose_together(talk.chat, [piece], said)
    talk.store.placed(task["id"], "/made/up", "gate", "a" * 40)
    attempt = talk.store.start(task["id"], "a" * 40)["id"]
    with pytest.raises(AeError, match="worker"):
        talk.store.put_away(talk.store.talk_of(attempt)["id"], True)


def test_news_for_its_lead_brings_it_back(talk):
    chat = talk.store.new_chat(talk.project)["id"]
    said = talk.store.say(chat, "Yes, fix the gate.", "")
    talk.store.given(said["id"], talk.session)
    piece = {"ticket": "1", "title": "The gate", "agreed": talk_agreed(), "agents": talk_agents()}
    (task,) = talk.store.propose_together(chat, [piece], said["id"])
    talk.store.placed(task["id"], "/made/up", "gate", "a" * 40)
    attempt = talk.store.start(task["id"], "a" * 40)["id"]
    talk.store.put_away(chat, True)
    worker = talk.store.begin_session(talk.store.talk_of(attempt)["id"], "claude")["id"]
    talk.store.record(worker, {"kind": "asks", "id": "1", "text": "Which hinge?"})
    assert not chat_of(talk, chat)["away"]


def talk_agreed():
    from simulated_work import AGREED
    return AGREED


def talk_agents():
    from simulated_work import AGENTS
    return AGENTS


def test_tickets_proposed_in_one_chat_leave_what_another_asks_alone(talk):
    project = talk.store.project(talk.project)
    other = talk.store.new_chat(talk.project)["id"]
    for chat, title in ((talk.chat, "A bell"), (other, "A lamp")):
        Desk(talk.store, project, chat)._propose({"name": title, "changes": [{"kind": "add", "title": title, "why": "Asked"}]})
    assert [one["state"] for one in talk.store.decisions(talk.project) if one["kind"] == "tickets"] == ["open", "open"]


@pytest.fixture
def bench(home):
    bench = Bench(home / "service" / "ae.db")
    yield bench
    bench.close()


def test_two_chats_of_a_project_are_both_here_and_neither_in_a_terminal(bench, home):
    (home / "Projects" / "shop").mkdir(parents=True)
    save_settings(Settings(projects_folder=str(home / "Projects")))
    save_project("shop", ProjectSettings())
    bench.store.know(["shop"])
    assert bench.store.state()["conversations"] == []  # none till the owner starts one
    first = bench.store.new_chat(bench.store.state()["projects"][-1]["id"])["id"]
    bench.chats["shop"] = first
    bench.say(first, "Beans?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(first, "You said: Beans?")
    second = bench.store.new_chat(bench.store.project_of(first)["id"])["id"]
    bench.chats["second"] = second
    bench.say(second, "Peas?")
    bench.hears(second, "Peas?")
    assert not [one for one in bench.entries(second) if one["data"].get("how") == "elsewhere"]
    with agents.only_lead("shop", 0) as free:
        assert not free  # a terminal can't have it


def test_a_chat_thats_started_with_words_is_saved_whole_and_only_once(talk):
    before = talk.store.state()
    with pytest.raises(AeError):
        talk.store.start_chat(talk.project, "  ", "press")
    assert talk.store.state()["conversations"] == before["conversations"]
    made = talk.store.start_chat(talk.project, "Fix the till", "press")
    assert made["title"] == "Fix the till"
    assert talk.store.start_chat(talk.project, "Fix the till", "press") == made
    with pytest.raises(AeError):
        talk.store.start_chat(talk.project, "Something else", "press")
    state = talk.store.state()
    assert [one["id"] for one in state["conversations"]] == [*(one["id"] for one in before["conversations"]), made["id"]]
    assert [one["text"] for one in talk.store.changes(0, 0)["entries"] if one["conversation"] == made["id"]] == ["Fix the till"]
