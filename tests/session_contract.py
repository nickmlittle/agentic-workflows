"""What both AI tools in `ae.sessions` have to do, with a stand-in for each one's program.

`standin_sessions.py` has what a stand-in can be told to do.
"""

import collections
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import asdict, replace
from pathlib import Path

import patience
import pytest
import standin_sessions

from ae import process, sessions
from ae.errors import AeError


class InProcess:
    """In place of `ae.sessions.program.Program`: the stand-in, here instead of in a program.

    It hears and says the same lines, also in threads of its own.
    """

    def __init__(self, command, folder, name, heard, ended, env=None):
        self.complaints = collections.deque(maxlen=20)
        self.command, self.folder, self.heard, self.ended = command, folder, heard, ended
        self.told, self.said, self.gone = queue.SimpleQueue(), queue.SimpleQueue(), threading.Event()
        self.code = 0
        sessions.program._running.add(self)
        for work in (self.listen, self.pass_on):
            threading.Thread(target=work, daemon=True).start()

    def listen(self):
        code = 0
        tool, *args = self.command
        line = self.told.get()  # first, as a program is never up before it's written to
        try:
            agent = standin_sessions.TOOLS[Path(tool).name](args, self.said.put, self.folder)
            while line is not None:
                agent.take(json.loads(line))
                line = self.told.get()
            agent.end()
        except SystemExit as ends:
            code = ends.code
        except Exception as error:  # a program would say so and end too
            self.complaints.append(repr(error))
            code = 1
        self.code = code
        self.said.put(None)

    def pass_on(self):
        while (line := self.said.get()) is not None:
            self.heard(line)
        sessions.program._running.discard(self)
        self.gone.set()
        self.ended(self.code)

    def write(self, line):
        assert "\n" not in line  # or it would be two
        if self.gone.is_set():
            raise sessions.program.NotTaken("The AI tool isn't running any more.")
        self.told.put(line)

    def has_gone(self):
        return self.gone.is_set()

    def watch(self, on):
        """Nothing it does can leave something behind."""

    def stop(self):
        self.told.put(None)
        self.gone.wait(60)

    def dies(self):
        """At once, whatever it was doing."""
        self.said.put(None)


class Opens:
    """Needs a `tool` fixture: a `SessionTool` that finds its stand-in."""

    @pytest.fixture
    def folder(self, tmp_path):
        folder = tmp_path / "a shop"
        folder.mkdir()
        return folder

    @pytest.fixture
    def start(self, folder):
        return sessions.Start("shop-lead", folder, (folder,))

    @pytest.fixture
    def open(self, tool, start):
        """Opens one, and stops it after the test."""
        opened = []

        def open(session="", **changes):
            wanted = replace(start, **changes)
            opened.append(tool.resume(wanted, session) if session else tool.start(wanted))
            return Listener(opened[-1])

        yield open
        for one in opened:
            one.stop()


