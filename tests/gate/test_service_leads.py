"""What ae does with a project's lead, with an AI tool that's simulated in this process."""

import threading
import time

import patience
import pytest
from simulated_work import switched_on
from simulated_leads import Simulated, SimulatedSession

from ae import agents, files, sessions, tickets
from ae.errors import AeError
from ae.rules import backlog
from ae.rules import lead as lead_rules
from ae.service import leads as leads_file
from ae.service.desk import tickets_of
from ae.service.known import in_terminal, with_folders
from ae.service.leads import Leads
from ae.service.store import Store
from ae.settings import ProjectSettings, Settings, project_notes_path, save_project, save_settings


class Bench:
    """A store with a lead's runner, and a clock that only a test moves."""

    def __init__(self, path):
        self.path, self.tool, self.now = path, Simulated(), 1000.0
        self.store = Store(path)
        self.leads = Leads(self.store, lambda name: self.tool, lambda: self.now)
        self.chats = {}

    def project(self, name="Garden", folders=()):
        made = self.store.make_project(name, [str(one) for one in folders])
        self.chats[name] = made["conversation"]["id"]
        return made["conversation"]["id"]

    def say(self, chat, text):
        entry = self.store.say(chat, text, "")
        self.leads.said(chat)
        return entry

    def until(self, true, what="that"):
        """Waits for what other threads do."""
        return patience.until(true, lambda: self.store._db.total_changes, lambda: str(self.told()), what)

    def told(self):
        return [self.texts(chat) for chat in self.chats.values()]

    def texts(self, chat):
        return [(one["by"], one["text"] or one["data"].get("how") or one["kind"], one["state"])
                for one in self.entries(chat)]

    def entries(self, chat):
        return self.store.conversation(chat)["entries"]

    def hears(self, chat, text):
        return self.until(lambda: [one for one in self.entries(chat) if one["by"] == "lead" and text in one["text"]
                                   and one["state"] == "done"], text)

    def note(self, chat, how):
        return self.until(lambda: [one for one in self.entries(chat) if one["data"].get("how") == how], how)[-1]

    def question(self, kind):
        return self.until(lambda: [one for one in self.store.state()["decisions"] if one["kind"] == kind], kind)[-1]

    def answer(self, one, choices, words=""):
        self.leads.answered(self.store.answer(one["id"], choices, words))

    def idle(self):
        """Also when it was sent something and didn't say yet that it's at it."""
        self.until(lambda: self.store.state()["sessions"][-1]["state"] == "ready"
                   and not any(one._busy for one in self.leads._leads.values()), "the end of the turn")

    def steps(self, chat):
        """Has the lead look at what there is to do, in its own thread, and waits until it has."""
        its = self.leads._of(chat)
        for _ in range(2):  # it takes up the second one only when it's done with the first
            its.wake()
            self.until(lambda: not its._woken, "a look")

    def restart(self):
        self.leads.close()
        self.store.close()
        self.store = Store(self.path)
        self.leads = Leads(self.store, lambda name: self.tool, lambda: self.now)

    def close(self):
        self.leads.close()
        self.store.close()


@pytest.fixture
def bench(home):
    bench = Bench(home / "service" / "ae.db")
    yield bench
    bench.close()


@pytest.fixture
def chat(bench):
    return bench.project()


# Talking


def test_a_message_gets_an_answer(bench, chat):
    bench.say(chat, "Beans?")
    bench.hears(chat, "You said: Beans?")
    assert bench.texts(chat) == [("owner", "Beans?", "done"), ("lead", "You said: Beans?", "done")]
    bench.say(chat, "Peas?")
    bench.hears(chat, "You said: Peas?")
    assert len(bench.tool.opened) == 1


def test_a_lead_is_started_with_its_role_its_records_and_its_limits(bench, chat):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    start = bench.tool.last.start
    assert "You are the lead of the project Garden" in start.instructions
    assert "What ae has on record for Garden" in start.instructions
    assert not start.limits.edits and "git push *" in start.limits.never
    assert start.permissions == "ask"
    assert {tool.name for tool in start.tools} == {
        "look_up", "tickets", "ask_owner", "write_down", "plan", "propose_tickets"}


def test_it_asks_even_if_the_owner_lets_other_agents_go_ahead(bench, chat):
    from ae.settings import ToolSettings

    save_settings(Settings(tool="claude", terminal="cmux", tools={"claude": ToolSettings(permissions="auto")}))
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    assert bench.tool.last.start.permissions == "ask"


def at_work(bench, chat, text="One"):
    """Its session, in the middle of a turn about this."""
    bench.tool.answer = lambda session, text: None  # it goes on working
    bench.say(chat, text)
    bench.until(lambda: bench.tool.opened and bench.tool.last.got and not bench.store.waiting(chat), text)
    return bench.tool.last


def passed_on(bench, chat, session, text):
    """The owner says this in the middle of a turn. The session has got it and hasn't heard it."""
    entry = bench.say(chat, text)
    bench.until(lambda: text in session.got, text)
    return entry


def test_what_the_owner_says_while_it_works_reaches_it_in_the_same_turn(bench, chat):
    session = at_work(bench, chat)
    two = passed_on(bench, chat, session, "Two")
    assert [one["text"] for one in bench.store.waiting(chat)] == ["Two"]  # until it says that it has it
    with pytest.raises(AeError, match="has that message already"):
        bench.leads.take_back(two["id"])
    session._said("m", "Looking")
    session.hears()
    bench.until(lambda: not bench.store.waiting(chat), "the mark that it has it")
    session.says("Both")
    bench.hears(chat, "Both")
    bench.idle()
    assert session.got == ["One", "Two"] and len(bench.tool.opened) == 1
    assert [text for _, text, _ in bench.texts(chat)] == ["One", "Looking", "Two", "Both"]


def test_what_it_never_heard_goes_to_the_next_one_once(bench, chat):
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    session.crashes()
    bench.hears(chat, "You said: Two")
    bench.idle()
    assert bench.tool.last.got == ["Two"] and not bench.store.waiting(chat)


def test_what_it_never_heard_goes_to_the_next_one_after_a_restart_too(bench, chat):
    passed_on(bench, chat, at_work(bench, chat), "Two")
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    bench.restart()
    bench.hears(chat, "You said: Two")
    assert bench.tool.last.got == ["Two"]


def test_what_comes_while_it_only_writes_is_a_turn_of_its_own_that_ae_does_not_send_again(bench, chat):
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    session.says("One is done")
    bench.idle()
    bench.leads._of(chat).wake()
    session._turn_begins()  # by itself
    session.hears()
    session.says("Two is done")
    bench.hears(chat, "Two is done")
    bench.idle()
    bench.now += leads_file.NOT_HEARD
    bench.leads._of(chat).wake()
    time.sleep(0.1)
    assert session.got == ["One", "Two"] and not bench.store.waiting(chat)


def test_what_it_does_not_take_in_goes_to_the_next_one_after_a_while(bench, chat):
    """Not to the same one again, as that may still have it in line."""
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    session.says("One is done")
    bench.idle()
    bench.leads._of(chat).wake()
    time.sleep(0.1)
    assert session.got == ["One", "Two"]
    bench.now += leads_file.NOT_HEARD
    bench.leads._of(chat).wake()
    bench.until(lambda: len(bench.tool.opened) == 2 and not bench.store.waiting(chat), "the next one")
    assert session.got == ["One", "Two"] and bench.tool.last.got == ["Two"]


def test_what_is_sent_just_as_it_begins_a_turn_by_itself_waits_until_it_has_it(bench, chat, monkeypatch):
    session = at_work(bench, chat)
    session.says("One is done")
    bench.idle()
    its = bench.leads._of(chat)
    really = its._send

    def late(news):
        session._turn_begins()
        bench.until(lambda: its._busy, "the turn")
        monkeypatch.setattr(its, "_send", really)
        really(news)

    monkeypatch.setattr(its, "_send", late)
    passed_on(bench, chat, session, "Two")
    assert bench.store.waiting(chat)
    session.hears()
    bench.until(lambda: not bench.store.waiting(chat), "the mark that it has it")
    assert session.got == ["One", "Two"]


def test_what_is_sent_before_ae_knows_that_a_turn_began_by_itself_is_not_lost(bench, chat):
    session = at_work(bench, chat)
    session.says("One is done")
    bench.idle()
    its = bench.leads._of(chat)
    with its._lock:  # so that it can't hear of the turn yet
        session._turn_begins()
        bench.store.say(chat, "Two", "")
        its._send([])
        assert session.got == ["One", "Two"] and bench.store.waiting(chat)
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    session.crashes()
    bench.hears(chat, "You said: Two")
    assert bench.tool.last.got == ["Two"] and not bench.store.waiting(chat)


def test_what_it_does_not_take_in_goes_to_the_next_one_also_if_the_talk_goes_on(bench, chat):
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    session.says("One is done")
    bench.idle()
    session.ids.clear()  # it never does
    for text in ("Three", "Four"):
        bench.now += leads_file.NOT_HEARD * 0.6
        if text == "Four":
            break
        passed_on(bench, chat, session, text)
        session.says("Done")
        bench.idle()
    bench.leads._of(chat).wake()
    bench.until(lambda: len(bench.tool.opened) == 2 and not bench.store.waiting(chat), "the next one")
    assert bench.tool.last.got == ["Two"]


def test_what_was_heard_just_after_a_limit_ended_the_turn_waits_with_the_rest(bench, chat):
    """Codex says that it has something from another thread, so that can come after the end."""
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    session.ends(sessions.LIMIT, "Enough", 1600.0)
    session.hears()
    bench.until(lambda: not bench.leads._of(chat)._passed, "it having heard")
    assert [one["text"] for one in bench.store.waiting(chat)] == ["One", "Two"]


def test_a_limit_in_the_turn_about_what_came_in_between_loses_neither(bench, chat):
    session = at_work(bench, chat)
    passed_on(bench, chat, session, "Two")
    session._said("m", "Half of one")
    session.ends(sessions.LIMIT, "Enough", 1600.0)
    session._turn_begins()
    session.hears()
    session.ends(sessions.LIMIT, "Enough", 1600.0)
    bench.until(lambda: bench.store.waiting(chat) and bench.store.last_session(chat)["state"] == "ready", "it back")
    bench.now = 1601.0
    bench.leads._of(chat).wake()
    bench.until(lambda: len(session.got) == 3, "the rest")
    assert session.got[2] == f"[from ae] {lead_rules.GO_ON}\n\n[from the owner]\n\nTwo"


def test_an_answer_reaches_it_in_the_middle_of_a_turn_too(bench, chat):
    session = at_work(bench, chat)
    assert session.uses("ask_owner", question="Beans or peas?", means="For bed 1.", options=[{"label": "Beans"}, {"label": "Peas"}])[0]
    bench.answer(bench.question("question"), ["1"])
    bench.until(lambda: len(session.got) == 2, "the answer")
    assert "Beans or peas?”: Beans" in session.got[1] and bench.store.untold(chat)
    session.hears()
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")


@pytest.mark.parametrize("others, sent", [(["Two"], ["One", "Two"]), ([], ["One"])])
def test_one_taken_back_just_before_it_is_sent_is_not_sent(bench, chat, monkeypatch, others, sent):
    bench.say(chat, "One")
    bench.hears(chat, "One")
    bench.idle()
    really, back = lead_rules.next_step, []

    def next_step(now):
        step = really(now)
        if step == lead_rules.SEND and not back:
            back.append(bench.leads.take_back(bench.store.waiting(chat)[-1]["id"]))
        return step

    monkeypatch.setattr(lead_rules, "next_step", next_step)
    with bench.leads._of(chat)._lock:  # it doesn't begin with only one of them
        for text in [*others, "No"]:
            bench.store.say(chat, text, "")
    bench.leads.said(chat)
    bench.until(lambda: back and not bench.store.waiting(chat), "it being taken back")
    bench.restart()
    assert bench.tool.last.got == sent


def test_two_projects_have_a_lead_each(bench, chat):
    other = bench.project("Orchard")
    bench.say(chat, "Beans?")
    bench.say(other, "Apples?")
    bench.hears(chat, "Beans?")
    bench.hears(other, "Apples?")
    assert len(bench.tool.opened) == 2


def test_stopping_ends_the_turn_and_not_the_conversation(bench, chat):
    bench.tool.answer = lambda session, text: session._saying("m", "Half of")
    bench.say(chat, "Beans?")
    bench.until(lambda: any(one["by"] == "lead" for one in bench.entries(chat)), "half")
    bench.leads.stop(chat)
    bench.note(chat, "interrupted")
    assert ("lead", "Half of", "cut off") in bench.texts(chat) or ("lead", "Half of", "done") in bench.texts(chat)
    bench.tool.answer = lambda session, text: session.says("The rest")
    bench.say(chat, "Carry on")
    bench.hears(chat, "The rest")
    assert len(bench.tool.opened) == 1


def test_stopping_when_nothing_goes_on_does_nothing(bench, chat):
    bench.leads.stop(chat)
    assert bench.entries(chat) == []


# Stopping ae, and what's wrong


def test_after_a_restart_the_conversation_goes_on_and_nothing_is_lost(bench, chat):
    bench.tool.answer = lambda session, text: session._saying("m", "Half of")
    bench.say(chat, "Beans?")
    bench.until(lambda: any(one["by"] == "lead" for one in bench.entries(chat)), "half")
    bench.say(chat, "And peas?")
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    bench.restart()
    bench.hears(chat, "You said: And peas?")
    said = [one["text"] for one in bench.entries(chat) if one["kind"] == "message"]
    assert said == ["Beans?", "Half of", "And peas?", "You said: And peas?"] or said == [
        "Beans?", "And peas?", "Half of", "You said: And peas?"] or "Half of" in said
    assert (bench.tool.last.resumed, bench.tool.last.id) == (True, "tool-1")
    assert not [one for one in bench.entries(chat) if one["data"].get("how") == "fresh"]


def test_a_restart_with_nothing_to_say_starts_nobody(bench, chat):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    bench.idle()
    bench.restart()
    assert len(bench.tool.opened) == 1


def test_a_crash_is_told_and_the_next_message_resumes(bench, chat):
    bench.tool.answer = lambda session, text: session.crashes()
    bench.say(chat, "Beans?")
    bench.note(chat, "failed")
    bench.tool.answer = lambda session, text: session.says("Back")
    bench.say(chat, "There?")
    bench.hears(chat, "Back")
    assert bench.tool.last.resumed


def test_a_conversation_the_tool_lost_goes_to_a_fresh_lead(bench, chat):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    bench.idle()
    bench.tool.lost = True
    bench.tool.last.crashes()
    bench.say(chat, "Peas?")
    bench.hears(chat, "Peas?")
    assert not bench.tool.last.resumed
    assert "owner: Beans?" in bench.note(chat, "fresh")["data"]["told"]


@pytest.mark.parametrize("error, there, how", [
    (sessions.SignedOut("Sign in."), True, "signed out"),
    (AeError("Not installed."), False, "missing"),
    (AeError("Something else."), True, "can't start"),
    (RuntimeError("A bug"), True, "can't start"),
])
def test_what_is_wrong_is_told_and_the_message_waits(bench, chat, error, there, how, capfd):
    bench.tool.fails, bench.tool.there = [error], there
    bench.say(chat, "Beans?")
    bench.note(chat, how)
    assert [one["text"] for one in bench.store.waiting(chat)] == ["Beans?"]
    bench.tool.there = True
    bench.leads.again(chat)
    bench.hears(chat, "Beans?")
    assert bench.note(chat, how)["data"]["over"]