class SessionContract(Opens):
    """All that needs no program of its own."""

    # Starting

    @pytest.mark.parametrize("trusted", ["none", "another", "the one it's in", "one inside it"])
    def test_refuses_a_folder_nobody_said_yes_to(self, tool, start, folder, tmp_path, trusted):
        inside, another = folder / "inside", tmp_path / "another"
        inside.mkdir(), another.mkdir()
        said = {"none": (), "another": (another, tmp_path / "gone"), "the one it's in": (tmp_path,),
                "one inside it": (inside,)}[trusted]
        for begin in (tool.start, lambda start: tool.resume(start, "abc-123")):
            with pytest.raises(sessions.NotTrusted) as refusal:
                begin(replace(start, trusted=said))
            assert refusal.value.next_step
        assert not sessions.program._running

    def test_knows_a_trusted_folder_however_it_was_written(self, open, folder):
        assert open(trusted=(folder / "..", folder / ".." / folder.name)).hears("say hello")

    def test_says_when_it_is_not_signed_in(self, tool, start, home):
        (home / "signed-out").touch()
        with pytest.raises(sessions.SignedOut, match="isn't signed in") as refusal:
            tool.start(start)
        assert "terminal of your own" in refusal.value.next_step
        assert not sessions.program._running

    def test_another_provider_has_a_sign_in_of_its_own(self, open, home):
        """Such as Amazon's. That isn't signed out."""
        (home / "signed-out").touch()
        (home / "another-provider").touch()
        assert open().hears("say hello") == "hello"

    @pytest.mark.parametrize("value", ["a b", "x&calc", "%PATH%", '"', "", "a\nb"])
    def test_refuses_what_a_command_could_take_for_something_else(self, tool, start, value):
        for name in ("model", "effort"):
            with pytest.raises(AeError):
                replace(start, **{name: value})
        with pytest.raises(sessions.NoSuchSession):
            tool.resume(start, value)

    # In a sandbox

    @pytest.fixture
    def box(self, folder, tmp_path):
        """It writes in its folder and one beside it, but not in what's kept there."""
        for name in ("temporary", "kept"):
            (tmp_path / name).mkdir()
        return sessions.Sandbox(
            writes=(folder, tmp_path / "temporary"), keeps=(folder / ".git", tmp_path / "temporary/kept"),
            hides=(tmp_path / "keys",), hides_named=(".env",), hides_in=(folder,))

    @pytest.mark.parametrize("again", [False, True])
    def test_in_a_sandbox_it_changes_files_there_without_asking_and_no_others(self, open, box, again):
        limits = sessions.Limits(sandbox=box)
        agent = open(limits=limits)
        if again:
            agent.hears("say hello")
            agent.session.stop()
            agent = open(agent.session.id, limits=limits)
        for file, may in (
            ("beans.txt", True), ("new/beans.txt", True), ("../temporary/x", True), ("../temporary/kept/x", False),
            (".git", False), (".git/config", False), ("../x", False), ("../a shop 2/x", False), ("new/../../x", False),
        ):
            events = agent.turn(f"edit {file}")
            assert agent.only("did", events).worked == may, file
            assert not [event for event in events if event.kind == "asks"]

    def test_in_a_sandbox_commands_need_no_yes_but_some_are_never_run(self, open, box):
        agent = open(limits=sessions.Limits(sandbox=box, never=("git push *",)))
        for command, may in (("echo hi", True), ("git push origin", False)):
            events = agent.turn(f"run {command}")
            assert not [event for event in events if event.kind == "asks"]
            if may:
                assert agent.only("did", events).worked

    def test_in_a_sandbox_it_can_still_ask_the_owner_something(self, open, box):
        assert "Red" in open(limits=sessions.Limits(sandbox=box)).hears("choose")

    # Talking

    def test_says_when_it_has_a_message_also_one_that_came_while_it_was_at_work(self, open):
        agent = open()
        agent.session.send("run exit 0", "first")
        assert agent.until("heard").id == "first"
        asks = agent.until("asks")
        agent.session.send("and the gate?", "second")
        agent.session.answer(asks.id, sessions.Answer(yes=True))
        assert agent.until("heard").id == "second"
        while (event := agent.next()).kind != "said":
            assert event.kind != "turn_ended"  # it's the same turn
        assert agent.until("turn_ended").how == "finished"
        assert not [one for one in agent.turn("say hello") if one.kind == "heard"]  # nobody wants to know

    def test_says_what_it_says_in_parts_and_then_whole(self, open):
        agent = open()
        agent.turn("say hello — “there” 你好")
        events = agent.turn("say it again")

        assert [event.kind for event in events] == [
            "turn_began", *["saying"] * 3, "said", "used", "turn_ended"]
        parts = [event for event in events if event.kind == "saying"]
        said = agent.only("said", events)
        assert "".join(part.text for part in parts) == said.text == "it again"
        assert {part.id for part in parts} == {said.id}
        assert events[-1] == sessions.TurnEnded("finished")
        assert [event.text for event in agent.heard if event.kind == "said"][0] == "hello — “there” 你好"

    def test_every_event_can_be_kept_as_json(self, open):
        agent = open()
        for text in ("run echo hi", "choose", "limit"):
            agent.turn(text)
        for event in agent.heard:
            data = event.as_data()
            assert data.pop("kind") == event.kind
            assert json.loads(json.dumps(data)) == json.loads(json.dumps(asdict(event)))

    # What ae gives it and what it can't do

    @pytest.fixture
    def beans(self):
        def grow(given):
            if given["kind"] == "stones":
                raise AeError("Stones don't grow.", "Try beans.")
            if given["kind"] == "none":
                raise KeyError("none")
            return f"{given['kind']} in {threading.current_thread() is threading.main_thread()}"

        takes = {"type": "object", "properties": {"kind": {"type": "string"}}, "required": ["kind"]}
        return sessions.Tool("grow", "Grows “things”", takes, grow, what="garden", names="kind")

    def test_gets_its_instructions_whole(self, open, start):
        long = 'Grow “beans” & "peas".\n%PATH% $HOME `ls`\n' * 1000
        agent = open(instructions=long)
        assert agent.hears("told") == long
        agent.session.stop()
        assert open(agent.session.id, instructions=long).hears("told") == long

    def test_knows_the_tools_of_ae(self, open, beans):
        assert json.loads(open(tools=(beans,)).hears("tools")) == [[beans.name, beans.about, beans.takes]]

    def test_uses_a_tool_of_ae(self, open, beans):
        agent = open(tools=(beans,))
        events = agent.turn('use grow {"kind": "beans"}')
        doing, did = agent.only("doing", events), agent.only("did", events)
        assert (doing.what, doing.about) == ("garden", "beans")
        assert (did.id, did.worked, did.output) == (doing.id, True, "beans in False")
        assert agent.only("said", events).text == "worked: beans in False"
        assert not [event for event in events if event.kind == "asks"]

    @pytest.mark.parametrize("kind, said", [("stones", "Stones don't grow. Try beans."), ("none", "KeyError")])
    def test_a_tool_of_ae_that_fails_tells_the_agent(self, open, beans, kind, said):
        agent = open(tools=(beans,))
        events = agent.turn(f'use grow {{"kind": "{kind}"}}')
        assert not agent.only("did", events).worked
        assert agent.only("said", events).text.startswith("failed: ") and said in agent.only("said", events).text
        assert agent.hears("say hello") == "hello"

    def test_one_that_may_not_run_a_command_is_refused_without_asking(self, open, folder):
        agent = open(limits=sessions.Limits(never=("git push *",)))
        agent.answer = sessions.Answer(yes=True)
        events = agent.turn("run echo hi && git push")
        assert not [event for event in events if event.kind == "asks" or event.kind == "did" and event.worked]
        assert [event.text for event in agent.turn("run echo hi") if event.kind == "asks"] == ["echo hi"]

    def test_one_with_shut_files_is_refused_what_names_them_and_asked_about_what_could_show_them(self, open, folder):
        (folder / ".env").write_text("KEY=made-up", encoding="utf-8")
        agent = open(limits=sessions.Limits(edits=False, secrets_in=(folder,)))
        events = agent.turn("run cat .env")
        assert not [event for event in events if event.kind == "asks" or event.kind == "did" and event.worked]
        asks = agent.only("asks", agent.turn("run grep -r KEY ."))
        assert (asks.text, "“.env”" in asks.note, asks.detail) == ("grep -r KEY .", True, "Try it")
        assert agent.only("asks", agent.turn("run echo hi")).note == ""
        (folder / "new.pem").write_text("made-up", encoding="utf-8")  # while it's open
        assert "“new.pem”" in agent.only("asks", agent.turn("run grep -r KEY .")).note
        assert not [event for event in agent.turn("run cat new.pem") if event.kind == "asks"]

    def test_without_such_files_the_question_is_as_it_was(self, open, folder):
        plain, held = (open(limits=limits).one("run grep -r KEY .", "asks") for limits in (
            sessions.Limits(edits=False), sessions.Limits(edits=False, secrets_in=(folder,))))
        assert replace(held, id=plain.id, begins="") == plain

    def test_one_that_may_write_in_one_folder_asks_there_and_is_refused_elsewhere(self, open, folder):
        (folder / "notes").mkdir()
        agent = open(limits=sessions.Limits(edits=False, writes_in=folder / "notes"))
        agent.answer = sessions.Answer(yes=True)
        for file in ("prices.txt", str(folder / "prices.txt"), "notes/../prices.txt", "notes"):
            events = agent.turn(f"edit {file}")
            assert not [event for event in events if event.kind == "asks"], file
            assert not agent.only("did", events).worked
        for file in ("notes/prices.txt", str(folder / "notes" / "new" / "prices.txt")):
            events = agent.turn(f"edit {file}")
            assert agent.only("asks", events).text == file
            assert agent.only("did", events).worked

    def test_nothing_is_not_sent(self, open):
        agent = open()
        with pytest.raises(AeError):
            agent.session.send(" \n")
        assert agent.hears("say hello") == "hello"

    def test_takes_in_what_is_sent_while_it_works(self, open):
        agent = open()
        agent.session.send("run echo hi")
        asks = agent.until("asks")
        agent.session.send("and this")
        agent.session.answer(asks.id, sessions.Answer(yes=True))
        agent.until("turn_ended")
        assert "also: and this" in [event.text for event in agent.heard if event.kind == "said"]
        assert [event.kind for event in agent.heard].count("turn_began") == 1

    def test_says_what_was_used(self, open):
        used = open().one("say hello", "used")
        assert (used.tokens_in, used.tokens_cached, used.tokens_out) == (60, 30, 4)
        assert [(one["hours"], one["used"]) for one in used.limits] == [(5, 0.25), (168, 0.5)]
        assert used.limits[0]["until"] == 1798373400

    def test_says_which_model_and_effort_it_really_ran_with(self, open):
        """Also if ae left the model to the tool."""
        assert open().one("say hello", "used").model == "standin"
        asked = open(model="big", effort="high").one("say hello", "used")
        assert (asked.model, asked.effort) == ("standin", "high")

    # Actions and questions

    def test_asks_before_a_command_and_obeys_a_yes(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        doing, asks = agent.until("doing"), agent.until("asks")
        assert (doing.what, doing.about) == ("run", "mkdir made")
        assert (asks.about, asks.what, asks.text, asks.detail) == ("permission", "run", "mkdir made", "Try it")
        assert not (folder / "made").exists()

        agent.session.answer(asks.id, sessions.Answer(yes=True))

        settled, did = agent.until("settled"), agent.until("did")
        assert (settled.id, settled.how) == (asks.id, "yes")
        assert (did.id, did.worked) == (doing.id, True)
        assert (folder / "made").is_dir()
        agent.until("turn_ended")

    def test_obeys_a_no_and_hears_why(self, open, folder):
        agent = open()
        agent.answer = sessions.Answer(yes=False, note="Not here")
        events = agent.turn("run mkdir made")
        assert agent.only("settled", events).how == "no"
        assert not agent.only("did", events).worked
        assert not (folder / "made").exists()
        assert "told: Not here" in [event.text for event in events if event.kind == "said"]

    def test_says_exactly_what_would_change_in_a_file(self, open):
        asks = open().one("edit prices.txt", "asks")
        assert (asks.about, asks.what, asks.text) == ("permission", "edit", "prices.txt")
        assert asks.detail.endswith("-old\n+new")

    def test_a_command_that_fails_and_one_that_says_a_lot(self, open):
        agent = open()
        assert not agent.one("run exit 3", "did").worked
        output = agent.one("loud", "did").output
        assert len(output) < 21_000 and "left out 30,000" in output

    @pytest.mark.parametrize("words", [["Blue"], ["Something darker"]])
    def test_asks_which_and_takes_an_option_or_own_words(self, open, words):
        agent = open()
        agent.session.send("choose")
        asks = agent.until("asks")
        assert asks.about == "choice"
        assert asks.questions == ({"question": "Which colour?", "many": False, "options": [
            {"label": "Red", "detail": "Warm"}, {"label": "Blue", "detail": "Cool"}]},)
        # Not an answer to what was asked, so it's still open.
        for wrong in ({}, {"Which size?": ["Blue"]}, {"Which colour?": []}, {"Which colour?": [" "]},
                      {"Which colour?": ["Red", "Blue"]}, {"Which colour?": "Red"}):
            with pytest.raises(AeError):
                agent.session.answer(asks.id, sessions.Answer(choices=wrong))
        agent.session.answer(asks.id, sessions.Answer(choices={"Which colour?": words}))
        assert agent.until("settled").how == "answered"
        assert not [event for event in agent.heard if event.kind == "doing"]  # asking isn't doing
        assert agent.until("said").text == f"chosen: {words[0]}"
        agent.until("turn_ended")

    def test_a_choice_can_be_declined(self, open):
        agent = open()
        agent.answer = sessions.Answer(yes=False)
        assert agent.hears("choose").endswith("none chosen")

    def test_an_answer_is_only_for_the_question_it_names(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        asks = agent.until("asks")
        with pytest.raises(AeError):
            agent.session.answer(asks.id, sessions.Answer())  # neither yes nor no
        with pytest.raises(sessions.Closed):
            agent.session.answer("another", sessions.Answer(yes=True))
        assert not (folder / "made").exists()
        agent.session.answer(asks.id, sessions.Answer(yes=False))
        with pytest.raises(sessions.Closed):
            agent.session.answer(asks.id, sessions.Answer(yes=True))
        agent.until("turn_ended")
        assert not (folder / "made").exists()

    def test_ids_are_never_used_again(self, open):
        agent = open()
        for text in ("run echo one", "run echo two", "choose"):
            agent.turn(text)
        agent.session.stop()
        again = open(agent.session.id)
        again.turn("run echo three"), again.turn("choose")
        for begins, ends in (("said", ""), ("doing", "did"), ("asks", "settled")):
            ids = [event.id for event in agent.heard + again.heard if event.kind == begins]
            assert ids and len(ids) == len(set(ids))
            if ends:
                assert ids == [event.id for event in agent.heard + again.heard if event.kind == ends]

    def test_a_helper_is_one_action_and_its_own_words_are_not_the_agents(self, open):
        events = open().turn("helper")
        doing = agent_only(events, "doing")
        assert (doing.what, doing.about) == ("helper", "Look around")
        assert agent_only(events, "did").id == doing.id
        assert not [event for event in events if event.kind == "said"]

    def test_goes_on_after_a_message_it_does_not_know(self, open):
        assert open().hears("odd") == "still here"

    # Ending a turn

    def test_stops_in_the_middle_of_an_answer_and_goes_on(self, open):
        agent = open()
        agent.session.send("long")
        agent.until("saying")
        agent.session.interrupt()
        assert agent.until("said").text == "one two three"  # what it had said isn't lost
        assert agent.until("turn_ended") == sessions.TurnEnded("interrupted")
        assert agent.hears("say hello") == "hello"

    def test_can_be_stopped_as_soon_as_something_is_sent(self, open):
        agent = open()
        agent.session.send("long")
        agent.session.interrupt()
        assert agent.until("turn_ended").how == "interrupted"
        assert agent.hears("say hello") == "hello"

    def test_says_so_when_it_will_not_stop(self, open, tool, monkeypatch):
        agent = open()
        agent.session.send("deaf")
        agent.until("saying")
        monkeypatch.setattr(sys.modules[type(tool).__module__], "ANSWERS_WITHIN", 0.2)
        with pytest.raises(AeError, match="didn't"):
            agent.session.interrupt()
        agent.session.stop()
        assert agent.rest()[-1] == sessions.Ended()

    def test_a_question_goes_when_its_turn_is_stopped(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        asks = agent.until("asks")
        agent.session.interrupt()
        assert agent.until("settled") == sessions.Settled(asks.id, "dropped")
        assert agent.until("turn_ended").how == "interrupted"
        with pytest.raises(sessions.Closed):
            agent.session.answer(asks.id, sessions.Answer(yes=True))
        assert not (folder / "made").exists()

    def test_stopping_with_nothing_under_way_does_nothing(self, open):
        agent = open()
        agent.session.interrupt()
        agent.hears("say hello")
        agent.session.interrupt()
        assert agent.hears("say hello again") == "hello again"

    @pytest.mark.parametrize("text, how", [("fail", "failed"), ("limit", "limit"), ("signed out", "signed out")])
    def test_says_how_a_turn_ended_and_can_go_on(self, open, text, how):
        agent = open()
        ended = agent.turn(text)[-1]
        assert ended.how == how and ended.why
        assert ended.until == (1798373400 if how == "limit" else 0)
        assert agent.hears("say hello") == "hello"

    # Ending the session

    def test_answers_after_what_it_left_running_was_ended(self, open):
        agent = open()
        agent.hears("leave")
        agent.session.stop()

        again = open(agent.session.id)
        events = again.turn("say hello")

        assert again.only("said", events).text == "hello"  # so its turn didn't end before that
        assert [event.kind for event in again.heard].count("turn_began") == 1
        assert again.hears("say more") == "more"

    def test_can_be_stopped_at_once_after_what_it_left_running_was_ended(self, open):
        agent = open()
        agent.hears("leave")
        agent.session.stop()

        again = open(agent.session.id)
        again.session.send("long")
        again.session.interrupt()

        assert again.until("turn_ended").how == "interrupted"
        assert again.hears("say hello") == "hello"

    def test_one_that_takes_nothing_any_more_but_goes_on_is_not_over(self, open, monkeypatch):
        """Whoever heard that it's over would wait for its end, which doesn't come."""
        monkeypatch.setattr(sessions, "ENDS_WITHIN", 0.1)
        agent = open()

        def refuses(line):
            raise sessions.program.NotTaken("It isn't listening.")

        with monkeypatch.context() as deaf:
            deaf.setattr(agent.session._program, "write", refuses)
            with pytest.raises(AeError, match="isn't listening") as refusal:
                agent.session.send("say lost")
        assert not isinstance(refusal.value, sessions.Over)
        assert agent.until("turn_ended").how == "failed"
        assert agent.hears("say hello") == "hello"

    def test_an_answer_when_its_program_has_only_just_gone_did_not_go_in(self, open):
        agent = open()
        agent.session.send("choose")
        asks, its, waits = agent.until("asks"), agent.session._program, threading.Event()
        ended, wait = its.ended, agent.session._over.wait
        its.ended = lambda code: (waits.wait(60), ended(code))  # it only hears of it once it waits for that
        agent.session._over.wait = lambda within: (waits.set(), wait(within))[1]
        its.dies()
        assert patience.comes(its.gone)
        with pytest.raises(sessions.Over):
            agent.session.answer(asks.id, sessions.Answer(choices={"Which colour?": ["Red"]}))
        assert [event.how for event in agent.rest() if event.kind == "settled"] == ["dropped"]

    def test_says_when_there_is_no_such_conversation(self, tool, start):
        with pytest.raises(sessions.NoSuchSession):
            tool.resume(start, "11111111-2222-4333-8444-555555555555")
        assert not sessions.program._running


@pytest.fixture
def knows_late(monkeypatch):
    """A session only hears that its program has gone once that was given something."""
    refused = threading.Event()
    end, write = sessions.program.Family.end, sessions.program.Program.write
    has_gone = sessions.program.Program.has_gone

    def ends(family, known):
        refused.wait(60)
        end(family, known)

    def writes(program, line):
        try:
            write(program, line)
        except AeError:
            refused.set()
            raise

    def tells(program):
        if has_gone(program):
            refused.set()
        return has_gone(program)

    monkeypatch.setattr(sessions.program.Program, "has_gone", tells)
    monkeypatch.setattr(sessions.program.Family, "end", ends)
    monkeypatch.setattr(sessions.program.Program, "write", writes)


class ProgramContract(Opens):
    """Starting, ending and being killed, with the stand-in as a real program."""

    def test_finds_its_program_and_version(self, tool):
        assert tool.name in sessions.NAMES and tool.label and tool.how_to_install
        assert tool.find().version == "9.9.9"

    def test_says_when_it_is_not_installed(self, tool, start, monkeypatch):
        monkeypatch.setenv("PATH", "")
        assert tool.find() is None
        with pytest.raises(AeError, match="isn't installed"):
            tool.start(start)

    def test_is_started_in_its_folder_as_an_agent_and_not_as_a_child_of_ours(self, open, folder, monkeypatch):
        parents = ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_MESSAGING_TOKEN", "CODEX_THREAD_ID",
                   "CMUX_SOCKET_PATH", "AE_RUN", "AE_TAB", "AE_PAGE_KEY")
        for name in parents:
            monkeypatch.setenv(name, "of-a-parent")
        monkeypatch.setenv("AE_AGENT", "another")
        monkeypatch.setenv("AE_CONFIG_DIR", str(folder))
        monkeypatch.setenv("CLAUDE_CODE_USE_BEDROCK", "0")

        told = json.loads(open().hears("env"))

        assert os.path.samefile(told["folder"], folder)
        env = told["env"]
        assert not [name for name in env if env[name] == "of-a-parent"]
        assert env["AE_AGENT"] == "shop-lead"  # or `ae` would take it for the owner
        assert env["AE_CONFIG_DIR"] == str(folder)  # or it would use other settings than ae here
        assert env["CLAUDE_CODE_USE_BEDROCK"] == "0"

    def test_looks_past_the_stand_ins_of_a_terminal(self, tool, tmp_path, monkeypatch):
        real = tool.find().path
        for place in ("cmux-tui/builds/abc/shims", "cmux-cli-shims", "cmux-cli-shims/1"):
            shim = tmp_path / place
            shim.mkdir(parents=True)
            shutil.copy(real, shim / real.name)
            monkeypatch.setenv("PATH", f"{shim}{os.pathsep}{os.environ['PATH']}")
        assert tool.find().path == real

    def test_never_runs_one_from_the_current_folder(self, tool, tmp_path, monkeypatch):
        shutil.copy(tool.find().path, tmp_path)
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("PATH", os.pathsep.join(("", ".")))
        assert tool.find() is None

    def test_resumes_in_a_new_process(self, open):
        agent = open()
        assert agent.hears("say hello — “there” 你好") == "hello — “there” 你好"
        assert agent.heard[0] == sessions.Began(agent.session.id)
        agent.session.stop()

        again = open(agent.session.id)
        assert again.session.id == agent.session.id
        assert again.hears("recall") == "say hello — “there” 你好 / recall"

    def test_a_long_line_comes_out_whole(self, open):
        assert "left out 30,000" in open().one("loud", "did").output

    def test_what_is_under_way_ends_when_it_is_stopped(self, open):
        agent = open()
        agent.session.send("run echo hi")
        asks = agent.until("asks")
        agent.session.stop()
        assert [(event.kind, getattr(event, "how", "")) for event in agent.rest()] == [
            ("settled", "dropped"), ("did", ""), ("turn_ended", "interrupted"), ("ended", "")]
        assert not sessions.program._running
        assert agent.heard[-1].why == ""
        for late in (lambda: agent.session.send("hello"), lambda: agent.session.answer(
                asks.id, sessions.Answer(yes=True))):
            with pytest.raises(AeError):
                late()
        agent.session.stop(), agent.session.interrupt()  # again, which does nothing
        assert list(agent.session.events()) == [sessions.Ended()]

    @pytest.mark.unheld
    def test_stopping_ends_all_it_started(self, open):
        agent = open()
        left = int(agent.hears("leave"))
        assert process.is_running(left)
        agent.session.stop()
        assert soon(lambda: not process.is_running(left))

    @pytest.mark.unheld
    def test_all_of_them_can_be_stopped_at_once(self, open):
        agents = [open(), open()]
        left = [int(agent.hears("leave")) for agent in agents]
        sessions.stop_all()
        assert soon(lambda: not any(map(process.is_running, left)))
        assert [agent.rest()[-1] for agent in agents] == [sessions.Ended()] * 2  # as it was asked to

    @pytest.mark.unheld
    def test_says_so_when_it_ends_by_itself_and_leaves_nothing_behind(self, open):
        agent = open()
        left = int(agent.hears("leave"))
        agent.session.send("crash")
        assert agent.until("said").text == "one two"
        ended = agent.until("turn_ended")
        assert ended.how == "failed" and "Something broke in here" in ended.why
        assert "Something broke in here" in agent.until("ended").why
        assert soon(lambda: not process.is_running(left))
        with pytest.raises(sessions.Over):
            agent.session.send("hello")

    @pytest.mark.parametrize("last", ["quit", "crash"])  # at rest, and in the middle of a turn
    def test_what_is_sent_when_its_program_has_only_just_gone_did_not_go_in(self, open, knows_late, last):
        agent = open()
        agent.hears("say hello")
        agent.session.send(last)
        if last == "quit":
            agent.until("turn_ended")
        assert soon(lambda: agent.session._program._process.poll() is not None)

        with pytest.raises(sessions.Over) as refusal:
            agent.session.send("say lost")

        assert refusal.value.next_step
        rest = agent.rest()
        assert [event.kind for event in rest].count("turn_ended") == 1
        assert rest[-1].kind == "ended" and rest[-1].why == rest[-2].why  # the tool's own reason, for both
        assert open(agent.session.id).hears("recall") == f"say hello / {last} / recall"

    @pytest.mark.unheld
    def test_ends_with_ae(self, tool, start, tmp_path):
        """Whoever started it only has to end."""
        script = tmp_path / "service.py"
        script.write_text(
            "import sys; from pathlib import Path; from ae import sessions\n"
            "folder = Path(sys.argv[2])\n"
            "session = sessions.get(sys.argv[1]).start(sessions.Start('a', folder, (folder,)))\n"
            "session.send('leave')\n"
            "print(next(event.text for event in session.events() if event.kind == 'said'))\n",
            encoding="utf-8",
        )
        done = subprocess.run([sys.executable, str(script), tool.name, str(start.folder)],
                              capture_output=True, text=True, timeout=60)
        assert done.returncode == 0 and not done.stderr, done.stderr
        assert soon(lambda: not process.is_running(int(done.stdout)))


def agent_only(events, kind):
    (only,) = [event for event in events if event.kind == kind]
    return only


def soon(true):
    """However long a program takes to start on a slow machine."""
    return patience.until(true)


class Listener:
    """Hears a session out, in a thread as a program would, and answers what it asks."""

    def __init__(self, session):
        self.session, self.heard, self.at = session, [], 0
        self.answer = None
        self.new = threading.Condition()
        self.thread = threading.Thread(target=self.listen, daemon=True)
        self.thread.start()

    def listen(self):
        for event in self.session.events():
            with self.new:
                self.heard.append(event)
                self.new.notify_all()

    def next(self):
        with self.new:
            assert self.new.wait_for(lambda: len(self.heard) > self.at, 60), self.heard
            self.at += 1
            return self.heard[self.at - 1]

    def until(self, kind):
        while True:
            event = self.next()
            if event.kind == kind:
                return event
            assert event.kind != "ended", self.heard

    def turn(self, text):
        """What it does because of this. Its questions get `answer`, or a yes."""
        begun = self.at
        self.session.send(text)
        while (event := self.next()).kind != "turn_ended":
            if event.kind == "asks":
                yes = sessions.Answer(yes=True) if event.about == "permission" else sessions.Answer(
                    choices={one["question"]: ["Red"] for one in event.questions})
                self.session.answer(event.id, self.answer or yes)
        return [event for event in self.heard[begun : self.at] if event.kind != "began"]

    def rest(self):
        patience.ends(self.thread)
        begun, self.at = self.at, len(self.heard)
        return self.heard[begun:]

    def hears(self, text):
        return "\n".join(event.text for event in self.turn(text) if event.kind == "said")

    def one(self, text, kind):
        return self.only(kind, self.turn(text))

    def only(self, kind, events):
        return agent_only(events, kind)