def test_it_does_not_keep_trying_by_itself(bench, chat):
    bench.tool.fails = [AeError("No")] * 5
    bench.say(chat, "Beans?")
    bench.note(chat, "can't start")
    time.sleep(0.15)
    assert len(bench.tool.fails) == 4


def test_a_usage_limit_holds_messages_until_it_is_over(bench, chat):
    bench.tool.answer = lambda session, text: session.ends(sessions.LIMIT, "Enough", 1600.0)
    bench.say(chat, "Beans?")
    note = bench.note(chat, "limit")
    assert note["data"]["until"] == 1600.0
    bench.until(lambda: bench.store.waiting(chat), "the message back")
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    bench.say(chat, "Peas?")
    time.sleep(0.1)
    assert len(bench.tool.last.got) == 1
    bench.now = 1601.0
    bench.leads._of(chat).wake()  # the clock here doesn't wake anyone
    bench.hears(chat, "You said: Beans?\n\nPeas?")
    bench.until(lambda: bench.note(chat, "limit")["data"].get("over"), "the end of it")


def test_a_message_that_was_answered_in_part_is_not_sent_twice(bench, chat):
    def answer(session, text):
        session._saying("m", "Half")
        session.ends(sessions.LIMIT, "Enough", 1600.0)

    bench.tool.answer = answer
    bench.say(chat, "Beans?")
    bench.note(chat, "limit")
    assert bench.store.waiting(chat) == []
    bench.tool.answer = lambda session, text: session.says(text)
    bench.now = 1601.0
    bench.leads._of(chat).wake()
    bench.hears(chat, "Carry on where you were cut off")  # by itself


def test_a_lead_gets_ready_when_the_owner_looks_and_not_for_long(bench, chat):
    bench.leads.opened(chat)
    bench.until(lambda: bench.tool.opened, "it")
    bench.idle()
    assert bench.tool.last.got == []
    bench.now += leads_file.UNUSED
    bench.leads._of(chat).wake()
    bench.until(lambda: bench.store.state()["sessions"][0]["state"] == "ended", "its end")
    bench.tool.lost = True  # Claude Code keeps no conversation in which nothing was said
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    assert not [one for one in bench.entries(chat) if one["data"].get("how") == "fresh"]


def test_looking_does_not_start_one_after_a_no_or_when_something_is_wrong(bench, chat, tmp_path):
    bench.tool.fails = [AeError("No")] * 3
    bench.say(chat, "Beans?")
    bench.note(chat, "can't start")
    bench.leads.opened(chat)
    other = bench.project("Shop", [tmp_path])
    bench.leads.opened(other)
    bench.answer(bench.question("trust"), ["no"])
    bench.leads.opened(other)
    time.sleep(0.1)
    assert len(bench.tool.fails) == 2 and bench.store.state()["decisions"] == []


def test_a_lead_that_does_nothing_for_long_is_ended_and_comes_back(bench, chat):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    bench.idle()
    bench.now += leads_file.IDLE
    bench.leads._of(chat).wake()
    bench.until(lambda: bench.store.state()["sessions"][0]["state"] == "ended", "its end")
    bench.say(chat, "Peas?")
    bench.hears(chat, "Peas?")
    assert bench.tool.last.resumed


# The folder


@pytest.fixture
def shop(tmp_path):
    folder = tmp_path / "shop"
    folder.mkdir()
    return folder


def test_a_folder_needs_a_yes_first(bench, shop):
    chat = bench.project("Shop", [shop])
    bench.say(chat, "Beans?")
    asked = bench.question("trust")
    assert asked["about"]["folders"] == [str(shop)] and bench.tool.opened == []
    bench.say(chat, "yes")  # which answers nothing
    assert len(bench.store.state()["decisions"]) == 1
    bench.answer(asked, ["yes"])
    bench.hears(chat, "Beans?\n\nyes")
    assert bench.tool.last.start.folder == shop
    bench.restart()
    bench.say(chat, "Peas?")
    bench.hears(chat, "Peas?")
    assert bench.store.state()["decisions"] == []


def test_a_no_to_the_folder_stands_until_the_owner_wants_to_be_asked_again(bench, shop):
    chat = bench.project("Shop", [shop])
    bench.say(chat, "Beans?")
    bench.answer(bench.question("trust"), ["no"])
    bench.say(chat, "Peas?")
    time.sleep(0.1)
    assert bench.store.state()["decisions"] == [] and bench.tool.opened == []
    bench.leads.again(chat)
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(chat, "Beans?\n\nPeas?")


def test_a_lead_is_held_from_the_projects_secret_files_in_each_of_its_folders_and_is_told_which(bench, shop, tmp_path):
    other = tmp_path / "papers"
    for folder, name in ((shop, ".env"), (other / "in", "server.pem")):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text("KEY=made-up", encoding="utf-8")
    chat = bench.project("Shop", [shop, other])
    bench.say(chat, "Beans?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(chat, "Beans?")
    start = bench.tool.last.start
    assert set(start.limits.secrets_in) == {shop.resolve(), other.resolve()}
    assert "\n- .env\n" in start.instructions and "\n- in/server.pem\n" in start.instructions
    assert "say so in plain words" in start.instructions and "made-up" not in start.instructions


def test_a_lead_of_a_project_without_any_is_told_nothing_of_it_and_is_held_all_the_same(bench, shop):
    chat = bench.project("Shop", [shop])
    bench.say(chat, "Beans?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(chat, "Beans?")
    assert bench.tool.last.start.limits.secrets_in == (shop.resolve(),)  # one can come later
    assert "secrets" not in bench.tool.last.start.instructions


def test_the_question_has_what_ae_says_about_a_shut_file(bench, chat):
    bench.tool.answer = lambda session, text: session.asks("grep -r KEY .", note="This could show what's in “.env”.")
    bench.say(chat, "Look")
    assert bench.question("permission")["about"]["note"] == "This could show what's in “.env”."


def test_a_folder_that_has_gone(bench, shop):
    chat = bench.project("Shop", [shop])
    shop.rmdir()
    bench.say(chat, "Beans?")
    assert str(shop) in bench.note(chat, "no folder")["text"]
    shop.mkdir()
    bench.leads.again(chat)
    bench.question("trust")


def test_a_project_without_a_folder_works_in_one_that_ae_keeps(bench, chat, home):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    folder = bench.tool.last.start.folder
    assert folder.is_dir() and home in folder.parents and list(folder.iterdir()) == []
    # Nowhere else can it write, and there only after a yes.
    limits = bench.tool.last.start.limits
    assert (limits.edits, limits.writes_in) == (False, folder)


# Permissions


@pytest.fixture
def asking(bench, chat):
    bench.tool.answer = lambda session, text: session.asks(text)
    return chat


def test_a_permission_waits_for_the_owner(bench, asking):
    bench.say(asking, "rm beans")
    one = bench.question("permission")
    assert one["question"] == "rm beans" and bench.tool.last.answered == []
    bench.answer(one, ["no"], "Keep them")
    assert bench.tool.last.answered == [("rm beans", False, "Keep them")]
    bench.tool.last.says("Fine")
    bench.hears(asking, "Fine")
    assert bench.store.untold(asking) == []
    assert len(bench.tool.last.got) == 1  # it isn't told once more


def test_a_yes_for_good_covers_the_same_command_in_this_project_only(bench, asking):
    bench.say(asking, "npm test")
    bench.answer(bench.question("permission"), ["always"])
    bench.tool.last.asks("npm test -- beds")
    bench.until(lambda: len(bench.tool.last.answered) == 2, "the second yes")
    assert bench.tool.last.answered == [("npm test", True, ""), ("npm test -- beds", True, "")]
    assert len(bench.store.decisions(bench.store.project_of(asking)["id"])) == 1
    bench.tool.last.asks("npm test && rm -rf beds")
    assert bench.question("permission")["question"] == "npm test && rm -rf beds"
    other = bench.project("Orchard")
    bench.say(other, "npm test")
    bench.until(lambda: len(bench.store.state()["decisions"]) == 2, "a question there too")


def test_a_plain_yes_covers_one_time(bench, asking):
    bench.say(asking, "npm test")
    bench.answer(bench.question("permission"), ["yes"])
    bench.tool.last.asks("npm test")
    assert bench.question("permission")["question"] == "npm test"


# A question of its helper, which goes on in the background


@pytest.fixture
def helped(bench, chat):
    def answer(session, text):
        if text == "Check the beds":
            session.over = session.helper("Beds and paths")
            session.asks("npm test", helper="Beds and paths")
        session.says(f"You said: {text}")

    bench.tool.answer = answer
    bench.say(chat, "Check the beds")
    bench.hears(chat, "Check the beds")
    bench.idle()
    return chat


def answers_its_helper(bench):
    one = bench.question("permission")
    assert (one["state"], one["question"], one["about"]["helper"]) == ("open", "npm test", "Beds and paths")
    session = bench.tool.last
    bench.answer(one, ["yes"])
    assert session.answered == [("npm test", True, "")] and len(bench.tool.opened) == 1


def helps(bench, chat):
    return [one["state"] for one in bench.entries(chat) if one["data"].get("what") == "helper"]


def test_the_owner_sees_a_helper_that_goes_on_after_the_turn_and_can_stop_it(bench, helped):
    assert helps(bench, helped) == ["going"]
    bench.leads.stop(helped)
    bench.until(lambda: helps(bench, helped) == ["failed"], "its end")


def test_a_helper_that_was_at_work_when_ae_ended_is_not_shown_as_if_it_were(bench, helped):
    bench.restart()
    assert "going" not in helps(bench, helped)


def test_a_helpers_question_can_be_answered_after_the_turn(bench, helped):
    answers_its_helper(bench)
    bench.until(lambda: bench.store.untold(helped) == [], "the note that it has it")  # so it isn't told once more


def test_a_helpers_question_stays_open_while_the_owner_talks_on(bench, helped):
    bench.say(helped, "And the paths?")
    bench.hears(helped, "And the paths?")
    bench.idle()
    answers_its_helper(bench)


def test_a_lead_is_not_ended_for_being_idle_while_a_helper_is_at_work(bench, helped):
    session = bench.tool.last
    bench.now += leads_file.IDLE * 5
    bench.steps(helped)
    answers_its_helper(bench)
    bench.steps(helped)  # it goes on with what it was allowed
    assert not session._over.is_set()
    session.over()
    bench.until(lambda: helps(bench, helped) == ["done"], "the helper's end")
    bench.now += leads_file.IDLE
    bench.leads._of(helped).wake()
    bench.until(session._over.is_set, "its end")


def test_the_leads_own_question_goes_with_its_turn(bench, asking):
    bench.say(asking, "npm test")
    one = bench.question("permission")
    bench.tool.last.ends(sessions.INTERRUPTED)
    bench.until(lambda: bench.store.decision(one["id"])["state"] == "withdrawn", "its end")


def test_a_helpers_question_goes_when_its_session_does(bench, helped):
    one = bench.question("permission")
    bench.tool.last.crashes()
    bench.until(lambda: bench.store.decision(one["id"])["state"] == "withdrawn", "its end")


@pytest.mark.parametrize("reports", [True, False])
def test_a_folder_opened_on_a_helpers_question_ends_neither_the_helper_nor_its_report(bench, shop, reports):
    private = shop.parent / "private"
    private.mkdir()
    (private / "costs.md").write_text("30", encoding="utf-8")

    def answer(session, text):
        if text == "Costs?":
            session.over = session.helper("The costs")
            session.asks("cat ../private/costs.md", helper="The costs")
        session.says(f"You said: {text}")

    bench.tool.answer = answer
    chat = bench.project("Shop", [shop])
    bench.say(chat, "Costs?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(chat, "Costs?")
    bench.idle()
    session = bench.tool.last
    bench.answer(bench.question("permission"), ["opens"])
    bench.steps(chat)
    bench.say(chat, "Go on")
    bench.hears(chat, "Go on")
    bench.idle()
    assert [yes for _, yes, _ in session.answered] == [True] and len(bench.tool.opened) == 1
    session.over()
    bench.until(lambda: helps(bench, chat) == ["done"], "the helper's end")
    bench.steps(chat)  # the lead's own turn about it only begins a moment later
    assert not session._over.is_set()
    if reports:
        session._turn_begins()
        session.says("It costs 30")
        bench.hears(chat, "It costs 30")
    else:  # such as after a stop
        bench.now += leads_file.REPORTS
        bench.leads._of(chat).wake()
    bench.until(session._over.is_set, "its end")  # and the next one is started with that folder's rules, and told of it
    bench.say(chat, "And now?")
    bench.hears(chat, "And now?")
    assert len(bench.tool.opened) == 2 and "opened these folders" in bench.tool.last.got[-1]


def test_a_helper_counts_as_at_work_until_the_lead_has_heard_its_end_and_may_tell_of_it(bench, helped, monkeypatch):
    its, record, just_recorded = bench.leads._of(helped), bench.store.record, []

    def would_end_it():
        return its._other_folders(["another one"])

    def recorded(row, told):
        record(row, told)
        just_recorded.append(would_end_it())

    monkeypatch.setattr(bench.store, "record", recorded)
    with its._lock:  # so the lead can't hear it yet
        bench.tool.last.over()
        assert not bench.tool.last.has_helpers() and not would_end_it()
    bench.until(lambda: just_recorded, "the helper's end")
    assert just_recorded == [False]
    bench.now += leads_file.REPORTS
    assert would_end_it()


def test_a_question_about_a_command_says_what_it_does_and_where_outside(bench, shop):
    bench.tool.answer = lambda session, text: session.asks(text, detail="Read a file")
    private = shop.parent / "private"
    private.mkdir()
    (private / "costs.md").write_text("30", encoding="utf-8")
    (shop / "link").symlink_to(private)
    chat = bench.project("Shop", [shop])
    bench.say(chat, "cat link/costs.md")
    bench.answer(bench.question("trust"), ["yes"])
    one = bench.question("permission")
    assert one["question"] == "cat link/costs.md" and one["about"]["detail"] == "Read a file"
    assert one["about"]["plainly"] == {
        "does": [[{"words": "Shows what's in"}, {"name": "link/costs.md"}]], "outside": [str(private.resolve())], "more": False, "looks": True}
    assert "always" not in one["about"] and [option["id"] for option in one["options"]] == ["yes", "opens", "no"]

    session = bench.tool.last
    for what, given, where, outside in (
        (sessions.READ, "../private/costs.md", "", [str(private.resolve())]), (sessions.READ, "till.py", "", []),
        (sessions.SEARCH, "costs", str(private), [str(private.resolve())]), (sessions.SEARCH, "costs", "", []),
        (sessions.RUN, "rm costs.md", str(private), []), (sessions.RUN, "cat ../shop/till.py", str(private), []),
    ):
        bench.answer(bench.question("permission"), ["yes"])
        session.asks(given, what, where=where)
        assert bench.question("permission")["about"]["plainly"]["outside"] == outside
    assert len(session.answered) == 6  # each was asked about
    bench.answer(bench.question("permission"), ["yes"])
    session.asks("ls", note="This is typed into a program.", usual=False)  # which can take it for anything
    typed = bench.question("permission")["about"]
    assert "plainly" not in typed and typed["note"] == "This is typed into a program."


def test_a_question_comes_also_if_ae_has_no_words_for_it(bench, asking, monkeypatch, capfd):
    def fails(*given):
        raise ValueError("Not this one")

    monkeypatch.setattr(leads_file.plainly, "command", fails)
    bench.say(asking, "ls ..")
    one = bench.question("permission")
    assert one["question"] == "ls .." and "plainly" not in one["about"]
    assert "Not this one" in capfd.readouterr().err


def test_a_lead_has_the_projects_notes_as_they_are_each_time_it_is_opened(bench, known):
    chat, asked = known
    notes = project_notes_path("shop")
    notes.write_text("The till comes first.", encoding="utf-8")
    bench.answer(asked, ["yes"])
    bench.hears(chat, "Beans?")
    assert "The till comes first." in bench.tool.last.start.instructions
    notes.write_text("The door comes first.", encoding="utf-8")
    bench.restart()
    bench.say(chat, "And now?")
    bench.hears(chat, "And now?")
    assert bench.tool.last.resumed
    told = bench.tool.last.start.instructions
    assert "The door comes first." in told and "The till" not in told


# What the lead asks and writes down


def test_an_answer_goes_to_the_lead_when_it_is_ready(bench, chat):
    bench.tool.answer = lambda session, text: None
    bench.say(chat, "What first?")
    bench.until(lambda: bench.tool.opened and bench.tool.last.got, "it")
    worked, said = bench.tool.last.uses(
        "ask_owner", question="Beans or peas?", means="It's what goes in bed 1.", options=[{"label": "Beans"}, {"label": "Peas"}])
    assert worked and "End your turn" in said
    one = bench.question("question")
    assert one["about"] == {"means": "It's what goes in bed 1."} and one["pick"] == []  # nobody to recommend one
    bench.answer(one, ["2"], "for soup")
    bench.until(lambda: len(bench.tool.last.got) == 2, "the answer")  # while it's working
    assert bench.store.untold(chat)
    bench.tool.last.hears()
    bench.tool.last.says("I asked.")
    assert bench.tool.last.got[1] == (
        f"[from ae] The owner answered your question {one['id'][:8]}, “Beans or peas?”: Peas: for soup")
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
    assert [one["text"] for one in bench.entries(chat) if one["by"] == "owner"] == ["What first?"]


def test_an_answer_reaches_the_lead_also_after_a_restart(bench, chat):
    one = bench.store.ask(chat, "Beans?")
    bench.store.answer(one["id"], None, "Yes, beans")
    bench.restart()
    bench.until(lambda: bench.tool.opened and bench.tool.last.got, "it")
    assert "“Beans?”: Yes, beans" in bench.tool.last.got[0]


@pytest.fixture
def lead(bench, chat):
    """One that's there, after the owner said something."""
    bench.say(chat, "Yes, beans in the first bed")
    bench.hears(chat, "beans")
    bench.idle()
    return bench.tool.last


@pytest.mark.parametrize("name, given", [
    ("ask_owner", {"question": " "}), ("ask_owner", {"question": "x?", "options": [{}]}),
    ("ask_owner", {"question": "x?", "options": [{"label": "a"}]}),
    ("ask_owner", {"question": "x?", "means": "z", "options": [{"label": "a"}], "replaces": "12345678", "replaces_why": "y"}),
    ("write_down", {"what": "Peas", "quote": "peas in the first bed"}), ("write_down", {"what": "", "quote": "beans"}),
    ("look_up", {"decision": "1"}), ("tickets", {"ticket": "99"}), ("propose_tickets", {"name": "x", "changes": []}),
    ("propose_tickets", {"name": " ", "changes": [{"kind": "add", "title": "x", "why": "y"}]}),
])
def test_what_a_lead_gets_wrong_changes_nothing(bench, chat, lead, name, given):
    before = bench.store.state()["rev"]
    worked, said = lead.uses(name, **given)
    assert not worked and said
    assert bench.store.state()["rev"] == before


def test_a_lead_can_look_up_what_was_said_and_decided(bench, chat, lead):
    assert lead.uses("write_down", what="Beans go in bed 1", quote="beans in the first bed")[0]
    one = bench.store.ask(chat, "Which soup?", options=[{"id": "a", "label": "Pea", "detail": "Green"}])
    found = lead.uses("look_up", words="beans")[1]
    assert "Beans go in bed 1" in found and "owner: Yes, beans in the first bed" in found and "soup" not in found
    assert "Not answered yet" in lead.uses("look_up", words="soup")[1]
    assert "Choice: Pea. Green" in lead.uses("look_up", decision=one["id"][:8])[1]
    assert lead.uses("look_up", words="corn")[1].count("Nothing on record") == 2
    assert "Beans go in bed 1" in lead.uses("look_up")[1] and "Which soup?" in lead.uses("look_up")[1]


# A fresh lead


def test_a_fresh_lead_has_the_records_and_not_the_conversation(bench, chat, lead):
    one = bench.store.ask(chat, "Which bed?", options=[{"id": "1", "label": "One"}, {"id": "2", "label": "Two"}])
    bench.answer(one, ["2"])
    bench.hears(chat, "Which bed?")  # it was told, and answers
    bench.idle()
    bench.leads.fresh(chat)
    note = bench.note(chat, "fresh")
    assert "Which bed? The owner chose: Two" in note["data"]["told"]
    bench.until(lambda: len(bench.tool.opened) == 2, "the new one")
    assert not bench.tool.last.resumed and bench.tool.last.id != lead.id
    assert note["data"]["told"] in bench.tool.last.start.instructions
    assert lead._over.is_set()
    bench.say(chat, "Hello?")
    bench.hears(chat, "Hello?")
    assert bench.tool.last.got == ["Hello?"]


def test_a_fresh_lead_does_not_cut_off_one_that_works(bench, chat):
    bench.tool.answer = lambda session, text: None
    bench.say(chat, "Beans?")
    bench.until(lambda: bench.tool.opened and bench.tool.last.got, "it")
    with pytest.raises(AeError, match="working"):
        bench.leads.fresh(chat)


# One lead at a time


@pytest.fixture
def known(bench, home, monkeypatch):
    """A project that ae has settings for, whose folder the owner trusts."""
    (home / "Projects" / "shop").mkdir(parents=True)
    save_settings(Settings(projects_folder=str(home / "Projects")))
    save_project("shop", ProjectSettings())
    bench.store.know(["shop"])
    chat = bench.store.state()["conversations"][-1]["id"]
    bench.chats["shop"] = chat
    bench.say(chat, "Beans?")
    asked = bench.question("trust")
    return chat, asked


def test_its_lead_is_here_or_in_a_terminal_never_in_both(bench, known, monkeypatch):
    chat, asked = known

    class Open:
        status = "working"

    monkeypatch.setattr(agents, "lead_of", lambda project: Open)
    bench.answer(asked, ["yes"])
    assert "terminal" in bench.note(chat, "elsewhere")["text"]
    assert bench.tool.opened == []
    monkeypatch.setattr(agents, "lead_of", lambda project: None)
    bench.leads.again(chat)
    bench.hears(chat, "Beans?")
    with agents.only_lead("shop", 0) as free:
        assert not free
    bench.idle()
    bench.now += leads_file.IDLE
    bench.leads._of(chat).wake()

    def let_go():
        with agents.only_lead("shop", 0) as free:
            return free

    bench.until(let_go, "its place")


# Changes to tickets


@pytest.fixture
def tracker(bench, chat):
    tracker = tickets_of(bench.store.project_of(chat))
    for title in ("Water", "Weed", "Sow"):
        tracker.new(tickets.Draft(title, text=f"{title} it"))
    return tracker


CHANGES = [
    {"kind": "edit", "ticket": "1", "priority": "high", "why": "It's dry"},
    {"kind": "drop", "ticket": "2", "why": "No weeds"},
    {"kind": "add", "title": "Harvest", "why": "It's ripe"},
]


def propose(bench, lead, changes=CHANGES, name="Tidy up"):
    worked, said = lead.uses("propose_tickets", name=name, changes=changes)
    assert worked, said
    return bench.question("tickets")


def made(bench, one):
    return bench.until(lambda: (now := bench.store.decision(one["id"]))["told"] and now, "all of it")


def test_nothing_changes_before_the_owner_approved(bench, chat, lead, tracker):
    before = [tracker.show(str(number)) for number in (1, 2, 3)]
    one = propose(bench, lead)
    bench.say(chat, "yes, do it all")
    bench.hears(chat, "yes, do it all")
    assert [tracker.show(str(number)) for number in (1, 2, 3)] == before
    assert len(tracker.open_tickets()) == 3
    assert one["pick"] == ["1", "2", "3"]  # all ticked at first


def test_exactly_what_was_ticked_is_made(bench, chat, lead, tracker):
    one = propose(bench, lead)
    bench.answer(one, ["1", "3"])
    outcome = made(bench, one)["outcome"]
    assert {id: how["state"] for id, how in outcome.items()} == {"1": "made", "3": "made"}
    assert outcome["3"]["made"] == ["4"]
    assert tracker.show("1").priority == "high"
    assert (tracker.show("2").status, tracker.show("2").comments) == ("idea", [])
    assert [one.title for one in tracker.open_tickets()] == ["Water", "Weed", "Sow", "Harvest"]
    assert "Close 2 as dropped, Weed: not approved" in lead.got[-1]


def test_none_of_them_changes_nothing(bench, chat, lead, tracker):
    one = propose(bench, lead)
    bench.answer(one, [], "Not now")
    assert made(bench, one)["outcome"] == {}
    assert len(tracker.open_tickets()) == 3 and "Not now" in lead.got[-1]


def test_a_newer_set_takes_the_place_of_an_open_one(bench, lead, tracker):
    first = propose(bench, lead)
    second = propose(bench, lead, CHANGES[:1], "Less")
    assert bench.store.decision(first["id"])["state"] == "withdrawn"
    assert second["about"]["name"] == "Less"
    with pytest.raises(AeError):
        bench.store.answer(first["id"], ["1"])


def test_one_that_fails_says_why_and_can_be_tried_again(bench, lead, tracker, monkeypatch):
    really, fails = type(tracker).drop, [AeError("No network.")]

    def drop(self, *given):
        if fails:
            raise fails.pop()
        really(self, *given)

    monkeypatch.setattr(type(tracker), "drop", drop)
    one = propose(bench, lead)
    bench.answer(one, ["1", "2", "3"])
    outcome = made(bench, one)["outcome"]
    assert (outcome["2"]["state"], outcome["2"]["why"]) == ("failed", "No network.")
    assert outcome["1"]["state"] == outcome["3"]["state"] == "made"
    bench.leads.retry(one["id"], "2")
    bench.until(lambda: bench.store.decision(one["id"])["outcome"]["2"]["state"] == "made", "the second try")
    closed = tracker.show("2")
    assert closed.status == "dropped"
    assert [comment.text for comment in closed.comments] == ["Dropped: No weeds"]  # once
    assert len(tracker.open_tickets()) == 3
    with pytest.raises(AeError):
        bench.leads.retry(one["id"], "2")


def test_a_ticket_that_changed_meanwhile_is_left_alone(bench, lead, tracker):
    one = propose(bench, lead)
    tracker.edit("1", tickets.Changes(priority="low"))
    bench.answer(one, ["1", "2"])
    outcome = made(bench, one)["outcome"]
    assert outcome["1"]["state"] == "failed" and "has changed" in outcome["1"]["why"]
    assert tracker.show("1").priority == "low" and outcome["2"]["state"] == "made"


@pytest.mark.parametrize("taken", [False, True])
def test_killed_while_it_makes_them_each_is_made_once(bench, chat, lead, tracker, taken):
    """`taken`: whether it got as far as making the ticket, but not as far as noting that."""
    one = propose(bench, lead)
    bench.store.answer(one["id"], ["2", "3"])
    bench.store.outcome(one["id"], "3", {"state": backlog.GOING, "step": 0, "made": [], "why": ""})
    if taken:
        tracker.new(tickets.Draft("Harvest"))
    bench.restart()
    outcome = made(bench, one)["outcome"]
    assert {how["state"] for how in outcome.values()} == {"made"} and outcome["3"]["made"] == ["4"]
    assert [one.title for one in tracker.open_tickets()] == ["Water", "Sow", "Harvest"]


def test_it_ends_with_no_thread_left(bench, chat, lead):
    bench.leads.close()
    assert lead._over.is_set()
    assert not [one for one in threading.enumerate() if "_work" in str(getattr(one, "_target", ""))]
    with pytest.raises(AeError):
        bench.leads.said(chat)


# What goes wrong at a bad moment.


def ends_just_before(session):
    """It crashes as the next message goes in, when ae can't have heard of it yet."""
    really = session.send

    def send(text, id=""):
        session.crashes()
        return really(text, id)

    session.send = send


def got(bench):
    return [text for one in bench.tool.opened for text in one.got]


def cant_start(bench, chat):
    return [one["text"] for one in bench.entries(chat) if one["data"].get("how") == "can't start"]


@pytest.mark.parametrize("lost", [False, True])
def test_a_message_sent_just_as_the_session_ends_goes_to_the_next_by_itself(bench, chat, lost):
    bench.say(chat, "Beans?")
    bench.hears(chat, "Beans?")
    bench.idle()
    bench.tool.lost = lost
    for text in ["Peas?", "Corn?"]:  # each time, and not only the first
        ends_just_before(bench.tool.last)
        bench.say(chat, text)
        bench.hears(chat, f"You said: {text}")
        bench.idle()
        assert bench.tool.last.resumed is not lost
    assert got(bench) == ["Beans?", "Peas?", "Corn?"]
    assert bench.store.waiting(chat) == [] and cant_start(bench, chat) == []


def test_an_answer_told_just_as_the_session_ends_goes_to_the_next_by_itself(bench, chat):
    bench.say(chat, "Hi")
    bench.hears(chat, "Hi")
    bench.idle()
    ends_just_before(bench.tool.last)
    bench.answer(bench.store.ask(chat, "Beans?"), None, "Yes, beans")
    bench.hears(chat, "“Beans?”: Yes, beans")
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
    bench.idle()
    assert len(got(bench)) == 2 and cant_start(bench, chat) == []


@pytest.mark.parametrize("closed", [False, True])
def test_an_answer_that_its_session_did_not_get_is_told_to_the_next_once(bench, chat, monkeypatch, closed):
    """Its program has only just gone, or it had dropped the question already."""
    bench.tool.answer = lambda session, text: session.asks(text) if text == "npm test" else session.ends()
    bench.say(chat, "npm test")
    one, session = bench.question("permission"), bench.tool.last

    def answer(asked, answer):
        threading.Timer(0.05, session.crashes).start()
        raise sessions.Closed("Dropped") if closed else sessions.program.NotTaken("Gone")

    session._answer = answer
    bench.answer(one, ["yes"])
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
    for _ in range(3):  # it isn't started over and over for it
        bench.now += leads_file.IDLE + 1
        bench.leads.said(chat)
        time.sleep(0.05)
    assert len(bench.tool.opened) == 2
    assert [one["id"][:8] in text for text in bench.tool.last.got] == [True]
    assert cant_start(bench, chat) == []


def test_an_answer_that_its_session_still_waits_for_is_not_told_as_news(bench, chat):
    bench.tool.answer = lambda session, text: session.ends()
    bench.say(chat, "Hi")
    bench.until(lambda: bench.tool.opened and got(bench) == ["Hi"], "Hi")
    bench.idle()
    bench.tool.last.asks("npm test")  # not in a turn, as then nothing is sent anyway
    one = bench.question("permission")
    answered = bench.store.answer(one["id"], ["yes"], "")
    bench.leads.said(chat)  # it looks for what there is to tell
    time.sleep(0.15)
    assert got(bench) == ["Hi"] and bench.tool.last.answered == []
    bench.leads.answered(answered)
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
    time.sleep(0.15)
    assert got(bench) == ["Hi"] and bench.tool.last.answered == [("npm test", True, "")]


def test_an_answer_that_its_session_gets_just_as_ae_looks_for_news_is_told_once(bench, chat, monkeypatch):
    bench.tool.answer = lambda session, text: session.asks("npm test")
    bench.say(chat, "Hi")
    one = bench.question("permission")
    answered, really, answering = bench.store.answer(one["id"], ["yes"], ""), bench.store.untold, []

    def gets_it_and_ends():
        bench.leads.answered(answered)
        bench.tool.last.ends()

    def untold(conversation):
        found = really(conversation)
        if not answering:
            answering.append(threading.Thread(target=gets_it_and_ends))
            answering[0].start()
            answering[0].join(0.3)
            time.sleep(0.1)  # for the lead to hear of both, if it can
        return found

    monkeypatch.setattr(bench.store, "untold", untold)
    bench.leads.said(chat)
    bench.until(lambda: answering and not really(chat), "the mark that it has it")
    patience.ends(answering[0])
    bench.idle()
    time.sleep(0.15)
    assert got(bench) == ["Hi"]


def test_an_answer_that_could_not_be_noted_is_told_to_the_next(bench, chat, monkeypatch, capfd):
    """ae doesn't hear that session any more, so also not that its question is settled."""
    bench.tool.answer = lambda session, text: session.asks("npm test")
    bench.say(chat, "Hi")
    one, really, fails = bench.question("permission"), bench.store.record, [AeError("The disk is full.")]

    def record(session, event):
        if event["kind"] == "settled" and fails:
            raise fails.pop()
        return really(session, event)

    monkeypatch.setattr(bench.store, "record", record)
    bench.tool.answer = lambda session, text: session.ends()
    bench.answer(one, ["yes"])
    bench.note(chat, "can't start")
    bench.leads.again(chat)
    bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
    assert len(got(bench)) == 2 and one["id"][:8] in got(bench)[1]
    assert "The disk is full." in capfd.readouterr().err


def test_what_a_limit_cut_off_goes_on_also_if_the_session_ends_just_then(bench, chat):
    bench.tool.answer = limit(bench, "Half an ans")
    bench.say(chat, "Tell me")
    bench.note(chat, "limit")
    bench.idle()
    ends_just_before(bench.tool.last)
    bench.tool.answer = lambda session, text: session.says("The rest")
    later(bench, chat)
    bench.hears(chat, "The rest")
    bench.idle()
    assert got(bench) == ["Tell me", f"[from ae] {lead_rules.GO_ON}"] and cant_start(bench, chat) == []


def test_messages_wait_for_the_end_of_a_session_that_takes_nothing_any_more(bench, chat):
    bench.say(chat, "Hi")
    bench.hears(chat, "Hi")
    bench.idle()
    session, really, tried = bench.tool.last, bench.tool.last.send, []

    def send(text, id=""):
        tried.append(text)
        return really(text, id)

    session.send, session._stopping = send, True  # it's over, and its end is still to be told
    for text in ["One", "Two"]:
        bench.say(chat, text)
        bench.until(lambda: tried and text in tried[-1], text)
    assert len(bench.tool.opened) == 1
    session.crashes()
    bench.hears(chat, "You said: One\n\nTwo")
    assert got(bench) == ["Hi", "One\n\nTwo"] and cant_start(bench, chat) == []


def test_it_does_not_open_one_after_another_if_each_is_over_at_once(bench, chat, monkeypatch):
    really, broken = SimulatedSession.send, [True]

    def send(session, text, id=""):
        if broken:
            session.crashes()
        return really(session, text, id)

    monkeypatch.setattr(SimulatedSession, "send", send)
    bench.say(chat, "Beans?")
    bench.note(chat, "can't start")
    time.sleep(0.15)
    assert len(bench.tool.opened) == 2
    assert [one["text"] for one in bench.store.waiting(chat)] == ["Beans?"]
    broken.clear()
    bench.leads.again(chat)
    bench.hears(chat, "You said: Beans?")
    assert got(bench) == ["Beans?"]


def limit(bench, *words):
    def answer(session, text):
        for one in words:
            session._saying("m-1", one)
        session.ends(sessions.LIMIT, "", bench.now + 100)

    return answer


def later(bench, chat):
    bench.now += 200
    bench.leads._of(chat).wake()


def test_an_answer_that_met_the_limit_is_told_again(bench, chat):
    bench.say(chat, "Hi")
    bench.hears(chat, "Hi")
    bench.idle()
    assert bench.tool.last.uses("ask_owner", question="Beans or peas?", means="For bed 1.", options=[
        {"label": "Beans"}, {"label": "Peas"}])[0]
    bench.tool.answer = limit(bench)
    bench.answer(bench.question("question"), ["1"])
    bench.note(chat, "limit")
    bench.until(lambda: bench.store.untold(chat), "the answer back")
    assert not bench.note(chat, "limit")["data"]["cut"]  # the lead had said all it wanted to
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    later(bench, chat)
    bench.hears(chat, "Beans or peas?")
    bench.idle()
    assert bench.store.untold(chat) == []


@pytest.mark.parametrize("meanwhile", ["limit", "restart"])
def test_what_a_limit_cut_off_goes_on_by_itself_whatever_comes_between(bench, chat, meanwhile):
    bench.tool.answer = limit(bench, "Half an ans")
    bench.say(chat, "Tell me")
    bench.note(chat, "limit")
    if meanwhile == "restart":
        bench.restart()
        assert len(bench.tool.opened) == 1  # not before the limit is over
    else:
        bench.tool.answer = limit(bench)
        later(bench, chat)
        bench.until(lambda: len(bench.tool.last.got) == 2 and bench.idle() is None, "the second limit")
    bench.tool.answer = lambda session, text: session.says("The rest")
    later(bench, chat)
    bench.hears(chat, "The rest")
    assert bench.tool.last.got[-1] == f"[from ae] {lead_rules.GO_ON}"


@pytest.mark.parametrize("how", ["fresh", "lost"])
def test_a_new_lead_does_not_go_on_with_what_another_was_saying(bench, chat, how):
    bench.tool.answer = limit(bench, "Half an ans")
    bench.say(chat, "Tell me")
    bench.note(chat, "limit")
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    if how == "fresh":
        bench.leads.fresh(chat)
    else:
        bench.leads._of(chat)._end_session()
        bench.tool.lost = True
        later(bench, chat)
    bench.note(chat, "fresh")
    bench.say(chat, "Hello")
    bench.now += 200
    bench.leads._of(chat).wake()
    bench.hears(chat, "Hello")
    assert bench.tool.last.got == ["Hello"]


def test_what_was_cut_off_goes_on_after_signing_in_too(bench, chat):
    bench.tool.answer = limit(bench, "Half an ans")
    bench.say(chat, "Tell me")
    bench.note(chat, "limit")
    bench.tool.answer = lambda session, text: session.ends(sessions.SIGNED_OUT)
    later(bench, chat)
    bench.note(chat, "signed out")
    bench.tool.answer = lambda session, text: session.says("The rest")
    bench.leads.again(chat)
    bench.hears(chat, "The rest")


def test_a_lead_never_has_the_owners_own_names_for_a_commit(bench, git, repo):
    git("config", "alias.ci", "commit -v", cwd=repo)
    chat = bench.project("Shop", [repo])
    bench.leads.opened(chat)
    bench.answer(bench.question("trust"), ["yes"])
    bench.until(lambda: bench.tool.opened, "the lead")
    assert "git ci *" in bench.tool.last.start.limits.never


def test_a_standing_yes_to_what_was_just_stopped_harms_nothing(bench, asking):
    chat = asking
    bench.say(chat, "npm test")
    bench.answer(bench.question("permission"), ["always"])
    bench.until(lambda: bench.tool.last.answered, "the yes")
    session = bench.tool.last
    session.says("Done")
    bench.idle()
    with bench.leads._of(chat)._lock:  # it hears all of this only afterwards
        session._turn_begins()
        session.asks("npm test")
        session._drop(f"{session.id}-q{session.number}")
        session.ends(sessions.INTERRUPTED)
    bench.tool.answer = lambda session, text: session.says(f"You said: {text}")
    bench.say(chat, "Still there?")
    bench.hears(chat, "Still there?")


def test_a_yes_for_tests_by_a_python_in_the_project_counts_while_it_is_the_same_one(bench, shop, tmp_path):
    home, environment = tmp_path / "Python312", shop / ".venv"
    home.mkdir()
    (environment / "Scripts").mkdir(parents=True)
    (environment / "Scripts" / "python.exe").write_text("made up")
    (environment / "pyvenv.cfg").write_text(f"home = {home}\n", encoding="utf-8")
    command = ".venv/Scripts/python.exe -m pytest"
    bench.tool.answer = lambda session, text: session.asks(text)
    chat = bench.project("Shop", [shop])
    bench.say(chat, f"{command} tests")
    bench.answer(bench.question("trust"), ["yes"])
    asked = bench.question("permission")
    assert asked["about"]["always"] == f"{command} (made from {home})" and "whoever works in it" in asked["about"]["note"]
    bench.answer(asked, ["always"])
    bench.until(lambda: bench.tool.last.answered, "the yes")
    session = bench.tool.last
    session._ask(sessions.Asks("again", sessions.PERMISSION, sessions.RUN, command))
    bench.until(lambda: len(session.answered) == 2, "the next one")
    shop.rename(tmp_path / "away")  # so nobody can tell any more
    session._ask(sessions.Asks("gone", sessions.PERMISSION, sessions.RUN, command))
    (one,) = bench.until(lambda: [one for one in bench.store.state()["decisions"] if one["state"] == "open"], "a question")
    assert "always" not in one["about"] and len(session.answered) == 2


def test_a_yes_for_good_is_not_one_for_another_folder(bench, asking):
    bench.say(asking, "npm test")
    bench.answer(bench.question("permission"), ["always"])
    bench.until(lambda: bench.tool.last.answered, "the yes")
    session = bench.tool.last
    session._ask(sessions.Asks("elsewhere", sessions.PERMISSION, sessions.RUN, "npm test", usual=False))
    asked = bench.until(lambda: [one for one in bench.store.state()["decisions"] if one["state"] == "open"], "it")
    assert "always" not in [one["id"] for one in asked[0]["options"]]


def test_what_cannot_be_saved_is_told_and_the_next_message_goes_on(bench, chat, monkeypatch, capfd):
    bench.say(chat, "Hi")
    bench.hears(chat, "Hi")
    bench.idle()
    really, fails = bench.store.record, [AeError("The disk is full.")]

    def record(session, event):
        if event["kind"] == "saying" and fails:
            raise fails.pop()
        return really(session, event)

    monkeypatch.setattr(bench.store, "record", record)
    bench.say(chat, "One")
    assert "The disk is full." in bench.note(chat, "can't start")["text"]
    bench.say(chat, "Two")
    bench.hears(chat, "Two")
    assert "The disk is full." in capfd.readouterr().err


def test_when_ae_stops_it_does_not_say_that_the_owner_did(bench, chat):
    bench.tool.answer = lambda session, text: session._saying("m", "Half of")
    bench.say(chat, "Beans?")
    bench.until(lambda: any(one["by"] == "lead" for one in bench.entries(chat)), "half")
    bench.restart()
    assert [one["data"]["how"] for one in bench.entries(chat) if one["kind"] == "note"] == ["ae stopped"]


def test_a_repo_that_the_terminal_knows_is_the_same_project_there(bench, repo):
    assert in_terminal([str(repo)]) == repo.name
    made = bench.store.make_project("Shop", [str(repo)], settings=in_terminal([str(repo)]))
    project = made["project"]
    tickets_of(project).new(tickets.Draft("From the page"))
    there = tickets.open_store(repo.name, ProjectSettings())
    assert [one.title for one in there.open_tickets()] == ["From the page"]
    assert [one["path"] for one in with_folders([project])[0][0]["folders"]] == [str(repo)]
    lead = bench.leads._of(made["conversation"]["id"])
    lead._take_place(project)
    with agents.only_lead(repo.name, 0) as free:
        assert not free
    bench.store.know([repo.name])
    assert len(bench.store.state()["projects"]) == 1
    with pytest.raises(AeError, match="already"):
        bench.store.make_project("Again", [str(repo)], settings=repo.name)


def test_any_other_folder_is_only_on_the_page(home, repo, tmp_path):
    (tmp_path / "elsewhere").mkdir()
    for folders in ([], [str(tmp_path / "elsewhere")], [str(repo / "gone")]):
        assert in_terminal(folders) == ""


# A worker's conversation is none of a lead's


@pytest.fixture
def worker_talk(bench, chat):
    """The conversation with an agent that builds, and its session."""
    agents = {role: {"tool": "claude", "model": "auto", "effort": "auto"} for role in ("builder", "reviewer")}
    agreed = {"what": "The gate shuts.", "right": ["It shuts."], "checks": "", "repo": "garden", "into": "main",
              "lands": "laptop"}
    store = bench.store
    switched_on(store, chat, agreed)
    task = store.propose(chat, ticket="14", title="The gate", agreed=agreed, agents=agents)["id"]
    store.answer(store.ask_about(task, "work")["id"], ["yes"])
    store.placed(task, "/garden-14", "14-the-gate", "a" * 40)
    talk = store.talk_of(store.start(task, "a" * 40)["id"])["id"]
    session = store.begin_session(talk, "claude")["id"]
    store.record(session, {"kind": "began", "session": "its-own"})
    return talk, session


def test_the_answer_to_a_workers_question_starts_no_lead_in_its_conversation(bench, worker_talk):
    talk, session = worker_talk
    bench.store.record(session, {"kind": "asks", "id": "q1", "about": "choice", "text": "Which colour?"})
    asked = bench.question("question")
    answered = bench.store.answer(asked["id"], None, "Green")
    with pytest.raises(AeError, match="with a worker"):
        bench.leads.answered(answered)
    assert not bench.tool.opened and not bench.leads._leads
    assert bench.store.untold(talk) == [answered]


@pytest.mark.parametrize("what", ["said", "opened", "stop", "again", "fresh"])
def test_nothing_that_is_meant_for_a_worker_reaches_a_lead(bench, worker_talk, what):
    talk, _ = worker_talk
    bench.store.say(talk, "Paint it green.", "")
    with pytest.raises(AeError, match="with a worker"):
        getattr(bench.leads, what)(talk)
    assert not bench.tool.opened and not bench.leads._leads
    assert [one["text"] for one in bench.store.waiting(talk)] == ["Paint it green."]


def test_after_a_restart_no_lead_goes_on_in_a_workers_conversation(bench, chat, worker_talk):
    talk, _ = worker_talk
    bench.store.say(talk, "Paint it green.", "")
    bench.restart()
    assert list(bench.leads._leads) == [chat]  # which has yet to hear that the work was approved
